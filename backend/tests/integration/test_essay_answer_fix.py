"""
서술형 답변 저장 및 평가 제출 CORS 수정사항 테스트
"""
import pytest
import json
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.models import Question, Assessment, Answer, User
from app.api.deps import get_db

client = TestClient(app)


class TestEssayAnswerFix:
    """서술형 답변 수정사항 테스트 클래스"""
    
    @pytest.fixture
    def test_essay_question(self, db_session: Session):
        """테스트용 서술형 문항 생성"""
        question = Question(
            id=999,
            title="테스트 서술형 문항",
            stem="다음 주제에 대해 서술하시오: 인공지능의 장단점",
            question_type="essay",
            correct_answer="인공지능, 장점, 단점, 효율성, 윤리",
            difficulty=0.5,
            explanation="키워드 기반 채점",
            # 필수 필드들 추가
            options="[]",
            tags="[]",
            material="",
            ai_response="",
            sub_questions="[]",
            sources="[]",
            drag_items="[]",
            drop_targets="[]",
            drag_drop_mapping="{}",
            ox_statements="[]",
            ox_answers="[]",
            text_block="",
            text_sentences="[]",
            highlight_instruction="",
            correct_sentences="[]"
        )
        db_session.add(question)
        db_session.commit()
        db_session.refresh(question)
        return question
    
    @pytest.fixture
    def test_user(self, db_session: Session):
        """테스트용 사용자 생성"""
        user = User(
            id=999,
            student_id="TEST999",
            name="테스트 사용자",
            is_admin=False
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user
    
    @pytest.fixture
    def test_assessment(self, db_session: Session, test_user):
        """테스트용 평가 생성"""
        assessment = Assessment(
            id=999,
            user_id=test_user.id,
            is_completed=False
        )
        db_session.add(assessment)
        db_session.commit()
        db_session.refresh(assessment)
        return assessment

    def test_essay_answer_save_and_load(self, db_session: Session, test_essay_question, test_assessment):
        """서술형 답변 저장 및 로드 테스트"""
        # Given: 서술형 답변 데이터
        essay_answer = "인공지능은 효율성을 높이는 장점이 있지만, 윤리적 문제와 일자리 대체라는 단점도 있습니다."
        
        # When: 답변 저장
        response = client.patch(f"/api/assessment/answer/{test_essay_question.id}", 
                              json={"user_answer": essay_answer})
        
        # Then: 저장 성공
        assert response.status_code == 200
        
        # 데이터베이스에서 확인
        saved_answer = db_session.query(Answer).filter(
            Answer.assessment_id == test_assessment.id,
            Answer.question_id == test_essay_question.id
        ).first()
        
        assert saved_answer is not None
        assert saved_answer.user_answer == essay_answer
        
        print(f"✅ 서술형 답변 저장 테스트 통과: {essay_answer[:50]}...")
    
    def test_essay_answer_update(self, db_session: Session, test_essay_question, test_assessment):
        """서술형 답변 수정 테스트"""
        # Given: 기존 답변 저장
        initial_answer = "초기 답변입니다."
        client.patch(f"/api/assessment/answer/{test_essay_question.id}", 
                    json={"user_answer": initial_answer})
        
        # When: 답변 수정
        updated_answer = "수정된 답변입니다. 인공지능의 장점과 단점을 포함합니다."
        response = client.patch(f"/api/assessment/answer/{test_essay_question.id}", 
                              json={"user_answer": updated_answer})
        
        # Then: 수정 성공
        assert response.status_code == 200
        
        # 데이터베이스에서 확인 (기존 답변이 업데이트되어야 함)
        answers = db_session.query(Answer).filter(
            Answer.assessment_id == test_assessment.id,
            Answer.question_id == test_essay_question.id
        ).all()
        
        assert len(answers) == 1  # 중복 생성되지 않아야 함
        assert answers[0].user_answer == updated_answer
        
        print(f"✅ 서술형 답변 수정 테스트 통과: {updated_answer[:50]}...")
    
    def test_submit_cors_options(self):
        """평가 제출 CORS OPTIONS 메서드 테스트"""
        # When: OPTIONS 요청
        response = client.options("/api/assessment/submit")
        
        # Then: 성공 응답
        assert response.status_code == 200
        
        print("✅ CORS OPTIONS 메서드 테스트 통과")
    
    def test_answer_cors_options(self):
        """답변 저장 CORS OPTIONS 메서드 테스트"""
        # When: OPTIONS 요청
        response = client.options("/api/assessment/answer/1")
        
        # Then: 성공 응답
        assert response.status_code == 200
        
        print("✅ 답변 CORS OPTIONS 메서드 테스트 통과")
    
    def test_submit_assessment_integration(self, db_session: Session, test_essay_question, test_assessment):
        """평가 제출 통합 테스트"""
        # Given: 서술형 답변 저장
        essay_answer = "인공지능은 효율성 향상이라는 장점과 윤리적 우려라는 단점을 모두 가지고 있습니다."
        client.patch(f"/api/assessment/answer/{test_essay_question.id}", 
                    json={"user_answer": essay_answer})
        
        # When: 평가 제출
        response = client.post("/api/assessment/submit")
        
        # Then: 제출 성공 및 채점 결과 반환
        assert response.status_code == 200
        
        result = response.json()
        assert "total_score" in result
        assert "question_results" in result
        assert "feedback" in result
        
        # 평가 완료 상태 확인
        assessment = db_session.query(Assessment).filter(Assessment.id == test_assessment.id).first()
        assert assessment.is_completed == True
        assert assessment.total_score is not None
        
        print(f"✅ 평가 제출 통합 테스트 통과: 총점 {result['total_score']}")


class TestAnswerDataStructure:
    """답변 데이터 구조 테스트"""
    
    def test_essay_answer_structure(self, db_session: Session):
        """서술형 답변 데이터 구조 테스트"""
        # Given: 서술형 답변 데이터
        answer_data = {
            "user_answer": "테스트 서술형 답변입니다."
        }
        
        # When: JSON 직렬화/역직렬화
        json_str = json.dumps(answer_data)
        parsed_data = json.loads(json_str)
        
        # Then: 데이터 구조 유지
        assert parsed_data["user_answer"] == answer_data["user_answer"]
        assert isinstance(parsed_data["user_answer"], str)
        
        print("✅ 서술형 답변 데이터 구조 테스트 통과")
    
    def test_mixed_answer_types(self, db_session: Session):
        """다양한 문항 유형 답변 테스트"""
        # Given: 다양한 유형의 답변
        answers = {
            "essay": {"user_answer": "서술형 답변"},
            "mcq": {"user_answer": "A"},
            "ox_check": {"user_answer": json.dumps({"stmt1": True, "stmt2": False})},
            "drag_drop": {"user_answer": json.dumps({"item1": "target1", "item2": "target2"})},
            "sentence_highlight": {"user_answer": "1,3,5"}
        }
        
        # When/Then: 각 답변 타입 검증
        for answer_type, answer_data in answers.items():
            # JSON 직렬화 가능 확인
            json_str = json.dumps(answer_data)
            parsed_data = json.loads(json_str)
            
            assert "user_answer" in parsed_data
            assert parsed_data["user_answer"] == answer_data["user_answer"]
            
            print(f"✅ {answer_type} 답변 구조 테스트 통과")


if __name__ == "__main__":
    print("🧪 서술형 답변 및 평가 제출 수정사항 테스트 시작...")
    pytest.main([__file__, "-v"]) 