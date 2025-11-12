#!/usr/bin/env python3
"""
데이터베이스 스키마 생성 스크립트
"""
import psycopg2

def create_schema():
    """데이터베이스 스키마 생성"""
    url = 'postgresql://literacy_user:ZXSJiIHXFWhwKZ81CcCrlnmyognDKMnk@dpg-d1h7uc7fte5s739eg7v0-a.singapore-postgres.render.com/literacy_db_0b84'
    
    print('🏗️ 데이터베이스 스키마 생성')
    print('=' * 50)
    
    # CREATE TABLE SQL 문들
    create_tables_sql = """
    -- Users 테이블
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        student_id VARCHAR(20) UNIQUE NOT NULL,
        name VARCHAR(100) NOT NULL,
        is_admin BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    -- Questions 테이블
    CREATE TABLE IF NOT EXISTS questions (
        id SERIAL PRIMARY KEY,
        title VARCHAR(200),
        stem TEXT,
        options TEXT,
        question_type VARCHAR(50),
        correct_answer TEXT,
        difficulty FLOAT,
        tags TEXT,
        explanation TEXT,
        material TEXT,
        ai_response TEXT,
        sub_questions TEXT,
        sources TEXT,
        drag_items TEXT,
        drop_targets TEXT,
        drag_drop_mapping TEXT,
        ox_statements TEXT,
        ox_answers TEXT,
        text_block TEXT,
        text_sentences TEXT,
        highlight_instruction TEXT,
        correct_sentences TEXT,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    -- Assessments 테이블
    CREATE TABLE IF NOT EXISTS assessments (
        id SERIAL PRIMARY KEY,
        user_id INTEGER REFERENCES users(id),
        start_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        end_time TIMESTAMP WITH TIME ZONE,
        total_score FLOAT,
        is_completed BOOLEAN DEFAULT FALSE
    );

    -- Answers 테이블
    CREATE TABLE IF NOT EXISTS answers (
        id SERIAL PRIMARY KEY,
        assessment_id INTEGER REFERENCES assessments(id),
        question_id INTEGER REFERENCES questions(id),
        user_answer TEXT,
        is_correct BOOLEAN,
        score FLOAT,
        submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    -- 인덱스 생성
    CREATE INDEX IF NOT EXISTS idx_users_student_id ON users(student_id);
    CREATE INDEX IF NOT EXISTS idx_questions_id ON questions(id);
    CREATE INDEX IF NOT EXISTS idx_assessments_user_id ON assessments(user_id);
    CREATE INDEX IF NOT EXISTS idx_answers_assessment_id ON answers(assessment_id);
    CREATE INDEX IF NOT EXISTS idx_answers_question_id ON answers(question_id);
    """
    
    try:
        print("📡 데이터베이스 연결 중...")
        conn = psycopg2.connect(url)
        cursor = conn.cursor()
        
        print("✅ 연결 성공!")
        
        print("🔨 테이블 생성 중...")
        cursor.execute(create_tables_sql)
        
        # 커밋
        conn.commit()
        
        print("✅ 스키마 생성 완료!")
        
        # 생성된 테이블 확인
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        
        print(f"\n📊 생성된 테이블 ({len(tables)}개):")
        for table in tables:
            print(f"   ✅ {table[0]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False

if __name__ == "__main__":
    success = create_schema()
    
    if success:
        print("\n" + "="*50)
        print("🎉 스키마 생성 성공!")
        print("📋 다음 단계: 문항 데이터 삽입")
        print("="*50)
    else:
        print("\n" + "="*50)
        print("❌ 스키마 생성 실패")
        print("="*50) 