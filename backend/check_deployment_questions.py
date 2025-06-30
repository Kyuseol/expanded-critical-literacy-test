#!/usr/bin/env python3
"""
배포 환경의 문항 데이터를 확인하는 스크립트
"""
import requests

def check_deployment_questions():
    """배포 환경의 문항 데이터를 확인합니다."""
    try:
        # 배포 환경 API 호출
        response = requests.get('https://expanded-critical-literacy-test.onrender.com/api/assessment/questions')
        
        print(f"📡 배포 환경 API 응답 상태: {response.status_code}")
        
        if response.status_code == 200:
            questions = response.json()
            print(f"📊 배포 환경 문항 수: {len(questions)}")
            
            if questions:
                print("\n📋 배포된 문항 목록:")
                for i, q in enumerate(questions, 1):
                    title = q.get('title', '제목없음')
                    q_type = q.get('question_type', '타입없음')
                    print(f"  {i}. {title} ({q_type})")
            else:
                print("❌ 배포 환경에 문항이 없습니다.")
        else:
            print(f"❌ API 호출 실패: {response.status_code}")
            print(f"응답: {response.text}")
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")

if __name__ == "__main__":
    print("🔍 배포 환경 문항 데이터 확인")
    print("=" * 40)
    check_deployment_questions() 