#!/usr/bin/env python3
"""
로컬 백엔드 API에서 실제 문항 데이터를 가져와서 분석하는 스크립트
"""
import requests
import json
from typing import Dict, List

def check_local_api():
    """로컬 백엔드 API에서 문항 데이터를 확인합니다."""
    try:
        print("🔍 로컬 백엔드 API 데이터 확인")
        print("=" * 60)
        
        # 1. questions API 확인
        print("📡 /api/assessment/questions 호출 중...")
        response = requests.get('http://localhost:8000/api/assessment/questions')
        
        if response.status_code == 200:
            questions_data = response.json()
            print(f"✅ 응답 성공: {len(questions_data)}개 문항")
            print(f"📊 응답 크기: {len(response.text)} bytes")
            
            analyze_questions_data(questions_data, "문항 세트 API")
            
        else:
            print(f"❌ API 호출 실패: {response.status_code}")
            return None
            
        print("\n" + "=" * 60)
        
        # 2. individual-questions API 확인
        print("📡 /api/assessment/individual-questions 호출 중...")
        try:
            response = requests.get('http://localhost:8000/api/assessment/individual-questions')
            
            if response.status_code == 200:
                individual_data = response.json()
                print(f"✅ 응답 성공: {len(individual_data)}개 개별 문항")
                print(f"📊 응답 크기: {len(response.text)} bytes")
                
                analyze_questions_data(individual_data, "개별 문항 API")
                
            else:
                print(f"❌ Individual API 호출 실패: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Individual API 오류: {e}")
            
        return questions_data
        
    except Exception as e:
        print(f"❌ API 확인 오류: {e}")
        return None

def analyze_questions_data(questions_data: List[Dict], api_name: str):
    """문항 데이터를 상세히 분석합니다."""
    print(f"\n📋 {api_name} 데이터 분석:")
    print("-" * 40)
    
    total_individual_questions = 0
    
    for i, question in enumerate(questions_data, 1):
        print(f"\n📄 문항 {i}: {question.get('title', 'N/A')}")
        print(f"   ID: {question.get('id', 'N/A')}")
        print(f"   타입: {question.get('question_type', 'N/A')}")
        
        # 하위 문항 분석
        sub_questions = question.get('sub_questions')
        if sub_questions:
            if isinstance(sub_questions, list) and len(sub_questions) > 0:
                print(f"   하위 문항 수: {len(sub_questions)}")
                total_individual_questions += len(sub_questions)
                
                for j, sub_q in enumerate(sub_questions[:2], 1):  # 처음 2개만 미리보기
                    if isinstance(sub_q, dict):
                        stem_preview = sub_q.get('stem', 'N/A')[:50] + '...' if len(sub_q.get('stem', '')) > 50 else sub_q.get('stem', 'N/A')
                        print(f"     {j}. {stem_preview}")
                        print(f"        타입: {sub_q.get('question_type', 'N/A')}")
                
                if len(sub_questions) > 2:
                    print(f"     ... (총 {len(sub_questions)}개 하위 문항)")
            else:
                print(f"   하위 문항: 없음")
                total_individual_questions += 1
        else:
            print(f"   하위 문항: 없음")
            total_individual_questions += 1
            
        # 출처 정보 분석
        sources = question.get('sources')
        if sources:
            if isinstance(sources, list) and len(sources) > 0:
                print(f"   출처 수: {len(sources)}")
                for k, source in enumerate(sources, 1):
                    if isinstance(source, dict):
                        title = source.get('title', 'N/A')
                        content_preview = source.get('content', '')[:30] + '...' if len(source.get('content', '')) > 30 else source.get('content', 'N/A')
                        print(f"     출처 {k}: {title} - {content_preview}")
            else:
                print(f"   출처: 없음")
        else:
            print(f"   출처: 없음")
            
        # AI 응답 확인
        ai_response = question.get('ai_response')
        if ai_response:
            ai_preview = ai_response[:100] + '...' if len(ai_response) > 100 else ai_response
            print(f"   AI 응답: {ai_preview}")
        else:
            print(f"   AI 응답: 없음")
    
    print(f"\n🎯 {api_name} 총 개별 문항 수: {total_individual_questions}")

def save_api_data_to_file():
    """API 데이터를 파일로 저장합니다."""
    try:
        # questions API 데이터 저장
        response = requests.get('http://localhost:8000/api/assessment/questions')
        if response.status_code == 200:
            with open('local_api_questions_data.json', 'w', encoding='utf-8') as f:
                json.dump(response.json(), f, ensure_ascii=False, indent=2)
            print(f"✅ 문항 세트 API 데이터를 'local_api_questions_data.json'에 저장했습니다.")
        
        # individual-questions API 데이터 저장
        try:
            response = requests.get('http://localhost:8000/api/assessment/individual-questions')
            if response.status_code == 200:
                with open('local_api_individual_data.json', 'w', encoding='utf-8') as f:
                    json.dump(response.json(), f, ensure_ascii=False, indent=2)
                print(f"✅ 개별 문항 API 데이터를 'local_api_individual_data.json'에 저장했습니다.")
        except Exception as e:
            print(f"⚠️ Individual API 저장 실패: {e}")
            
    except Exception as e:
        print(f"❌ 파일 저장 오류: {e}")

def main():
    """메인 실행 함수"""
    print("🚀 로컬 백엔드 API 실제 데이터 확인")
    print()
    
    # 1. API 데이터 확인
    questions_data = check_local_api()
    
    if questions_data:
        # 2. 파일로 저장
        print("\n📤 API 데이터 파일 저장 중...")
        save_api_data_to_file()
        
        print(f"\n✅ 분석 완료!")

if __name__ == "__main__":
    main() 