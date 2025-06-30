import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json
import re

# DB 연결
db = SessionLocal()

def clean_html_duplicates(html_content):
    """HTML 내용에서 중복 제거"""
    if not html_content:
        return html_content
    
    # 1. 완전히 동일한 큰 블록 중복 제거
    lines = html_content.split('\n')
    cleaned_lines = []
    seen_blocks = set()
    
    i = 0
    while i < len(lines):
        current_line = lines[i].strip()
        
        # 20줄 이상의 큰 블록 중복 검사
        if i + 20 < len(lines):
            block_20 = '\n'.join(lines[i:i+20]).strip()
            block_hash_20 = hash(block_20)
            
            if block_hash_20 in seen_blocks and len(block_20) > 500:
                print(f'🚨 20줄 블록 중복 제거: 라인 {i+1}~{i+20}')
                print(f'   내용: {block_20[:100]}...')
                i += 20  # 중복 블록 건너뛰기
                continue
            else:
                seen_blocks.add(block_hash_20)
        
        # 10줄 블록 중복 검사
        if i + 10 < len(lines):
            block_10 = '\n'.join(lines[i:i+10]).strip()
            block_hash_10 = hash(block_10)
            
            if block_hash_10 in seen_blocks and len(block_10) > 200:
                print(f'🚨 10줄 블록 중복 제거: 라인 {i+1}~{i+10}')
                print(f'   내용: {block_10[:100]}...')
                i += 10  # 중복 블록 건너뛰기
                continue
            else:
                seen_blocks.add(block_hash_10)
        
        cleaned_lines.append(lines[i])
        i += 1
    
    cleaned_content = '\n'.join(cleaned_lines)
    
    # 2. 문단 레벨 중복 제거
    paragraphs = re.split(r'(<p[^>]*>.*?</p>)', cleaned_content, flags=re.DOTALL | re.IGNORECASE)
    seen_paragraphs = set()
    unique_paragraphs = []
    
    for para in paragraphs:
        para_clean = re.sub(r'\s+', ' ', para.strip())
        if len(para_clean) > 50:  # 의미있는 문단만 검사
            para_hash = hash(para_clean)
            if para_hash in seen_paragraphs:
                print(f'🚨 문단 중복 제거: {para_clean[:100]}...')
                continue
            seen_paragraphs.add(para_hash)
        unique_paragraphs.append(para)
    
    final_content = ''.join(unique_paragraphs)
    
    # 3. 결과 요약
    original_size = len(html_content)
    final_size = len(final_content)
    size_reduction = original_size - final_size
    
    if size_reduction > 0:
        print(f'✅ 중복 제거 완료: {original_size}자 → {final_size}자 ({size_reduction}자 절약)')
    else:
        print('✅ 중복 없음')
    
    return final_content

def fix_html_structure(html_content):
    """HTML 구조 문제 수정"""
    if not html_content:
        return html_content
    
    # 1. DOCTYPE과 HTML 구조 태그 제거 (콘텐츠만 유지)
    cleaned = html_content
    
    # DOCTYPE 제거
    cleaned = re.sub(r'<!DOCTYPE[^>]*>', '', cleaned, flags=re.IGNORECASE)
    
    # HTML, HEAD, BODY 태그 제거하되 내용은 유지
    cleaned = re.sub(r'<html[^>]*>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'</html>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<head[^>]*>.*?</head>', '', cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r'<body[^>]*>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'</body>', '', cleaned, flags=re.IGNORECASE)
    
    # 2. 중복 div 래핑 제거
    # 최외곽 div만 남기고 불필요한 중첩 제거
    div_pattern = r'^(\s*<div[^>]*>\s*<div[^>]*>)(.*)(</div>\s*</div>\s*)$'
    match = re.match(div_pattern, cleaned.strip(), flags=re.DOTALL)
    if match:
        print('🔧 중복 div 래핑 제거')
        cleaned = f'<div>{match.group(2).strip()}</div>'
    
    # 3. 공백 정리
    cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)  # 과도한 빈 줄 제거
    cleaned = cleaned.strip()
    
    return cleaned

# 문제 문항들 수정
target_questions = [
    {'id': 12, 'sub_index': 1, 'description': '인문 분야 문항 12-2 (문항 6번)'},
    {'id': 11, 'sub_index': 3, 'description': '사회 분야 문항 11-4 (문항 12번)'}
]

print('=== HTML 내용 중복 제거 및 구조 개선 ===')

for target in target_questions:
    print(f'\n{"="*80}')
    print(f'🎯 처리 대상: {target["description"]}')
    
    # 해당 문항 조회
    question = db.query(Question).filter(Question.id == target['id']).first()
    if not question:
        print(f'❌ 문항 ID {target["id"]}를 찾을 수 없습니다.')
        continue
    
    try:
        if isinstance(question.sub_questions, str):
            sub_questions_data = json.loads(question.sub_questions)
        else:
            sub_questions_data = question.sub_questions
            
        if not sub_questions_data or target['sub_index'] >= len(sub_questions_data):
            print(f'❌ 하위 문항 인덱스 {target["sub_index"]}가 유효하지 않습니다.')
            continue
        
        # 현재 stem 가져오기
        current_stem = sub_questions_data[target['sub_index']].get('stem', '')
        
        if not current_stem:
            print('❌ stem이 비어있습니다.')
            continue
        
        print(f'📊 수정 전 상태: {len(current_stem)}자')
        
        # HTML 중복 제거
        cleaned_stem = clean_html_duplicates(current_stem)
        
        # HTML 구조 개선
        improved_stem = fix_html_structure(cleaned_stem)
        
        # 변경사항이 있는 경우에만 DB 업데이트
        if improved_stem != current_stem:
            sub_questions_data[target['sub_index']]['stem'] = improved_stem
            
            # DB 업데이트
            question.sub_questions = json.dumps(sub_questions_data, ensure_ascii=False)
            db.commit()
            
            print(f'✅ DB 업데이트 완료: {len(current_stem)}자 → {len(improved_stem)}자')
            print(f'📝 개선된 내용 미리보기 (처음 200자):')
            print(improved_stem[:200])
            print('...\n')
        else:
            print('ℹ️ 변경사항 없음')
            
    except Exception as e:
        print(f'❌ 처리 중 오류: {e}')
        db.rollback()

print('\n=== 최종 검증 ===')
# 수정 결과 확인
for target in target_questions:
    question = db.query(Question).filter(Question.id == target['id']).first()
    if question:
        try:
            sub_questions_data = json.loads(question.sub_questions) if isinstance(question.sub_questions, str) else question.sub_questions
            if sub_questions_data and target['sub_index'] < len(sub_questions_data):
                stem = sub_questions_data[target['sub_index']].get('stem', '')
                print(f'✅ {target["description"]}: {len(stem)}자')
        except:
            pass

db.close()
print('\n🎉 HTML 내용 중복 제거 및 구조 개선 완료!') 