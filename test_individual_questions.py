import requests
import json

def test_individual_questions():
    """개별 문항 API 테스트"""
    try:
        # API 호출
        response = requests.get('http://localhost:8000/api/assessment/individual-questions')
        response.raise_for_status()
        
        questions = response.json()
        
        print('=== 개별 문항 API 테스트 결과 ===')
        print(f'총 문항 수: {len(questions)}')
        print()
        
        # 특별히 6번과 12번 문항 검사
        target_questions = [5, 11]  # 0-based index (6번, 12번)
        
        for i in target_questions:
            if i < len(questions):
                q = questions[i]
                question_num = i + 1
                
                print(f'[문항 {question_num}번]')
                print(f'ID: {q.get("id", "N/A")}')
                print(f'제목: {q.get("title", "N/A")}')
                
                stem = q.get('stem', '')
                has_html = '<' in stem and '>' in stem
                
                print(f'HTML 포함: {has_html}')
                print(f'Stem 길이: {len(stem)}자')
                
                if has_html and stem:
                    # 간단한 중복 검사
                    lines = [line.strip() for line in stem.split('\n') if line.strip() and len(line.strip()) > 15]
                    seen = set()
                    duplicates = []
                    
                    for line in lines:
                        if line in seen:
                            duplicates.append(line[:100] + '...' if len(line) > 100 else line)
                        seen.add(line)
                    
                    if duplicates:
                        print('🚨 중복 발견:')
                        for dup in duplicates:
                            print(f'  - {dup}')
                    else:
                        print('✅ 중복 없음')
                    
                    # Stem 샘플 출력
                    print('\n📝 Stem 샘플 (처음 200자):')
                    print(stem[:200] + ('...' if len(stem) > 200 else ''))
                
                print('\n' + '='*80 + '\n')
                
    except Exception as e:
        print(f'API 테스트 실패: {e}')

if __name__ == '__main__':
    test_individual_questions() 