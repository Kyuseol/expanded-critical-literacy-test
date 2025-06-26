from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from datetime import datetime
import json

from app.api.deps import get_db
from app.models.models import User, Question, Assessment, Answer
from app.schemas.schemas import (
    QuestionResponse, AnswerCreate, AnswerUpdate, AnswerResponse,
    AssessmentCreate, AssessmentResponse, SubmitAssessment, AssessmentResult,
    Source, SubQuestion, IndividualQuestionResponse
)
from app.api.routes.auth import get_current_user
from app.services.assessment_service import grade_assessment

router = APIRouter()

# OPTIONS 메서드를 명시적으로 처리하는 핸들러 추가
@router.options("/answer/{question_id}")
async def options_answer(question_id: int):
    # CORS preflight 요청에 대해 빈 응답을 반환
    return {}

@router.get("/questions", response_model=List[QuestionResponse])
async def get_questions(
    # 개발 테스트를 위해 일시적으로 authentication 비활성화
    # current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """현재 평가에 포함된 문항 목록을 가져옵니다."""
    print("🔍 DEBUG: get_questions API 호출됨")
    
    # 실제 구현에서는 사용자별 평가 구성에 따라 문항을 필터링할 수 있습니다.
    try:
        # 데이터베이스 연결 정보 확인
        print(f"🔍 DEBUG: 사용 중인 DB URL: {db.bind.url}")
        
        questions = db.query(Question).all()
        print(f"🔍 DEBUG: 조회된 문항 개수: {len(questions)}")
        
        if len(questions) > 0:
            print(f"🔍 DEBUG: 첫 번째 문항 ID: {questions[0].id}, 제목: {questions[0].title}")
        else:
            print("🔍 DEBUG: 조회된 문항이 없습니다!")
            # 직접 SQL 쿼리로 확인
            result = db.execute(text("SELECT COUNT(*) FROM questions")).fetchone()
            print(f"🔍 DEBUG: 직접 SQL 카운트: {result[0] if result else 'None'}")
            
    except Exception as e:
        print(f"❌ DEBUG: 문항 조회 중 오류: {e}")
        import traceback
        traceback.print_exc()
        questions = []
    
    # Add question information to response as plain dictionaries
    results = []
    for q in questions:
        # Parse JSON fields safely
        def safe_parse_json(field_value, field_name, question_id):
            if field_value is None:
                return None
                
            if not isinstance(field_value, str):
                return field_value
                
            try:
                return json.loads(field_value)
            except (json.JSONDecodeError, TypeError):
                print(f"Warning: Could not parse {field_name} for question {question_id}")
                return None
        
        # Parse all JSON fields using the helper function
        sub_questions_data = safe_parse_json(q.sub_questions, "sub_questions", q.id)
        sources_data = safe_parse_json(q.sources, "sources", q.id)
        options_data = safe_parse_json(q.options, "options", q.id)
        tags_data = safe_parse_json(q.tags, "tags", q.id)
        
        # Parse additional JSON fields for sentence highlight questions
        text_sentences_data = safe_parse_json(q.text_sentences, "text_sentences", q.id)
        correct_sentences_data = safe_parse_json(q.correct_sentences, "correct_sentences", q.id)
        
        # Create a dictionary with properly parsed JSON fields
        q_dict = {
            "id": q.id,
            "title": q.title,
            "stem": q.stem,
            "options": options_data,
            "question_type": q.question_type,
            "difficulty": q.difficulty,
            "tags": tags_data,
            "explanation": q.explanation,
            "ai_response": q.ai_response,
            "created_at": q.created_at if q.created_at else datetime.now(),
            "updated_at": q.updated_at if q.updated_at else datetime.now(),
            "sub_questions": sub_questions_data,
            "sources": sources_data,
            # Add fields for sentence highlight questions
            "text_block": q.text_block,
            "text_sentences": text_sentences_data,
            "highlight_instruction": q.highlight_instruction,
            "correct_sentences": correct_sentences_data
        }
        
        results.append(q_dict)
        print(f"🔍 DEBUG: 문항 {q.id} 처리 완료, results 길이: {len(results)}")
    
    print(f"🔍 DEBUG: 최종 반환할 results 길이: {len(results)}")
    return results

@router.get("/individual-questions", response_model=List[IndividualQuestionResponse])
async def get_individual_questions(
    db: Session = Depends(get_db)
):
    """하위 문항들을 개별 문항으로 분리하여 반환합니다."""
    print("🔍 DEBUG: get_individual_questions API 호출됨")
    
    try:
        questions = db.query(Question).all()
        print(f"🔍 DEBUG: 조회된 문항 세트 개수: {len(questions)}")
        
        # 개별 문항들을 저장할 리스트
        individual_questions = []
        
        for q in questions:
            # JSON 필드 파싱 함수
            def safe_parse_json(field_value, field_name, question_id):
                if field_value is None:
                    return None
                    
                if not isinstance(field_value, str):
                    return field_value
                    
                try:
                    return json.loads(field_value)
                except (json.JSONDecodeError, TypeError):
                    print(f"Warning: Could not parse {field_name} for question {question_id}")
                    return None
            
            # JSON 필드들 파싱
            sub_questions_data = safe_parse_json(q.sub_questions, "sub_questions", q.id)
            sources_data = safe_parse_json(q.sources, "sources", q.id)
            options_data = safe_parse_json(q.options, "options", q.id)
            tags_data = safe_parse_json(q.tags, "tags", q.id)
            text_sentences_data = safe_parse_json(q.text_sentences, "text_sentences", q.id)
            correct_sentences_data = safe_parse_json(q.correct_sentences, "correct_sentences", q.id)
            
            # 하위 문항이 있는 경우 각각을 개별 문항으로 분리
            if sub_questions_data and isinstance(sub_questions_data, list) and len(sub_questions_data) > 0:
                for i, sub_q in enumerate(sub_questions_data):
                    # 개별 문항 생성 (상위 문항의 정보 + 하위 문항의 정보)
                    individual_question = {
                        "id": f"{q.id}-{i+1}",  # 고유 ID 생성
                        "original_id": q.id,    # 원본 문항 ID
                        "sub_question_index": i,
                        "title": f"{q.title} - 문항 {i+1}",
                        "stem": sub_q.get("stem", ""),
                        "options": sub_q.get("options", []),
                        "question_type": sub_q.get("question_type", "mcq"),
                        "difficulty": sub_q.get("difficulty", q.difficulty),
                        "tags": tags_data,
                        "explanation": sub_q.get("explanation", ""),
                        "ai_response": q.ai_response,  # 상위 문항의 AI 응답 유지
                        "created_at": q.created_at if q.created_at else datetime.now(),
                        "updated_at": q.updated_at if q.updated_at else datetime.now(),
                        "sub_questions": None,  # 개별 문항에서는 하위 문항 없음
                        "sources": sources_data,  # 상위 문항의 출처 유지
                        "text_block": q.text_block,  # sentence_highlight용
                        "text_sentences": text_sentences_data,  # sentence_highlight용
                        "highlight_instruction": q.highlight_instruction,
                        "correct_sentences": correct_sentences_data,
                        "correct_answer": sub_q.get("correct_answer", "")
                    }
                    individual_questions.append(individual_question)
            else:
                # 하위 문항이 없는 경우 메인 문항을 그대로 추가
                main_question = {
                    "id": str(q.id),
                    "original_id": q.id,
                    "sub_question_index": None,
                    "title": q.title,
                    "stem": q.stem,
                    "options": options_data,
                    "question_type": q.question_type,
                    "difficulty": q.difficulty,
                    "tags": tags_data,
                    "explanation": q.explanation,
                    "ai_response": q.ai_response,
                    "created_at": q.created_at if q.created_at else datetime.now(),
                    "updated_at": q.updated_at if q.updated_at else datetime.now(),
                    "sub_questions": None,
                    "sources": sources_data,
                    "text_block": q.text_block,
                    "text_sentences": text_sentences_data,
                    "highlight_instruction": q.highlight_instruction,
                    "correct_sentences": correct_sentences_data
                }
                individual_questions.append(main_question)
        
        print(f"🔍 DEBUG: 분리된 개별 문항 개수: {len(individual_questions)}")
        return individual_questions
        
    except Exception as e:
        print(f"❌ DEBUG: 개별 문항 조회 중 오류: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"문항을 불러오는 중 오류가 발생했습니다: {str(e)}"
        )

@router.post("/start", response_model=AssessmentResponse)
async def start_assessment(
    assessment_create: AssessmentCreate,
    # 개발 테스트를 위해 일시적으로 authentication 비활성화
    # current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """새로운 평가를 시작합니다."""
    # 이미 진행 중인 미완료 평가가 있는지 확인
    existing_assessment = db.query(Assessment).filter(
        Assessment.user_id == assessment_create.user_id,
        Assessment.is_completed == False
    ).first()
    
    if existing_assessment:
        return existing_assessment
    
    # 새 평가 생성
    new_assessment = Assessment(
        user_id=assessment_create.user_id,
        start_time=datetime.now(),
        is_completed=False
    )
    db.add(new_assessment)
    db.commit()
    db.refresh(new_assessment)
    
    return new_assessment

@router.patch("/answer/{question_id}", response_model=AnswerResponse)
async def save_answer(
    question_id: int,
    answer_update: AnswerUpdate,
    # 개발 테스트를 위해 일시적으로 authentication 비활성화
    # current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # 개발 환경에서 테스트용 사용자 지정
        user_id = 1  # 테스트용 사용자 ID

        # 현재 진행 중인 평가 확인
        assessment = db.query(Assessment).filter(
            Assessment.user_id == user_id,
            Assessment.is_completed == False
        ).first()
        # 진행 중인 평가가 없으면 새로 생성
        if not assessment:
            assessment = Assessment(
                user_id=user_id,
                start_time=datetime.now(),
                is_completed=False
            )
            db.add(assessment)
            db.commit()
            db.refresh(assessment)

        # 문항 존재 확인
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="문항을 찾을 수 없습니다."
            )

        # 기존 답변이 있는지 확인
        answer = db.query(Answer).filter(
            Answer.assessment_id == assessment.id,
            Answer.question_id == question_id
        ).first()

        if answer:
            # 기존 답변 업데이트
            answer.user_answer = answer_update.user_answer
            answer.submitted_at = datetime.now()
        else:
            # 새 답변 생성
            answer = Answer(
                assessment_id=assessment.id,
                question_id=question_id,
                user_answer=answer_update.user_answer,
                submitted_at=datetime.now()
            )
            db.add(answer)

        db.commit()
        db.refresh(answer)
        return answer
    except Exception as e:
        print(f"PATCH /answer/{question_id} error: {e}")
        raise

@router.post("/submit", response_model=AssessmentResult)
async def submit_assessment(
    # 개발 테스트를 위해 일시적으로 authentication 비활성화
    # current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """평가를 제출하고 채점 결과를 반환합니다."""
    # 개발 환경에서 테스트용 사용자 지정
    user_id = 1  # 테스트용 사용자 ID
    
    # 현재 진행 중인 평가 확인
    assessment = db.query(Assessment).filter(
        Assessment.user_id == user_id,
        Assessment.is_completed == False
    ).first()
    
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="제출할 평가가 없습니다."
        )
    
    # 평가 완료 처리
    assessment.end_time = datetime.now()
    assessment.is_completed = True
    
    # 채점 서비스 호출
    result = grade_assessment(assessment.id, db)
    
    # 총점 업데이트
    assessment.total_score = result.total_score
    db.commit()
    
    return result 