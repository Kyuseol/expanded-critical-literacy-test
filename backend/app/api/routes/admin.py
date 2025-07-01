from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import pandas as pd
import io
import json
import re
import logging
import traceback
from sqlalchemy.sql import text
from datetime import datetime

# 로깅 설정
logger = logging.getLogger("uvicorn")
logger.setLevel(logging.DEBUG)

from app.api.deps import get_db
from app.models.models import User, Question, Assessment, Answer
from app.schemas.schemas import (
    QuestionCreate, QuestionUpdate, QuestionResponse, QuestionWithAnswer,
    QuestionStat, UserStat, UserResponse,
    DragItem, DropTarget, DragDropMapping,
    OXStatement, OXAnswer,
    TextSentence
)
from app.api.routes.auth import get_current_admin
from app.db.seed_data import auto_seed_database

router = APIRouter()

@router.get("/questions", response_model=List[QuestionWithAnswer])
async def get_all_questions(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """모든 문항을 가져옵니다 (관리자용)."""
    try:
        logger.debug("====== Starting get_all_questions ======")
        logger.debug(f"Current admin user: {current_user.student_id}, is_admin: {current_user.is_admin}")
        
        # 데이터베이스 연결 확인
        try:
            connection_test = db.execute(text("SELECT 1")).fetchone()
            if not connection_test or connection_test[0] != 1:
                logger.error("데이터베이스 연결 테스트 실패")
                raise Exception("Database connection test failed")
            logger.debug("데이터베이스 연결 성공 확인됨")
        except Exception as db_error:
            logger.error(f"데이터베이스 연결 실패: {db_error}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"데이터베이스 연결 오류: {str(db_error)}"
            )
        
        # 문항 조회
        try:
            questions = db.query(Question).all()
            logger.debug(f"Found {len(questions)} questions in database")
        except Exception as query_error:
            logger.error(f"문항 조회 중 오류: {query_error}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"문항 조회 중 오류: {str(query_error)}"
            )
        
        # 빈 목록인 경우 처리
        if not questions:
            logger.debug("No questions found in database, returning empty list")
            return []
        
        questions_with_answers = [q.to_dict() for q in questions]
        
        logger.debug(f"관리자용 문항 조회: {len(questions_with_answers)}개 문항 반환")
        
        return questions_with_answers
        
    except Exception as e:
        logger.error(f"Global error in get_all_questions: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"문항 목록을 가져오는 중 오류가 발생했습니다: {str(e)}"
        )

@router.post("/questions", response_model=QuestionWithAnswer)
async def create_question(
    question: QuestionCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """새로운 문항을 생성합니다."""
    try:
        # Pydantic 모델을 dict로 변환
        question_data = question.dict()

        # JSON으로 변환해야 할 필드 목록
        json_fields = [
            'options', 'tags', 'sub_questions', 'sources', 'drag_items', 
            'drop_targets', 'drag_drop_mapping', 'ox_statements', 'ox_answers',
            'text_sentences', 'correct_sentences', 'checkbox_options', 
            'correct_checkbox_answers'
        ]

        # 각 필드를 JSON 문자열로 변환
        for field in json_fields:
            if field in question_data and question_data[field] is not None:
                question_data[field] = json.dumps(question_data[field], ensure_ascii=False)

        # 데이터베이스 객체 생성
        db_question = Question(**question_data)
        
        db.add(db_question)
        db.commit()
        db.refresh(db_question)
        
        # 순환 참조를 피하기 위해 필요한 필드만 선택적으로 로드
        db.refresh(db_question)
        
        logger.info(f"문항 생성 완료: ID {db_question.id}")

        # 응답 모델에 맞게 데이터 재구성 (JSON 문자열을 다시 파싱)
        response_data = db_question.to_dict()
        
        return QuestionWithAnswer(**response_data)

    except Exception as e:
        logger.error(f"문항 생성 중 오류 발생: {e}")
        logger.error(traceback.format_exc())
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"문항 생성 중 오류 발생: (psycopg2.ProgrammingError) {e}"
        )

@router.put("/questions/{question_id}", response_model=QuestionWithAnswer)
async def update_question(
    question_id: int,
    question: QuestionUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """기존 문항을 업데이트합니다."""
    try:
        # 데이터베이스에서 기존 문항 조회
        db_question = db.query(Question).filter(Question.id == question_id).first()
        if not db_question:
            raise HTTPException(status_code=404, detail="문항을 찾을 수 없습니다.")

        # Pydantic 모델을 dict로 변환 (unset 필드 제외)
        update_data = question.dict(exclude_unset=True)

        # JSON으로 변환해야 할 필드 목록
        json_fields = [
            'options', 'tags', 'sub_questions', 'sources', 'drag_items', 
            'drop_targets', 'drag_drop_mapping', 'ox_statements', 'ox_answers',
            'text_sentences', 'correct_sentences', 'checkbox_options', 
            'correct_checkbox_answers'
        ]

        # 각 필드를 JSON 문자열로 변환
        for field in json_fields:
            if field in update_data and update_data[field] is not None:
                # 이미 문자열인 경우는 다시 JSON으로 변환하지 않음
                if not isinstance(update_data[field], str):
                    update_data[field] = json.dumps(update_data[field], ensure_ascii=False)

        # 데이터 업데이트
        for key, value in update_data.items():
            setattr(db_question, key, value)
        
        # updated_at 필드 수동 업데이트
        db_question.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(db_question)
        
        logger.info(f"문항 업데이트 완료: ID {db_question.id}")
        
        # 응답 모델에 맞게 데이터 재구성
        response_data = db_question.to_dict()
        
        return QuestionWithAnswer(**response_data)

    except Exception as e:
        logger.error(f"문항 업데이트 중 오류 발생: {e}")
        logger.error(traceback.format_exc())
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"문항 업데이트 중 오류 발생: {e}"
        )

@router.delete("/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """문항을 삭제합니다."""
    db_question = db.query(Question).filter(Question.id == question_id).first()
    if not db_question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="문항을 찾을 수 없습니다."
        )
    
    db.delete(db_question)
    db.commit()
    return None

@router.post("/questions/upload", response_model=List[QuestionWithAnswer])
async def upload_questions(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """CSV 파일에서 문항을 일괄 업로드합니다."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CSV 파일만 업로드할 수 있습니다."
        )
    
    # CSV 파일 읽기
    contents = await file.read()
    df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    
    # 필수 열 확인
    required_columns = ['title', 'stem', 'question_type', 'correct_answer']
    for col in required_columns:
        if col not in df.columns:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"CSV 파일에 필수 열 '{col}'이 없습니다."
            )
    
    # 문항 생성
    created_questions = []
    for _, row in df.iterrows():
        # options 처리 (쉼표로 구분된 문자열을 리스트로 변환)
        options = None
        if 'options' in df.columns and not pd.isna(row['options']):
            options = row['options'].split(',')
        
        # tags 처리
        tags = []
        if 'tags' in df.columns and not pd.isna(row['tags']):
            tags = row['tags'].split(',')
        
        # 난이도 기본값
        difficulty = 0.5
        if 'difficulty' in df.columns and not pd.isna(row['difficulty']):
            difficulty = float(row['difficulty'])
        
        # sub_questions 처리 (JSON 문자열로 가정)
        sub_questions = None
        if 'sub_questions' in df.columns and not pd.isna(row['sub_questions']):
            try:
                import json
                sub_questions = json.loads(row['sub_questions'])
            except Exception as e:
                logger.error(f"sub_questions 파싱 중 오류: {str(e)}")
                
        # sources 처리 (JSON 문자열로 가정)
        sources = None
        if 'sources' in df.columns and not pd.isna(row['sources']):
            try:
                import json
                sources = json.loads(row['sources'])
            except Exception as e:
                logger.error(f"sources 파싱 중 오류: {str(e)}")
                
        # 문항 생성
        db_question = Question(
            title=row['title'],
            stem=row['stem'],
            options=options,
            question_type=row['question_type'],
            correct_answer=row['correct_answer'],
            difficulty=difficulty,
            tags=tags,
            explanation=row['explanation'] if 'explanation' in df.columns and not pd.isna(row['explanation']) else None,
            ai_response=row['ai_response'] if 'ai_response' in df.columns and not pd.isna(row['ai_response']) else None,
            sub_questions=sub_questions,
            sources=sources
        )
        
        db.add(db_question)
        created_questions.append(db_question)
    
    db.commit()
    for question in created_questions:
        db.refresh(question)
    
    return created_questions

