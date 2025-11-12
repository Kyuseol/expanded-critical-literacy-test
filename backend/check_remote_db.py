#!/usr/bin/env python3
"""
Render PostgreSQL 데이터베이스 상태 확인 스크립트
"""
import os
import psycopg2
from urllib.parse import urlparse

def check_remote_database():
    """원격 데이터베이스 상태 확인"""
    # Render PostgreSQL URL (실제 URL로 교체 필요)
    DATABASE_URL = "postgresql://literacy_postgres_db_user:your_password@dpg-xxx-a.oregon-postgres.render.com:5432/literacy_postgres_db"
    
    print("🔍 Render PostgreSQL 데이터베이스 상태 확인")
    print("=" * 60)
    
    try:
        # 데이터베이스 연결
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        print("✅ 데이터베이스 연결 성공")
        
        # 테이블 목록 확인
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        
        print(f"\n📊 테이블 목록 ({len(tables)}개):")
        for table in tables:
            print(f"   - {table[0]}")
        
        # 문항 관련 테이블 레코드 수 확인
        tables_to_check = ['questions', 'question_sets', 'users']
        
        print(f"\n📈 레코드 수 확인:")
        for table in tables_to_check:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table};")
                count = cursor.fetchone()[0]
                status = "✅" if count > 0 else "❌" 
                print(f"   {status} {table}: {count}개")
            except Exception as e:
                print(f"   ⚠️ {table}: 오류 - {e}")
        
        # questions 테이블 구조 확인
        print(f"\n🏗️ questions 테이블 구조:")
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns 
            WHERE table_name = 'questions'
            ORDER BY ordinal_position;
        """)
        columns = cursor.fetchall()
        
        for col in columns:
            print(f"   - {col[0]}: {col[1]} ({'NULL' if col[2] == 'YES' else 'NOT NULL'})")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 데이터베이스 연결 실패: {e}")
        return False

if __name__ == "__main__":
    check_remote_database() 