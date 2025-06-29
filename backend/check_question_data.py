import sqlite3
import json

conn = sqlite3.connect('literacy.db')
cursor = conn.cursor()

print('=== OX형 및 드래그앤드롭 문항 확인 ===')
cursor.execute('''
    SELECT id, title, question_type, ox_statements, ox_answers, 
           drag_items, drop_targets, drag_drop_mapping, sub_questions
    FROM questions 
    WHERE question_type IN ('ox_check', 'drag_drop') OR sub_questions IS NOT NULL
    ORDER BY id
''')

for row in cursor.fetchall():
    id, title, qtype, ox_statements, ox_answers, drag_items, drop_targets, drag_drop_mapping, sub_questions = row
    print(f'\n📋 문항 ID: {id}')
    print(f'📝 제목: {title}')
    print(f'🏷️ 유형: {qtype}')
    
    if ox_statements:
        print(f'✅ ox_statements: {ox_statements[:100]}...')
    else:
        print('❌ ox_statements: None')
        
    if ox_answers:
        print(f'✅ ox_answers: {ox_answers[:100]}...')
    else:
        print('❌ ox_answers: None')
        
    if drag_items:
        print(f'✅ drag_items: {drag_items[:100]}...')
    else:
        print('❌ drag_items: None')
        
    if drop_targets:
        print(f'✅ drop_targets: {drop_targets[:100]}...')
    else:
        print('❌ drop_targets: None')
        
    if sub_questions:
        try:
            sub_q = json.loads(sub_questions)
            print(f'📂 하위문항 개수: {len(sub_q)}')
            for i, sq in enumerate(sub_q):
                print(f'  - 하위문항 {i+1}: {sq.get("question_type", "unknown")} 유형')
                if sq.get("question_type") == "ox_check":
                    print(f'    ox_statements: {sq.get("ox_statements", "없음")}')
                    print(f'    ox_answers: {sq.get("ox_answers", "없음")}')
                elif sq.get("question_type") == "drag_drop":
                    print(f'    drag_items: {sq.get("drag_items", "없음")}')
                    print(f'    drop_targets: {sq.get("drop_targets", "없음")}')
        except Exception as e:
            print(f'📂 하위문항: 파싱 실패 - {e}')

conn.close() 