@router.get("/stats/questions", response_model=List[QuestionStat])
async def get_question_stats(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """문항별 통계를 가져옵니다."""
    # 모든 문항 가져오기
    questions = db.query(Question).all()
    
    stats = []
    for q in questions:
        # 해당 문항에 대한 모든 답변
        answers = db.query(Answer).filter(Answer.question_id == q.id).all()
        
        # 시도 횟수
        attempt_count = len(answers)
        
        # 정답률 계산
        correct_count = sum(1 for a in answers if a.is_correct)
        correct_rate = correct_count / attempt_count if attempt_count > 0 else 0
        
        stats.append(QuestionStat(
            question_id=q.id,
            title=q.title,
            correct_rate=correct_rate,
            attempt_count=attempt_count
        ))
    
    return stats

@router.get("/stats/users", response_model=List[UserStat])
async def get_user_stats(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """사용자별 통계를 가져옵니다."""
    # 모든 사용자 가져오기 (관리자 제외)
    users = db.query(User).filter(User.is_admin == False).all()
    
    stats = []
    for u in users:
        # 완료된 평가
        assessments = db.query(Assessment).filter(
            Assessment.user_id == u.id,
            Assessment.is_completed == True
        ).all()
        
        # 평가 수
        assessments_count = len(assessments)
        
        # 평균 점수 계산
        total_scores = sum(a.total_score for a in assessments if a.total_score is not None)
        average_score = total_scores / assessments_count if assessments_count > 0 else 0
        
        stats.append(UserStat(
            user_id=u.id,
            student_id=u.student_id,
            name=u.name,
            average_score=average_score,
            assessments_count=assessments_count
        ))
    
    return stats

@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """모든 사용자를 가져옵니다 (관리자용)."""
    users = db.query(User).all()
    return users

@router.put("/users/{user_id}/admin", response_model=UserResponse)
async def set_user_admin_status(
    user_id: int,
    is_admin: bool,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """사용자의 관리자 권한을 설정합니다."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다."
        )
    
    # 자기 자신의 관리자 권한을 해제하려는 경우 방지
    if user.id == current_user.id and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="자신의 관리자 권한을 해제할 수 없습니다."
        )
    
    user.is_admin = is_admin
    db.commit()
    db.refresh(user)
    
    return user

@router.post("/questions/migrate", response_model=List[QuestionWithAnswer])
async def migrate_questions(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    기존 문항 데이터를 최신 형식으로 마이그레이션합니다.
    특히 문항 유형별 특수 필드를 올바르게 설정합니다.
    """
    try:
        # 모든 문항 가져오기
        questions = db.query(Question).all()
        logger.debug(f"문항 마이그레이션: 총 {len(questions)}개의 문항을 처리합니다.")
        
        # 마이그레이션된 문항 목록
        migrated_questions = []
        
        for question in questions:
            question_type = question.question_type
            was_updated = False
            
            # 드래그 앤 드롭 문항 마이그레이션
            if question_type == "drag_drop":
                # 아이템, 타깃, 매핑이 JSON 형식이 아닌 경우 변환
                if question.drag_items and isinstance(question.drag_items, str):
                    try:
                        question.drag_items = json.loads(question.drag_items)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} drag_items JSON 변환 오류: {e}")
                
                if question.drop_targets and isinstance(question.drop_targets, str):
                    try:
                        question.drop_targets = json.loads(question.drop_targets)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} drop_targets JSON 변환 오류: {e}")
                
                if question.drag_drop_mapping and isinstance(question.drag_drop_mapping, str):
                    try:
                        question.drag_drop_mapping = json.loads(question.drag_drop_mapping)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} drag_drop_mapping JSON 변환 오류: {e}")
                
                # 기본 구조 확인 및 보정
                if not question.drag_items:
                    # PostgreSQL JSON 컬럼에 저장하기 위해 JSON 문자열로 변환
                    question.drag_items = json.dumps([], ensure_ascii=False)
                    was_updated = True
                    
                if not question.drop_targets:
                    # PostgreSQL JSON 컬럼에 저장하기 위해 JSON 문자열로 변환
                    question.drop_targets = json.dumps([], ensure_ascii=False)
                    was_updated = True
                    
                if not question.drag_drop_mapping:
                    question.drag_drop_mapping = []
                    was_updated = True
                
                # ID 필드 보정
                for i, item in enumerate(question.drag_items):
                    if not isinstance(item, dict):
                        question.drag_items[i] = {"id": f"item_{i+1}", "content": str(item), "type": "text"}
                        was_updated = True
                    elif not item.get("id"):
                        item["id"] = f"item_{i+1}"
                        was_updated = True
                
                for i, target in enumerate(question.drop_targets):
                    if not isinstance(target, dict):
                        question.drop_targets[i] = {"id": f"target_{i+1}", "position": i+1}
                        was_updated = True
                    elif not target.get("id"):
                        target["id"] = f"target_{i+1}"
                        was_updated = True
                    
                    if not target.get("position"):
                        target["position"] = i+1
                        was_updated = True
            
            # OX 체크 문항 마이그레이션
            elif question_type == "ox_check":
                # 진술문과 답변이 JSON 형식이 아닌 경우 변환
                if question.ox_statements and isinstance(question.ox_statements, str):
                    try:
                        question.ox_statements = json.loads(question.ox_statements)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} ox_statements JSON 변환 오류: {e}")
                
                if question.ox_answers and isinstance(question.ox_answers, str):
                    try:
                        question.ox_answers = json.loads(question.ox_answers)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} ox_answers JSON 변환 오류: {e}")
                
                # 기본 구조 확인 및 보정
                if not question.ox_statements:
                    # PostgreSQL JSON 컬럼에 저장하기 위해 JSON 문자열로 변환
                    question.ox_statements = json.dumps([], ensure_ascii=False)
                    was_updated = True
                    
                if not question.ox_answers:
                    # PostgreSQL JSON 컬럼에 저장하기 위해 JSON 문자열로 변환
                    question.ox_answers = json.dumps([], ensure_ascii=False)
                    was_updated = True
                
                # ID 필드 보정 및 진술문-답변 매핑 확인 (JSON 파싱 후 처리)
                statements_modified = False
                for i, statement in enumerate(statements_data):
                    if not isinstance(statement, dict):
                        statements_data[i] = {"id": f"statement_{i+1}", "content": str(statement)}
                        statements_modified = True
                    elif not statement.get("id"):
                        statement["id"] = f"statement_{i+1}"
                        statements_modified = True
                
                # 진술문이 수정되었으면 JSON 문자열로 저장
                if statements_modified:
                    question.ox_statements = json.dumps(statements_data, ensure_ascii=False)
                    was_updated = True
                
                # 각 진술문에 대한 답변이 있는지 확인 (JSON 파싱 후 처리)
                statements_data = question.ox_statements_list if hasattr(question, 'ox_statements_list') else (json.loads(question.ox_statements) if question.ox_statements and isinstance(question.ox_statements, str) else [])
                answers_data = question.ox_answers_list if hasattr(question, 'ox_answers_list') else (json.loads(question.ox_answers) if question.ox_answers and isinstance(question.ox_answers, str) else [])
                
                statement_ids = {stmt.get("id") for stmt in statements_data if isinstance(stmt, dict) and stmt.get("id")}
                answer_statement_ids = {ans.get("statement_id") for ans in answers_data if isinstance(ans, dict) and ans.get("statement_id")}
                
                missing_answers = statement_ids - answer_statement_ids
                if missing_answers:
                    for stmt_id in missing_answers:
                        answers_data.append({
                            "statement_id": stmt_id,
                            "is_true": None  # 기본값은 null (미선택)
                        })
                    # 수정된 답변 목록을 JSON 문자열로 저장
                    question.ox_answers = json.dumps(answers_data, ensure_ascii=False)
                    was_updated = True
            
            # 문장 하이라이트 문항 마이그레이션
            elif question_type == "sentence_highlight":
                # 문장 목록과 정답 문장 목록이 JSON 형식이 아닌 경우 변환
                if question.text_sentences and isinstance(question.text_sentences, str):
                    try:
                        question.text_sentences = json.loads(question.text_sentences)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} text_sentences JSON 변환 오류: {e}")
                
                if question.correct_sentences and isinstance(question.correct_sentences, str):
                    try:
                        question.correct_sentences = json.loads(question.correct_sentences)
                        was_updated = True
                    except Exception as e:
                        logger.error(f"문항 ID {question.id} correct_sentences JSON 변환 오류: {e}")
                
                # 기본 구조 확인 및 보정
                if not question.text_sentences and question.text_block:
                    # 텍스트 블록에서 문장 자동 분리
                    sentences = re.split(r'([.!?])\s+', question.text_block.strip())
                    processed_sentences = []
                    
                    for i in range(0, len(sentences), 2):
                        if i + 1 < len(sentences):
                            processed_sentences.append(sentences[i] + sentences[i+1])
                        else:
                            processed_sentences.append(sentences[i])
                    
                    # PostgreSQL JSON 컬럼에 저장하기 위해 JSON 문자열로 변환
                    question.text_sentences = json.dumps(processed_sentences, ensure_ascii=False)
                    was_updated = True
                
                if not question.correct_sentences:
                    # PostgreSQL JSON 컬럼에 저장하기 위해 JSON 문자열로 변환
                    question.correct_sentences = json.dumps([], ensure_ascii=False)
                    was_updated = True
            
            # 변경사항이 있으면 저장
            if was_updated:
                db.add(question)
                migrated_questions.append(question)
                logger.debug(f"문항 ID {question.id} ({question_type}) 마이그레이션 완료")
        
        # 변경사항 커밋
        if migrated_questions:
            db.commit()
            logger.debug(f"총 {len(migrated_questions)}개 문항 마이그레이션 완료")
        else:
            logger.debug("마이그레이션이 필요한 문항이 없습니다.")
        
        # 마이그레이션된 문항 반환
        result = []
        for question in migrated_questions:
            db.refresh(question)
            
            # 결과 데이터 생성
            question_data = {
                "id": question.id,
                "title": question.title,
                "stem": question.stem,
                "options": question.options_list,
                "question_type": question.question_type,
                "correct_answer": question.correct_answer if question.correct_answer is not None else "",
                "difficulty": question.difficulty,
                "tags": question.tags_list,
                "explanation": question.explanation,
                "ai_response": question.ai_response,
                "created_at": question.created_at,
                "updated_at": question.updated_at,
                "sub_questions": question.sub_questions_list,
                "sources": question.sources_list
            }
            
            # 문항 유형별 특수 필드 추가
            if question.question_type == "drag_drop":
                question_data["drag_items"] = question.drag_items_list
                question_data["drop_targets"] = question.drop_targets_list
                question_data["drag_drop_mapping"] = question.drag_drop_mapping_list
            elif question.question_type == "ox_check":
                question_data["ox_statements"] = question.ox_statements_list
                question_data["ox_answers"] = question.ox_answers_list
            elif question.question_type == "sentence_highlight":
                question_data["text_block"] = question.text_block
                question_data["text_sentences"] = question.text_sentences_list
                question_data["highlight_instruction"] = question.highlight_instruction
                question_data["correct_sentences"] = question.correct_sentences_list
            
            result.append(question_data)
        
        return result
    except Exception as e:
        logger.error(f"문항 마이그레이션 중 오류 발생: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"문항 마이그레이션 중 오류 발생: {str(e)}"
        ) 

