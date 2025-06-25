import sqlite3
import os
from datetime import datetime

def create_admin_sqlite():
    # SQLite 데이터베이스 파일 경로
    db_path = "./literacy.db"
    
    print(f"SQLite 데이터베이스 파일: {db_path}")
    
    # 데이터베이스 연결
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 기존 admin 사용자 확인
        cursor.execute("SELECT * FROM users WHERE student_id = ?", ("admin",))
        existing_user = cursor.fetchone()
        
        if existing_user:
            print(f"기존 admin 사용자 발견: {existing_user}")
            # is_admin을 True로 업데이트
            cursor.execute(
                "UPDATE users SET is_admin = ? WHERE student_id = ?", 
                (True, "admin")
            )
            print("기존 admin 사용자의 is_admin을 True로 업데이트했습니다.")
        else:
            # 새로운 admin 사용자 생성
            now = datetime.now()
            cursor.execute("""
                INSERT INTO users (student_id, name, is_admin, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, ("admin", "관리자", True, now, now))
            print("새로운 admin 사용자를 생성했습니다.")
        
        # 변경사항 커밋
        conn.commit()
        
        # 최종 확인
        cursor.execute("SELECT id, student_id, name, is_admin FROM users WHERE student_id = ?", ("admin",))
        admin_user = cursor.fetchone()
        
        if admin_user:
            print(f"✅ 관리자 계정 설정 완료:")
            print(f"   ID: {admin_user[0]}")
            print(f"   Student ID: {admin_user[1]}")
            print(f"   Name: {admin_user[2]}")
            print(f"   Is Admin: {admin_user[3]}")
        else:
            print("❌ 관리자 계정 생성 실패")
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    create_admin_sqlite() 