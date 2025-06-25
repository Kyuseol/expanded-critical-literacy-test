"""
관리자 계정 생성 스크립트
사용 방법: python create_admin.py
"""
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Add the project directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import models
try:
    from app.models.models import Base, User
except ImportError as e:
    print(f"Import error: {e}")
    print(f"Current path: {sys.path}")
    sys.exit(1)

# Load environment variables and setup database connection
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./literacy.db")
print(f"Using database: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # Create admin user
    admin_user = User(
        student_id="admin",
        name="관리자",
        is_admin=True
    )
    
    # Check if admin already exists
    existing_admin = db.query(User).filter(User.student_id == "admin").first()
    if existing_admin:
        print(f"Admin user already exists with ID: {existing_admin.id}")
    else:
        db.add(admin_user)
        db.commit()
        print(f"Created admin user with ID: {admin_user.id}")
    
    # Print all users
    users = db.query(User).all()
    print(f"\nAll users ({len(users)}):")
    for user in users:
        print(f"ID: {user.id}, Student ID: {user.student_id}, Name: {user.name}, Is Admin: {user.is_admin}")
    
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

print("완료. 이제 학번 'admin', 이름 '관리자'로 로그인하여 관리자 기능을 이용할 수 있습니다.") 