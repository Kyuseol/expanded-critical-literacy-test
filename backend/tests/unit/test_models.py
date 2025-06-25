import pytest
from app.models.models import User, Question

class TestUserModel:
    """사용자 모델 테스트"""
    
    def test_create_user(self, db_session):
        """사용자 생성 테스트"""
        # Given
        user_data = {
            "student_id": "20230001",
            "name": "홍길동",
            "is_admin": False
        }
        
        # When
        user = User(**user_data)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        
        # Then
        assert user.id is not None
        assert user.student_id == "20230001"
        assert user.name == "홍길동"
        assert user.is_admin is False
        assert user.created_at is not None
    
    def test_create_admin_user(self, db_session):
        """관리자 사용자 생성 테스트"""
        # Given
        admin_data = {
            "student_id": "admin",
            "name": "관리자",
            "is_admin": True
        }
        
        # When
        admin = User(**admin_data)
        db_session.add(admin)
        db_session.commit()
        db_session.refresh(admin)
        
        # Then
        assert admin.is_admin is True
        assert admin.student_id == "admin"
    
    def test_user_unique_student_id(self, db_session):
        """학번 유일성 테스트"""
        # Given
        user1 = User(student_id="duplicate", name="사용자1", is_admin=False)
        user2 = User(student_id="duplicate", name="사용자2", is_admin=False)
        
        # When & Then
        db_session.add(user1)
        db_session.commit()
        
        db_session.add(user2)
        with pytest.raises(Exception):  # 무결성 제약 위반
            db_session.commit()

class TestQuestionModel:
    """문항 모델 테스트"""
    
    def test_create_mcq_question(self, db_session):
        """선다형 문항 생성 테스트"""
        # Given
        question_data = {
            "title": "테스트 선다형 문항",
            "stem": "다음 중 올바른 답은?",
            "question_type": "mcq",
            "options": ["A", "B", "C", "D"],
            "correct_answer": "B",
            "difficulty": 0.6,
            "tags": ["테스트", "선다형"],
            "explanation": "정답은 B입니다."
        }
        
        # When
        question = Question(**question_data)
        db_session.add(question)
        db_session.commit()
        db_session.refresh(question)
        
        # Then
        assert question.id is not None
        assert question.title == "테스트 선다형 문항"
        assert question.question_type == "mcq"
        assert question.options == ["A", "B", "C", "D"]
        assert question.correct_answer == "B"
        assert question.difficulty == 0.6
        assert question.created_at is not None
        assert question.updated_at is None
    
    def test_question_options_list_property(self, db_session):
        """문항 options_list 속성 테스트"""
        # Given
        question = Question(
            title="옵션 테스트",
            stem="테스트 지문",
            question_type="mcq",
            options=["옵션1", "옵션2", "옵션3"],
            correct_answer="옵션1",
            difficulty=0.5,
            tags=["테스트"]
        )
        db_session.add(question)
        db_session.commit()
        db_session.refresh(question)
        
        # When
        options_list = question.options_list
        
        # Then
        assert options_list == ["옵션1", "옵션2", "옵션3"]
    
    def test_question_tags_list_property(self, db_session):
        """문항 tags_list 속성 테스트"""
        # Given
        question = Question(
            title="태그 테스트",
            stem="테스트 지문",
            question_type="mcq",
            options=["A", "B"],
            correct_answer="A",
            difficulty=0.5,
            tags=["태그1", "태그2", "카테고리"]
        )
        db_session.add(question)
        db_session.commit()
        db_session.refresh(question)
        
        # When
        tags_list = question.tags_list
        
        # Then
        assert tags_list == ["태그1", "태그2", "카테고리"]
    
    def test_question_with_sub_questions(self, db_session):
        """하위 문항이 있는 문항 테스트"""
        # Given
        sub_questions = [
            {
                "stem": "하위 문항 1",
                "question_type": "mcq",
                "options": ["A", "B", "C"],
                "correct_answer": "A",
                "difficulty": 0.3
            },
            {
                "stem": "하위 문항 2", 
                "question_type": "essay",
                "correct_answer": "키워드1, 키워드2",
                "difficulty": 0.7
            }
        ]
        
        question = Question(
            title="복합 문항",
            stem="이 문항은 여러 하위 문항을 포함합니다.",
            question_type="complex",
            correct_answer="",
            difficulty=0.5,
            tags=["복합"],
            sub_questions=sub_questions
        )
        
        # When
        db_session.add(question)
        db_session.commit()
        db_session.refresh(question)
        
        # Then
        assert question.sub_questions_list == sub_questions
        assert len(question.sub_questions_list) == 2
        assert question.sub_questions_list[0]["stem"] == "하위 문항 1"
    
    def test_question_with_sources(self, db_session):
        """출처가 있는 문항 테스트"""
        # Given
        sources = [
            {
                "title": "출처 1",
                "content": "출처 내용 1",
                "source_type": "text"
            },
            {
                "title": "출처 2",
                "content": "출처 내용 2", 
                "source_type": "web"
            }
        ]
        
        question = Question(
            title="출처가 있는 문항",
            stem="다음 자료를 참고하여 답하시오.",
            question_type="mcq",
            options=["A", "B", "C", "D"],
            correct_answer="C",
            difficulty=0.7,
            tags=["출처"],
            sources=sources
        )
        
        # When
        db_session.add(question)
        db_session.commit()
        db_session.refresh(question)
        
        # Then
        assert question.sources_list == sources
        assert len(question.sources_list) == 2
        assert question.sources_list[0]["title"] == "출처 1" 