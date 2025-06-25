#!/usr/bin/env python3
"""
SQLAlchemy ORM을 사용해서 관리자 계정을 생성하는 스크립트
백엔드가 실제로 사용하는 데이터베이스에 직접 연결합니다.
"""

import sys
import os
from datetime import datetime

# 앱 경로를 sys.path에 추가
sys.path.append('/app')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.models import User, Base

def create_admin_user():
    print(f"📂 현재 디렉토리: {os.getcwd()}")
    print(f"🔍 데이터베이스 URL: {settings.DATABASE_URL}")
    
    # 데이터베이스 엔진 생성
    engine = create_engine(settings.DATABASE_URL)
    
    # 세션 생성
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 기존 admin 사용자 확인
        existing_admin = db.query(User).filter(User.student_id == "admin").first()
        
        if existing_admin:
            print(f"🔍 기존 admin 사용자 발견:")
            print(f"   ID: {existing_admin.id}")
            print(f"   Student ID: {existing_admin.student_id}")
            print(f"   Name: {existing_admin.name}")
            print(f"   Is Admin: {existing_admin.is_admin}")
            
            if not existing_admin.is_admin:
                print("🔧 is_admin을 True로 업데이트 중...")
                existing_admin.is_admin = True
                existing_admin.updated_at = datetime.now()
                db.commit()
                print("✅ 관리자 권한 업데이트 완료")
            else:
                print("✅ 이미 관리자 권한을 가지고 있습니다")
                
            return existing_admin
        else:
            print("👤 새로운 admin 사용자 생성 중...")
            new_admin = User(
                student_id="admin",
                name="관리자",
                is_admin=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            db.add(new_admin)
            db.commit()
            db.refresh(new_admin)
            
            print(f"✅ 새로운 관리자 계정 생성 완료:")
            print(f"   ID: {new_admin.id}")
            print(f"   Student ID: {new_admin.student_id}")
            print(f"   Name: {new_admin.name}")
            print(f"   Is Admin: {new_admin.is_admin}")
            
            return new_admin
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    try:
        admin_user = create_admin_user()
        print("\n🎉 관리자 계정 설정이 완료되었습니다!")
        print("학번 'admin', 이름 '관리자'로 로그인하여 관리자 기능을 이용할 수 있습니다.")
    except Exception as e:
        print(f"\n💥 관리자 계정 생성 실패: {e}")
        sys.exit(1) 