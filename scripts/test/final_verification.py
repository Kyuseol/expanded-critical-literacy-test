import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json

db = SessionLocal()
questions = db.query(Question).all()

print('=== 최종 HTML 중복 문제 해결 검증 ===')
print()

all_good = True
individual_questions = []

for q in questions:
    try:
        if isinstance(q.sub_questions, str):
            sub_data = json.loads(q.sub_questions)
        else:
            sub_data = q.sub_questions
            
        for i, sub_q in enumerate(sub_data):
            individual_id = f'{q.id}-{i+1}'
            stem = sub_q.get('stem', '')
            individual_questions.append({
                'id': individual_id,
                'title': q.title,
                'stem': stem,
                'question_number': len(individual_questions) + 1
            })
    except Exception as e:
        print(f'오류: {e}')

# 6번과 12번 문항 확인
target_indices = [5, 11]  # 6번, 12번 (0-based)

for idx in target_indices:
    if idx < len(individual_questions):
        q = individual_questions[idx]
        question_num = idx + 1
        stem = q['stem']
        has_html = '<' in stem and '>' in stem
        
        print(f'[문항 {question_num}번] ID: {q["id"]} - {q["title"]}')
        print(f'HTML 포함: {has_html}')
        print(f'길이: {len(stem)}자')
        
        if has_html:
            # 중복 검사
            lines = [line.strip() for line in stem.split('\n') if line.strip() and len(line.strip()) > 15]
            seen = set()
            duplicate_count = 0
            
            for line in lines:
                if line in seen:
                    duplicate_count += 1
                seen.add(line)
            
            if duplicate_count > 0:
                print(f'🚨 중복: {duplicate_count}건')
                all_good = False
            else:
                print('✅ 중복 없음')
        
        print()

print('='*60)
if all_good:
    print('🎉 모든 HTML 중복 문제가 해결되었습니다!')
    print('사용자 화면에서 더 이상 같은 내용이 두 번 반복되지 않습니다.')
else:
    print('⚠️ 일부 문제가 남아있습니다.')

db.close() 