import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

try:
    # Get all questions
    cursor.execute("SELECT id, title, sub_questions, sources FROM questions")
    questions = cursor.fetchall()
    
    print(f"Found {len(questions)} questions in the database")
    
    for q in questions:
        q_id = q['id']
        title = q['title']
        sub_questions = q['sub_questions']
        sources = q['sources']
        
        print(f"\nQuestion {q_id}: {title}")
        print(f"  sub_questions: {sub_questions}")
        print(f"  sources: {sources}")
        
        # Parse existing data if available
        parsed_sub_questions = None
        parsed_sources = None
        
        if sub_questions:
            try:
                parsed_sub_questions = json.loads(sub_questions)
                print(f"  Parsed {len(parsed_sub_questions)} sub_questions")
            except json.JSONDecodeError:
                print("  Failed to parse sub_questions")
        
        if sources:
            try:
                parsed_sources = json.loads(sources)
                print(f"  Parsed {len(parsed_sources)} sources")
            except json.JSONDecodeError:
                print("  Failed to parse sources")
        
        # Create plain JSON strings to update if needed
        if parsed_sub_questions or parsed_sources:
            print(f"  No update needed for question {q_id}")
            continue
            
        # Generate test data for question ID 3
        if q_id == 3:
            new_sub_questions = [
                {
                    "stem": "하위 문항 1", 
                    "question_type": "mcq",
                    "options": ["선택지 1", "선택지 2", "선택지 3"],
                    "correct_answer": "선택지 2",
                    "difficulty": 0.3
                },
                {
                    "stem": "하위 문항 2", 
                    "question_type": "essay",
                    "options": [],
                    "correct_answer": "키워드1, 키워드2",
                    "difficulty": 0.7
                }
            ]
            
            new_sources = [
                {
                    "title": "소스 1",
                    "content": "소스 내용 1",
                    "source_type": "text"
                },
                {
                    "title": "소스 2",
                    "content": "소스 내용 2",
                    "source_type": "web"
                }
            ]
            
            # Create JSON strings
            sub_questions_json = json.dumps(new_sub_questions)
            sources_json = json.dumps(new_sources)
            
            # Update the question (make sub_questions and sources plain JSON strings)
            cursor.execute(
                "UPDATE questions SET sub_questions = ?, sources = ? WHERE id = ?",
                (sub_questions_json, sources_json, q_id)
            )
            
            print(f"  Updated question {q_id} with new data")
    
    # Commit changes
    conn.commit()
    print("\nAll updates committed successfully")
    
except Exception as e:
    print(f"Error: {e}")
    conn.rollback()
finally:
    conn.close() 