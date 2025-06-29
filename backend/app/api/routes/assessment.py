from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from datetime import datetime
import json
import re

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

def extract_body_content(html_string):
    """완전한 HTML 문서에서 body 내용만 추출"""
    if not html_string or not isinstance(html_string, str):
        return ""
    
    try:
        # DOCTYPE 선언 제거
        cleaned_content = re.sub(r'<!DOCTYPE\s+html[^>]*>', '', html_string, flags=re.IGNORECASE)
        
        # HTML 태그 제거
        cleaned_content = re.sub(r'<html[^>]*>', '', cleaned_content, flags=re.IGNORECASE)
        cleaned_content = re.sub(r'</html>', '', cleaned_content, flags=re.IGNORECASE)
        
        # HEAD 섹션 전체 제거
        cleaned_content = re.sub(r'<head[^>]*>.*?</head>', '', cleaned_content, flags=re.IGNORECASE | re.DOTALL)
        
        # BODY 태그만 제거하고 내용 유지
        cleaned_content = re.sub(r'<body[^>]*>', '', cleaned_content, flags=re.IGNORECASE)
        cleaned_content = re.sub(r'</body>', '', cleaned_content, flags=re.IGNORECASE)
        
        # 앞뒤 공백 정리
        cleaned_content = cleaned_content.strip()
        
        print(f"🧹 HTML body 내용 추출 완료: {cleaned_content[:100]}...")
        return cleaned_content
        
    except Exception as error:
        print(f"🚫 HTML body 추출 실패, 원본 반환: {error}")
        return html_string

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
        
        # Parse additional JSON fields for OX check questions
        ox_statements_data = safe_parse_json(q.ox_statements, "ox_statements", q.id)
        ox_answers_data = safe_parse_json(q.ox_answers, "ox_answers", q.id)
        
        # Parse additional JSON fields for drag and drop questions
        drag_items_data = safe_parse_json(q.drag_items, "drag_items", q.id)
        drop_targets_data = safe_parse_json(q.drop_targets, "drop_targets", q.id)
        drag_drop_mapping_data = safe_parse_json(q.drag_drop_mapping, "drag_drop_mapping", q.id)
        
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
            "correct_sentences": correct_sentences_data,
            # Add fields for OX check questions
            "ox_statements": ox_statements_data,
            "ox_answers": ox_answers_data,
            # Add fields for drag and drop questions
            "drag_items": drag_items_data,
            "drop_targets": drop_targets_data,
            "drag_drop_mapping": drag_drop_mapping_data
        }
        
        results.append(q_dict)
        print(f"🔍 DEBUG: 문항 {q.id} 처리 완료, results 길이: {len(results)}")
    
    print(f"🔍 DEBUG: 최종 반환할 results 길이: {len(results)}")
    return results

