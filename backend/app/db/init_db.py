from app.db.base import init_db
from app.models.models import User
from sqlalchemy.orm import Session
from app.db.base import SessionLocal

def init():
    init_db()
    
    # 초기 관리자 계정 생성
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.is_admin == True).first()
        if not admin:
            admin = User(
                student_id="admin",
                name="관리자",
                is_admin=True
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    init() 