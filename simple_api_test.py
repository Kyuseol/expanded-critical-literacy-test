import requests
import json

# Just test the GET endpoint first
url = "http://localhost:8000/api/admin/questions"

try:
    response = requests.get(url)
    print(f"Status code: {response.status_code}")
    
    if response.status_code == 200:
        questions = response.json()
        print(f"Retrieved {len(questions)} questions")
        
        # Check the first question
        if questions:
            q = questions[0]
            print(f"\nFirst question:")
            print(f"  ID: {q.get('id')}")
            print(f"  Title: {q.get('title')}")
            print(f"  Has sub_questions: {q.get('sub_questions') is not None}")
            print(f"  Has sources: {q.get('sources') is not None}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}") 