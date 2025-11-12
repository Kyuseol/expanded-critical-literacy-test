import requests
import json

# Test the assessment endpoint which doesn't require auth
url = "http://localhost:8000/api/assessment/questions"

try:
    response = requests.get(url)
    print(f"Status code: {response.status_code}")
    
    if response.status_code == 200:
        questions = response.json()
        print(f"Retrieved {len(questions)} questions")
        
        # Check the test question (ID=3)
        test_question = None
        for q in questions:
            if q.get('id') == 3:
                test_question = q
                break
                
        if test_question:
            print(f"\nFound test question:")
            print(f"  ID: {test_question.get('id')}")
            print(f"  Title: {test_question.get('title')}")
            print(f"  Type: {test_question.get('question_type')}")
            
            # Check for sub_questions
            sub_questions = test_question.get('sub_questions')
            print(f"  sub_questions: {sub_questions}")
            print(f"  sub_questions type: {type(sub_questions).__name__}")
            
            # Check for sources
            sources = test_question.get('sources')
            print(f"  sources: {sources}")
            print(f"  sources type: {type(sources).__name__}")
            
            # Print full JSON
            print("\nFull test question JSON:")
            print(json.dumps(test_question, indent=2, ensure_ascii=False))
        else:
            print("Test question with ID=3 not found")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}") 