#!/usr/bin/env python3
"""
Docker 환경에서 PostgreSQL에서 SQLite로 문항 데이터를 마이그레이션하는 스크립트
"""
import psycopg2
import sqlite3
import json
from datetime import datetime

def convert_to_sqlite_compatible(value):
    """PostgreSQL 값을 SQLite 호환 형식으로 변환"""
    if value is None:
        return None
    elif isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    elif isinstance(value, datetime):
        return value.isoformat()
    else:
        return value

def migrate_questions():
    print("🚀 PostgreSQL → SQLite 문항 데이터 마이그레이션 시작 (Docker 환경)")
    
    # PostgreSQL 연결 (Docker 네트워크)
    try:
        pg_conn = psycopg2.connect(
            host="db",  # Docker 네트워크에서는 db 호스트명 사용
            port=5432,
            user="user",
            password="password",
            database="literacy_db"
        )
        pg_cursor = pg_conn.cursor()
        print("✅ PostgreSQL 연결 성공 (Docker 네트워크)")
    except Exception as e:
        print(f"❌ PostgreSQL 연결 실패: {e}")
        return False
    
    # SQLite 연결 (컨테이너 내부)
    try:
        sqlite_conn = sqlite3.connect("/app/literacy.db")  # 컨테이너 내부 경로
        sqlite_cursor = sqlite_conn.cursor()
        print("✅ SQLite 연결 성공 (컨테이너 내부)")
    except Exception as e:
        print(f"❌ SQLite 연결 실패: {e}")
        return False
    
    try:
        # PostgreSQL에서 문항 데이터 조회
        pg_cursor.execute("SELECT * FROM questions ORDER BY id")
        questions = pg_cursor.fetchall()
        print(f"📊 PostgreSQL에서 {len(questions)}개 문항 조회됨")
        
        # 컬럼 이름 가져오기
        pg_cursor.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'questions' ORDER BY ordinal_position")
        column_names = [row[0] for row in pg_cursor.fetchall()]
        print(f"📊 컬럼: {column_names}")
        
        # SQLite 테이블 생성 (있으면 무시)
        sqlite_cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY,
                title TEXT,
                stem TEXT,
                options TEXT,
                question_type TEXT,
                correct_answer TEXT,
                difficulty REAL,
                tags TEXT,
                explanation TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                ai_response TEXT,
                sub_questions TEXT,
                sources TEXT,
                drag_items TEXT,
                drop_targets TEXT,
                drag_drop_mapping TEXT,
                ox_statements TEXT,
                ox_answers TEXT,
                text_block TEXT,
                text_sentences TEXT,
                highlight_instruction TEXT,
                correct_sentences TEXT
            )
        """)
        
        # 기존 데이터 삭제
        sqlite_cursor.execute("DELETE FROM questions")
        print("🗑️ 기존 SQLite 데이터 삭제")
        
        # 문항 데이터 삽입
        for i, question in enumerate(questions, 1):
            print(f"🔄 문항 {i}/{len(questions)} 마이그레이션 중...")
            
            # 모든 값을 SQLite 호환 형식으로 변환
            converted_question = tuple(convert_to_sqlite_compatible(value) for value in question)
            
            print(f"   📝 문항 ID: {converted_question[0]}, 제목: {converted_question[1]}")
            
            # SQLite에 삽입 (컬럼 수에 맞게 플레이스홀더 생성)
            placeholders = ", ".join(["?" for _ in converted_question])
            sqlite_cursor.execute(f"INSERT INTO questions VALUES ({placeholders})", converted_question)
        
        sqlite_conn.commit()
        print("💾 SQLite 데이터베이스 저장 완료")
        
        # 결과 확인
        sqlite_cursor.execute("SELECT COUNT(*) FROM questions")
        count = sqlite_cursor.fetchone()[0]
        print(f"📊 SQLite에 총 {count}개 문항 저장됨")
        
        # 첫 번째 문항 확인
        sqlite_cursor.execute("SELECT id, title, question_type FROM questions LIMIT 1")
        first_question = sqlite_cursor.fetchone()
        if first_question:
            print(f"📊 첫 번째 문항: ID={first_question[0]}, 제목={first_question[1]}, 타입={first_question[2]}")
        
        return True
        
    except Exception as e:
        print(f"❌ 마이그레이션 중 오류: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        pg_cursor.close()
        pg_conn.close()
        sqlite_cursor.close()
        sqlite_conn.close()
        print("🔒 데이터베이스 연결 종료")

if __name__ == "__main__":
    success = migrate_questions()
    if success:
        print("✅ 마이그레이션 성공!")
        print("🔄 API를 다시 호출하여 변경사항을 확인하세요.")
    else:
        print("❌ 마이그레이션 실패!") 