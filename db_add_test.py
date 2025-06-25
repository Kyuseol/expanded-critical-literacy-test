import os
import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create test data
sub_questions = [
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

sources = [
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

try:
    # Insert a test question with sub_questions and sources
    cursor.execute("""
    INSERT INTO questions (
        title, stem, options, question_type, correct_answer, 
        difficulty, tags, explanation, sub_questions, sources, 
        created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
    """, (
        "테스트 복합 문항", 
        "이것은 하위 문항과 출처가 있는 테스트 문항입니다.",
        json.dumps(["A", "B", "C", "D"]), 
        "complex", 
        "A", 
        0.5, 
        json.dumps(["테스트", "복합문항"]), 
        "이것은 설명입니다.", 
        json.dumps(sub_questions), 
        json.dumps(sources)
    ))
    
    # Get the inserted question ID
    question_id = cursor.lastrowid
    print(f"Inserted test question with ID: {question_id}")
    
    # Commit the changes
    conn.commit()
    
    # Verify the question was inserted correctly
    cursor.execute("SELECT id, title, sub_questions, sources FROM questions WHERE id = ?", (question_id,))
    question = cursor.fetchone()
    
    print(f"Retrieved question #{question[0]}: {question[1]}")
    print(f"sub_questions: {question[2]}")
    print(f"sources: {question[3]}")
    
    # Parse JSON data
    sub_questions_json = json.loads(question[2]) if question[2] else None
    sources_json = json.loads(question[3]) if question[3] else None
    
    print("\nParsed sub_questions:")
    if sub_questions_json:
        for i, sq in enumerate(sub_questions_json):
            print(f"  {i+1}. {sq['stem']} (Type: {sq['question_type']})")
    else:
        print("  None")
    
    print("\nParsed sources:")
    if sources_json:
        for i, src in enumerate(sources_json):
            print(f"  {i+1}. {src['title']} (Type: {src['source_type']})")
    else:
        print("  None")
        
except Exception as e:
    print(f"Error: {e}")
    conn.rollback()
finally:
    conn.close() 