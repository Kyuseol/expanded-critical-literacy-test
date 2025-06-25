import os
import sys
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add the project directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import models and schemas
try:
    from app.models.models import Base, Question
    from app.schemas.schemas import Source, SubQuestion
except ImportError as e:
    print(f"Import error: {e}")
    print(f"Current path: {sys.path}")
    sys.exit(1)

# Load environment variables and setup database connection
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./literacy.db")
print(f"Using database: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception as e:
    print(f"Database connection error: {e}")
    sys.exit(1)

def test_complex_question():
    """Test creating and retrieving a question with sub_questions and sources."""
    db = SessionLocal()
    
    try:
        # Create a test question with sub_questions and sources
        sources = [
            {"title": "소스 1", "content": "소스 내용 1", "source_type": "text"},
            {"title": "소스 2", "content": "소스 내용 2", "source_type": "web"}
        ]
        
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
                "correct_answer": "키워드1, 키워드2",
                "difficulty": 0.7,
                "options": []
            }
        ]
        
        print("Using source and sub_question data:")
        print(f"Sources: {json.dumps(sources, ensure_ascii=False)}")
        print(f"Sub questions: {json.dumps(sub_questions, ensure_ascii=False)}")
        
        # Create the question
        question = Question(
            title="복합 문항 테스트",
            stem="이 문항은 하위 문항과 소스를 포함하는 테스트입니다.",
            question_type="complex",
            options=["A", "B", "C", "D"],
            correct_answer="A",
            difficulty=0.5,
            tags=["테스트", "복합문항"],
            explanation="이것은 설명입니다.",
            sub_questions=sub_questions,
            sources=sources
        )
        
        # Add and commit to database
        db.add(question)
        db.commit()
        db.refresh(question)
        
        print(f"Created question with ID: {question.id}")
        print(f"Sources: {question.sources}")
        print(f"Sub_questions: {question.sub_questions}")
        
        # Retrieve the question and check if sub_questions and sources are preserved
        retrieved = db.query(Question).filter(Question.id == question.id).first()
        print("\nRetrieved question:")
        print(f"ID: {retrieved.id}")
        print(f"Title: {retrieved.title}")
        print(f"Sources: {json.dumps(retrieved.sources, ensure_ascii=False, indent=2)}")
        print(f"Sub_questions: {json.dumps(retrieved.sub_questions, ensure_ascii=False, indent=2)}")
        
        # Cleanup
        db.delete(question)
        db.commit()
        
        print("\nTest completed and test data cleaned up.")
    except Exception as e:
        print(f"Error during test: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_complex_question() 