#!/usr/bin/env python3
"""
배포된 백엔드 API 상태 확인 스크립트
"""
import requests
import json

def test_remote_api():
    """배포된 API 상태 확인"""
    base_url = "https://expanded-critical-literacy-test.onrender.com"
    
    print("🔍 배포된 백엔드 API 상태 확인")
    print("=" * 60)
    
    # 1. Health check
    try:
        print("📡 Health check...")
        response = requests.get(f"{base_url}/api/health", timeout=10)
        if response.status_code == 200:
            print("   ✅ 백엔드 서버 정상 작동")
        else:
            print(f"   ⚠️ 백엔드 서버 상태: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 백엔드 서버 접근 불가: {e}")
        return
    
    # 2. Questions API
    try:
        print("\n📡 문항 데이터 확인...")
        response = requests.get(f"{base_url}/api/assessment/questions", timeout=15)
        
        if response.status_code == 200:
            questions = response.json()
            print(f"   ✅ 응답 성공: {len(questions)}개 문항")
            print(f"   📊 응답 크기: {len(response.text)} bytes")
            
            if len(questions) > 0:
                print(f"   📋 문항 목록:")
                for i, q in enumerate(questions, 1):
                    title = q.get('title', 'Unknown')
                    print(f"      {i}. {title}")
            else:
                print("   ❌ 문항 데이터 없음 - 시딩 필요!")
                
        else:
            print(f"   ❌ 문항 API 오류: {response.status_code}")
            print(f"   📄 응답: {response.text[:200]}...")
            
    except Exception as e:
        print(f"   ❌ 문항 API 접근 실패: {e}")
    
    # 3. Individual Questions API  
    try:
        print("\n📡 개별 문항 데이터 확인...")
        response = requests.get(f"{base_url}/api/assessment/individual-questions", timeout=15)
        
        if response.status_code == 200:
            individual_questions = response.json()
            print(f"   ✅ 개별 문항: {len(individual_questions)}개")
            
            if len(individual_questions) > 0:
                print("   📋 개별 문항 ID 목록:")
                for q in individual_questions[:5]:  # 처음 5개만
                    question_id = q.get('id', 'Unknown')
                    title = q.get('title', 'Unknown')
                    print(f"      - ID: {question_id}, 제목: {title}")
                if len(individual_questions) > 5:
                    print(f"      ... 및 {len(individual_questions) - 5}개 더")
            else:
                print("   ❌ 개별 문항 데이터 없음!")
                
        else:
            print(f"   ❌ 개별 문항 API 오류: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ 개별 문항 API 접근 실패: {e}")

if __name__ == "__main__":
    test_remote_api() 