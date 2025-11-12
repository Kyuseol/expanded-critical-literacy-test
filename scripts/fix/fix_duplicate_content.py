import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json

# DB 연결
db = SessionLocal()

try:
    # 11-3 문항 (문항 11번) 중복 제거
    question = db.query(Question).filter(Question.id == 11).first()
    if question and question.sub_questions:
        sub_questions_data = json.loads(question.sub_questions) if isinstance(question.sub_questions, str) else question.sub_questions
        
        # 3번째 하위 문항 (11-3)
        if len(sub_questions_data) >= 3:
            sub_q = sub_questions_data[2]  # 0-based index
            stem = sub_q.get('stem', '')
            
            print('=== 수정 전 ===')
            print(f'원본 길이: {len(stem)} 문자')
            
            # 중복된 구문 제거
            duplicate_phrase = "지은이는 생성형 인공지능의 소득 불평등 수준에 대한 설명을 읽고 소득 불평등 수준 측정 방법의 한계와 대안을 모색하기 위해 추가 자료를 탐색하였다. 아래의 자료를 바탕으로 생성형 인공지능의 텍스트를 보완할 내용을 작성하시오."
            
            # 첫 번째 출현은 유지하고, 두 번째 출현부터 제거
            lines = stem.split('\n')
            cleaned_lines = []
            seen_content = set()
            
            for line in lines:
                line_clean = line.strip()
                if line_clean in seen_content and len(line_clean) > 50:
                    print(f'🗑️ 중복 제거: {line_clean[:100]}...')
                    continue
                elif len(line_clean) > 50:
                    seen_content.add(line_clean)
                
                cleaned_lines.append(line)
            
            # 수정된 내용
            cleaned_stem = '\n'.join(cleaned_lines)
            
            print('=== 수정 후 ===')
            print(f'수정된 길이: {len(cleaned_stem)} 문자')
            print(f'제거된 문자 수: {len(stem) - len(cleaned_stem)}')
            
            # 중복 제거 확인
            duplicate_count = cleaned_stem.count(duplicate_phrase)
            print(f'중복 구문 출현 횟수: {duplicate_count}회')
            
            if duplicate_count <= 1:
                print('✅ 중복 제거 성공')
                
                # DB 업데이트
                sub_questions_data[2]['stem'] = cleaned_stem
                question.sub_questions = json.dumps(sub_questions_data, ensure_ascii=False)
                
                db.commit()
                print('💾 DB 업데이트 완료')
                
                # 수정된 내용 출력
                print('\n=== 수정된 전체 내용 ===')
                print(cleaned_stem)
            else:
                print('❌ 중복 제거 실패')
                
except Exception as e:
    print(f'오류 발생: {e}')
    db.rollback()
finally:
    db.close() 