from pydantic_settings import BaseSettings
from typing import List
import os
# Docker 환경에서는 dotenv를 사용하지 않음
# from dotenv import load_dotenv

# Docker 환경 확인 (DOCKER_ENV 환경변수 또는 컨테이너 내부 확인)
IS_DOCKER = (
    os.getenv("DOCKER_ENV") == "true" or 
    os.path.exists("/.dockerenv") or
    os.getenv("PYTHONPATH") == "/app"  # Docker 컨테이너에서 설정된 PYTHONPATH
)

if not IS_DOCKER:
    # 로컬 개발 환경에서만 .env 파일 로드
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("🔍 .env 파일 로드됨 (로컬 개발 환경)")
    except ImportError:
        print("🔍 dotenv 모듈이 없어서 .env 파일을 로드하지 않음")
else:
    print("🐳 Docker 환경에서 실행 중 - .env 파일 무시하고 환경변수만 사용")
    print(f"🔍 Docker 감지 조건: DOCKER_ENV={os.getenv('DOCKER_ENV')}, dockerenv존재={os.path.exists('/.dockerenv')}, PYTHONPATH={os.getenv('PYTHONPATH')}")

# 디버깅: 환경변수 확인
print("🔍 환경변수 디버깅:")
print(f"   IS_DOCKER: {IS_DOCKER}")
print(f"   DATABASE_URL 환경변수: {os.getenv('DATABASE_URL', 'NOT_SET')}")
print(f"   DATABASE_USER 환경변수: {os.getenv('DATABASE_USER', 'NOT_SET')}")
print(f"   DATABASE_PASSWORD 환경변수: {os.getenv('DATABASE_PASSWORD', 'NOT_SET')}")
print(f"   DATABASE_NAME 환경변수: {os.getenv('DATABASE_NAME', 'NOT_SET')}")
print(f"   PYTHONPATH 환경변수: {os.getenv('PYTHONPATH', 'NOT_SET')}")
print(f"   DOCKER_ENV 환경변수: {os.getenv('DOCKER_ENV', 'NOT_SET')}")

class Settings(BaseSettings):
    PROJECT_NAME: str = "리터러시 평가 서비스"
    API_V1_STR: str = "/api"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Database settings - Docker 환경에서 PostgreSQL 강제 사용
    @property
    def DATABASE_URL(self) -> str:
        if IS_DOCKER:
            # Docker 환경에서는 PostgreSQL 강제 사용
            return "postgresql://user:password@db:5432/literacy_db"
        else:
            # 로컬 환경에서는 환경변수 사용
            return os.getenv("DATABASE_URL", "sqlite:///./literacy.db")
    
    DATABASE_CONNECT_ARGS: str = os.getenv("DATABASE_CONNECT_ARGS", '{"check_same_thread": false}')
    DATABASE_USER: str = os.getenv("DATABASE_USER", "user")
    DATABASE_PASSWORD: str = os.getenv("DATABASE_PASSWORD", "password")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "literacy_db")
    
    # Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    
    # CORS settings - 환경별 분리
    @property
    def CORS_ORIGINS(self) -> List[str]:
        if self.ENVIRONMENT == "production":
            # 프로덕션 환경: 실제 도메인만 허용
            return [
                "https://literacy-app.example.com",
                "https://www.literacy-app.example.com",
                "https://literacy-frontend-v2.onrender.com"  # Render 배포된 프론트엔드
            ]
        elif self.ENVIRONMENT == "staging":
            # 스테이징 환경: 스테이징 도메인 허용
            return [
                "https://staging-literacy-app.example.com",
                "https://literacy-frontend-v2.onrender.com",  # Render 배포된 프론트엔드
                "http://localhost:3000",
                "http://localhost:3001"
            ]
        else:
            # 개발 환경: 로컬 개발 포트들 허용
            return [
                "http://localhost:3000",
                "http://localhost:3001", 
                "http://localhost:3002",
                "http://127.0.0.1:3000",
                "http://127.0.0.1:3001",
                "http://127.0.0.1:3002",
                "http://frontend:3000",  # Docker 네트워크
                "https://literacy-frontend-v2.onrender.com"  # Render 배포된 프론트엔드
            ]
    
    @property
    def CORS_ALLOW_CREDENTIALS(self) -> bool:
        return self.ENVIRONMENT != "production"
    
    @property
    def CORS_ALLOW_METHODS(self) -> List[str]:
        if self.ENVIRONMENT == "production":
            return ["GET", "POST", "PUT", "DELETE"]
        else:
            return ["*"]
    
    @property
    def CORS_ALLOW_HEADERS(self) -> List[str]:
        if self.ENVIRONMENT == "production":
            return ["Content-Type", "Authorization", "Accept", "x-disable-websocket"]
        else:
            return ["*"]
    
    class Config:
        case_sensitive = True

settings = Settings()

# 디버깅: 최종 설정 확인
print("🔍 최종 설정 확인:")
print(f"   settings.DATABASE_URL: {settings.DATABASE_URL}")
print(f"   settings.DATABASE_USER: {settings.DATABASE_USER}")
print(f"   settings.ENVIRONMENT: {settings.ENVIRONMENT}") 