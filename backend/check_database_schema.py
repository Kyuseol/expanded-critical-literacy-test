#!/usr/bin/env python3
"""
데이터베이스 스키마 상태 확인
"""
import psycopg2

def check_schema():
    url = 'postgresql://literacy_user:ZXSJiIHXFWhwKZ81CcCrlnmyognDKMnk@dpg-d1h7uc7fte5s739eg7v0-a.singapore-postgres.render.com/literacy_db_0b84'
    
    print('🔍 데이터베이스 스키마 확인')
    print('=' * 40)
    
    try:
        conn = psycopg2.connect(url)
        cursor = conn.cursor()
        
        # 모든 테이블 확인
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f'📊 테이블 목록 ({len(tables)}개):')
            for table in tables:
                print(f'   - {table[0]}')
                
                # 각 테이블의 레코드 수 확인
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table[0]};")
                    count = cursor.fetchone()[0]
                    print(f'     → {count}개 레코드')
                except Exception as e:
                    print(f'     → 오류: {str(e)[:50]}...')
                    
        else:
            print('❌ 테이블이 전혀 없습니다!')
            print('   → 스키마 생성 필요')
            
        conn.close()
        return len(tables) > 0
        
    except Exception as e:
        print(f'❌ 연결 오류: {e}')
        return False

if __name__ == "__main__":
    has_tables = check_schema()
    
    if not has_tables:
        print('\n' + '='*50)
        print('🚨 근본 문제: 데이터베이스 스키마(테이블) 없음')
        print('📋 해결 방법:')
        print('   1. Alembic 마이그레이션 실행')
        print('   2. 또는 CREATE TABLE 직접 실행')
        print('='*50) 