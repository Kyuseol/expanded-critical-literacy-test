#!/usr/bin/env python3
import os
import sys
import psycopg2
from psycopg2 import OperationalError
import time

def test_postgres_connection():
    """PostgreSQL 연결을 테스트합니다."""
    
    # 환경변수에서 DB 정보 가져오기
    db_url = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/literacy_db")
    
    print(f"🔍 테스트할 DATABASE_URL: {db_url}")
    
    # URL 파싱
    if db_url.startswith('postgresql://'):
        # postgresql://user:password@host:port/database 형식 파싱
        url_parts = db_url.replace('postgresql://', '').split('/')
        host_part = url_parts[0]
        database = url_parts[1] if len(url_parts) > 1 else 'literacy_db'
        
        if '@' in host_part:
            user_pass, host_port = host_part.split('@')
            user, password = user_pass.split(':')
        else:
            user, password = 'user', 'password'
            host_port = host_part
            
        if ':' in host_port:
            host, port = host_port.split(':')
            port = int(port)
        else:
            host, port = host_port, 5432
    else:
        print("❌ PostgreSQL URL 형식이 아닙니다.")
        return False
    
    print(f"🔍 연결 정보: host={host}, port={port}, user={user}, database={database}")
    
    # 연결 테스트 (최대 5회 시도)
    for attempt in range(5):
        try:
            print(f"🔄 연결 시도 {attempt + 1}/5...")
            
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database,
                connect_timeout=10
            )
            
            cursor = conn.cursor()
            
            # 기본 쿼리 테스트
            cursor.execute("SELECT version();")
            version = cursor.fetchone()
            print(f"✅ PostgreSQL 연결 성공!")
            print(f"📊 PostgreSQL 버전: {version[0]}")
            
            # questions 테이블 확인
            cursor.execute("SELECT COUNT(*) FROM questions;")
            count = cursor.fetchone()
            print(f"📊 questions 테이블 레코드 수: {count[0]}")
            
            # 첫 번째 문항 확인
            cursor.execute("SELECT id, title, question_type FROM questions LIMIT 1;")
            first_question = cursor.fetchone()
            if first_question:
                print(f"📊 첫 번째 문항: ID={first_question[0]}, 제목={first_question[1]}, 타입={first_question[2]}")
            
            cursor.close()
            conn.close()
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
    
    return False

if __name__ == "__main__":
    print("🚀 PostgreSQL 연결 테스트 시작")
    success = test_postgres_connection()
    
    if success:
        print("✅ PostgreSQL 연결 테스트 성공!")
        sys.exit(0)
    else:
        print("❌ PostgreSQL 연결 테스트 실패!")
        sys.exit(1) 