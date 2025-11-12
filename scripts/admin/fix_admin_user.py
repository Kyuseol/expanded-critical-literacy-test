#!/usr/bin/env python3
"""
Docker 컨테이너 내부에서 admin 사용자의 is_admin 값을 확실히 설정
"""
import sqlite3
import sys

def fix_admin_user():
    try:
        # 데이터베이스 연결
        conn = sqlite3.connect('/app/literacy.db')
        cursor = conn.cursor()
        
        print("📋 현재 admin 사용자 상태 확인 중...")
        
        # admin 사용자 조회
        cursor.execute('SELECT id, student_id, name, is_admin FROM users WHERE student_id=?', ('admin',))
        result = cursor.fetchone()
        
        if result:
            print(f"✅ admin 사용자 발견: ID={result[0]}, is_admin={result[3]}")
            
            if not result[3]:
                # is_admin이 False인 경우 True로 업데이트
                print("🔧 admin 사용자의 is_admin을 1로 업데이트 중...")
                cursor.execute('UPDATE users SET is_admin=1 WHERE student_id=?', ('admin',))
                conn.commit()
                print("✅ admin 사용자의 is_admin을 1로 업데이트 완료!")
            else:
                print("✅ admin 사용자의 is_admin이 이미 1로 설정되어 있습니다.")
        else:
            # admin 사용자가 없는 경우 생성
            print("🆕 admin 사용자가 없습니다. 새로 생성 중...")
            cursor.execute('INSERT INTO users (student_id, name, is_admin) VALUES (?, ?, ?)', 
                          ('admin', '관리자', 1))
            conn.commit()
            print("✅ 새로운 admin 사용자를 생성했습니다.")
        
        # 최종 확인
        print("\n📋 최종 확인 중...")
        cursor.execute('SELECT id, student_id, name, is_admin FROM users WHERE student_id=?', ('admin',))
        result = cursor.fetchone()
        if result:
            print(f"🎯 최종 admin 사용자 상태:")
            print(f"   - ID: {result[0]}")
            print(f"   - student_id: {result[1]}")
            print(f"   - name: {result[2]}")  
            print(f"   - is_admin: {result[3]} ({'관리자' if result[3] else '일반사용자'})")
        
        # 전체 사용자 목록도 출력
        print("\n📋 전체 사용자 목록:")
        cursor.execute('SELECT id, student_id, name, is_admin FROM users ORDER BY id')
        all_users = cursor.fetchall()
        for user in all_users:
            print(f"   - ID:{user[0]} | {user[1]} | {user[2]} | is_admin:{user[3]}")
        
        conn.close()
        print("\n✅ 작업 완료!")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        sys.exit(1)

if __name__ == "__main__":
    fix_admin_user() 