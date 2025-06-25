#!/bin/sh

# 데이터베이스가 준비될 때까지 대기
echo "Waiting for database..."
while ! nc -z db 5432; do
  sleep 1
done
echo "Database is ready!"

# 데이터베이스 초기화 실행
echo "Initializing database..."
python -c "
from app.db.base import init_db
from app.models.models import User
from sqlalchemy.orm import Session
from app.db.base import SessionLocal

def init():
    init_db()
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.is_admin == True).first()
        if not admin:
            admin = User(
                student_id='admin',
                name='관리자',
                is_admin=True
            )
            db.add(admin)
            db.commit()
    except Exception as e:
        print(f'Error creating admin user: {e}')
    finally:
        db.close()

init()
"

echo "Database initialization completed!"

# FastAPI 앱 실행
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 