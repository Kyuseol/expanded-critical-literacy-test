#!/usr/bin/env python3
"""
응급 상황용: 백엔드가 오프라인일 때 로컬 문항 데이터를 배포 환경에 직접 업로드
"""
import json
import requests
import time
import sys
from typing import Dict, List

class EmergencyDataUpload:
    def __init__(self):
        self.backend_url = "https://expanded-critical-literacy-test.onrender.com"
        self.admin_credentials = {"username": "admin", "password": "admin123"}
        self.token = None
        
    def wake_up_backend(self):
        """백엔드 서비스를 깨우기 위한 지속적인 요청"""
        print("🔄 백엔드 서비스 깨우는 중...")
        
        for attempt in range(10):  # 10번 시도
            try:
                print(f"   시도 {attempt + 1}/10: 백엔드 상태 확인...")
                response = requests.get(
                    f"{self.backend_url}/api/health", 
                    timeout=60  # 60초 타임아웃
                )
                if response.status_code == 200:
                    print("✅ 백엔드 서비스가 깨어났습니다!")
                    return True
                    
            except requests.exceptions.RequestException as e:
                print(f"   ❌ 시도 {attempt + 1} 실패: {str(e)[:100]}...")
                if attempt < 9:  # 마지막 시도가 아니면
                    print(f"   ⏳ 30초 대기 후 재시도...")
                    time.sleep(30)
                    
        print("❌ 백엔드 서비스를 깨울 수 없습니다. 수동으로 Render 대시보드에서 재시작하세요.")
        return False
    
    def admin_login(self):
        """관리자 로그인"""
        try:
            login_data = {
                "username": self.admin_credentials["username"],
                "password": self.admin_credentials["password"]
            }
            
            response = requests.post(
                f"{self.backend_url}/api/login",
                data=login_data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("access_token")
                print("✅ 관리자 로그인 성공")
                return True
            else:
                print(f"❌ 로그인 실패: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 로그인 오류: {e}")
            return False
    
    def check_existing_questions(self):
        """기존 문항 데이터 확인"""
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = requests.get(
                f"{self.backend_url}/api/assessment/questions",
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                questions = response.json()
                print(f"📊 기존 문항 수: {len(questions)}개")
                return questions
            else:
                print(f"❌ 문항 조회 실패: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"❌ 문항 조회 오류: {e}")
            return []
    
    def upload_local_questions(self):
        """로컬 문항 데이터 업로드"""
        try:
            # 로컬 JSON 파일에서 데이터 로드
            with open("local_api_questions_data.json", "r", encoding="utf-8") as f:
                questions_data = json.load(f)
            
            print(f"📁 로컬에서 {len(questions_data)}개 문항 세트 로드")
            
            headers = {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json"
            }
            
            success_count = 0
            for i, question in enumerate(questions_data, 1):
                try:
                    print(f"📤 문항 {i}/{len(questions_data)} 업로드 중: {question.get('title', 'Unknown')}")
                    
                    # 기존 ID 제거 (새로 생성되도록)
                    if 'id' in question:
                        del question['id']
                    
                    response = requests.post(
                        f"{self.backend_url}/api/admin/questions",
                        json=question,
                        headers=headers,
                        timeout=30
                    )
                    
                    if response.status_code == 201:
                        print(f"   ✅ 성공: {question.get('title')}")
                        success_count += 1
                    else:
                        print(f"   ❌ 실패: {response.status_code} - {response.text[:200]}")
                        
                except Exception as e:
                    print(f"   ❌ 업로드 오류: {e}")
                
                # 요청 간 간격
                time.sleep(1)
            
            print(f"🎉 업로드 완료: {success_count}/{len(questions_data)}개 성공")
            return success_count > 0
            
        except FileNotFoundError:
            print("❌ 로컬 문항 데이터 파일을 찾을 수 없습니다: local_api_questions_data.json")
            return False
        except Exception as e:
            print(f"❌ 업로드 오류: {e}")
            return False
    
    def run_emergency_upload(self):
        """응급 업로드 실행"""
        print("🚨 응급 문항 데이터 업로드 시작")
        print("=" * 60)
        
        # 1. 백엔드 깨우기
        if not self.wake_up_backend():
            return False
        
        # 2. 관리자 로그인
        if not self.admin_login():
            return False
        
        # 3. 기존 데이터 확인
        existing_questions = self.check_existing_questions()
        
        if len(existing_questions) >= 3:
            print(f"ℹ️ 이미 {len(existing_questions)}개 문항이 있습니다. 추가 업로드를 생략합니다.")
            return True
        
        # 4. 로컬 데이터 업로드
        return self.upload_local_questions()

def main():
    uploader = EmergencyDataUpload()
    
    try:
        success = uploader.run_emergency_upload()
        if success:
            print("\n🎉 응급 업로드 완료! 웹사이트를 새로고침해보세요.")
            print(f"🌐 프론트엔드: https://literacy-frontend-v2.onrender.com")
            print(f"🔧 백엔드: https://expanded-critical-literacy-test.onrender.com")
        else:
            print("\n❌ 응급 업로드 실패. 수동으로 Render 대시보드에서 서비스를 확인하세요.")
            
    except KeyboardInterrupt:
        print("\n⏹️ 사용자가 중단했습니다.")
    except Exception as e:
        print(f"\n💥 예상치 못한 오류: {e}")

if __name__ == "__main__":
    main() 