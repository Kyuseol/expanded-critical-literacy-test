#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json
import time
import sys

API_BASE = "http://localhost:8000"

def test_complete_assessment_flow():
    """전체 평가 플로우를 테스트합니다."""
    print("🧪 전체 평가 플로우 테스트 시작\n")
    
    session = requests.Session()
    
    # 1. 로그인 테스트
    print("1️⃣ 로그인 테스트...")
    login_data = {
        "student_id": "123",
        "name": "테스트사용자"
    }
    
    try:
        login_response = session.post(f"{API_BASE}/api/auth/login", json=login_data)
        if login_response.status_code == 200:
            print("✅ 로그인 성공")
            print(f"   응답: {login_response.json()}")
        else:
            print(f"❌ 로그인 실패: {login_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 로그인 오류: {e}")
        return False
    
    # 2. 개별 문항 조회 테스트
    print("\n2️⃣ 개별 문항 조회 테스트...")
    try:
        questions_response = session.get(f"{API_BASE}/api/assessment/individual-questions")
        if questions_response.status_code == 200:
            questions = questions_response.json()
            print(f"✅ 문항 조회 성공: {len(questions)}개 문항")
            
            # 문항 유형별 확인
            types_count = {}
            for q in questions:
                qtype = q.get('question_type', 'unknown')
                types_count[qtype] = types_count.get(qtype, 0) + 1
            
            print("   문항 유형별 개수:")
            for qtype, count in types_count.items():
                print(f"   - {qtype}: {count}개")
        else:
            print(f"❌ 문항 조회 실패: {questions_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 문항 조회 오류: {e}")
        return False
    
    # 3. 샘플 답변 저장 테스트
    print("\n3️⃣ 샘플 답변 저장 테스트...")
    sample_answers = [
        {"question_id": 10, "answer": {"user_answer": "샘플 답변 1"}},
        {"question_id": 6, "answer": {"user_answer": "샘플 답변 2"}},
        {"question_id": 4, "answer": {"user_answer": "샘플 답변 3"}}
    ]
    
    for sample in sample_answers:
        try:
            answer_response = session.patch(
                f"{API_BASE}/api/assessment/answer/{sample['question_id']}", 
                json=sample['answer']
            )
            if answer_response.status_code == 200:
                print(f"✅ 문항 {sample['question_id']} 답변 저장 성공")
            else:
                print(f"⚠️ 문항 {sample['question_id']} 답변 저장 실패: {answer_response.status_code}")
        except Exception as e:
            print(f"❌ 답변 저장 오류 (문항 {sample['question_id']}): {e}")
    
    # 4. 평가 제출 테스트
    print("\n4️⃣ 평가 제출 테스트...")
    try:
        submit_response = session.post(f"{API_BASE}/api/assessment/submit")
        if submit_response.status_code == 200:
            print("✅ 평가 제출 성공")
            submit_data = submit_response.json()
            print(f"   응답: {submit_data}")
        else:
            print(f"❌ 평가 제출 실패: {submit_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 평가 제출 오류: {e}")
        return False
    
    # 5. 결과 조회 테스트
    print("\n5️⃣ 결과 조회 테스트...")
    try:
        results_response = session.get(f"{API_BASE}/api/assessment/results")
        if results_response.status_code == 200:
            results = results_response.json()
            print("✅ 결과 조회 성공")
            print(f"   총 문항 수: {results.get('total_questions', 0)}")
            print(f"   정답 수: {results.get('total_correct', 0)}")
            print(f"   정답률: {results.get('percentage', 0)}%")
            
            # 문항별 결과 요약
            question_results = results.get('question_results', [])
            if question_results:
                print("   문항별 결과:")
                for qr in question_results:
                    status = "⭕" if qr.get('is_correct') else "❌"
                    print(f"   {status} 문항 {qr.get('question_id')}: {qr.get('question_type')}")
        else:
            print(f"❌ 결과 조회 실패: {results_response.status_code}")
            print(f"   응답 내용: {results_response.text}")
            return False
    except Exception as e:
        print(f"❌ 결과 조회 오류: {e}")
        return False
    
    # 6. 전체 플로우 성공
    print("\n🎉 전체 평가 플로우 테스트 완료!")
    print("   ✅ 로그인 → 문항 조회 → 답변 저장 → 평가 제출 → 결과 조회")
    print("   🔗 결과 페이지 URL: http://localhost:3000/result")
    
    return True

def test_result_api_directly():
    """결과 API를 직접 테스트합니다."""
    print("\n🔍 결과 API 직접 테스트...")
    try:
        response = requests.get(f"{API_BASE}/api/assessment/results")
        if response.status_code == 200:
            data = response.json()
            print("✅ 결과 API 직접 호출 성공")
            print(f"   메시지: {data.get('message')}")
            print(f"   총 문항: {data.get('total_questions')}")
            print(f"   정답 수: {data.get('total_correct')}")
            print(f"   정답률: {data.get('percentage')}%")
            return True
        else:
            print(f"❌ 결과 API 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 결과 API 오류: {e}")
        return False

if __name__ == "__main__":
    print("🧪 리터러시 평가 시스템 완전성 테스트")
    print("=" * 50)
    
    # 결과 API 직접 테스트
    direct_test = test_result_api_directly()
    
    print("\n" + "=" * 50)
    
    # 전체 플로우 테스트
    full_test = test_complete_assessment_flow()
    
    print("\n" + "=" * 50)
    print("📊 테스트 결과 요약:")
    print(f"   결과 API 직접 테스트: {'✅ 성공' if direct_test else '❌ 실패'}")
    print(f"   전체 플로우 테스트: {'✅ 성공' if full_test else '❌ 실패'}")
    
    if direct_test and full_test:
        print("\n🎉 모든 테스트 통과! 시스템이 정상 작동합니다.")
        print("\n📱 사용자 테스트 가이드:")
        print("   1. http://localhost:3000 접속")
        print("   2. 학번: 123, 이름: 123 으로 로그인")
        print("   3. 평가 진행 후 '평가 완료' 클릭")
        print("   4. 결과 페이지에서 점수 및 상세 결과 확인")
        sys.exit(0)
    else:
        print("\n❌ 일부 테스트 실패. 시스템 점검이 필요합니다.")
        sys.exit(1) 