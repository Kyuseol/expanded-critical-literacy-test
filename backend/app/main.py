import sys
import os
import logging
from pathlib import Path

# 로깅 설정
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("uvicorn")
logger.setLevel(logging.DEBUG)

# Add the parent directory to sys.path to find environment module
sys.path.append(str(Path(__file__).parent.parent))
from environment import os  # Import after setting environment variables

from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from datetime import datetime
from app.api.routes import assessment, admin, auth
from app.core.config import settings
from app.db.base import init_db, engine, Base
from app.api.deps import get_db
from app.models import models

# 시딩 로직 임포트
from app.db.seed_data import auto_seed_database

app = FastAPI(
    title="리터러시 평가 서비스 API",
    description="온라인 리터러시 평가를 위한 백엔드 API",
    version="1.0.0"
)

# 환경변수 기반 CORS 설정
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "").split(",")
allowed_origins = [o.strip() for o in ALLOWED_ORIGINS if o.strip()]

# 환경변수가 설정되지 않은 경우 기본값 사용
if not allowed_origins:
    allowed_origins = settings.CORS_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 데이터베이스 초기화
init_db()

# 서버 시작 이벤트 - 데이터베이스 시딩
@app.on_event("startup")
async def startup_event():
    """서버 시작 시 실행되는 초기화 작업"""
    logger.info("🚀 서버 시작 중...")
    
    try:
        # 데이터베이스 시딩 수행
        logger.info("🌱 데이터베이스 시딩 시작...")
        seeding_success = auto_seed_database()
        
        if seeding_success:
            logger.info("✅ 데이터베이스 시딩 완료")
        else:
            logger.warning("⚠️ 데이터베이스 시딩에서 일부 문제 발생")
            
    except Exception as e:
        logger.error(f"❌ 서버 시작 중 오류: {e}")
        # 시딩 실패해도 서버는 계속 실행 (기존 데이터가 있을 수 있음)
    
    logger.info("🎉 서버 시작 완료!")

# 모든 요청에 대한 로깅 미들웨어
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.debug(f"Request: {request.method} {request.url}")
    logger.debug(f"Request headers: {request.headers}")
    
    # CORS preflight 요청 특별 처리 (CORSMiddleware와 충돌 방지를 위해 제거)
    # FastAPI의 CORSMiddleware가 자동으로 처리하도록 함
    
    response = await call_next(request)
    logger.debug(f"Response status: {response.status_code}")
    
    # FastAPI CORSMiddleware가 자동으로 올바른 CORS 헤더를 처리합니다
    
    return response

# CORS 디버깅 라우트 - 환경별 설정 확인
@app.get("/debug-cors", include_in_schema=False)
async def debug_cors(request: Request):
    logger.debug(f"CORS Debug endpoint called from {request.client.host}")
    logger.debug(f"Request headers: {request.headers}")
    
    return {
        "message": "CORS debug info",
        "environment": settings.ENVIRONMENT,
        "headers_received": dict(request.headers),
        "cors_config": {
            "allowed_origins_env": os.getenv("ALLOWED_ORIGINS", "NOT_SET"),
            "allowed_origins_parsed": allowed_origins,
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
        }
    }

# 라우터 등록
app.include_router(auth.router, prefix="/api", tags=["인증"])
app.include_router(assessment.router, prefix="/api/assessment", tags=["평가"])
app.include_router(admin.router, prefix="/api/admin", tags=["관리자"])
# Force redeploy: 2025-07-01 12:00

# Health check endpoint for monitoring
@app.get("/api/health", tags=["health"])
async def health_check(request: Request, db: Session = Depends(get_db)):
    try:
        # Check database connection
        db.execute(text("SELECT 1"))
        
        # Get server info
        server_time = datetime.now().isoformat()
        client_host = request.client.host if request.client else "unknown"
        
        return {
            "status": "healthy",
            "database": "connected",
            "server_time": server_time,
            "client": client_host,
            "uptime": "unknown"  # Could be enhanced with actual server uptime
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Health check failed: {str(e)}"
        )

# Simple ping endpoint that just returns success
@app.get("/ping", tags=["health"])
async def ping():
    return {"ping": "pong", "time": datetime.now().isoformat()}

@app.get("/")
async def root():
    return {"message": "리터러시 평가 서비스 API에 오신 것을 환영합니다!"} 