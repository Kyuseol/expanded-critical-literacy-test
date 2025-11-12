#!/usr/bin/env python3
"""
배포된 백엔드가 실제 사용하는 데이터베이스 찾기
"""
import requests
import psycopg2
import json

def find_actual_database():
    """실제 사용 중인 데이터베이스 찾기"""
    
    print('🔍 실제 사용 중인 데이터베이스 찾기')
    print('=' * 50)
    
    # 가능한 DATABASE_URL들
    possible_urls = [
        # 현재 우리가 사용한 URL
        'postgresql://literacy_user:ZXSJiIHXFWhwKZ81CcCrlnmyognDKMnk@dpg-d1h7uc7fte5s739eg7v0-a.singapore-postgres.render.com/literacy_db_0b84',
        
        # 다른 가능한 URL 패턴들
        'postgresql://literacy_user:ZXSJiIHXFWhwKZ81CcCrlnmyognDKMnk@dpg-d1h7uc7fte5s739eg7v0-a.singapore-postgres.render.com/literacy_postgres_db',
        'postgresql://literacy_postgres_db_user:ZXSJiIHXFWhwKZ81CcCrlnmyognDKMnk@dpg-d1h7uc7fte5s739eg7v0-a.singapore-postgres.render.com/literacy_postgres_db',
    ]
    
    print("📡 여러 데이터베이스 URL 테스트 중...")
    
    for i, url in enumerate(possible_urls, 1):
        try:
            print(f"\n🔗 URL {i} 테스트:")
            print(f"   {url[:50]}...")
            
            conn = psycopg2.connect(url)
            cursor = conn.cursor()
            
            # 사용자 테이블 확인
            cursor.execute("SELECT COUNT(*) FROM users;")
            user_count = cursor.fetchone()[0]
            
            # 문항 테이블 확인 
            cursor.execute("SELECT COUNT(*) FROM questions;")
            question_count = cursor.fetchone()[0]
            
            print(f"   ✅ 연결 성공!")
            print(f"   📊 사용자: {user_count}개")
            print(f"   📊 문항: {question_count}개")
            
            # 백엔드 API 응답과 비교
            try:
                response = requests.get("https://expanded-critical-literacy-test.onrender.com/api/assessment/questions", 
                                      timeout=10, verify=False)
                if response.status_code == 200:
                    api_questions = response.json()
                    api_count = len(api_questions)
                    print(f"   🌐 API 응답: {api_count}개 문항")
                    
                    if api_count == question_count:
                        print(f"   🎉 매치! 이 데이터베이스가 실제 사용 중입니다!")
                        
                        # 이 데이터베이스에 데이터가 없다면 삽입
                        if question_count == 0:
                            print(f"   🌱 이 데이터베이스에 문항 데이터 삽입 필요!")
                            return url
                        else:
                            print(f"   ✅ 이미 문항 데이터가 있습니다.")
                            return None
                    else:
                        print(f"   ❌ API 응답과 불일치 ({api_count} vs {question_count})")
                else:
                    print(f"   ⚠️ API 응답 오류: {response.status_code}")
            except Exception as e:
                print(f"   ⚠️ API 테스트 실패: {str(e)[:50]}...")
            
            conn.close()
            
        except Exception as e:
            print(f"   ❌ 연결 실패: {str(e)[:50]}...")
    
    return None

if __name__ == "__main__":
    target_url = find_actual_database()
    
    if target_url:
        print(f"\n" + "="*60)
        print(f"🎯 실제 사용 데이터베이스 발견!")
        print(f"📋 이 URL에 데이터를 삽입하세요:")
        print(f"   {target_url}")
        print(f"="*60)
    else:
        print(f"\n" + "="*60)
        print(f"❓ 실제 사용 데이터베이스를 찾지 못했습니다.")
        print(f"💡 Render 대시보드에서 환경변수를 확인해주세요.")
        print(f"="*60) 