@router.get("/questions/{question_id}", response_model=QuestionWithAnswer)
async def get_question(
    question_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """특정 ID의 문항을 가져옵니다."""
    try:
        logger.info(f"문항 ID {question_id} 조회 요청 - 사용자: {current_user.student_id}")
        
        # 문항 조회
        db_question = db.query(Question).filter(Question.id == question_id).first()
        if not db_question:
            logger.error(f"문항 ID {question_id}를 찾을 수 없습니다")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"문항 ID {question_id}를 찾을 수 없습니다"
            )
        
        # 결과 데이터 구성
        result = {
            "id": db_question.id,
            "title": db_question.title,
            "stem": db_question.stem,
            "options": db_question.options_list,
            "question_type": db_question.question_type,
            "correct_answer": db_question.correct_answer if db_question.correct_answer is not None else "",
            "difficulty": db_question.difficulty,
            "tags": db_question.tags_list,
            "explanation": db_question.explanation,
            "ai_response": db_question.ai_response,
            "created_at": db_question.created_at,
            "updated_at": db_question.updated_at,
            "sub_questions": db_question.sub_questions_list,
            "sources": db_question.sources_list
        }
        
        # 문항 유형별 특수 필드 추가
        if db_question.question_type == "drag_drop":
            result["drag_items"] = db_question.drag_items_list
            result["drop_targets"] = db_question.drop_targets_list
            result["drag_drop_mapping"] = db_question.drag_drop_mapping_list
        elif db_question.question_type == "ox_check":
            result["ox_statements"] = db_question.ox_statements_list
            result["ox_answers"] = db_question.ox_answers_list
        elif db_question.question_type == "sentence_highlight":
            result["text_block"] = db_question.text_block
            result["text_sentences"] = db_question.text_sentences_list
            result["highlight_instruction"] = db_question.highlight_instruction
            result["correct_sentences"] = db_question.correct_sentences_list
        
        # Null 값 필터링
        result = {k: v for k, v in result.items() if v is not None}
        
        logger.info(f"문항 ID {question_id} 조회 성공")
        return result
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"문항 조회 중 오류 발생: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"문항 조회 중 오류 발생: {str(e)}"
        ) 

