import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row  # This enables column access by name
cursor = conn.cursor()

try:
    # First, verify the current state of the test question
    cursor.execute("SELECT id, title, sub_questions, sources FROM questions WHERE id = 3")
    question = cursor.fetchone()
    
    if question:
        print(f"Found question ID {question['id']}: {question['title']}")
        print(f"Current sub_questions: {question['sub_questions']}")
        print(f"Current sources: {question['sources']}")
        
        # Parse the existing JSON if available
        sub_questions = json.loads(question['sub_questions']) if question['sub_questions'] else []
        sources = json.loads(question['sources']) if question['sources'] else []
        
        print(f"Parsed sub_questions: {json.dumps(sub_questions, indent=2)}")
        print(f"Parsed sources: {json.dumps(sources, indent=2)}")
        
        # Update with new data if needed
        if not sub_questions or not sources:
            print("\nUpdating question with new sub_questions and sources...")
            
            # Create test data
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
            
            # Update the question
            cursor.execute(
                "UPDATE questions SET sub_questions = ?, sources = ? WHERE id = 3",
                (json.dumps(new_sub_questions), json.dumps(new_sources))
            )
            conn.commit()
            
            # Verify the update
            cursor.execute("SELECT id, title, sub_questions, sources FROM questions WHERE id = 3")
            updated = cursor.fetchone()
            
            print("\nQuestion updated successfully:")
            print(f"New sub_questions: {updated['sub_questions']}")
            print(f"New sources: {updated['sources']}")
            
            # Parse and print for verification
            updated_sub_questions = json.loads(updated['sub_questions']) if updated['sub_questions'] else []
            updated_sources = json.loads(updated['sources']) if updated['sources'] else []
            
            print(f"\nParsed updated sub_questions: {json.dumps(updated_sub_questions, indent=2)}")
            print(f"Parsed updated sources: {json.dumps(updated_sources, indent=2)}")
        else:
            print("\nQuestion already has sub_questions and sources, no update needed.")
    else:
        print("Question with ID 3 not found")
    
except Exception as e:
    print(f"Error: {e}")
    conn.rollback()
finally:
    conn.close() 