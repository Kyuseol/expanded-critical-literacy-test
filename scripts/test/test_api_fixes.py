#!/usr/bin/env python3
"""
API 수정사항 테스트 스크립트

이 스크립트는 다음 문제들이 해결되었는지 확인합니다:
1. 서술형 문항 입력 문제
2. 평가 제출 CORS 오류

실행 방법:
python test_api_fixes.py
"""

import requests
import json
import time
import sys
from datetime import datetime

# API 기본 URL
BASE_URL = "http://localhost:8000"

def test_submission_api():
    """평가 제출 API 테스트"""
    print("\n=== 🚀 평가 제출 API 테스트 ===")
    
    try:
        # 1. OPTIONS 요청 테스트 (CORS Preflight)
        print("1. CORS Preflight 테스트...")
        options_response = requests.options(f"{BASE_URL}/api/assessment/submit")
        print(f"   OPTIONS 응답 코드: {options_response.status_code}")
        print(f"   CORS 헤더: {dict(options_response.headers)}")
        
        # 2. POST 요청 테스트
        print("\n2. 평가 제출 테스트...")
        headers = {
            'Content-Type': 'application/json',
            'Origin': 'http://localhost:3000'
        }
        
        response = requests.post(f"{BASE_URL}/api/assessment/submit", headers=headers)
        print(f"   응답 코드: {response.status_code}")
        print(f"   응답 헤더: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ 평가 제출 성공!")
            print(f"   총점: {result.get('total_score', 'N/A')}")
            print(f"   최대점수: {result.get('max_score', 'N/A')}")
            return True
        else:
            print(f"   ❌ 평가 제출 실패: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ 평가 제출 테스트 중 오류: {e}")
        return False

def test_answer_saving():
    """답변 저장 테스트"""
    print("\n=== 💾 답변 저장 테스트 ===")
    
    try:
        # 서술형 답변 저장 테스트
        test_answers = [
            {
                "question_id": 12,
                "answer": "이것은 서술형 답변 테스트입니다.",
                "answer_type": "essay"
            },
            {
                "question_id": 10,
                "answer": '{"highlight_indices": [1, 3], "answer_type": "sentence_highlight"}',
                "answer_type": "sentence_highlight"
            }
        ]
        
        success_count = 0
        
        for i, test_data in enumerate(test_answers, 1):
            print(f"{i}. 문항 {test_data['question_id']} 답변 저장...")
            
            headers = {
                'Content-Type': 'application/json',
                'Origin': 'http://localhost:3000'
            }
            
            payload = {
                "user_answer": test_data["answer"]
            }
            
            response = requests.patch(
                f"{BASE_URL}/api/assessment/answer/{test_data['question_id']}", 
                headers=headers,
                data=json.dumps(payload)
            )
            
            if response.status_code == 200:
                print(f"   ✅ 답변 저장 성공")
                success_count += 1
            else:
                print(f"   ❌ 답변 저장 실패: {response.text}")
        
        return success_count == len(test_answers)
        
    except Exception as e:
        print(f"   ❌ 답변 저장 테스트 중 오류: {e}")
        return False

def test_questions_api():
    """문항 로드 테스트"""
    print("\n=== 📖 문항 로드 테스트 ===")
    
    try:
        # 개별 문항 API 테스트
        response = requests.get(f"{BASE_URL}/api/assessment/individual-questions")
        
        if response.status_code == 200:
            questions = response.json()
            print(f"   ✅ 개별 문항 로드 성공: {len(questions)}개 문항")
            
            # 서술형 문항 확인
            essay_questions = [q for q in questions if q.get('question_type') == 'essay']
            print(f"   📝 서술형 문항: {len(essay_questions)}개")
            
            return True
        else:
            print(f"   ❌ 문항 로드 실패: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ 문항 로드 테스트 중 오류: {e}")
        return False

def main():
    """메인 테스트 실행"""
    print("🔧 리터러시 평가 시스템 - API 수정사항 검증 테스트")
    print("=" * 60)
    print(f"테스트 시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 백엔드 헬스체크
    print("\n🏥 백엔드 헬스체크...")
    try:
        health_response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if health_response.status_code == 200:
            print("   ✅ 백엔드 서버 정상")
        else:
            print("   ❌ 백엔드 서버 응답 이상")
            return
    except Exception as e:
        print(f"   ❌ 백엔드 서버 연결 실패: {e}")
        return
    
    # 테스트 실행
    test_results = {
        "문항_로드": test_questions_api(),
        "답변_저장": test_answer_saving(), 
        "평가_제출": test_submission_api()
    }
    
    # 결과 요약
    print("\n" + "=" * 60)
    print("📊 테스트 결과 요약")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 전체 결과: {passed}/{total} 테스트 통과 ({(passed/total)*100:.1f}%)")
    
    if passed == total:
        print("🎉 모든 테스트가 성공했습니다!")
        print("✅ 서술형 문항 입력 문제 해결됨")
        print("✅ 평가 제출 CORS 오류 해결됨")
    else:
        print("⚠️ 일부 테스트에서 문제가 발생했습니다.")
        print("🔍 로그를 확인하여 추가 디버깅이 필요합니다.")
    
    # 테스트 결과를 파일로 저장
    results_data = {
        "timestamp": datetime.now().isoformat(),
        "tests": test_results,
        "summary": {
            "passed": passed,
            "total": total,
            "success_rate": f"{(passed/total)*100:.1f}%"
        }
    }
    
    with open("test_results.json", "w", encoding="utf-8") as f:
        json.dump(results_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n📄 상세 결과가 test_results.json에 저장되었습니다.")

if __name__ == "__main__":
    main() 