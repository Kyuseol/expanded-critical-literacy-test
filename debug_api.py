#!/usr/bin/env python3

import sys
import os
import json
sys.path.append('/app')

from app.models.models import Question
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 데이터베이스 연결
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@db:5432/literacy_db')
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

print('🔍 백엔드 API 로직 디버깅...')

try:
    # assessment.py의 get_questions 엔드포인트와 동일한 로직
    questions = db.query(Question).all()
    print(f'📊 조회된 문항 개수: {len(questions)}')
    
    if len(questions) > 0:
        print('\n✅ 문항 목록:')
        for i, q in enumerate(questions):
            print(f'{i+1}. ID: {q.id}, 제목: {q.title}, 유형: {q.question_type}')
        
        # 첫 번째 문항의 상세 정보 확인
        first_q = questions[0]
        print(f'\n🔍 첫 번째 문항 상세 정보:')
        print(f'  ID: {first_q.id}')
        print(f'  제목: {first_q.title}')
        print(f'  지문 길이: {len(first_q.stem) if first_q.stem else 0}자')
        print(f'  옵션 타입: {type(first_q.options)}')
        print(f'  옵션 값: {first_q.options}')
        
        # assessment.py의 JSON 파싱 로직 테스트
        def safe_parse_json(field_value, field_name, question_id):
            if field_value is None:
                return None
                
            if not isinstance(field_value, str):
                return field_value
                
            try:
                return json.loads(field_value)
            except (json.JSONDecodeError, TypeError):
                print(f"Warning: Could not parse {field_name} for question {question_id}")
                return None
        
        # 첫 번째 문항으로 JSON 파싱 테스트
        options_data = safe_parse_json(first_q.options, "options", first_q.id)
        print(f'  파싱된 옵션: {options_data}')
        print(f'  파싱된 옵션 타입: {type(options_data)}')
        
        # API 응답과 동일한 딕셔너리 구성
        q_dict = {
            "id": first_q.id,
            "title": first_q.title,
            "stem": first_q.stem,
            "options": options_data,
            "question_type": first_q.question_type,
            "difficulty": first_q.difficulty,
            "explanation": first_q.explanation
        }
        
        print(f'\n📤 API 응답 형식:')
        print(json.dumps(q_dict, ensure_ascii=False, indent=2))
        
    else:
        print('❌ 조회된 문항이 없습니다!')
        
except Exception as e:
    print(f'❌ 문항 조회 중 오류: {e}')
    import traceback
    traceback.print_exc()
    
finally:
    db.close() 