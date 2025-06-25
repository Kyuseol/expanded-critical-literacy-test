import pytest
from fastapi.testclient import TestClient

class TestAuthRoutes:
    """인증 관련 API 테스트"""
    
    def test_login_success(self, client, test_user):
        """로그인 성공 테스트"""
        # Given
        login_data = {
            "username": test_user.student_id,
            "password": test_user.name
        }
        
        # When
        response = client.post("/api/login", data=login_data)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["student_id"] == test_user.student_id
        assert data["name"] == test_user.name
        assert data["is_admin"] == test_user.is_admin
    
    def test_admin_login_success(self, client, admin_user):
        """관리자 로그인 성공 테스트"""
        # Given
        login_data = {
            "username": admin_user.student_id,
            "password": admin_user.name
        }
        
        # When
        response = client.post("/api/login", data=login_data)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["is_admin"] is True
    
    def test_login_invalid_credentials(self, client):
        """잘못된 인증 정보로 로그인 실패 테스트"""
        # Given
        login_data = {
            "username": "nonexistent",
            "password": "wrongpassword"
        }
        
        # When
        response = client.post("/api/login", data=login_data)
        
        # Then
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    def test_login_missing_username(self, client):
        """사용자명 누락 로그인 테스트"""
        # Given
        login_data = {
            "password": "somepassword"
        }
        
        # When
        response = client.post("/api/login", data=login_data)
        
        # Then
        assert response.status_code == 422  # Validation error
    
    def test_login_missing_password(self, client):
        """비밀번호 누락 로그인 테스트"""
        # Given
        login_data = {
            "username": "someuser"
        }
        
        # When
        response = client.post("/api/login", data=login_data)
        
        # Then
        assert response.status_code == 422  # Validation error
    
    def test_create_user_on_first_login(self, client):
        """첫 로그인 시 사용자 생성 테스트"""
        # Given
        new_user_data = {
            "username": "newuser123",
            "password": "새로운사용자"
        }
        
        # When
        response = client.post("/api/login", data=new_user_data)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert data["student_id"] == "newuser123"
        assert data["name"] == "새로운사용자"
        assert data["is_admin"] is False
    
    def test_cors_debug_endpoint(self, client):
        """CORS 디버그 엔드포인트 테스트"""
        # When
        response = client.get("/debug-cors")
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "cors_config" in data
        assert "allow_origins" in data["cors_config"]
    
    def test_health_check_endpoint(self, client):
        """Health check 엔드포인트 테스트"""
        # When
        response = client.get("/api/health")
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"
        assert "server_time" in data
    
    def test_ping_endpoint(self, client):
        """Ping 엔드포인트 테스트"""
        # When
        response = client.get("/ping")
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert data["ping"] == "pong"
        assert "time" in data
    
    def test_root_endpoint(self, client):
        """루트 엔드포인트 테스트"""
        # When
        response = client.get("/")
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "리터러시 평가 서비스" in data["message"] 