import sqlite3
import json

conn = sqlite3.connect('literacy.db')
cursor = conn.cursor()

print('=== 전체 문항 상세 확인 ===')
cursor.execute('''
    SELECT id, title, question_type, stem, 
           ox_statements, ox_answers, 
           drag_items, drop_targets, drag_drop_mapping, 
           sub_questions
    FROM questions 
    ORDER BY id
''')

for row in cursor.fetchall():
    id, title, qtype, stem, ox_statements, ox_answers, drag_items, drop_targets, drag_drop_mapping, sub_questions = row
    print(f'\n📋 문항 ID: {id}')
    print(f'📝 제목: {title}')
    print(f'🏷️ 메인 유형: {qtype}')
    print(f'📄 stem: {stem[:50] if stem else "None"}...')
    
    # OX 관련 필드
    print(f'OX - statements: {"✅" if ox_statements else "❌"} answers: {"✅" if ox_answers else "❌"}')
    
    # 드래그앤드롭 관련 필드  
    print(f'Drag&Drop - items: {"✅" if drag_items else "❌"} targets: {"✅" if drop_targets else "❌"} mapping: {"✅" if drag_drop_mapping else "❌"}')
    
    # 하위 문항 상세 분석
    if sub_questions:
        try:
            sub_q = json.loads(sub_questions)
            print(f'📂 하위문항 개수: {len(sub_q)}')
            for i, sq in enumerate(sub_q):
                sq_type = sq.get("question_type", "unknown")
                print(f'  📌 하위문항 {i+1}: {sq_type} 유형')
                print(f'     stem: {sq.get("stem", "")[:50]}...')
                
                if sq_type == "ox_check":
                    has_ox_statements = bool(sq.get("ox_statements"))
                    has_ox_answers = bool(sq.get("ox_answers"))
                    print(f'     OX데이터 - statements: {"✅" if has_ox_statements else "❌"} answers: {"✅" if has_ox_answers else "❌"}')
                    if has_ox_statements:
                        print(f'     ox_statements 내용: {sq.get("ox_statements")[:100]}...')
                    
                elif sq_type == "drag_drop":
                    has_drag_items = bool(sq.get("drag_items"))
                    has_drop_targets = bool(sq.get("drop_targets"))
                    print(f'     드래그앤드롭데이터 - items: {"✅" if has_drag_items else "❌"} targets: {"✅" if has_drop_targets else "❌"}')
                    if has_drag_items:
                        print(f'     drag_items 내용: {sq.get("drag_items")[:100]}...')
                    if has_drop_targets:
                        print(f'     drop_targets 내용: {sq.get("drop_targets")[:100]}...')
                        
        except Exception as e:
            print(f'📂 하위문항 파싱 실패: {e}')
    else:
        print('📂 하위문항 없음')

conn.close() 