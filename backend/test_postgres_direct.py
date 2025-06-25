#!/usr/bin/env python3
"""
PostgreSQL 연결 테스트 스크립트
백엔드 컨테이너 내에서 실행됩니다.
"""
import os
import sys
import time
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

def test_postgres_connection():
    """PostgreSQL 연결을 테스트합니다."""
    
    # 환경변수에서 DB 정보 가져오기
    db_url = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/literacy_db")
    
    print(f"🔍 테스트할 DATABASE_URL: {db_url}")
    print(f"🔍 현재 작업 디렉토리: {os.getcwd()}")
    print(f"🔍 Python 경로: {sys.path}")
    
    # SQLAlchemy 엔진 생성
    try:
        print("🔄 SQLAlchemy 엔진 생성 중...")
        engine = create_engine(db_url)
        
        # 연결 테스트 (최대 5회 시도)
        for attempt in range(5):
            try:
                print(f"🔄 연결 시도 {attempt + 1}/5...")
                
                with engine.connect() as conn:
                    # 기본 쿼리 테스트
                    result = conn.execute(text("SELECT version();"))
                    version = result.fetchone()
                    print(f"✅ PostgreSQL 연결 성공!")
                    print(f"📊 PostgreSQL 버전: {version[0]}")
                    
                    # questions 테이블 확인
                    result = conn.execute(text("SELECT COUNT(*) FROM questions;"))
                    count = result.fetchone()
                    print(f"📊 questions 테이블 레코드 수: {count[0]}")
                    
                    # 첫 번째 문항 확인
                    result = conn.execute(text("SELECT id, title, question_type FROM questions LIMIT 1;"))
                    first_question = result.fetchone()
                    if first_question:
                        print(f"📊 첫 번째 문항: ID={first_question[0]}, 제목={first_question[1]}, 타입={first_question[2]}")
                    else:
                        print("⚠️ questions 테이블이 비어있습니다.")
                
                return True
                
            except OperationalError as e:
                print(f"❌ 연결 실패 (시도 {attempt + 1}): {e}")
                if attempt < 4:
                    print("⏳ 2초 후 재시도...")
                    time.sleep(2)
                else:
                    print("❌ 최대 재시도 횟수 초과")
                    return False
            except Exception as e:
                print(f"❌ 예상치 못한 오류: {e}")
                return False
                
    except Exception as e:
        print(f"❌ 엔진 생성 실패: {e}")
        return False
    
    return False

def test_current_app_connection():
    """현재 앱의 데이터베이스 연결을 테스트합니다."""
    print("\n🔍 현재 앱의 데이터베이스 연결 테스트")
    
    try:
        # 현재 앱의 설정 확인
        sys.path.append('/app')
        from app.core.config import settings
        from app.db.base import engine, SessionLocal
        
        print(f"🔍 앱 설정의 DATABASE_URL: {settings.DATABASE_URL}")
        
        # 엔진 테스트
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ 앱의 엔진 연결 성공")
            
            # 실제 데이터베이스 확인
            try:
                result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
                tables = result.fetchall()
                print(f"📊 현재 연결된 DB의 테이블들: {[table[0] for table in tables]}")
                
                if any('questions' in table[0] for table in tables):
                    result = conn.execute(text("SELECT COUNT(*) FROM questions;"))
                    count = result.fetchone()
                    print(f"📊 현재 DB의 questions 테이블 레코드 수: {count[0]}")
                else:
                    print("⚠️ 현재 DB에 questions 테이블이 없습니다.")
                    
            except Exception as e:
                # PostgreSQL인 경우
                try:
                    result = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public';"))
                    tables = result.fetchall()
                    print(f"📊 현재 연결된 PostgreSQL의 테이블들: {[table[0] for table in tables]}")
                    
                    if any('questions' in table[0] for table in tables):
                        result = conn.execute(text("SELECT COUNT(*) FROM questions;"))
                        count = result.fetchone()
                        print(f"📊 현재 PostgreSQL의 questions 테이블 레코드 수: {count[0]}")
                    else:
                        print("⚠️ 현재 PostgreSQL에 questions 테이블이 없습니다.")
                        
                except Exception as e2:
                    print(f"❌ 테이블 조회 실패: {e2}")
        
        return True
        
    except Exception as e:
        print(f"❌ 앱 연결 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    print("🚀 PostgreSQL 연결 테스트 시작")
    print("=" * 50)
    
    # 직접 연결 테스트
    success1 = test_postgres_connection()
    
    print("\n" + "=" * 50)
    
    # 앱 연결 테스트
    success2 = test_current_app_connection()
    
    print("\n" + "=" * 50)
    print("📊 테스트 결과 요약:")
    print(f"   직접 PostgreSQL 연결: {'✅ 성공' if success1 else '❌ 실패'}")
    print(f"   앱 데이터베이스 연결: {'✅ 성공' if success2 else '❌ 실패'}")
    
    if success1 and success2:
        print("✅ 모든 테스트 성공!")
        sys.exit(0)
    else:
        print("❌ 일부 또는 모든 테스트 실패!")
        sys.exit(1) 