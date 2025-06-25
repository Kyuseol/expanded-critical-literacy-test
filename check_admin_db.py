#!/usr/bin/env python3
"""
데이터베이스에서 admin 사용자 상태 확인
"""
import sqlite3
import os

# 컨테이너 내부 데이터베이스 경로 확인
db_path = "./backend/literacy.db"

def check_admin_status():
    print("🔍 데이터베이스에서 admin 사용자 확인 중...")
    
    if not os.path.exists(db_path):
        print(f"❌ 데이터베이스 파일이 없습니다: {db_path}")
        print("Docker 컨테이너 내부 파일을 확인해야 합니다.")
        return
        
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 테이블 구조 확인
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        print("📋 users 테이블 구조:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")
        
        # 컬럼 이름 추출
        column_names = [col[1] for col in columns]
        
        # 존재하는 컬럼만으로 쿼리 구성
        base_columns = "id, student_id, name, is_admin"
        if 'created_at' in column_names:
            base_columns += ", created_at"
        if 'updated_at' in column_names:
            base_columns += ", updated_at"
            
        # 모든 사용자 조회
        cursor.execute(f"SELECT {base_columns} FROM users")
        users = cursor.fetchall()
        
        print(f"\n📋 전체 사용자 목록:")
        for user in users:
            print(f"   - ID: {user[0]}, Student ID: {user[1]}, Name: {user[2]}, Is Admin: {user[3]} (타입: {type(user[3])})")
            
        # admin 사용자 특별 조회
        cursor.execute("SELECT id, student_id, name, is_admin FROM users WHERE student_id = 'admin'")
        admin_user = cursor.fetchone()
        
        if admin_user:
            print(f"\n✅ admin 사용자 발견:")
            print(f"   ID: {admin_user[0]}")
            print(f"   Student ID: {admin_user[1]}")
            print(f"   Name: {admin_user[2]}")
            print(f"   Is Admin: {admin_user[3]} (타입: {type(admin_user[3])})")
            
            if admin_user[3]:
                print("✅ 관리자 권한이 설정되어 있습니다.")
            else:
                print("❌ 관리자 권한이 설정되어 있지 않습니다!")
                
                # 관리자 권한 설정
                print("🔧 관리자 권한을 설정하는 중...")
                cursor.execute("UPDATE users SET is_admin = 1 WHERE student_id = 'admin'")
                conn.commit()
                print("✅ 관리자 권한 설정 완료")
                
                # 확인
                cursor.execute("SELECT is_admin FROM users WHERE student_id = 'admin'")
                updated_status = cursor.fetchone()
                print(f"🔍 업데이트 후 상태: {updated_status[0]}")
        else:
            print("❌ admin 사용자를 찾을 수 없습니다.")
            print("🔧 admin 사용자를 생성하는 중...")
            
            if 'created_at' in column_names and 'updated_at' in column_names:
                from datetime import datetime
                now = datetime.now()
                cursor.execute("""
                    INSERT INTO users (student_id, name, is_admin, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                """, ("admin", "관리자", 1, now, now))
            else:
                cursor.execute("""
                    INSERT INTO users (student_id, name, is_admin)
                    VALUES (?, ?, ?)
                """, ("admin", "관리자", 1))
            conn.commit()
            print("✅ admin 사용자 생성 완료")
            
        conn.close()
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")

if __name__ == "__main__":
    check_admin_status() 