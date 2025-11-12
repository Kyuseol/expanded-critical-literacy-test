-- 온라인 리터러시 평가 시스템 데이터베이스 초기화 스크립트

-- 확장 기능 활성화
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 기본 설정
SET timezone = 'Asia/Seoul';

-- 관리자 사용자 생성 (예시 - 실제 배포시 수정 필요)
INSERT INTO users (username, hashed_password, is_admin, created_at) 
VALUES ('admin', '$2b$12$example_hashed_password', TRUE, NOW())
ON CONFLICT (username) DO NOTHING;

-- 인덱스 생성 (성능 최적화)
CREATE INDEX IF NOT EXISTS idx_questions_question_type ON questions(question_type);
CREATE INDEX IF NOT EXISTS idx_questions_created_at ON questions(created_at);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_user_responses_user_id ON user_responses(user_id);
CREATE INDEX IF NOT EXISTS idx_user_responses_question_id ON user_responses(question_id);

-- 기본 데이터 삽입 (선택사항)
-- 실제 문항 데이터는 별도 마이그레이션 스크립트 사용

COMMIT; 