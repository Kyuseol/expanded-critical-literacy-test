import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json

# DB 연결
db = SessionLocal()

def find_duplicates_in_text(text, min_length=50):
    """텍스트에서 중복된 구문을 찾는 함수"""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    duplicates = []
    seen = {}
    
    for i, line in enumerate(lines):
        if len(line) >= min_length:
            if line in seen:
                duplicates.append({
                    'content': line,
                    'first_line': seen[line],
                    'duplicate_line': i + 1
                })
            else:
                seen[line] = i + 1
    
    return duplicates

try:
    print('=== 전체 문항 중복 검사 ===')
    
    questions = db.query(Question).all()
    total_duplicates = 0
    
    for q in questions:
        if q.sub_questions:
            sub_questions_data = json.loads(q.sub_questions) if isinstance(q.sub_questions, str) else q.sub_questions
            
            for i, sub_q in enumerate(sub_questions_data):
                individual_id = f'{q.id}-{i+1}'
                stem = sub_q.get('stem', '')
                
                # HTML 태그가 포함된 문항만 검사
                if '<' in stem and '>' in stem:
                    duplicates = find_duplicates_in_text(stem)
                    
                    if duplicates:
                        total_duplicates += len(duplicates)
                        print(f'\n🚨 문항 {individual_id} ({q.title})')
                        print(f'   Stem 길이: {len(stem)} 문자')
                        
                        for dup in duplicates:
                            print(f'   중복: 줄 {dup["first_line"]} → 줄 {dup["duplicate_line"]}')
                            print(f'   내용: {dup["content"][:100]}...')
                    else:
                        print(f'✅ 문항 {individual_id}: 중복 없음')
                        
        # AI 응답과 출처에서도 중복 검사
        fields_to_check = ['ai_response', 'sources']
        for field in fields_to_check:
            content = getattr(q, field, '')
            if content and isinstance(content, str) and len(content) > 100:
                duplicates = find_duplicates_in_text(content)
                if duplicates:
                    total_duplicates += len(duplicates)
                    print(f'\n🚨 문항 {q.id} {field}에서 중복 발견')
                    for dup in duplicates:
                        print(f'   중복: 줄 {dup["first_line"]} → 줄 {dup["duplicate_line"]}')
                        print(f'   내용: {dup["content"][:100]}...')
    
    print(f'\n=== 검사 완료 ===')
    print(f'총 중복 발견: {total_duplicates}개')
    
    if total_duplicates == 0:
        print('🎉 모든 문항에서 중복 문제가 해결되었습니다!')
    else:
        print('⚠️ 추가 중복 문제가 발견되었습니다.')

except Exception as e:
    print(f'오류 발생: {e}')
finally:
    db.close() 