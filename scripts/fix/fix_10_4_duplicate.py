import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json

# DB 연결
db = SessionLocal()

try:
    # 10-4 문항 중복 제거
    question = db.query(Question).filter(Question.id == 10).first()
    if question and question.sub_questions:
        sub_questions_data = json.loads(question.sub_questions) if isinstance(question.sub_questions, str) else question.sub_questions
        
        # 4번째 하위 문항 (10-4)
        if len(sub_questions_data) >= 4:
            sub_q = sub_questions_data[3]  # 0-based index
            stem = sub_q.get('stem', '')
            
            print('=== 문항 10-4 중복 분석 ===')
            print(f'원본 길이: {len(stem)} 문자')
            
            # 줄별로 분석
            lines = stem.split('\n')
            print(f'총 줄 수: {len(lines)}')
            
            # 중복된 줄 찾기
            seen_lines = {}
            duplicates_found = []
            
            for i, line in enumerate(lines):
                line_clean = line.strip()
                if len(line_clean) > 30:  # 의미있는 길이의 줄만 검사
                    if line_clean in seen_lines:
                        duplicates_found.append({
                            'line': line_clean,
                            'first_occurrence': seen_lines[line_clean],
                            'duplicate_occurrence': i + 1
                        })
                        print(f'🚨 중복 발견!')
                        print(f'  첫 번째 출현: 줄 {seen_lines[line_clean]}')
                        print(f'  중복 출현: 줄 {i + 1}')
                        print(f'  내용: {line_clean[:100]}...')
                    else:
                        seen_lines[line_clean] = i + 1
            
            if duplicates_found:
                print('\n=== 중복 제거 진행 ===')
                
                # 중복 제거 로직
                cleaned_lines = []
                seen_content = set()
                
                for line in lines:
                    line_clean = line.strip()
                    if line_clean in seen_content and len(line_clean) > 30:
                        print(f'🗑️ 중복 제거: {line_clean[:100]}...')
                        continue
                    elif len(line_clean) > 30:
                        seen_content.add(line_clean)
                    
                    cleaned_lines.append(line)
                
                # 수정된 내용
                cleaned_stem = '\n'.join(cleaned_lines)
                
                print(f'\n=== 수정 결과 ===')
                print(f'수정된 길이: {len(cleaned_stem)} 문자')
                print(f'제거된 문자 수: {len(stem) - len(cleaned_stem)}')
                
                # DB 업데이트
                sub_questions_data[3]['stem'] = cleaned_stem
                question.sub_questions = json.dumps(sub_questions_data, ensure_ascii=False)
                
                db.commit()
                print('💾 DB 업데이트 완료')
                
                # 수정된 내용 출력 (처음 1000자)
                print('\n=== 수정된 내용 (샘플) ===')
                print(cleaned_stem[:1000])
                print('...' if len(cleaned_stem) > 1000 else '')
                
            else:
                print('✅ 중복이 발견되지 않았습니다.')
                
except Exception as e:
    print(f'오류 발생: {e}')
    db.rollback()
finally:
    db.close() 