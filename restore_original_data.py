import json
import os
import sqlite3
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL 연결 정보
PG_HOST = "literacy-db-1"
PG_PORT = "5432"
PG_DB = "literacy_db"
PG_USER = "literacy_user"
PG_PASSWORD = "literacy_password"

# SQLite 연결 정보
SQLITE_DB = "/app/literacy.db"

def restore_from_postgresql():
    """PostgreSQL에서 원본 데이터를 가져와 SQLite를 복원합니다."""
    
    # PostgreSQL 연결
    try:
        pg_conn = psycopg2.connect(
            host=PG_HOST,
            port=PG_PORT,
            database=PG_DB,
            user=PG_USER,
            password=PG_PASSWORD
        )
        pg_cursor = pg_conn.cursor(cursor_factory=RealDictCursor)
        print("✅ PostgreSQL 연결 성공")
    except Exception as e:
        print(f"❌ PostgreSQL 연결 실패: {e}")
        return

    # SQLite 연결
    try:
        sqlite_conn = sqlite3.connect(SQLITE_DB)
        sqlite_cursor = sqlite_conn.cursor()
        print("✅ SQLite 연결 성공")
    except Exception as e:
        print(f"❌ SQLite 연결 실패: {e}")
        return

    try:
        # PostgreSQL에서 모든 문항 데이터 조회
        pg_cursor.execute("SELECT * FROM questions ORDER BY id")
        pg_questions = pg_cursor.fetchall()
        print(f"📊 PostgreSQL에서 {len(pg_questions)}개 문항 조회됨")

        # 각 문항을 SQLite에 업데이트
        for pg_q in pg_questions:
            question_id = pg_q['id']
            
            # JSON 필드들을 문자열로 변환
            def convert_to_string(value):
                if value is None:
                    return None
                if isinstance(value, (list, dict)):
                    return json.dumps(value, ensure_ascii=False)
                return value

            # 업데이트할 데이터 준비
            update_data = {
                'title': pg_q['title'],
                'stem': pg_q['stem'],
                'options': convert_to_string(pg_q['options']),
                'question_type': pg_q['question_type'],
                'correct_answer': pg_q['correct_answer'],
                'difficulty': pg_q['difficulty'],
                'tags': convert_to_string(pg_q['tags']),
                'explanation': pg_q['explanation'],
                'ai_response': pg_q['ai_response'],
                'sub_questions': convert_to_string(pg_q['sub_questions']),
                'sources': convert_to_string(pg_q['sources']),
                'drag_items': convert_to_string(pg_q['drag_items']),
                'drop_targets': convert_to_string(pg_q['drop_targets']),
                'drag_drop_mapping': convert_to_string(pg_q['drag_drop_mapping']),
                'ox_statements': convert_to_string(pg_q['ox_statements']),
                'ox_answers': convert_to_string(pg_q['ox_answers']),
                'text_block': pg_q['text_block'],
                'text_sentences': convert_to_string(pg_q['text_sentences']),
                'highlight_instruction': pg_q['highlight_instruction'],
                'correct_sentences': convert_to_string(pg_q['correct_sentences'])
            }

            # SQLite 업데이트 실행
            update_sql = """
                UPDATE questions SET 
                    title = ?, stem = ?, options = ?, question_type = ?, correct_answer = ?,
                    difficulty = ?, tags = ?, explanation = ?, ai_response = ?, sub_questions = ?,
                    sources = ?, drag_items = ?, drop_targets = ?, drag_drop_mapping = ?,
                    ox_statements = ?, ox_answers = ?, text_block = ?, text_sentences = ?,
                    highlight_instruction = ?, correct_sentences = ?
                WHERE id = ?
            """
            
            update_values = list(update_data.values()) + [question_id]
            sqlite_cursor.execute(update_sql, update_values)
            print(f"✅ 문항 ID {question_id} 복원 완료")

        sqlite_conn.commit()
        print("🎉 모든 문항 데이터가 원본으로 성공적으로 복원되었습니다!")

    except Exception as e:
        print(f"❌ 복원 중 오류 발생: {e}")
        sqlite_conn.rollback()

    finally:
        pg_cursor.close()
        pg_conn.close()
        sqlite_cursor.close()
        sqlite_conn.close()
        print("🔒 데이터베이스 연결 종료")

if __name__ == "__main__":
    restore_from_postgresql() 