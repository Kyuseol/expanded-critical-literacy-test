#!/usr/bin/env python3
"""
3번째 문항 (과학 분야) 문제 분석 및 수정 스크립트
"""
import sqlite3
import json
import requests

DEPLOYMENT_API_URL = "https://expanded-critical-literacy-test.onrender.com"

def analyze_third_question():
    """3번째 문항의 데이터 구조를 분석합니다."""
    try:
        conn = sqlite3.connect('literacy.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM questions WHERE id = 6')
        columns = [description[0] for description in cursor.description]
        question = cursor.fetchone()
        
        if question:
            question_dict = dict(zip(columns, question))
            
            print("📄 3번째 문항 (과학 분야) 분석:")
            print(f"ID: {question_dict['id']}")
            print(f"제목: {question_dict['title']}")
            print(f"타입: {question_dict['question_type']}")
            print(f"정답: {question_dict['correct_answer']}")
            print(f"정답 타입: {type(question_dict['correct_answer'])}")
            
            # drag_drop 관련 필드들 확인
            print(f"\nDrag & Drop 관련 필드들:")
            print(f"drag_items: {question_dict.get('drag_items', 'None')}")
            print(f"drop_targets: {question_dict.get('drop_targets', 'None')}")
            print(f"drag_drop_mapping: {question_dict.get('drag_drop_mapping', 'None')}")
            
            return question_dict
        else:
            print("❌ 3번째 문항을 찾을 수 없습니다.")
            return None
            
    except Exception as e:
        print(f"❌ 분석 오류: {e}")
        return None
    finally:
        conn.close()

def get_admin_token():
    """관리자 토큰을 획득합니다."""
    login_url = f"{DEPLOYMENT_API_URL}/api/login"
    admin_credentials = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(
            login_url,
            data=admin_credentials,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            return token_data.get("access_token", "")
        else:
            print(f"❌ 로그인 실패: {response.status_code}")
            return ""
            
    except Exception as e:
        print(f"❌ 로그인 오류: {e}")
        return ""

def upload_fixed_question(question_data, token):
    """수정된 3번째 문항을 업로드합니다."""
    upload_url = f"{DEPLOYMENT_API_URL}/api/admin/questions"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 문제가 되는 부분을 수정
    question_data_copy = question_data.copy()
    
    # id 필드 제거
    if 'id' in question_data_copy:
        del question_data_copy['id']
    
    # correct_answer가 null이면 빈 문자열로 설정
    if question_data_copy.get('correct_answer') is None:
        question_data_copy['correct_answer'] = ""
    
    # JSON 필드들 처리
    json_fields = [
        'options', 'tags', 'sub_questions', 'sources', 'drag_items',
        'drop_targets', 'drag_drop_mapping', 'ox_statements', 'ox_answers',
        'text_sentences', 'correct_sentences'
    ]
    
    for field in json_fields:
        field_value = question_data_copy.get(field)
        if field_value and isinstance(field_value, str):
            try:
                question_data_copy[field] = json.loads(field_value)
            except json.JSONDecodeError:
                question_data_copy[field] = None
    
    try:
        response = requests.post(
            upload_url,
            json=question_data_copy,
            headers=headers
        )
        
        if response.status_code in [200, 201]:
            print(f"✅ 3번째 문항 업로드 성공!")
            return True
        else:
            print(f"❌ 업로드 실패: {response.status_code}")
            print(f"응답: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 업로드 오류: {e}")
        return False

def main():
    """메인 실행 함수"""
    print("🔧 3번째 문항 (과학 분야) 문제 해결")
    print("=" * 50)
    
    # 1. 문항 분석
    print("\n1️⃣ 문항 데이터 분석 중...")
    question_data = analyze_third_question()
    
    if not question_data:
        return
    
    # 2. 관리자 로그인
    print("\n2️⃣ 관리자 로그인 중...")
    token = get_admin_token()
    
    if not token:
        return
    
    # 3. 수정된 문항 업로드
    print("\n3️⃣ 수정된 문항 업로드 중...")
    if upload_fixed_question(question_data, token):
        print("\n✅ 3번째 문항 업로드 완료!")
    else:
        print("\n❌ 3번째 문항 업로드 실패")

if __name__ == "__main__":
    main() 