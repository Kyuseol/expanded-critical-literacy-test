import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Query all questions with their sub_questions data
    cursor.execute("SELECT id, title, question_type, sub_questions FROM questions ORDER BY id")
    questions = cursor.fetchall()
    
    print(f"Found {len(questions)} questions in the database")
    print("=" * 80)
    
    for q in questions:
        q_id, title, question_type, sub_questions_raw = q
        
        print(f"\nQuestion ID: {q_id}")
        print(f"Title: {title}")
        print(f"Main question_type: {question_type}")
        print(f"sub_questions (raw): {sub_questions_raw[:200] if sub_questions_raw else 'None'}...")
        
        # Parse the sub_questions JSON data if present
        if sub_questions_raw:
            try:
                sub_questions = json.loads(sub_questions_raw)
                print(f"sub_questions parsed: {type(sub_questions).__name__} with {len(sub_questions)} items")
                
                for i, sq in enumerate(sub_questions):
                    sq_type = sq.get('question_type', 'unknown')
                    sq_stem = sq.get('stem', '')[:50] + "..." if sq.get('stem') else 'No stem'
                    sq_options = sq.get('options', [])
                    
                    print(f"  Sub-question {i+1}:")
                    print(f"    Type: {sq_type}")
                    print(f"    Stem: {sq_stem}")
                    print(f"    Options: {len(sq_options) if sq_options else 0} options")
                    if sq_options and len(sq_options) > 0:
                        print(f"    Option 1: {sq_options[0][:30] if sq_options[0] else 'Empty'}...")
                    
            except json.JSONDecodeError as e:
                print(f"  ❌ Failed to parse sub_questions JSON: {e}")
        else:
            print("  No sub_questions data")
        
        print("-" * 40)
    
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()

print("\n✅ Database check completed!") 