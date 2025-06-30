#!/usr/bin/env python3
"""
로컬 SQLite 데이터베이스의 문항 데이터를 배포 환경에 추가하는 스크립트
"""
import sqlite3
import json
import requests
import sys
from typing import List, Dict

# 배포된 백엔드 API URL
DEPLOYMENT_API_URL = "https://expanded-critical-literacy-test.onrender.com"

def extract_local_questions() -> List[Dict]:
    """로컬 SQLite에서 문항 데이터를 추출합니다."""
    try:
        conn = sqlite3.connect('literacy.db')
        cursor = conn.cursor()
        
        # 문항 데이터 조회
        cursor.execute('SELECT * FROM questions')
        questions = cursor.fetchall()
        
        # 컬럼 이름 가져오기
        columns = [description[0] for description in cursor.description]
        
        print(f"✅ 로컬 데이터베이스 문항 수: {len(questions)}")
        print(f"📋 컬럼: {columns}")
        
        # 딕셔너리 형태로 변환
        questions_list = []
        for question_data in questions:
            question_dict = dict(zip(columns, question_data))
            
            # JSON 필드들을 파싱
            json_fields = [
                'options', 'tags', 'sub_questions', 'sources', 'drag_items',
                'drop_targets', 'drag_drop_mapping', 'ox_statements', 'ox_answers',
                'text_sentences', 'correct_sentences'
            ]
            
            for field in json_fields:
                if question_dict.get(field) and isinstance(question_dict[field], str):
                    try:
                        question_dict[field] = json.loads(question_dict[field])
                    except json.JSONDecodeError:
                        question_dict[field] = None
            
            questions_list.append(question_dict)
            print(f"📄 문항 {question_dict['id']}: {question_dict['title'][:50]}...")
        
        conn.close()
        return questions_list
        
    except Exception as e:
        print(f"❌ 로컬 데이터베이스 읽기 오류: {e}")
        return []

def get_admin_token() -> str:
    """관리자 토큰을 획득합니다."""
    login_url = f"{DEPLOYMENT_API_URL}/api/login"
    
    # 관리자 계정 정보 (실제 배포 환경에 설정된 계정)
    admin_credentials = {
        "username": "admin",  # 실제 관리자 아이디
        "password": "admin123"  # 실제 관리자 비밀번호
    }
    
    try:
        response = requests.post(
            login_url,
            data=admin_credentials,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            print(f"✅ 관리자 로그인 성공")
            return token_data.get("access_token", "")
        else:
            print(f"❌ 관리자 로그인 실패: {response.status_code}")
            print(f"응답: {response.text}")
            return ""
            
    except Exception as e:
        print(f"❌ 로그인 요청 오류: {e}")
        return ""

def upload_question_to_deployment(question_data: Dict, token: str) -> bool:
    """문항 데이터를 배포 환경에 업로드합니다."""
    upload_url = f"{DEPLOYMENT_API_URL}/api/admin/questions"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        # id 필드 제거 (새로 생성되도록)
        question_data_copy = question_data.copy()
        if 'id' in question_data_copy:
            del question_data_copy['id']
        
        response = requests.post(
            upload_url,
            json=question_data_copy,
            headers=headers
        )
        
        if response.status_code in [200, 201]:
            print(f"✅ 문항 업로드 성공: {question_data['title'][:50]}...")
            return True
        else:
            print(f"❌ 문항 업로드 실패: {response.status_code}")
            print(f"응답: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 문항 업로드 오류: {e}")
        return False

def main():
    """메인 실행 함수"""
    print("🚀 배포 환경 문항 데이터 추가 작업 시작")
    print("=" * 60)
    
    # 1. 로컬 문항 데이터 추출
    print("\n1️⃣ 로컬 데이터베이스에서 문항 데이터 추출 중...")
    questions = extract_local_questions()
    
    if not questions:
        print("❌ 로컬에서 문항 데이터를 찾을 수 없습니다.")
        return
    
    # 2. 관리자 토큰 획득
    print("\n2️⃣ 배포 환경 관리자 로그인 중...")
    token = get_admin_token()
    
    if not token:
        print("❌ 관리자 토큰을 획득할 수 없습니다.")
        return
    
    # 3. 문항 데이터 업로드
    print(f"\n3️⃣ {len(questions)}개 문항 데이터를 배포 환경에 업로드 중...")
    success_count = 0
    
    for i, question in enumerate(questions, 1):
        print(f"\n[{i}/{len(questions)}] 업로드 중...")
        if upload_question_to_deployment(question, token):
            success_count += 1
        else:
            print(f"⚠️ 문항 {i} 업로드 실패")
    
    # 4. 결과 출력
    print("\n" + "=" * 60)
    print(f"🎯 작업 완료!")
    print(f"📊 성공: {success_count}/{len(questions)} 문항")
    
    if success_count == len(questions):
        print("✅ 모든 문항이 성공적으로 업로드되었습니다!")
    else:
        print(f"⚠️ {len(questions) - success_count}개 문항 업로드 실패")

if __name__ == "__main__":
    main() 