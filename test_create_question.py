import requests
import json

# URL for the admin questions endpoint
url = "http://localhost:8000/api/admin/questions"

# Sample question data with sub_questions and sources
question_data = {
    "title": "API 테스트 복합 문항",
    "stem": "이것은 API를 통해 생성하는 복합 문항입니다.",
    "question_type": "complex",
    "options": ["A", "B", "C", "D"],
    "correct_answer": "A",
    "difficulty": 0.5,
    "tags": ["테스트", "API", "복합문항"],
    "explanation": "이것은 설명입니다.",
    "sub_questions": [
        {
            "stem": "API 하위 문항 1",
            "question_type": "mcq",
            "options": ["선택지 1", "선택지 2", "선택지 3"],
            "correct_answer": "선택지 2",
            "difficulty": 0.3
        },
        {
            "stem": "API 하위 문항 2",
            "question_type": "essay",
            "options": [],
            "correct_answer": "키워드1, 키워드2",
            "difficulty": 0.7
        }
    ],
    "sources": [
        {
            "title": "API 소스 1",
            "content": "API 소스 내용 1",
            "source_type": "text"
        },
        {
            "title": "API 소스 2",
            "content": "API 소스 내용 2",
            "source_type": "web"
        }
    ]
}

try:
    # Make POST request to create a question
    response = requests.post(url, json=question_data)
    
    if response.status_code == 200 or response.status_code == 201:
        created_question = response.json()
        print(f"Successfully created question with ID: {created_question.get('id')}")
        print(f"Title: {created_question.get('title')}")
        
        # Check if sub_questions was properly saved
        sub_questions = created_question.get('sub_questions')
        if sub_questions:
            print(f"\nSub-questions ({len(sub_questions)}):")
            for i, sq in enumerate(sub_questions):
                print(f"  {i+1}. {sq.get('stem')} (Type: {sq.get('question_type')})")
        else:
            print("\nNo sub-questions found in the response")
        
        # Check if sources was properly saved
        sources = created_question.get('sources')
        if sources:
            print(f"\nSources ({len(sources)}):")
            for i, src in enumerate(sources):
                print(f"  {i+1}. {src.get('title')} (Type: {src.get('source_type')})")
        else:
            print("\nNo sources found in the response")
            
        # Print complete response for debugging
        print("\nComplete response:")
        print(json.dumps(created_question, indent=2, ensure_ascii=False))
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"Error: {e}") 