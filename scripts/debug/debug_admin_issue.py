#!/usr/bin/env python3
"""
관리자 권한 문제 진단 스크립트
"""
import sqlite3
import os
import requests
import json
from datetime import datetime, timedelta
from jose import jwt

# 데이터베이스 파일 경로
DB_PATH = "./backend/literacy.db"
API_URL = "http://localhost:8000"

def check_admin_in_db():
    """데이터베이스에서 admin 사용자 확인"""
    print("🔍 데이터베이스에서 admin 사용자 확인 중...")
    
    if not os.path.exists(DB_PATH):
        print(f"❌ 데이터베이스 파일을 찾을 수 없습니다: {DB_PATH}")
        return None
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # admin 사용자 조회
        cursor.execute("SELECT id, student_id, name, is_admin, created_at, updated_at FROM users WHERE student_id = ?", ("admin",))
        result = cursor.fetchone()
        
        if result:
            print(f"✅ admin 사용자 발견:")
            print(f"   ID: {result[0]}")
            print(f"   Student ID: {result[1]}")
            print(f"   Name: {result[2]}")
            print(f"   Is Admin: {result[3]} (타입: {type(result[3])})")
            print(f"   Created At: {result[4]}")
            print(f"   Updated At: {result[5]}")
            return result
        else:
            print("❌ admin 사용자를 찾을 수 없습니다")
            
        # 모든 사용자 확인
        cursor.execute("SELECT id, student_id, name, is_admin FROM users")
        all_users = cursor.fetchall()
        print(f"\n📋 전체 사용자 목록 ({len(all_users)}개):")
        for user in all_users:
            print(f"   - ID: {user[0]}, Student ID: {user[1]}, Name: {user[2]}, Is Admin: {user[3]}")
            
        conn.close()
        return None
        
    except Exception as e:
        print(f"❌ 데이터베이스 확인 중 오류: {e}")
        return None

def test_admin_login():
    """관리자 로그인 테스트"""
    print("\n🚀 관리자 로그인 테스트 중...")
    
    try:
        # 로그인 요청
        login_data = {
            "username": "admin",
            "password": "관리자"
        }
        
        response = requests.post(f"{API_URL}/api/login", data=login_data)
        
        if response.status_code == 200:
            token_data = response.json()
            print("✅ 로그인 성공:")
            print(f"   Token Type: {token_data.get('token_type')}")
            
            # JWT 토큰 디코딩
            access_token = token_data.get('access_token')
            if access_token:
                try:
                    # JWT 토큰을 SECRET_KEY 없이 디코딩 (헤더와 페이로드만)
                    token_parts = access_token.split('.')
                    if len(token_parts) == 3:
                        import base64
                        import json
                        
                        # 페이로드 디코딩
                        payload_b64 = token_parts[1]
                        # Base64 패딩 추가
                        payload_b64 += '=' * (4 - len(payload_b64) % 4)
                        payload_bytes = base64.b64decode(payload_b64)
                        payload = json.loads(payload_bytes)
                        
                        print("🔍 JWT 토큰 페이로드:")
                        print(f"   sub (사용자 ID): {payload.get('sub')}")
                        print(f"   is_admin: {payload.get('is_admin')} (타입: {type(payload.get('is_admin'))})")
                        print(f"   exp (만료시간): {payload.get('exp')}")
                        
                        return access_token
                    else:
                        print("❌ JWT 토큰 형식이 잘못되었습니다")
                        
                except Exception as e:
                    print(f"❌ JWT 토큰 디코딩 오류: {e}")
            
        else:
            print(f"❌ 로그인 실패 ({response.status_code}): {response.text}")
            
    except Exception as e:
        print(f"❌ 로그인 테스트 오류: {e}")
        
    return None

def test_admin_api_access(token):
    """관리자 API 접근 테스트"""
    if not token:
        print("❌ 토큰이 없어 관리자 API 테스트를 건너뜁니다")
        return
        
    print("\n🔐 관리자 API 접근 테스트 중...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        # /api/me 엔드포인트 테스트
        print("1. /api/me 엔드포인트 테스트...")
        response = requests.get(f"{API_URL}/api/me", headers=headers)
        if response.status_code == 200:
            user_data = response.json()
            print("✅ 프로필 조회 성공:")
            print(f"   Student ID: {user_data.get('student_id')}")
            print(f"   Name: {user_data.get('name')}")
            print(f"   Is Admin: {user_data.get('is_admin')} (타입: {type(user_data.get('is_admin'))})")
        else:
            print(f"❌ 프로필 조회 실패 ({response.status_code}): {response.text}")
            
        # /api/admin/questions 엔드포인트 테스트
        print("\n2. /api/admin/questions 엔드포인트 테스트...")
        response = requests.get(f"{API_URL}/api/admin/questions", headers=headers)
        if response.status_code == 200:
            questions = response.json()
            print(f"✅ 관리자 문항 조회 성공: {len(questions)}개 문항")
        else:
            print(f"❌ 관리자 문항 조회 실패 ({response.status_code}): {response.text}")
            
    except Exception as e:
        print(f"❌ 관리자 API 테스트 오류: {e}")

def main():
    print("🐛 관리자 권한 문제 진단 시작\n")
    
    # 1. 데이터베이스 확인
    check_admin_in_db()
    
    # 2. 로그인 테스트
    token = test_admin_login()
    
    # 3. API 접근 테스트
    test_admin_api_access(token)
    
    print("\n🔍 진단 완료")

if __name__ == "__main__":
    main() 