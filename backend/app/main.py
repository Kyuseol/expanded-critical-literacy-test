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

app = FastAPI(
    title="리터러시 평가 서비스 API",
    description="온라인 리터러시 평가를 위한 백엔드 API",
    version="1.0.0"
)

# 환경별 CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# 데이터베이스 초기화
init_db()

# 모든 요청에 대한 로깅 미들웨어
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.debug(f"Request: {request.method} {request.url}")
    logger.debug(f"Request headers: {request.headers}")
    
    # CORS preflight 요청 특별 처리 (CORSMiddleware와 충돌 방지를 위해 제거)
    # FastAPI의 CORSMiddleware가 자동으로 처리하도록 함
    
    response = await call_next(request)
    logger.debug(f"Response status: {response.status_code}")
    
    # 모든 응답에 CORS 헤더 추가 (안전장치)
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept, x-disable-websocket"
    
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
            "allow_origins": settings.CORS_ORIGINS,
            "allow_credentials": settings.CORS_ALLOW_CREDENTIALS,
            "allow_methods": settings.CORS_ALLOW_METHODS,
            "allow_headers": settings.CORS_ALLOW_HEADERS,
        }
    }

# 라우터 등록
app.include_router(auth.router, prefix="/api", tags=["인증"])
app.include_router(assessment.router, prefix="/api/assessment", tags=["평가"])
app.include_router(admin.router, prefix="/api/admin", tags=["관리자"])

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