from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import json
import os
import sys
from dotenv import load_dotenv

# Add the project directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import models and schemas
try:
    from app.models.models import Base, Question
    from app.schemas.schemas import QuestionCreate, Source, SubQuestion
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

# 샘플 문항 데이터
sample_questions = [
    {
        "title": "디지털 정보의 신뢰성 평가",
        "stem": "다음은 기후 변화에 관한 기사의 일부입니다.\n\n'최근 연구에 따르면, 지구 온난화가 예상보다 빠르게 진행되고 있으며, 이로 인한 해수면 상승은 향후 10년 내에 많은 해안 도시들을 위협할 것으로 보입니다. 과학자들은 즉각적인 탄소 배출 감소 없이는 돌이킬 수 없는 지점에 도달할 것이라고 경고합니다.'\n\n이 정보의 신뢰성을 평가하기 위해 가장 중요하게 고려해야 할 요소는 무엇인가요?",
        "options": [
            "기사에 사용된 감정적인 언어와 어조",
            "연구를 수행한 과학자들의 소속 기관과 연구 방법론",
            "기사가 게재된 웹사이트의 디자인과 인터페이스",
            "기사 작성자의 소셜 미디어 프로필"
        ],
        "question_type": "mcq",
        "correct_answer": "연구를 수행한 과학자들의 소속 기관과 연구 방법론",
        "difficulty": 0.6,
        "tags": ["정보 평가", "신뢰성", "환경"],
        "explanation": "정보의 신뢰성을 평가할 때는 출처의 전문성과 연구 방법론을 확인하는 것이 가장 중요합니다. 감정적 언어, 웹사이트 디자인, 작성자의 소셜 미디어는 상대적으로 덜 중요한 요소입니다."
    },
    {
        "title": "허위 정보 식별하기",
        "stem": "소셜 미디어에서 다음과 같은 게시물을 발견했습니다.\n\n'놀라운 발견! 레몬 주스와 베이킹 소다를 섞으면 모든 유형의 암을 치료할 수 있습니다. 제 친구의 사촌이 이 방법으로 말기 암을 완치했습니다! 병원에서는 이 정보를 숨기고 있습니다. 공유하세요!'\n\n이 게시물이 허위 정보일 가능성이 높다고 판단할 수 있는 근거를 모두 선택하세요.",
        "options": [
            "검증되지 않은 개인적 일화를 증거로 제시",
            "극적인 효과를 약속하는 과장된 주장",
            "음모론적 요소 포함",
            "공유를 강조하는 요청",
            "권위 있는 의학 저널에 게재되지 않음"
        ],
        "question_type": "mcq",
        "correct_answer": "검증되지 않은 개인적 일화를 증거로 제시",
        "difficulty": 0.7,
        "tags": ["허위 정보", "비판적 사고", "건강 정보"],
        "explanation": "이 게시물은 허위 정보의 여러 특징을 보여줍니다: 검증되지 않은 일화적 증거, 과장된 주장, 음모론, 공유 요청 등이 포함되어 있으며 신뢰할 수 있는 출처가 없습니다."
    },
    {
        "title": "정보 출처 평가",
        "stem": "기후 변화에 관한 연구 보고서를 읽고 있습니다. 이 보고서의 신뢰성을 평가하기 위해 다음 중 가장 중요하게 고려해야 할 사항은 무엇인가요?",
        "options": [
            "보고서의 페이지 수와 형식",
            "연구 방법론, 데이터 수집 과정, 그리고 저자의 전문성",
            "보고서에 포함된 그래프와 이미지의 품질",
            "보고서가 디자인된 방식과 가독성"
        ],
        "question_type": "mcq",
        "correct_answer": "연구 방법론, 데이터 수집 과정, 그리고 저자의 전문성",
        "difficulty": 0.5,
        "tags": ["정보 평가", "연구 방법론", "환경"],
        "explanation": "정보 출처를 평가할 때는 연구 방법론, 데이터 수집 과정, 저자의 전문성이 가장 중요한 고려사항입니다. 페이지 수, 형식, 그래프 품질, 디자인은 내용의 신뢰성보다 덜 중요합니다."
    }
]

def add_sample_questions():
    # 데이터베이스 세션 생성
    db = SessionLocal()
    try:
        # 기존 "테스트" 제목 문항이 있다면 삭제
        db.execute(text("DELETE FROM questions WHERE title = '테스트'"))
        db.commit()
        
        print("샘플 문항 추가 중...")
        
        # 샘플 문항 추가
        for q in sample_questions:
            # JSON 필드 처리
            options_json = json.dumps(q["options"], ensure_ascii=False)
            tags_json = json.dumps(q["tags"], ensure_ascii=False)
            
            query = text("""
            INSERT INTO questions (title, stem, options, question_type, correct_answer, difficulty, tags, explanation)
            VALUES (:title, :stem, :options, :question_type, :correct_answer, :difficulty, :tags, :explanation)
            """)
            
            db.execute(query, {
                "title": q["title"],
                "stem": q["stem"],
                "options": options_json,
                "question_type": q["question_type"],
                "correct_answer": q["correct_answer"],
                "difficulty": q["difficulty"],
                "tags": tags_json,
                "explanation": q["explanation"]
            })
        
        db.commit()
        print(f"{len(sample_questions)}개의 샘플 문항이 추가되었습니다.")
    except Exception as e:
        db.rollback()
        print(f"오류 발생: {str(e)}")
    finally:
        db.close()

def test_complex_question():
    """Test creating and retrieving a question with sub_questions and sources."""
    db = SessionLocal()
    
    try:
        # Create a test question with sub_questions and sources
        sources = [
            Source(title="소스 1", content="소스 내용 1", source_type="text"),
            Source(title="소스 2", content="소스 내용 2", source_type="web")
        ]
        
        sub_questions = [
            SubQuestion(
                stem="하위 문항 1", 
                question_type="mcq",
                options=["선택지 1", "선택지 2", "선택지 3"],
                correct_answer="선택지 2",
                difficulty=0.3
            ),
            SubQuestion(
                stem="하위 문항 2", 
                question_type="essay",
                correct_answer="키워드1, 키워드2",
                difficulty=0.7
            )
        ]
        
        # Convert to dict for database
        sources_dict = [s.model_dump() for s in sources]
        sub_questions_dict = [sq.model_dump() for sq in sub_questions]
        
        print("Converting Pydantic models to dicts:")
        print(f"Sources dict: {json.dumps(sources_dict, ensure_ascii=False)}")
        print(f"Sub questions dict: {json.dumps(sub_questions_dict, ensure_ascii=False)}")
        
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
            sub_questions=sub_questions_dict,
            sources=sources_dict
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
    add_sample_questions()
    test_complex_question() 