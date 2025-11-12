from sqlalchemy.orm import Session
from app.models.models import Assessment, Answer, Question
from app.schemas.schemas import AssessmentResult, QuestionResult
import json

def grade_assessment(assessment_id: int, db: Session) -> AssessmentResult:
    """
    평가를 채점하고 결과를 반환합니다.
    """
    # 평가 및 답변 가져오기
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    answers = db.query(Answer).filter(Answer.assessment_id == assessment_id).all()
    
    # 결과 초기화
    total_score = 0.0
    max_score = 0.0
    question_results = []
    
    # 각 답변 채점
    for answer in answers:
        # 🔧 개별 문항 ID 처리 - 원본 문항 ID 추출
        question_id = answer.question_id
        
        # 문항을 찾되, 개별 문항 ID인 경우 원본 문항 ID로 변환
        question = db.query(Question).filter(Question.id == question_id).first()
        
        if not question:
            # 개별 문항 ID인 경우 (예: "12-1", "12-2") 원본 ID 추출 시도
            try:
                if isinstance(question_id, str) and '-' in question_id:
                    original_id = int(question_id.split('-')[0])
                    question = db.query(Question).filter(Question.id == original_id).first()
                    print(f"🔍 개별 문항 ID {question_id}에서 원본 ID {original_id}로 문항 조회")
                elif isinstance(question_id, int):
                    # 정수 ID인 경우 그대로 사용 (이미 위에서 시도했으므로)
                    print(f"❌ 문항 ID {question_id}를 찾을 수 없습니다")
                    continue
            except (ValueError, IndexError):
                print(f"❌ 잘못된 문항 ID 형식: {question_id}")
                continue
        
        if not question:
            print(f"❌ 문항을 찾을 수 없습니다: {question_id}")
            continue
            
        print(f"✅ 문항 채점 중: ID={question_id}, 타입={question.question_type}")
        
        # 문항 유형에 따른 채점
        is_correct = False
        score = 0.0
        
        if question.question_type == "mcq":  # 선다형
            # 정답과 사용자 답변 비교 (대소문자 무시)
            is_correct = answer.user_answer.strip().lower() == question.correct_answer.strip().lower()
            score = 1.0 if is_correct else 0.0
            
        elif question.question_type == "essay":  # 서술형
            # 키워드 기반 채점 (간단한 구현)
            keywords = question.correct_answer.lower().split(',')
            user_answer_lower = answer.user_answer.lower()
            
            # 키워드 포함 여부에 따라 부분 점수 부여
            matched_keywords = sum(1 for keyword in keywords if keyword.strip() in user_answer_lower)
            score = matched_keywords / len(keywords)
            is_correct = score > 0.5  # 50% 이상 일치하면 정답으로 간주
            
        elif question.question_type == "sentence_selection":  # 문장 선택형
            is_correct = answer.user_answer.strip() == question.correct_answer.strip()
            score = 1.0 if is_correct else 0.0
            
        elif question.question_type == "drag_drop":  # 드래그 앤 드롭형
            try:
                # 사용자 답변 파싱 (JSON 형태의 문자열로 가정)
                user_mapping = json.loads(answer.user_answer)
                
                # 정답 매핑 가져오기
                correct_mapping = question.drag_drop_mapping
                
                if not correct_mapping:
                    score = 0.0
                    is_correct = False
                else:
                    # 각 타깃에 대한 정확도 계산
                    total_targets = len(correct_mapping)
                    correct_targets = 0
                    
                    # 각 타깃별로 정답 여부 확인
                    for target_id, user_item_id in user_mapping.items():
                        # 해당 타깃의 정답 아이템 찾기
                        correct_item_id = next((m["item_id"] for m in correct_mapping if m["target_id"] == target_id), None)
                        
                        if correct_item_id and user_item_id == correct_item_id:
                            correct_targets += 1
                    
                    # 부분 점수 계산
                    score = correct_targets / total_targets if total_targets > 0 else 0
                    is_correct = score == 1.0  # 모두 맞았을 때만 완전 정답
            except (json.JSONDecodeError, TypeError, KeyError) as e:
                score = 0.0
                is_correct = False
                
        elif question.question_type == "ox_check":  # OX 체크형
            try:
                # 사용자 답변 파싱 (JSON 형태의 문자열로 가정)
                user_answers = json.loads(answer.user_answer)
                
                # 정답 목록 가져오기
                correct_answers = question.ox_answers
                
                if not correct_answers:
                    score = 0.0
                    is_correct = False
                else:
                    # 각 진술문에 대한 정확도 계산
                    total_statements = len(correct_answers)
                    correct_statements = 0
                    
                    # 각 진술문별로 정답 여부 확인
                    for statement_id, user_is_o in user_answers.items():
                        # 해당 진술문의 정답 찾기
                        correct_answer = next((a for a in correct_answers if a["statement_id"] == statement_id), None)
                        
                        if correct_answer and user_is_o == correct_answer.get("is_o", correct_answer.get("is_true", True)):
                            correct_statements += 1
                    
                    # 부분 점수 계산
                    score = correct_statements / total_statements if total_statements > 0 else 0
                    is_correct = score >= 0.75  # 75% 이상 맞았을 때 정답으로 간주
            except (json.JSONDecodeError, TypeError, KeyError) as e:
                score = 0.0
                is_correct = False
                
        elif question.question_type == "sentence_highlight":  # 문장 하이라이트 클릭형
            try:
                # 사용자 답변 파싱 (JSON 형태의 문자열로 가정)
                user_selected_sentences = json.loads(answer.user_answer)
                
                # 정답 문장 ID 목록 가져오기
                correct_sentences = question.correct_sentences
                
                if not correct_sentences:
                    score = 0.0
                    is_correct = False
                else:
                    # 정확도 계산: 정답 중 맞힌 비율과 선택한 것 중 정답인 비율의 조화 평균
                    if not user_selected_sentences:
                        score = 0.0
                        is_correct = False
                    else:
                        # 사용자가 선택한 정답 문장 수
                        correct_selections = len(set(user_selected_sentences).intersection(set(correct_sentences)))
                        
                        # 재현율: 전체 정답 중 맞춘 비율
                        recall = correct_selections / len(correct_sentences) if correct_sentences else 0
                        
                        # 정밀도: 선택한 것 중 정답인 비율
                        precision = correct_selections / len(user_selected_sentences) if user_selected_sentences else 0
                        
                        # F1 점수 계산 (조화 평균)
                        if precision + recall > 0:
                            score = 2 * precision * recall / (precision + recall)
                        else:
                            score = 0.0
                            
                        # 정답 판정 (F1 점수 0.7 이상이면 정답으로 간주)
                        is_correct = score >= 0.7
            except (json.JSONDecodeError, TypeError) as e:
                score = 0.0
                is_correct = False
        
        # 난이도에 따른 가중치 적용 (선택 사항)
        weighted_score = score * (1 + question.difficulty)
        
        # 답변 업데이트
        answer.is_correct = is_correct
        answer.score = weighted_score
        
        # 총점 누적
        total_score += weighted_score
        max_score += (1 + question.difficulty)
        
        # 결과 추가
        question_results.append(QuestionResult(
            question_id=question.id,
            is_correct=is_correct,
            score=weighted_score,
            correct_answer=question.correct_answer,
            explanation=question.explanation
        ))
    
    # DB 업데이트
    assessment.total_score = total_score
    db.commit()
    
    # 피드백 생성
    feedback = generate_feedback(total_score, max_score, question_results)
    
    # 결과 반환
    return AssessmentResult(
        total_score=total_score,
        max_score=max_score,
        question_results=question_results,
        feedback=feedback
    )

