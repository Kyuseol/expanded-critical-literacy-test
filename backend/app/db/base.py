from app.models.models import Base  # 모든 모델이 정의된 파일
from sqlalchemy import create_engine, text, event
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import time
import json
from sqlalchemy.exc import OperationalError
import sqlite3

# Register JSON adapters for SQLite
def _sqlite_json_support(dbapi_con, con_record):
    dbapi_con.execute('PRAGMA foreign_keys=ON')
    sqlite3.register_adapter(dict, json.dumps)
    sqlite3.register_adapter(list, json.dumps)
    sqlite3.register_converter("JSON", json.loads)

def create_db_engine(max_retries=5, retry_interval=5):
    print(f"🔍 데이터베이스 URL: {settings.DATABASE_URL}")
    
    # PostgreSQL configuration
    if settings.DATABASE_URL and settings.DATABASE_URL.startswith('postgresql'):
        print("🐘 PostgreSQL 데이터베이스 사용")
        
        for attempt in range(max_retries):
            try:
                print(f"🔄 PostgreSQL 연결 시도 {attempt + 1}/{max_retries}...")
                engine = create_engine(
                    settings.DATABASE_URL,
                    pool_pre_ping=True,
                    pool_recycle=300,
                    connect_args={"connect_timeout": 10}
                )
                
                # Test connection
                with engine.connect() as conn:
                    result = conn.execute(text("SELECT 1"))
                    print("✅ PostgreSQL 연결 성공")
                    
                    # 테이블 존재 확인
                    result = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public';"))
                    tables = [row[0] for row in result.fetchall()]
                    print(f"📊 사용 가능한 테이블: {tables}")
                    
                    if 'questions' in tables:
                        result = conn.execute(text("SELECT COUNT(*) FROM questions;"))
                        count = result.fetchone()[0]
                        print(f"📊 questions 테이블 레코드 수: {count}")
                    
                return engine
                
            except OperationalError as e:
                print(f"❌ PostgreSQL 연결 실패 (시도 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    print(f"⏳ {retry_interval}초 후 재시도...")
                    time.sleep(retry_interval)
                else:
                    print("❌ PostgreSQL 연결 최대 재시도 횟수 초과")
                    print("🚨 PostgreSQL 연결에 실패했습니다. 다음을 확인해주세요:")
                    print("   1. PostgreSQL 컨테이너가 실행 중인지 확인")
                    print("   2. 네트워크 연결 상태 확인")
                    print("   3. DATABASE_URL 환경변수 확인")
                    print("   4. PostgreSQL 서비스 헬스체크 확인")
                    raise Exception(f"PostgreSQL 연결 실패: {e}")
            except Exception as e:
                print(f"❌ PostgreSQL 연결 중 예상치 못한 오류: {e}")
                raise Exception(f"PostgreSQL 연결 오류: {e}")
    
    # SQLite configuration with JSON support (개발 환경 전용)
    elif settings.DATABASE_URL and settings.DATABASE_URL.startswith('sqlite:'):
        print("🗄️ SQLite 데이터베이스 사용 (개발 환경)")
        connect_args = {"check_same_thread": False}
        connect_args['detect_types'] = sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
        
        engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)
        event.listen(engine, 'connect', _sqlite_json_support)
        return engine
    
    # 잘못된 DATABASE_URL
    else:
        print(f"❌ 지원되지 않는 데이터베이스 URL: {settings.DATABASE_URL}")
        print("🚨 DATABASE_URL은 'postgresql://' 또는 'sqlite:'로 시작해야 합니다.")
        raise Exception(f"지원되지 않는 데이터베이스 URL: {settings.DATABASE_URL}")

# 엔진 생성 - 실패 시 예외 발생
try:
    engine = create_db_engine()
    print("✅ 데이터베이스 엔진 생성 완료")
except Exception as e:
    print(f"❌ 데이터베이스 엔진 생성 실패: {e}")
    raise

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 데이터베이스 테이블 생성
def init_db():
    print("🔄 데이터베이스 테이블 초기화 중...")
    Base.metadata.create_all(bind=engine)
    print("✅ 데이터베이스 테이블 초기화 완료") 