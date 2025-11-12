import os
import sqlite3

# Check if the database file exists
db_path = "./backend/literacy.db"
if os.path.exists(db_path):
    print(f"Database file found at {os.path.abspath(db_path)}")
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # List all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Tables in the database: {[table[0] for table in tables]}")
        
        # Check if the questions table exists
        if ('questions',) in tables:
            # Get column info for the questions table
            cursor.execute("PRAGMA table_info(questions);")
            columns = cursor.fetchall()
            print("Columns in questions table:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
                
            # Check for sub_questions and sources columns
            has_sub_questions = any(col[1] == 'sub_questions' for col in columns)
            has_sources = any(col[1] == 'sources' for col in columns)
            
            print(f"Has sub_questions column: {has_sub_questions}")
            print(f"Has sources column: {has_sources}")
            
            # Count the number of questions
            cursor.execute("SELECT COUNT(*) FROM questions;")
            count = cursor.fetchone()[0]
            print(f"Number of questions in the database: {count}")
            
            if count > 0:
                # Sample a question to check structure
                cursor.execute("SELECT id, title, sub_questions, sources FROM questions LIMIT 1;")
                sample = cursor.fetchone()
                print(f"Sample question #{sample[0]}: {sample[1]}")
                print(f"  sub_questions: {sample[2]}")
                print(f"  sources: {sample[3]}")
        else:
            print("Questions table not found in the database.")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {e}")
else:
    print(f"Database file not found at {os.path.abspath(db_path)}") 