def generate_feedback(total_score: float, max_score: float, question_results: list) -> str:
    """
    점수와 문항 결과를 기반으로 피드백을 생성합니다.
    """
    score_percentage = (total_score / max_score) * 100 if max_score > 0 else 0
    
    # 점수대별 피드백
    if score_percentage >= 90:
        general_feedback = "탁월한 성과입니다! 리터러시 능력이 매우 뛰어납니다."
    elif score_percentage >= 80:
        general_feedback = "우수한 성과입니다. 대부분의 문항을 잘 이해하고 있습니다."
    elif score_percentage >= 70:
        general_feedback = "좋은 성과입니다. 기본적인 리터러시 능력을 갖추고 있습니다."
    elif score_percentage >= 60:
        general_feedback = "보통 수준입니다. 일부 영역에서 보완이 필요합니다."
    else:
        general_feedback = "기본적인 리터러시 능력 향상이 필요합니다. 더 많은 연습을 권장합니다."
    
    # 취약 영역 분석 (오답 문항의 태그 기반)
    incorrect_tags = {}
    for result in question_results:
        if not result.is_correct:
            # 실제 구현에서는 문항의 태그 정보를 가져와 분석
            # 여기서는 간단히 처리
            pass
    
    # 최종 피드백 조합
    feedback = f"{general_feedback}\n\n"
    feedback += f"총점: {total_score:.1f}/{max_score:.1f} ({score_percentage:.1f}%)\n\n"
    
    # 추가 피드백 (실제 구현에서는 더 상세하게)
    if score_percentage < 70:
        feedback += "개선이 필요한 영역:\n"
        feedback += "- 문항 해설을 참고하여 오답 문항을 복습해보세요.\n"
        feedback += "- 다양한 유형의 텍스트를 읽고 분석하는 연습을 해보세요."
    
    return feedback 