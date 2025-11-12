#!/usr/bin/env python3
"""
배포된 백엔드 API 상태 확인 스크립트 (SSL 검증 비활성화)
"""
import requests
import json
import urllib3

# SSL 경고 비활성화
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_remote_api():
    """배포된 API 상태 확인 (SSL 검증 없이)"""
    base_url = "https://expanded-critical-literacy-test.onrender.com"
    
    print("🔍 배포된 백엔드 API 상태 확인 (SSL 검증 우회)")
    print("=" * 60)
    
    # 1. Health check
    try:
        print("📡 Health check...")
        response = requests.get(f"{base_url}/api/health", timeout=15, verify=False)
        if response.status_code == 200:
            print("   ✅ 백엔드 서버 정상 작동")
            health_data = response.json()
            print(f"   📊 서버 상태: {health_data.get('status', 'unknown')}")
        else:
            print(f"   ⚠️ 백엔드 서버 상태: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 백엔드 서버 접근 불가: {e}")
        return
    
    # 2. Questions API
    try:
        print("\n📡 문항 데이터 확인...")
        response = requests.get(f"{base_url}/api/assessment/questions", timeout=20, verify=False)
        
        if response.status_code == 200:
            questions = response.json()
            print(f"   ✅ 응답 성공: {len(questions)}개 문항")
            print(f"   📊 응답 크기: {len(response.text)} bytes")
            
            if len(questions) > 0:
                print(f"   📋 문항 목록:")
                for i, q in enumerate(questions, 1):
                    title = q.get('title', 'Unknown')
                    question_type = q.get('question_type', 'unknown')
                    print(f"      {i}. {title} ({question_type})")
                    
                print(f"\n   🎉 시딩 시스템이 성공적으로 작동했습니다!")
                return True
            else:
                print("   ❌ 문항 데이터 없음 - 즉시 시딩 필요!")
                return False
                
        else:
            print(f"   ❌ 문항 API 오류: {response.status_code}")
            print(f"   📄 응답: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"   ❌ 문항 API 접근 실패: {e}")
        return False

if __name__ == "__main__":
    success = test_remote_api()
    
    if not success:
        print("\n" + "="*60)
        print("🚨 즉시 해결 필요!")
        print("📋 다음 방법 중 하나를 선택하세요:")
        print("   A. Render PostgreSQL에 직접 데이터 삽입 (가장 빠름)")
        print("   B. 자동 시딩 시스템 재배포 대기")
        print("   C. 수동 API 업로드 스크립트 실행")
        print("="*60) 