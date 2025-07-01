"""
데이터베이스 시딩 로직
서버 시작 시 JSON 파일에서 문항 데이터를 읽어 자동으로 데이터베이스에 삽입
"""
import json
import os
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Dict, Any

from app.models.models import Question
from app.db.base import get_db, engine
from app.core.config import settings

def safe_json_parse(value):
    """JSON 문자열을 안전하게 파싱"""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    return value

def prepare_question_data(question_data: Dict[str, Any]) -> Dict[str, Any]:
    """JSON 데이터를 Question 모델에 맞게 변환"""
    # 기본 필드들
    prepared = {
        'title': question_data.get('title', ''),
        'stem': question_data.get('stem', ''),
        'question_type': question_data.get('question_type', 'mcq'),
        'difficulty': question_data.get('difficulty', 0.5),
        'explanation': question_data.get('explanation', ''),
        'ai_response': question_data.get('ai_response', ''),
        'created_at': datetime.now(),
        'updated_at': datetime.now(),
    }
    
    # JSON 필드들 - 문자열로 저장
    json_fields = [
        'options', 'tags', 'sub_questions', 'sources', 
        'drag_items', 'drop_targets', 'drag_drop_mapping',
        'ox_statements', 'ox_answers', 'text_sentences', 
        'correct_sentences', 'checkbox_options', 'correct_checkbox_answers'
    ]
    
    for field in json_fields:
        value = question_data.get(field)
        if value is not None:
            if isinstance(value, (list, dict)):
                prepared[field] = json.dumps(value, ensure_ascii=False)
            else:
                prepared[field] = value
        else:
            prepared[field] = None
    
    # 단순 문자열 필드들
    simple_fields = [
        'correct_answer', 'text_block', 'highlight_instruction'
    ]
    
    for field in simple_fields:
        prepared[field] = question_data.get(field)
    
    return prepared

def seed_questions_from_json(db: Session, json_file_path: str) -> int:
    """JSON 파일에서 문항 데이터를 읽어 데이터베이스에 삽입"""
    try:
        if not os.path.exists(json_file_path):
            print(f"❌ JSON 파일을 찾을 수 없습니다: {json_file_path}")
            return 0
            
        with open(json_file_path, 'r', encoding='utf-8') as f:
            questions_data = json.load(f)
        
        print(f"📁 JSON 파일에서 {len(questions_data)}개 문항 로드")
        
        success_count = 0
        for i, question_data in enumerate(questions_data, 1):
            try:
                # 데이터 준비
                prepared_data = prepare_question_data(question_data)
                
                # Question 객체 생성
                db_question = Question(**prepared_data)
                
                # 데이터베이스에 추가
                db.add(db_question)
                db.flush()  # ID 생성을 위해 flush
                
                print(f"   ✅ 문항 {i}/{len(questions_data)}: {prepared_data['title']}")
                success_count += 1
                
            except Exception as e:
                print(f"   ❌ 문항 {i} 추가 실패: {str(e)[:100]}...")
                continue
        
        # 모든 변경사항 커밋
        db.commit()
        print(f"🎉 시딩 완료: {success_count}/{len(questions_data)}개 성공")
        return success_count
        
    except Exception as e:
        print(f"❌ 시딩 오류: {e}")
        db.rollback()
        return 0

def check_if_seeding_needed(db: Session) -> bool:
    """시딩이 필요한지 확인 (데이터베이스가 비어있는지)"""
    question_count = db.query(Question).count()
    print(f"📊 현재 데이터베이스 문항 수: {question_count}개")
    return question_count == 0

def auto_seed_database():
    """서버 시작 시 자동으로 호출되는 시딩 함수"""
    print("\n🌱 데이터베이스 시딩 프로세스 시작")
    print("=" * 60)
    
    # 데이터베이스 세션 생성
    db_gen = get_db()
    db = next(db_gen)
    
    try:
        # 시딩이 필요한지 확인
        if not check_if_seeding_needed(db):
            print("ℹ️ 데이터베이스에 이미 문항이 있습니다. 시딩을 건너뜁니다.")
            return True
        
        print("🔍 데이터베이스가 비어있습니다. 시딩을 시작합니다...")
        
        # JSON 파일 경로들 - Docker 컨테이너 환경 고려
        current_dir = os.getcwd()  # Docker에서는 /app
        possible_paths = [
            current_dir,  # /app (Docker 컨테이너 내)
            os.path.join(current_dir, "backend"),  # 로컬 개발 시
            "/app",  # Docker 명시적 경로
        ]
        
        json_files = [
            'local_api_questions_data.json',
            # 필요한 경우 추가 파일들
        ]
        
        total_seeded = 0
        for json_file in json_files:
            file_found = False
            
            # 여러 경로에서 파일 찾기
            for base_path in possible_paths:
                json_path = os.path.join(base_path, json_file)
                print(f"🔍 파일 검색 중: {json_path}")
                
                if os.path.exists(json_path):
                    print(f"📂 {json_file} 발견: {json_path}")
                    seeded = seed_questions_from_json(db, json_path)
                    total_seeded += seeded
                    file_found = True
                    break
            
            if not file_found:
                print(f"⚠️ {json_file} 파일을 찾을 수 없습니다.")
                print(f"   검색한 경로들: {possible_paths}")
        
        if total_seeded > 0:
            print(f"\n🎉 시딩 성공! 총 {total_seeded}개 문항이 데이터베이스에 추가되었습니다.")
            return True
        else:
            print("\n❌ 시딩 실패: 추가된 문항이 없습니다.")
            return False
            
    except Exception as e:
        print(f"\n💥 시딩 중 오류 발생: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    # 직접 실행 시 시딩 수행
    auto_seed_database() 