import requests
import json
import time

print("🚀 API 확인 시작...")

try:
    print("📡 백엔드 상태 확인 중...")
    time.sleep(2)  # 백엔드 시작 대기
    
    # API 호출
    print("📞 API 호출: http://localhost:8000/api/assessment/questions")
    response = requests.get('http://localhost:8000/api/assessment/questions', timeout=10)
    
    print(f"📊 응답 상태: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ API 응답 성공: {len(data)}개 문항")
        
        for i, question in enumerate(data):
            print(f"\n📋 문항 {i+1} (ID: {question.get('id')})")
            print(f"  📝 제목: {question.get('title', 'N/A')}")
            print(f"  🏷️ 타입: {question.get('question_type', 'N/A')}")
            
            stem = question.get('stem', '')
            if stem:
                print(f"  📄 stem: {stem[:50]}...")
            else:
                print(f"  📄 stem: 없음")
            
            # options 확인
            options = question.get('options')
            if options:
                if isinstance(options, list):
                    print(f"  ✅ options: {len(options)}개")
                    if len(options) > 0:
                        print(f"     첫 번째: {str(options[0])[:30]}...")
                else:
                    print(f"  ❌ options (타입 오류): {type(options)}")
            else:
                print(f"  ❌ options: 없음")
            
            # sub_questions 확인
            sub_questions = question.get('sub_questions')
            if sub_questions:
                if isinstance(sub_questions, list):
                    print(f"  ✅ sub_questions: {len(sub_questions)}개")
                    for j, sq in enumerate(sub_questions):
                        if isinstance(sq, dict):
                            sq_type = sq.get('question_type', 'unknown')
                            sq_stem = sq.get('stem', '')
                            print(f"     하위{j+1}: {sq_type} | {sq_stem[:20]}...")
                        else:
                            print(f"     하위{j+1}: 타입 오류 {type(sq)}")
                else:
                    print(f"  ❌ sub_questions (타입 오류): {type(sub_questions)}")
            else:
                print(f"  ❌ sub_questions: 없음")
            
            # sources 확인
            sources = question.get('sources')
            if sources:
                if isinstance(sources, list):
                    print(f"  ✅ sources: {len(sources)}개")
                else:
                    print(f"  ❌ sources (타입 오류): {type(sources)}")
            else:
                print(f"  ❌ sources: 없음")
                
            # sentence_highlight 전용 필드 확인
            if question.get('question_type') == 'sentence_highlight':
                print(f"  🎯 text_block: {'있음' if question.get('text_block') else '없음'}")
                print(f"  📝 text_sentences: {'있음' if question.get('text_sentences') else '없음'}")
                print(f"  🔍 highlight_instruction: {'있음' if question.get('highlight_instruction') else '없음'}")
    else:
        print(f"❌ API 오류: {response.status_code}")
        print(f"응답 내용: {response.text[:200]}...")
        
except requests.exceptions.RequestException as e:
    print(f"❌ 네트워크 오류: {e}")
except Exception as e:
    print(f"❌ 예상치 못한 오류: {e}")
    import traceback
    traceback.print_exc()

print("\n✅ API 확인 완료!") 