import sqlite3
import datetime

# SQLite 데이터베이스 연결
conn = sqlite3.connect('literacy.db')
cursor = conn.cursor()

# Users 테이블이 존재하는지 확인
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
table_exists = cursor.fetchone()

if not table_exists:
    print("Users 테이블을 생성합니다...")
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            is_admin BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

# 기존 admin 사용자 확인
cursor.execute("SELECT * FROM users WHERE student_id = 'admin'")
existing_admin = cursor.fetchone()

if existing_admin:
    # 기존 admin 사용자 업데이트
    cursor.execute("UPDATE users SET is_admin = 1 WHERE student_id = 'admin'")
    print("기존 admin 사용자 권한을 업데이트했습니다.")
else:
    # 새 admin 사용자 생성
    cursor.execute("""
        INSERT INTO users (student_id, name, is_admin, created_at, updated_at)
        VALUES ('admin', '관리자', 1, datetime('now'), datetime('now'))
    """)
    print("새로운 admin 사용자를 생성했습니다.")

# 변경사항 저장
conn.commit()

# 모든 사용자 확인
cursor.execute("SELECT * FROM users")
users = cursor.fetchall()
print(f"\n총 {len(users)}명의 사용자:")
for user in users:
    print(f"  ID: {user[0]}, Student ID: {user[1]}, Name: {user[2]}, is_admin: {user[3]}")

conn.close()
print("\nSQLite admin 사용자 설정 완료!") 