import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Query the test question (ID 3)
    cursor.execute("SELECT id, title, sub_questions, sources FROM questions WHERE id = 3")
    question = cursor.fetchone()
    
    if question:
        print(f"Question ID: {question[0]}")
        print(f"Title: {question[1]}")
        print(f"sub_questions (raw): {question[2]}")
        print(f"sources (raw): {question[3]}")
        
        # Parse the JSON data if present
        if question[2]:
            sub_questions = json.loads(question[2])
            print(f"\nParsed sub_questions ({type(sub_questions).__name__}):")
            for i, sq in enumerate(sub_questions):
                print(f"  {i+1}. {sq['stem']} (Type: {sq['question_type']})")
        else:
            print("\nNo sub_questions data found")
            
        if question[3]:
            sources = json.loads(question[3])
            print(f"\nParsed sources ({type(sources).__name__}):")
            for i, src in enumerate(sources):
                print(f"  {i+1}. {src['title']} (Type: {src['source_type']})")
        else:
            print("\nNo sources data found")
    else:
        print("Question ID 3 not found")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close() 