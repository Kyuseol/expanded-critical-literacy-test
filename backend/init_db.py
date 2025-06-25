from app.models.models import Base
from app.db.base import engine
from app.api.deps import get_db
from app.models.models import User
from sqlalchemy.orm import Session

def init_db():
    # 모든 테이블 생성
    print("데이터베이스 테이블 초기화 중...")
    Base.metadata.create_all(bind=engine)
    
    # 관리자 계정이 없는 경우 생성
    db = next(get_db())
    admin = db.query(User).filter(User.is_admin == True).first()
    
    if not admin:
        print("관리자 계정 생성 중...")
        admin = User(
            student_id="admin",
            name="관리자",
            is_admin=True
        )
        db.add(admin)
        db.commit()
        print(f"관리자 계정이 생성되었습니다. ID: {admin.id}")
    else:
        print(f"기존 관리자 계정이 있습니다. ID: {admin.id}")
    
    print("데이터베이스 초기화 완료!")

if __name__ == "__main__":
    init_db() 