@router.post("/questions/migrate-to-sqlite", response_model=List[QuestionWithAnswer])
async def migrate_questions_to_sqlite(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    PostgreSQL의 문항 데이터를 SQLite로 마이그레이션합니다.
    """
    try:
        import sqlite3
        import os
        from app.core.config import settings
        
        logger.debug("PostgreSQL → SQLite 마이그레이션 시작")
        
        # PostgreSQL에서 모든 문항 가져오기
        questions = db.query(Question).all()
        logger.debug(f"PostgreSQL에서 {len(questions)}개 문항 조회됨")
        
        if not questions:
            logger.debug("PostgreSQL에 마이그레이션할 문항이 없습니다.")
            return []
        
        # SQLite 연결
        sqlite_path = "/app/literacy.db"
        sqlite_conn = sqlite3.connect(sqlite_path)
        sqlite_cursor = sqlite_conn.cursor()
        
        # SQLite 테이블 생성
        sqlite_cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY,
                title TEXT,
                stem TEXT,
                options TEXT,
                question_type TEXT,
                correct_answer TEXT,
                difficulty REAL,
                tags TEXT,
                explanation TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                ai_response TEXT,
                sub_questions TEXT,
                sources TEXT,
                drag_items TEXT,
                drop_targets TEXT,
                drag_drop_mapping TEXT,
                ox_statements TEXT,
                ox_answers TEXT,
                text_block TEXT,
                text_sentences TEXT,
                highlight_instruction TEXT,
                correct_sentences TEXT,
                checkbox_options TEXT,
                correct_checkbox_answers TEXT
            )
        """)
        
        # 기존 SQLite 데이터 백업 (수정된 항목만 보존)
        sqlite_cursor.execute("SELECT id, title, stem, updated_at FROM questions WHERE updated_at > created_at")
        modified_questions = sqlite_cursor.fetchall()
        logger.debug(f"수정된 문항 {len(modified_questions)}개 발견됨")
        
        # 수정된 문항 임시 저장
        modified_questions_dict = {}
        for mq in modified_questions:
            sqlite_cursor.execute("SELECT * FROM questions WHERE id = ?", (mq[0],))
            full_record = sqlite_cursor.fetchone()
            if full_record:
                modified_questions_dict[mq[0]] = full_record
                logger.debug(f"수정된 문항 ID {mq[0]} 백업됨")
        
        # 기존 SQLite 데이터 삭제
        sqlite_cursor.execute("DELETE FROM questions")
        logger.debug("기존 SQLite 데이터 삭제됨")
        
        # 마이그레이션된 문항 목록
        migrated_questions = []
        
        def convert_to_sqlite_compatible(value):
            """PostgreSQL 값을 SQLite 호환 형식으로 변환"""
            if value is None:
                return None
            elif isinstance(value, (list, dict)):
                return json.dumps(value, ensure_ascii=False)
            elif hasattr(value, 'isoformat'):  # datetime 객체
                return value.isoformat()
            else:
                return str(value)
        
        # 각 문항을 SQLite로 복사
        for question in questions:
            try:
                # PostgreSQL 문항을 dict로 변환 (JSON 필드 자동 파싱)
                question_dict = question.to_dict()
                
                # SQLite에 삽입할 데이터 준비
                sqlite_data = (
                    question_dict.get('id'),
                    question_dict.get('title'),
                    question_dict.get('stem'),
                    convert_to_sqlite_compatible(question_dict.get('options')),
                    question_dict.get('question_type'),
                    question_dict.get('correct_answer'),
                    question_dict.get('difficulty'),
                    convert_to_sqlite_compatible(question_dict.get('tags')),
                    question_dict.get('explanation'),
                    convert_to_sqlite_compatible(question_dict.get('created_at')),
                    convert_to_sqlite_compatible(question_dict.get('updated_at')),
                    question_dict.get('ai_response'),
                    convert_to_sqlite_compatible(question_dict.get('sub_questions')),
                    convert_to_sqlite_compatible(question_dict.get('sources')),
                    convert_to_sqlite_compatible(question_dict.get('drag_items')),
                    convert_to_sqlite_compatible(question_dict.get('drop_targets')),
                    convert_to_sqlite_compatible(question_dict.get('drag_drop_mapping')),
                    convert_to_sqlite_compatible(question_dict.get('ox_statements')),
                    convert_to_sqlite_compatible(question_dict.get('ox_answers')),
                    question_dict.get('text_block'),
                    convert_to_sqlite_compatible(question_dict.get('text_sentences')),
                    question_dict.get('highlight_instruction'),
                    convert_to_sqlite_compatible(question_dict.get('correct_sentences')),
                    convert_to_sqlite_compatible(question_dict.get('checkbox_options')),
                    convert_to_sqlite_compatible(question_dict.get('correct_checkbox_answers'))
                )
                
                # SQLite에 삽입
                sqlite_cursor.execute("""
                    INSERT INTO questions (
                        id, title, stem, options, question_type, correct_answer, difficulty, tags, 
                        explanation, created_at, updated_at, ai_response, sub_questions, sources,
                        drag_items, drop_targets, drag_drop_mapping, ox_statements, ox_answers,
                        text_block, text_sentences, highlight_instruction, correct_sentences,
                        checkbox_options, correct_checkbox_answers
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, sqlite_data)
                
                migrated_questions.append(question_dict)
                logger.debug(f"문항 ID {question.id} SQLite로 마이그레이션 완료")
                
            except Exception as e:
                logger.error(f"문항 ID {question.id} 마이그레이션 중 오류: {e}")
                continue
        
        # 수정된 문항 복원
        for question_id, backup_data in modified_questions_dict.items():
            try:
                # 백업된 수정 데이터로 덮어쓰기
                sqlite_cursor.execute("""
                    UPDATE questions SET 
                        title=?, stem=?, options=?, question_type=?, correct_answer=?, difficulty=?, tags=?, 
                        explanation=?, created_at=?, updated_at=?, ai_response=?, sub_questions=?, sources=?,
                        drag_items=?, drop_targets=?, drag_drop_mapping=?, ox_statements=?, ox_answers=?,
                        text_block=?, text_sentences=?, highlight_instruction=?, correct_sentences=?,
                        checkbox_options=?, correct_checkbox_answers=?
                    WHERE id=?
                """, backup_data[1:] + (backup_data[0],))
                logger.debug(f"수정된 문항 ID {question_id} 복원됨")
            except Exception as e:
                logger.error(f"수정된 문항 ID {question_id} 복원 중 오류: {e}")
        
        # SQLite 변경사항 저장
        sqlite_conn.commit()
        sqlite_conn.close()
        
        if modified_questions_dict:
            logger.debug(f"PostgreSQL → SQLite 마이그레이션 완료: {len(migrated_questions)}개 문항 (수정된 문항 {len(modified_questions_dict)}개 복원됨)")
        else:
            logger.debug(f"PostgreSQL → SQLite 마이그레이션 완료: {len(migrated_questions)}개 문항")
        
        return migrated_questions
        
    except Exception as e:
        logger.error(f"PostgreSQL → SQLite 마이그레이션 중 오류: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"PostgreSQL → SQLite 마이그레이션 중 오류: {str(e)}"
        ) 

@router.post("/seed-database")
async def manual_seed_database():
    """수동으로 데이터베이스 시딩을 실행합니다."""
    try:
        print("🚀 수동 시딩 요청 받음")
        result = auto_seed_database()
        
        if result:
            return {
                "success": True,
                "message": "데이터베이스 시딩이 성공적으로 완료되었습니다.",
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": "시딩 중 일부 문제가 발생했습니다.",
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        print(f"❌ 수동 시딩 오류: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"시딩 실행 중 오류 발생: {str(e)}"
        )

# === 임시 공개 마이그레이션 엔드포인트들 (인증 불필요) ===

@router.post("/public-migrate")
async def public_migrate_questions(db: Session = Depends(get_db)):
    """
    임시 공개 마이그레이션 엔드포인트 (인증 불필요)
    기존 문항 데이터를 최신 형식으로 마이그레이션합니다.
    """
    try:
        logger.debug("=== 공개 마이그레이션 시작 ===")
        
        # 모든 문항 조회
        questions = db.query(Question).all()
        logger.debug(f"총 {len(questions)}개 문항 발견")
        
        if not questions:
            return {
                "success": False,
                "message": "마이그레이션할 문항이 없습니다.",
                "migrated_count": 0
            }
        
        migrated_count = 0
        
        for question in questions:
            try:
                # 각 문항 업데이트
                needs_update = False
                
                # 문항 유형별 특수 필드 설정
                if question.question_type == "drag_drop":
                    if not question.drag_items or not question.drop_targets:
                        needs_update = True
                        # 기본 드래그 앤 드롭 데이터 설정
                        question.drag_items = json.dumps([
                            {"id": "item1", "content": "항목 1", "type": "text"},
                            {"id": "item2", "content": "항목 2", "type": "text"}
                        ], ensure_ascii=False)
                        question.drop_targets = json.dumps([
                            {"id": "target1", "position": 1, "name": "영역 1"},
                            {"id": "target2", "position": 2, "name": "영역 2"}
                        ], ensure_ascii=False)
                        question.drag_drop_mapping = json.dumps([
                            {"item_id": "item1", "target_id": "target1"}
                        ], ensure_ascii=False)
                
                elif question.question_type == "ox_check":
                    if not question.ox_statements or not question.ox_answers:
                        needs_update = True
                        # 기본 OX 데이터 설정
                        question.ox_statements = json.dumps([
                            "첫 번째 진술문입니다.",
                            "두 번째 진술문입니다."
                        ], ensure_ascii=False)
                        question.ox_answers = json.dumps([True, False], ensure_ascii=False)
                
                elif question.question_type == "sentence_highlight":
                    if not question.text_block or not question.text_sentences:
                        needs_update = True
                        # 기본 하이라이트 데이터 설정
                        question.text_block = question.stem or "기본 텍스트 블록입니다."
                        question.text_sentences = json.dumps([
                            "첫 번째 문장입니다.",
                            "두 번째 문장입니다."
                        ], ensure_ascii=False)
                        question.highlight_instruction = "적절한 문장을 선택하세요."
                        question.correct_sentences = json.dumps(["첫 번째 문장입니다."], ensure_ascii=False)
                
                # 업데이트 시간 설정
                if needs_update:
                    question.updated_at = datetime.now()
                    migrated_count += 1
                    logger.debug(f"문항 ID {question.id} 마이그레이션 완료")
                
            except Exception as e:
                logger.error(f"문항 ID {question.id} 마이그레이션 중 오류: {e}")
                continue
        
        # 모든 변경사항 커밋
        db.commit()
        
        logger.debug(f"공개 마이그레이션 완료: {migrated_count}개 문항 업데이트됨")
        
        return {
            "success": True,
            "message": f"마이그레이션이 완료되었습니다. {migrated_count}개 문항이 업데이트되었습니다.",
            "total_questions": len(questions),
            "migrated_count": migrated_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"공개 마이그레이션 중 오류: {str(e)}")
        logger.error(traceback.format_exc())
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"마이그레이션 중 오류: {str(e)}"
        )

@router.post("/public-migrate-to-sqlite")
async def public_migrate_to_sqlite(db: Session = Depends(get_db)):
    """
    임시 공개 PostgreSQL → SQLite 마이그레이션 엔드포인트 (인증 불필요)
    PostgreSQL의 문항 데이터를 SQLite로 마이그레이션합니다.
    """
    try:
        import sqlite3
        import os
        
        logger.debug("=== 공개 PostgreSQL → SQLite 마이그레이션 시작 ===")
        
        # PostgreSQL에서 모든 문항 가져오기
        questions = db.query(Question).all()
        logger.debug(f"PostgreSQL에서 {len(questions)}개 문항 조회됨")
        
        if not questions:
            return {
                "success": False,
                "message": "PostgreSQL에 마이그레이션할 문항이 없습니다.",
                "migrated_count": 0
            }
        
        # SQLite 연결
        sqlite_path = "/app/literacy.db"
        sqlite_conn = sqlite3.connect(sqlite_path)
        sqlite_cursor = sqlite_conn.cursor()
        
        # SQLite 테이블 생성
        sqlite_cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY,
                title TEXT,
                stem TEXT,
                options TEXT,
                question_type TEXT,
                correct_answer TEXT,
                difficulty REAL,
                tags TEXT,
                explanation TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                ai_response TEXT,
                sub_questions TEXT,
                sources TEXT,
                drag_items TEXT,
                drop_targets TEXT,
                drag_drop_mapping TEXT,
                ox_statements TEXT,
                ox_answers TEXT,
                text_block TEXT,
                text_sentences TEXT,
                highlight_instruction TEXT,
                correct_sentences TEXT,
                checkbox_options TEXT,
                correct_checkbox_answers TEXT
            )
        """)
        
        # 기존 SQLite 데이터 삭제
        sqlite_cursor.execute("DELETE FROM questions")
        logger.debug("기존 SQLite 데이터 삭제됨")
        
        # 마이그레이션된 문항 수
        migrated_count = 0
        
        def convert_to_sqlite_compatible(value):
            """PostgreSQL 값을 SQLite 호환 형식으로 변환"""
            if value is None:
                return None
            elif isinstance(value, (list, dict)):
                return json.dumps(value, ensure_ascii=False)
            elif hasattr(value, 'isoformat'):  # datetime 객체
                return value.isoformat()
            else:
                return str(value)
        
        # 각 문항을 SQLite로 복사
        for question in questions:
            try:
                # PostgreSQL 문항을 dict로 변환
                question_dict = question.to_dict()
                
                # SQLite에 삽입할 데이터 준비
                sqlite_data = (
                    question_dict.get('id'),
                    question_dict.get('title'),
                    question_dict.get('stem'),
                    convert_to_sqlite_compatible(question_dict.get('options')),
                    question_dict.get('question_type'),
                    question_dict.get('correct_answer'),
                    question_dict.get('difficulty'),
                    convert_to_sqlite_compatible(question_dict.get('tags')),
                    question_dict.get('explanation'),
                    convert_to_sqlite_compatible(question_dict.get('created_at')),
                    convert_to_sqlite_compatible(question_dict.get('updated_at')),
                    question_dict.get('ai_response'),
                    convert_to_sqlite_compatible(question_dict.get('sub_questions')),
                    convert_to_sqlite_compatible(question_dict.get('sources')),
                    convert_to_sqlite_compatible(question_dict.get('drag_items')),
                    convert_to_sqlite_compatible(question_dict.get('drop_targets')),
                    convert_to_sqlite_compatible(question_dict.get('drag_drop_mapping')),
                    convert_to_sqlite_compatible(question_dict.get('ox_statements')),
                    convert_to_sqlite_compatible(question_dict.get('ox_answers')),
                    question_dict.get('text_block'),
                    convert_to_sqlite_compatible(question_dict.get('text_sentences')),
                    question_dict.get('highlight_instruction'),
                    convert_to_sqlite_compatible(question_dict.get('correct_sentences')),
                    convert_to_sqlite_compatible(question_dict.get('checkbox_options')),
                    convert_to_sqlite_compatible(question_dict.get('correct_checkbox_answers'))
                )
                
                # SQLite에 삽입
                sqlite_cursor.execute("""
                    INSERT INTO questions (
                        id, title, stem, options, question_type, correct_answer, difficulty, tags, 
                        explanation, created_at, updated_at, ai_response, sub_questions, sources,
                        drag_items, drop_targets, drag_drop_mapping, ox_statements, ox_answers,
                        text_block, text_sentences, highlight_instruction, correct_sentences,
                        checkbox_options, correct_checkbox_answers
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, sqlite_data)
                
                migrated_count += 1
                logger.debug(f"문항 ID {question.id} SQLite로 마이그레이션 완료")
                
            except Exception as e:
                logger.error(f"문항 ID {question.id} 마이그레이션 중 오류: {e}")
                continue
        
        # SQLite 변경사항 저장
        sqlite_conn.commit()
        sqlite_conn.close()
        
        logger.debug(f"공개 PostgreSQL → SQLite 마이그레이션 완료: {migrated_count}개 문항")
        
        return {
            "success": True,
            "message": f"PostgreSQL → SQLite 마이그레이션이 완료되었습니다. {migrated_count}개 문항이 이동되었습니다.",
            "total_questions": len(questions),
            "migrated_count": migrated_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"공개 PostgreSQL → SQLite 마이그레이션 중 오류: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"PostgreSQL → SQLite 마이그레이션 중 오류: {str(e)}"
        )

@router.post("/force-seed-hardcoded")
async def force_seed_hardcoded(db: Session = Depends(get_db)):
    """
    강제 하드코딩 시딩 엔드포인트 (파일 접근 불필요)
    JSON 파일에 접근할 수 없을 때 하드코딩된 데이터로 시딩합니다.
    """
    try:
        # 기존 문항 수 확인
        existing_count = db.query(Question).count()
        
        # 하드코딩된 문항 데이터 (local_api_questions_data.json의 핵심 부분)
        hardcoded_questions = [
            {
                "title": "과학 분야",
                "stem": "지구 온난화에 대한 메탄가스의 위험성에 대해 설명해 주세요.",
                "question_type": "drag_drop",
                "difficulty": 0.5,
                "tags": ["과학", "기후 변화"],
                "explanation": "",
                "ai_response": "지구 온난화는 인류와 자연환경에 치명적인 영향을 미칠 수 있는 중대한 위협입니다. 온실가스 중 하나인 메탄은 이산화탄소보다 훨씬 강력하게 열을 가두어 기후 시스템에 급격한 변화를 불러올 위험이 있습니다.",
                "sources": [
                    {
                        "title": "[웹사이트]",
                        "content": "과학자들로 구성된 팀에서 실외 우려스러운 발견을 하자, 그는 자신의 트위터 계정에 이런 말을 올린 것이다. 북극 해저에서 엄청난 양의 메탄가스가 유출되어 대기로 유입된 것으로 보인다.",
                        "source_type": "text"
                    }
                ],
                "sub_questions": [
                    {
                        "stem": "위 인공 텍스트의 출처에 대해 신뢰성을 평가한 것으로 적절하지 않은 것은?",
                        "question_type": "ox_check",
                        "options": [],
                        "correct_answer": "",
                        "difficulty": 0.5,
                        "explanation": ""
                    },
                    {
                        "stem": "위 인공 텍스트의 출처를 읽고 각 출처에 대해 북극 지역 메탄 가스에 대한 견해의 편향을 판단하여 적절한 영역에 배치하시오.",
                        "question_type": "drag_drop",
                        "options": [],
                        "correct_answer": "",
                        "difficulty": 0.5,
                        "explanation": ""
                    },
                    {
                        "stem": "수민이는 위 인공 텍스트의 내용이 편향되었다고 생각하여, 검색형 인공지능 서비스에게 대립되는 관점의 자료를 찾도록 요구하였다.",
                        "question_type": "mcq",
                        "options": [
                            "① 북극의 급격한 기후 변화에 대해 상황을 비관적으로 보는 관점에 대해 비판한 내용은 출처에 없는 내용으로, 이를 통해 기후 변화에 대해 점진적 변화를 주장하는 관점을 가지므로, 해당 내용을 삭제해야겠어.",
                            "② 비관적 전망에 동의하지 않는다는 저명한 기관에 소속된 인물의 말을 인용하여, 출처의 신빙성을 바탕으로 북극 기후 변화에 대한 감정적 시각을 제시하고 있으므로, 감정적 표현이 들어간 내용을 삭제해야겠어.",
                            "③ 북극에서 급격한 기후 변화에 대한 실제 증거가 없다는 인용은 출처에 없는 내용으로, 이와 같은 환각 현상을 바탕으로 북극 기후 변화에 대해 문제가 없다는 시각을 드러내고 있으므로, 해당 내용을 삭제해야겠어."
                        ],
                        "correct_answer": "③ 북극에서 급격한 기후 변화에 대한 실제 증거가 없다는 인용은 출처에 없는 내용으로, 이와 같은 환각 현상을 바탕으로 북극 기후 변화에 대해 문제가 없다는 시각을 드러내고 있으므로, 해당 내용을 삭제해야겠어."
                    }
                ],
                "ox_statements": ["출처 1: 인터넷 뉴스로 매체의 신뢰성을 담보하기 어렵다", "출처 2: 개인 블로그이므로 매체의 신뢰성을 담보하기 어렵다", "출처 3: 인터넷 사이트로 매체의 신뢰성이 전제되지 않는다"],
                "ox_answers": [True, False, True],
                # 드래그앤드롭 관련 데이터 추가
                "drag_items": [
                    {"id": "item1", "content": "출처 1: [웹사이트]", "type": "text"},
                    {"id": "item2", "content": "출처 2: [개인 블로그]", "type": "text"},
                    {"id": "item3", "content": "출처 3: [뉴스 기사]", "type": "text"}
                ],
                "drop_targets": [
                    {"id": "target1", "position": 1, "name": "편향적 (Biased)"},
                    {"id": "target2", "position": 2, "name": "중립적 (Neutral)"},
                    {"id": "target3", "position": 3, "name": "객관적 (Objective)"}
                ],
                "drag_drop_mapping": [
                    {"item_id": "item1", "target_id": "target1"},
                    {"item_id": "item2", "target_id": "target1"},
                    {"item_id": "item3", "target_id": "target2"}
                ]
            },
            {
                "title": "사회 분야",
                "stem": "지니계수와 이외의 소득불평등 측정 방법에 대해 설명해 주세요.",
                "question_type": "sentence_highlight",
                "difficulty": 0.5,
                "tags": ["사회", "지니 계수"],
                "explanation": "",
                "ai_response": "지니계수(Gini Coefficient)는 소득 불평등을 측정하는 가장 일반적인 지표 중 하나로, 1912년 이탈리아 통계학자 코라도 지니(Corrado Gini)가 개발했습니다.",
                "sources": [
                    {
                        "title": "[기획재정부 경제배움e 웹사이트]",
                        "content": "지니계수는 이탈리아의 인구ㆍ통계학자이자 사회학자인 지니(Corrado Gini)가 소득분포에 관해 제시한 통계적 법칙인 '지니의 법칙'에서 나온 개념으로 소득분포의 불균등 정도를 측정하는 지표이다.",
                        "source_type": "text"
                    }
                ],
                "sub_questions": [
                    {
                        "stem": "검색형 인공지능의 응답에 대해 출처의 정보를 바탕으로 올바르게 수정한 것이 아닌 것은?",
                        "question_type": "mcq",
                        "options": [
                            "① 출처 1에 따르면 지니계수는 0~1 사이의 값을 가지므로 백분율로 표시된다는 내용을 수정해야겠어.",
                            "② 출처 2에 따르면 우리나라의 팔마 비율에 대한 기준 연도가 잘못되었으므로 기사 출고일을 기준으로 2019년으로 수정해야겠어."
                        ],
                        "correct_answer": "② 출처 2에 따르면 우리나라의 팔마 비율에 대한 기준 연도가 잘못되었으므로 기사 출고일을 기준으로 2019년으로 수정해야겠어.",
                        "difficulty": 0.5,
                        "explanation": ""
                    }
                ],
                "text_block": "지니계수는 이탈리아의 인구ㆍ통계학자이자 사회학자인 지니(Corrado Gini)가 소득분포에 관해 제시한 통계적 법칙입니다. 이는 소득분포의 불균등 정도를 측정하는 지표로 사용됩니다.",
                "text_sentences": ["지니계수는 이탈리아의 인구ㆍ통계학자이자 사회학자인 지니(Corrado Gini)가 소득분포에 관해 제시한 통계적 법칙입니다.", "이는 소득분포의 불균등 정도를 측정하는 지표로 사용됩니다."],
                "highlight_instruction": "지니계수의 정의와 관련된 문장을 선택하세요.",
                "correct_sentences": ["지니계수는 이탈리아의 인구ㆍ통계학자이자 사회학자인 지니(Corrado Gini)가 소득분포에 관해 제시한 통계적 법칙입니다."]
            },
            {
                "title": "인문 분야",
                "stem": "조선 후기 실학자 정약용의 주요 저작과 그의 사회적 특징에 대해 알려주세요.",
                "question_type": "mcq",
                "difficulty": 0.5,
                "tags": ["인문", "역사"],
                "explanation": "",
                "ai_response": "정약용은 조선 후기의 대표적인 실학자로, 다산이라는 호로 잘 알려져 있습니다. 그는 방대한 저작을 남겼으며, 특히 《경세유표》, 《목민심서》, 《흠흠신서》 등이 대표작입니다.",
                "options": [
                    "정약용의 대표작 중 하나",
                    "조선 후기 실학 사상",
                    "정치 개혁론",
                    "사회 개혁 방안"
                ],
                "correct_answer": "정약용의 대표작 중 하나",
                "sources": [
                    {
                        "title": "[한국사 교과서]",
                        "content": "정약용은 조선 후기 실학자로 다산이라는 호로 불렸으며, 《경세유표》, 《목민심서》, 《흠흠신서》 등의 저작을 남겼다.",
                        "source_type": "text"
                    }
                ],
                "sub_questions": [
                    {
                        "stem": "정약용의 실학 사상의 특징으로 옳은 것은?",
                        "question_type": "mcq",
                        "options": [
                            "현실 개혁을 중시하는 경향",
                            "전통 유학의 고수",
                            "불교 사상의 수용",
                            "서구 문물의 무조건적 수용"
                        ],
                        "correct_answer": "현실 개혁을 중시하는 경향",
                        "difficulty": 0.5,
                        "explanation": ""
                    }
                ]
            }
        ]
        
        # 데이터베이스가 비어있지 않으면 기존 데이터 삭제 여부 확인
        if existing_count > 0:
            # 기존 데이터 삭제
            db.query(Question).delete()
            db.commit()
            print(f"🗑️ 기존 {existing_count}개 문항 삭제됨")
        
        # 하드코딩된 문항 데이터 삽입
        success_count = 0
        total_count = len(hardcoded_questions)
        
        for i, question_data in enumerate(hardcoded_questions, 1):
            try:
                # JSON 필드들을 문자열로 변환
                json_fields = ['tags', 'sources', 'sub_questions', 'ox_statements', 'ox_answers', 'text_sentences', 'correct_sentences', 'options', 'drag_items', 'drop_targets', 'drag_drop_mapping']
                
                for field in json_fields:
                    if field in question_data and question_data[field] is not None:
                        if isinstance(question_data[field], (list, dict)):
                            question_data[field] = json.dumps(question_data[field], ensure_ascii=False)
                
                # Question 객체 생성
                db_question = Question(
                    title=question_data.get('title', ''),
                    stem=question_data.get('stem', ''),
                    question_type=question_data.get('question_type', 'mcq'),
                    difficulty=question_data.get('difficulty', 0.5),
                    explanation=question_data.get('explanation', ''),
                    ai_response=question_data.get('ai_response', ''),
                    tags=question_data.get('tags'),
                    sources=question_data.get('sources'),
                    sub_questions=question_data.get('sub_questions'),
                    ox_statements=question_data.get('ox_statements'),
                    ox_answers=question_data.get('ox_answers'),
                    text_block=question_data.get('text_block'),
                    text_sentences=question_data.get('text_sentences'),
                    highlight_instruction=question_data.get('highlight_instruction'),
                    correct_sentences=question_data.get('correct_sentences'),
                    options=question_data.get('options'),
                    correct_answer=question_data.get('correct_answer'),
                    # 드래그앤드롭 관련 필드 추가
                    drag_items=question_data.get('drag_items'),
                    drop_targets=question_data.get('drop_targets'),
                    drag_drop_mapping=question_data.get('drag_drop_mapping'),
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                
                # 데이터베이스에 추가
                db.add(db_question)
                db.flush()  # ID 생성을 위해 flush
                
                print(f"   ✅ 문항 {i}/{total_count}: {question_data['title']}")
                success_count += 1
                
            except Exception as e:
                print(f"   ❌ 문항 {i} 추가 실패: {str(e)[:100]}...")
                continue
        
        # 모든 변경사항 커밋
        db.commit()
        
        return {
            "success": True,
            "message": f"강제 하드코딩 시딩이 완료되었습니다. {success_count}/{total_count}개 문항이 추가되었습니다.",
            "previous_count": existing_count,
            "added_count": success_count,
            "total_count": total_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"❌ 강제 시딩 오류: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"강제 시딩 중 오류: {str(e)}"
        ) 