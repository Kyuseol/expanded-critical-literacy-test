import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json
import re

# DB 연결
db = SessionLocal()

def fix_html_duplicates(text):
    """HTML 중복 제거"""
    if not text:
        return text
    
    original_length = len(text)
    lines = text.split('\n')
    
    # 중복 라인 제거
    seen_lines = set()
    unique_lines = []
    
    for line in lines:
        stripped_line = line.strip()
        
        # 의미있는 HTML 라인만 중복 검사 (공백 제외)
        if stripped_line and len(stripped_line) > 5:
            # 이미 본 라인이면 건너뛰기
            if stripped_line in seen_lines:
                print(f'  📝 중복 라인 제거: {stripped_line[:80]}...')
                continue
            seen_lines.add(stripped_line)
        
        unique_lines.append(line)
    
    fixed_text = '\n'.join(unique_lines)
    
    # 태그 균형 수정
    fixed_text = fix_html_tags(fixed_text)
    
    new_length = len(fixed_text)
    print(f'  📊 텍스트 길이: {original_length} → {new_length} ({original_length - new_length} 절약)')
    
    return fixed_text

def fix_html_tags(text):
    """HTML 태그 균형 수정"""
    if not text:
        return text
    
    # 태그 균형 체크 및 수정
    common_tags = ['div', 'p', 'table', 'tr', 'td', 'th', 'head', 'body', 'html']
    
    for tag in common_tags:
        open_pattern = f'<{tag}'
        close_pattern = f'</{tag}>'
        
        open_count = text.count(open_pattern)
        close_count = text.count(close_pattern)
        
        if open_count > close_count:
            # 닫는 태그가 부족한 경우
            missing_closes = open_count - close_count
            print(f'  🔧 {tag.upper()} 태그 {missing_closes}개 닫기 태그 추가')
            text += '\n' + f'</{tag}>' * missing_closes
            
        elif close_count > open_count:
            # 닫는 태그가 과도한 경우 - 마지막 닫는 태그들 제거
            excess_closes = close_count - open_count
            print(f'  🔧 {tag.upper()} 태그 {excess_closes}개 닫기 태그 제거')
            
            # 마지막 닫는 태그들만 제거
            for _ in range(excess_closes):
                last_close_pos = text.rfind(close_pattern)
                if last_close_pos != -1:
                    text = text[:last_close_pos] + text[last_close_pos + len(close_pattern):]
    
    return text

def update_question_in_db(question_id, sub_question_index, new_stem):
    """데이터베이스의 문항 업데이트"""
    try:
        # 해당 문항 조회
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            print(f'❌ 문항 ID {question_id}를 찾을 수 없습니다.')
            return False
        
        # sub_questions 파싱
        if isinstance(question.sub_questions, str):
            sub_questions_data = json.loads(question.sub_questions)
        else:
            sub_questions_data = question.sub_questions
            
        if not sub_questions_data or sub_question_index >= len(sub_questions_data):
            print(f'❌ 하위 문항 인덱스 {sub_question_index}가 유효하지 않습니다.')
            return False
        
        # stem 업데이트
        old_stem = sub_questions_data[sub_question_index].get('stem', '')
        sub_questions_data[sub_question_index]['stem'] = new_stem
        
        # 데이터베이스에 저장
        question.sub_questions = json.dumps(sub_questions_data, ensure_ascii=False)
        db.commit()
        
        print(f'✅ 문항 {question_id}-{sub_question_index+1} 업데이트 완료')
        print(f'   길이: {len(old_stem)} → {len(new_stem)}')
        
        return True
        
    except Exception as e:
        print(f'❌ 업데이트 실패: {e}')
        db.rollback()
        return False

# 메인 실행
print('=== HTML 중복 제거 및 태그 수정 ===')

# 문제가 있는 문항들 식별
problems = [
    {'id': 11, 'sub_index': 1, 'description': '사회 분야 문항 11-2 (문항 10번)'},
    {'id': 10, 'sub_index': 2, 'description': '과학 분야 문항 10-3 (문항 3번)'},
    {'id': 10, 'sub_index': 3, 'description': '과학 분야 문항 10-4 (문항 4번)'},
    {'id': 12, 'sub_index': 1, 'description': '인문 분야 문항 12-2 (문항 6번)'},
]

for problem in problems:
    print(f'\n{"="*80}')
    print(f'🔧 수정 대상: {problem["description"]}')
    
    # 현재 문항 조회
    question = db.query(Question).filter(Question.id == problem['id']).first()
    if not question:
        print(f'❌ 문항 ID {problem["id"]}를 찾을 수 없습니다.')
        continue
    
    # sub_questions 파싱
    try:
        if isinstance(question.sub_questions, str):
            sub_questions_data = json.loads(question.sub_questions)
        else:
            sub_questions_data = question.sub_questions
            
        if not sub_questions_data or problem['sub_index'] >= len(sub_questions_data):
            print(f'❌ 하위 문항 인덱스 {problem["sub_index"]}가 유효하지 않습니다.')
            continue
        
        # 현재 stem 가져오기
        current_stem = sub_questions_data[problem['sub_index']].get('stem', '')
        
        if not current_stem:
            print('❌ stem이 비어있습니다.')
            continue
        
        print(f'📝 현재 stem 길이: {len(current_stem)}자')
        
        # HTML 중복 제거 및 태그 수정
        fixed_stem = fix_html_duplicates(current_stem)
        
        # 변경사항이 있는 경우에만 업데이트
        if fixed_stem != current_stem:
            success = update_question_in_db(problem['id'], problem['sub_index'], fixed_stem)
            if success:
                print('✅ 수정 완료')
            else:
                print('❌ 수정 실패')
        else:
            print('ℹ️ 수정할 내용이 없습니다.')
            
    except Exception as e:
        print(f'❌ 처리 중 오류: {e}')

print(f'\n{"="*80}')
print('=== 수정 완료 ===')

# 수정 결과 검증
print('\n=== 수정 결과 검증 ===')
for problem in problems:
    question = db.query(Question).filter(Question.id == problem['id']).first()
    if question:
        try:
            if isinstance(question.sub_questions, str):
                sub_questions_data = json.loads(question.sub_questions)
            else:
                sub_questions_data = question.sub_questions
                
            if sub_questions_data and problem['sub_index'] < len(sub_questions_data):
                stem = sub_questions_data[problem['sub_index']].get('stem', '')
                
                # 중복 체크
                lines = [line.strip() for line in stem.split('\n') if line.strip()]
                significant_lines = [line for line in lines if len(line) > 15]
                
                duplicates = []
                seen = set()
                for line in significant_lines:
                    if line in seen:
                        duplicates.append(line)
                    seen.add(line)
                
                print(f'📊 {problem["description"]}:')
                print(f'   길이: {len(stem)}자')
                print(f'   중복: {len(duplicates)}건')
                
        except Exception as e:
            print(f'❌ 검증 실패: {e}')

db.close() 