@router.get("/individual-questions")
async def get_individual_questions(
    db: Session = Depends(get_db)
):
    """하위 문항들을 개별 문항으로 분리하여 반환합니다."""
    print("🔍 DEBUG: get_individual_questions API 호출됨")
    
    try:
        questions = db.query(Question).all()
        print(f"🔍 DEBUG: 조회된 문항 세트 개수: {len(questions)}")
        
        individual_questions = []
        
        for q in questions:
            # --- 공통 파싱 로직 ---
            def safe_parse_json(field_value, field_name, question_id):
                if field_value is None: 
                    return None
                if not isinstance(field_value, str): 
                    return field_value
                if field_value.strip() == "":
                    return None
                try:
                    parsed = json.loads(field_value)
                    print(f"✅ Successfully parsed {field_name} for question {question_id}: {type(parsed)}")
                    return parsed
                except (json.JSONDecodeError, TypeError) as e:
                    print(f"❌ Warning: Could not parse {field_name} for question {question_id}: {e}")
                    print(f"❌ Raw value: {field_value[:100]}...")
                    return None

            sub_questions_data = safe_parse_json(q.sub_questions, "sub_questions", q.id)
            sources_data = safe_parse_json(q.sources, "sources", q.id)
            options_data = safe_parse_json(q.options, "options", q.id)
            tags_data = safe_parse_json(q.tags, "tags", q.id)
            text_sentences_data = safe_parse_json(q.text_sentences, "text_sentences", q.id)
            correct_sentences_data = safe_parse_json(q.correct_sentences, "correct_sentences", q.id)
            ox_statements_data = safe_parse_json(q.ox_statements, "ox_statements", q.id)
            ox_answers_data = safe_parse_json(q.ox_answers, "ox_answers", q.id)
            drag_items_data = safe_parse_json(q.drag_items, "drag_items", q.id)
            drop_targets_data = safe_parse_json(q.drop_targets, "drop_targets", q.id)
            drag_drop_mapping_data = safe_parse_json(q.drag_drop_mapping, "drag_drop_mapping", q.id)

            # --- 하위 문항 처리 ---
            if sub_questions_data and isinstance(sub_questions_data, list) and len(sub_questions_data) > 0:
                print(f"🔍 DEBUG: 문항 {q.id}에 {len(sub_questions_data)}개의 하위 문항 발견")
                for i, sub_q in enumerate(sub_questions_data):
                    # 상위 문항의 데이터를 기본으로 복사
                    individual_question = {
                        "id": f"{q.id}-{i+1}",
                        "original_id": q.id,
                        "title": sub_q.get('title') or q.title,
                        "stem": sub_q.get('stem') or q.stem,
                        "question_type": q.question_type,
                        "options": options_data, "difficulty": q.difficulty,
                        "explanation": q.explanation,
                        "tags": tags_data, "ai_response": q.ai_response, "sources": sources_data,
                        "created_at": q.created_at or datetime.now(), "updated_at": q.updated_at or datetime.now(),
                        "sub_questions": [], "sub_question_index": i,
                        "text_block": q.text_block, "text_sentences": text_sentences_data,
                        "highlight_instruction": q.highlight_instruction, "correct_sentences": correct_sentences_data,
                        "ox_statements": ox_statements_data, "ox_answers": ox_answers_data,
                        "drag_items": drag_items_data, "drop_targets": drop_targets_data, "drag_drop_mapping": drag_drop_mapping_data
                    }
                    
                    # 하위 문항에만 있는 값으로 덮어쓰기
                    for key, value in sub_q.items():
                        if value is not None:
                            if key in ['options', 'text_sentences', 'correct_sentences', 'ox_statements', 'ox_answers', 'drag_items', 'drop_targets', 'drag_drop_mapping']:
                                # JSON 필드는 안전하게 파싱
                                individual_question[key] = safe_parse_json(value, f"sub_q_{key}", q.id) if isinstance(value, str) else value
                            else:
                                # 일반 필드는 그대로 사용
                                individual_question[key] = value
                    
                    # 🔍 문항 타입 디버깅
                    print(f"🔍 DEBUG: 하위 문항 {q.id}-{i+1} 타입 확인")
                    print(f"  - 상위 문항 타입: {q.question_type}")
                    print(f"  - 하위 문항 타입: {sub_q.get('question_type', '없음')}")
                    print(f"  - 최종 타입: {individual_question.get('question_type')}")
                    
                    # 🔍 HTML 내용 디버깅 및 정화
                    stem_content = individual_question.get('stem', '')
                    if isinstance(stem_content, str) and len(stem_content) > 0:
                        if stem_content.startswith('<!DOCTYPE'):
                            print(f"  🚨 완전한 HTML 문서 감지: {stem_content[:50]}...")
                            # 완전한 HTML 문서에서 body 내용만 추출
                            cleaned_stem = extract_body_content(stem_content)
                            individual_question['stem'] = cleaned_stem
                            print(f"  🧹 body 내용 추출 완료: {cleaned_stem[:50]}...")
                        elif '<' in stem_content and '>' in stem_content:
                            print(f"  ⚠️ HTML 태그 포함: {stem_content[:50]}...")
                        else:
                            print(f"  ✅ 일반 텍스트: {stem_content[:50]}...")
                    
                    # ✅ ResponseValidationError 방지를 위한 포괄적 JSON 강제 파싱
                    json_fields_to_force = ['options', 'tags', 'text_sentences', 'correct_sentences', 'ox_statements', 'ox_answers', 'drag_items', 'drop_targets', 'drag_drop_mapping']
                    for field in json_fields_to_force:
                        if field in individual_question:
                            if isinstance(individual_question[field], str):
                                try:
                                    individual_question[field] = json.loads(individual_question[field])
                                    print(f"✅ 하위 문항 {q.id}-{i+1} {field} 강제 파싱 성공: {individual_question[field]}")
                                except (json.JSONDecodeError, TypeError):
                                    print(f"❌ 하위 문항 {q.id}-{i+1} {field} 강제 파싱 실패, 빈 리스트로 설정")
                                    individual_question[field] = []
                            elif individual_question[field] is None:
                                individual_question[field] = []
                    
                    # 🔧 서술형 문항 타입 정규화
                    current_type = individual_question.get('question_type', '').lower()
                    print(f"🔍 하위 문항 {q.id}-{i+1} 타입 확인: '{current_type}'")
                    
                    if current_type in ['constructed_response', 'essay', 'text', 'subjective']:
                        individual_question['question_type'] = 'essay'
                        print(f"✅ 하위 문항 {q.id}-{i+1} 서술형으로 정규화: 'essay'")
                    elif current_type == 'ox':
                        individual_question['question_type'] = 'ox_check'
                        print(f"✅ 하위 문항 {q.id}-{i+1} OX 체크로 정규화: 'ox_check'")
                    
                    # 🔧 OX 체크 문항 특별 처리
                    if individual_question.get('question_type') == 'ox_check':
                        print(f"🔍 OX 체크 문항 처리 중: {individual_question['id']}")
                        
                        # ox_statements 검증 및 기본값 설정
                        ox_statements = individual_question.get('ox_statements', [])
                        if not ox_statements or (isinstance(ox_statements, list) and len(ox_statements) == 0):
                            # 기본 OX 문항 생성
                            default_statements = [
                                {"id": "stmt1", "content": "이 내용은 참입니다."},
                                {"id": "stmt2", "content": "이 내용은 거짓입니다."}
                            ]
                            individual_question['ox_statements'] = default_statements
                            print(f"🔧 OX 문항 {individual_question['id']} 기본 진술문 설정: {default_statements}")
                        else:
                            print(f"✅ OX 문항 {individual_question['id']} 진술문 확인됨: {ox_statements}")
                        
                        # ox_answers 검증
                        ox_answers = individual_question.get('ox_answers', [])
                        if not ox_answers:
                            individual_question['ox_answers'] = [True, False]  # 기본 정답
                            print(f"🔧 OX 문항 {individual_question['id']} 기본 정답 설정")
                    
                    # 🔧 드래그드롭 데이터 추가 처리 - drop_targets name 확인
                    if individual_question.get('question_type') == 'drag_drop':
                        drop_targets = individual_question.get('drop_targets', [])
                        if isinstance(drop_targets, list):
                            for target in drop_targets:
                                if isinstance(target, dict) and not target.get('name'):
                                    # name이 없는 경우 position 기반으로 기본 이름 설정
                                    position = target.get('position', 1)
                                    target['name'] = f'영역 {position}'
                                    print(f"🔧 드롭 타겟 기본 이름 설정: {target}")
                            individual_question['drop_targets'] = drop_targets
                            print(f"🎯 드래그드롭 문항 {individual_question['id']} 드롭 타겟 처리 완료")
                    
                    individual_questions.append(individual_question)
                    print(f"🔍 DEBUG: 하위 문항 {q.id}-{i+1} 추가됨")
            else:
                # 하위 문항이 없는 경우 상위 문항을 그대로 추가
                print(f"🔍 DEBUG: 문항 {q.id}에 하위 문항 없음, 상위 문항 그대로 추가")
                q_dict = {
                    "id": str(q.id), "original_id": q.id,
                    "title": q.title, "stem": q.stem,
                    "question_type": q.question_type,
                    "options": options_data, "difficulty": q.difficulty,
                    "explanation": q.explanation,
                    "tags": tags_data, "ai_response": q.ai_response, "sources": sources_data,
                    "created_at": q.created_at or datetime.now(), "updated_at": q.updated_at or datetime.now(),
                    "sub_questions": [],
                    "text_block": q.text_block, "text_sentences": text_sentences_data,
                    "highlight_instruction": q.highlight_instruction, "correct_sentences": correct_sentences_data,
                    "ox_statements": ox_statements_data, "ox_answers": ox_answers_data,
                    "drag_items": drag_items_data, "drop_targets": drop_targets_data, "drag_drop_mapping": drag_drop_mapping_data
                }
                
                # ✅ ResponseValidationError 방지를 위한 포괄적 JSON 강제 파싱 (상위 문항)
                json_fields_to_force = ['options', 'tags', 'text_sentences', 'correct_sentences', 'ox_statements', 'ox_answers', 'drag_items', 'drop_targets', 'drag_drop_mapping']
                for field in json_fields_to_force:
                    if field in q_dict:
                        if isinstance(q_dict[field], str):
                            try:
                                q_dict[field] = json.loads(q_dict[field])
                                print(f"✅ 상위 문항 {q.id} {field} 강제 파싱 성공: {q_dict[field]}")
                            except (json.JSONDecodeError, TypeError):
                                print(f"❌ 상위 문항 {q.id} {field} 강제 파싱 실패, 빈 리스트로 설정")
                                q_dict[field] = []
                        elif q_dict[field] is None:
                            q_dict[field] = []
                
                # 🔍 HTML 내용 디버깅 및 정화 (상위 문항)
                stem_content = q_dict.get('stem', '')
                if isinstance(stem_content, str) and len(stem_content) > 0:
                    if stem_content.startswith('<!DOCTYPE'):
                        print(f"  🚨 상위 문항 완전한 HTML 문서 감지: {stem_content[:50]}...")
                        # 완전한 HTML 문서에서 body 내용만 추출
                        cleaned_stem = extract_body_content(stem_content)
                        q_dict['stem'] = cleaned_stem
                        print(f"  🧹 상위 문항 body 내용 추출 완료: {cleaned_stem[:50]}...")
                    elif '<' in stem_content and '>' in stem_content:
                        print(f"  ⚠️ 상위 문항 HTML 태그 포함: {stem_content[:50]}...")
                    else:
                        print(f"  ✅ 상위 문항 일반 텍스트: {stem_content[:50]}...")
                
                # 🔧 서술형 문항 타입 정규화 (상위 문항)
                current_type = q_dict.get('question_type', '').lower()
                print(f"🔍 상위 문항 {q.id} 타입 확인: '{current_type}'")
                
                if current_type in ['constructed_response', 'essay', 'text', 'subjective']:
                    q_dict['question_type'] = 'essay'
                    print(f"✅ 상위 문항 {q.id} 서술형으로 정규화: 'essay'")
                elif current_type == 'ox':
                    q_dict['question_type'] = 'ox_check'
                    print(f"✅ 상위 문항 {q.id} OX 체크로 정규화: 'ox_check'")
                
                # 🔧 OX 체크 문항 특별 처리 (상위 문항)
                if q_dict.get('question_type') == 'ox_check':
                    print(f"🔍 상위 OX 체크 문항 처리 중: {q.id}")
                    
                    # ox_statements 검증 및 기본값 설정
                    ox_statements = q_dict.get('ox_statements', [])
                    if not ox_statements or (isinstance(ox_statements, list) and len(ox_statements) == 0):
                        # 기본 OX 문항 생성
                        default_statements = [
                            {"id": "stmt1", "content": "이 내용은 참입니다."},
                            {"id": "stmt2", "content": "이 내용은 거짓입니다."}
                        ]
                        q_dict['ox_statements'] = default_statements
                        print(f"🔧 상위 OX 문항 {q.id} 기본 진술문 설정: {default_statements}")
                    else:
                        print(f"✅ 상위 OX 문항 {q.id} 진술문 확인됨: {ox_statements}")
                    
                    # ox_answers 검증
                    ox_answers = q_dict.get('ox_answers', [])
                    if not ox_answers:
                        q_dict['ox_answers'] = [True, False]  # 기본 정답
                        print(f"🔧 상위 OX 문항 {q.id} 기본 정답 설정")
                
                # 🔧 드래그드롭 데이터 추가 처리 - drop_targets name 확인 (상위 문항)
                if q_dict.get('question_type') == 'drag_drop':
                    drop_targets = q_dict.get('drop_targets', [])
                    if isinstance(drop_targets, list):
                        for target in drop_targets:
                            if isinstance(target, dict) and not target.get('name'):
                                # name이 없는 경우 position 기반으로 기본 이름 설정
                                position = target.get('position', 1)
                                target['name'] = f'영역 {position}'
                                print(f"🔧 상위 문항 드롭 타겟 기본 이름 설정: {target}")
                        q_dict['drop_targets'] = drop_targets
                        print(f"🎯 상위 드래그드롭 문항 {q.id} 드롭 타겟 처리 완료")
                
                individual_questions.append(q_dict)

        print(f"🔍 DEBUG: 최종 반환할 개별 문항 수: {len(individual_questions)}")
        
        # datetime 객체를 문자열로 변환하여 JSON 직렬화 문제 해결
        for question in individual_questions:
            if 'created_at' in question and question['created_at']:
                if hasattr(question['created_at'], 'isoformat'):
                    question['created_at'] = question['created_at'].isoformat()
            if 'updated_at' in question and question['updated_at']:
                if hasattr(question['updated_at'], 'isoformat'):
                    question['updated_at'] = question['updated_at'].isoformat()
        
        # JSONResponse로 직접 반환하여 Pydantic 검증 우회
        from fastapi.responses import JSONResponse
        return JSONResponse(content=individual_questions)

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"개별 문항 목록을 가져오는 중 오류 발생: {str(e)}"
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