import pytest
import asyncio
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.db.base import Base
from app.api.deps import get_db
from app.models.models import User, Question

# 테스트용 인메모리 SQLite 데이터베이스
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def event_loop():
    """이벤트 루프 설정"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def db_session():
    """데이터베이스 세션 픽스처"""
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(db_session):
    """테스트 클라이언트 픽스처"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()

@pytest.fixture
def test_user(db_session):
    """테스트 사용자 픽스처"""
    user = User(
        student_id="test123",
        name="테스트 사용자",
        is_admin=False
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def admin_user(db_session):
    """관리자 사용자 픽스처"""
    admin = User(
        student_id="admin",
        name="관리자",
        is_admin=True
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin

@pytest.fixture
def sample_question(db_session):
    """샘플 문항 픽스처"""
    question = Question(
        title="테스트 문항",
        stem="이것은 테스트 문항입니다.",
        question_type="mcq",
        options=["선택지 1", "선택지 2", "선택지 3", "선택지 4"],
        correct_answer="선택지 2",
        difficulty=0.5,
        tags=["테스트"],
        explanation="이것은 테스트 설명입니다."
    )
    db_session.add(question)
    db_session.commit()
    db_session.refresh(question)
    return question

@pytest.fixture
def auth_headers(client, test_user):
    """인증 헤더 픽스처"""
    # 로그인 요청
    response = client.post(
        "/api/login",
        data={"username": test_user.student_id, "password": test_user.name}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_headers(client, admin_user):
    """관리자 인증 헤더 픽스처"""
    # 관리자 로그인 요청
    response = client.post(
        "/api/login",
        data={"username": admin_user.student_id, "password": admin_user.name}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"} 