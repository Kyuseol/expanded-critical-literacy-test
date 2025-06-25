import requests
import json

# Make a request to the assessment/questions endpoint
url = "http://localhost:8000/api/assessment/questions"
response = requests.get(url)

if response.status_code == 200:
    questions = response.json()
    print(f"Retrieved {len(questions)} questions")
    
    # Debug: Print raw response for investigation
    print("\nRaw response keys for first question:")
    for key in questions[0].keys():
        print(f"  - {key}")
    
    # Check each question for sub_questions and sources
    for i, question in enumerate(questions):
        print(f"\nQuestion #{i+1}: {question['title']}")
        print(f"  Type: {question['question_type']}")
        
        # Check if sub_questions exists and has content
        has_sub_questions = 'sub_questions' in question and question['sub_questions'] is not None
        sub_questions_type = type(question.get('sub_questions')).__name__
        print(f"  Has sub_questions: {has_sub_questions} (type: {sub_questions_type})")
        
        if has_sub_questions:
            if isinstance(question['sub_questions'], list):
                print(f"  Number of sub_questions: {len(question['sub_questions'])}")
                for j, sq in enumerate(question['sub_questions']):
                    print(f"    Sub-question #{j+1}: {sq['stem']}")
            else:
                print(f"  sub_questions value: {question['sub_questions']}")
        
        # Check if sources exists and has content
        has_sources = 'sources' in question and question['sources'] is not None
        sources_type = type(question.get('sources')).__name__
        print(f"  Has sources: {has_sources} (type: {sources_type})")
        
        if has_sources:
            if isinstance(question['sources'], list):
                print(f"  Number of sources: {len(question['sources'])}")
                for j, src in enumerate(question['sources']):
                    print(f"    Source #{j+1}: {src['title']}")
            else:
                print(f"  sources value: {question['sources']}")
        
        # For the test question (ID 3), print complete question data
        if question.get('id') == 3:
            print("\nDetailed data for test question:")
            print(json.dumps(question, indent=2, ensure_ascii=False))
else:
    print(f"Error: {response.status_code} - {response.text}") 