import sqlite3
import json
import requests

# 1. Update the database to ensure sub_questions and sources are JSON strings
def update_db():
    db_path = "./backend/literacy.db"
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        # Get question ID 3 (our test question)
        cursor.execute("SELECT id, title, sub_questions, sources FROM questions WHERE id = 3")
        question = cursor.fetchone()
        
        if not question:
            print("Test question not found")
            return
            
        print(f"Found question: {question['title']}")
        
        # Parse existing data
        sub_questions_raw = question['sub_questions']
        sources_raw = question['sources']
        
        # Create test data
        new_sub_questions = [
            {
                "stem": "하위 문항 1 (수정됨)", 
                "question_type": "mcq",
                "options": ["선택지 1", "선택지 2", "선택지 3"],
                "correct_answer": "선택지 2",
                "difficulty": 0.3
            },
            {
                "stem": "하위 문항 2 (수정됨)", 
                "question_type": "essay",
                "options": [],
                "correct_answer": "키워드1, 키워드2",
                "difficulty": 0.7
            }
        ]
        
        new_sources = [
            {
                "title": "소스 1 (수정됨)",
                "content": "소스 내용 1",
                "source_type": "text"
            },
            {
                "title": "소스 2 (수정됨)",
                "content": "소스 내용 2",
                "source_type": "web"
            }
        ]
        
        # Create JSON strings
        sub_questions_json = json.dumps(new_sub_questions)
        sources_json = json.dumps(new_sources)
        
        # Update the database
        cursor.execute(
            "UPDATE questions SET sub_questions = ?, sources = ? WHERE id = 3",
            (sub_questions_json, sources_json)
        )
        conn.commit()
        
        print("Database updated successfully")
        
    except Exception as e:
        print(f"Database error: {e}")
        conn.rollback()
    finally:
        conn.close()

# 2. Check the API response
def check_api():
    url = "http://localhost:8000/api/assessment/questions"
    try:
        response = requests.get(url)
        print(f"API status code: {response.status_code}")
        
        if response.status_code == 200:
            questions = response.json()
            
            # Find our test question
            test_question = None
            for q in questions:
                if q.get('id') == 3:
                    test_question = q
                    break
                    
            if test_question:
                print(f"\nTest question found in API response:")
                print(f"  Title: {test_question.get('title')}")
                
                # Check for sub_questions
                sub_questions = test_question.get('sub_questions')
                if sub_questions:
                    print(f"  sub_questions found ({len(sub_questions)}):")
                    for i, sq in enumerate(sub_questions):
                        print(f"    #{i+1}: {sq.get('stem')} (Type: {sq.get('question_type')})")
                else:
                    print("  sub_questions not found in API response")
                
                # Check for sources
                sources = test_question.get('sources')
                if sources:
                    print(f"  sources found ({len(sources)}):")
                    for i, src in enumerate(sources):
                        print(f"    #{i+1}: {src.get('title')} (Type: {src.get('source_type')})")
                else:
                    print("  sources not found in API response")
            else:
                print("Test question not found in API response")
        else:
            print(f"API error: {response.text}")
    except Exception as e:
        print(f"API check error: {e}")

# 3. Create a direct update to the assessment route to fix the issue
def create_fix():
    filename = "./backend/app/api/routes/assessment.py"
    
    try:
        # Read the current file
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create the fix
        fix_code = """
@router.get("/questions", response_model=List[QuestionResponse])
async def get_questions(
    # 개발 테스트를 위해 일시적으로 authentication 비활성화
    # current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    \"\"\"현재 평가에 포함된 문항 목록을 가져옵니다.\"\"\"
    import json
    
    # 실제 구현에서는 사용자별 평가 구성에 따라 문항을 필터링할 수 있습니다.
    questions = db.query(Question).all()
    
    # Add question information to response as plain dictionaries
    results = []
    for q in questions:
        # Create a dictionary with raw values first
        q_dict = {
            "id": q.id,
            "title": q.title,
            "stem": q.stem,
            "question_type": q.question_type,
            "difficulty": q.difficulty,
            "explanation": q.explanation,
            "ai_response": q.ai_response,
            "created_at": q.created_at,
            "updated_at": q.updated_at,
        }
        
        # Handle JSON fields by explicitly parsing them if needed
        try:
            q_dict["options"] = json.loads(q.options) if isinstance(q.options, str) else q.options
        except (json.JSONDecodeError, TypeError):
            q_dict["options"] = None
            
        try:
            q_dict["tags"] = json.loads(q.tags) if isinstance(q.tags, str) else q.tags
        except (json.JSONDecodeError, TypeError):
            q_dict["tags"] = []
            
        try:
            q_dict["sub_questions"] = json.loads(q.sub_questions) if isinstance(q.sub_questions, str) and q.sub_questions else None
        except (json.JSONDecodeError, TypeError, AttributeError):
            q_dict["sub_questions"] = None
            
        try:
            q_dict["sources"] = json.loads(q.sources) if isinstance(q.sources, str) and q.sources else None
        except (json.JSONDecodeError, TypeError, AttributeError):
            q_dict["sources"] = None
        
        # Now remove the correct_answer from the response
        if hasattr(q, 'correct_answer'):
            q.correct_answer = None
        
        # Add this dictionary to results
        results.append(q_dict)
    
    return results
"""
        
        # Check if the function needs to be replaced or added
        if "@router.get(\"/questions\", response_model=List[QuestionResponse])" in content:
            # Replace existing function
            import re
            pattern = r"@router\.get\(\"/questions\".*?def get_questions.*?return.*?\n"
            fix_content = re.sub(pattern, fix_code, content, flags=re.DOTALL)
        else:
            # Add function at the beginning after the imports
            fix_content = content.replace("router = APIRouter()\n", "router = APIRouter()\n\n" + fix_code)
        
        # Write the fixed file
        with open(filename + ".fixed", 'w', encoding='utf-8') as f:
            f.write(fix_content)
            
        print(f"Fix created at {filename}.fixed")
        print("Please review the fix and replace the original file if it looks good.")
        
    except Exception as e:
        print(f"Fix creation error: {e}")

if __name__ == "__main__":
    update_db()
    check_api()
    create_fix() 