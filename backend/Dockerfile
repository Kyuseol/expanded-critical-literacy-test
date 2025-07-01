# 개발 환경용 Dockerfile (최적화)
FROM python:3.9-slim

WORKDIR /app

# 시스템 패키지 업데이트 및 필요한 패키지 설치
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python 의존성 파일 복사 및 설치 (캐시 최적화)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사 (개발 환경에서는 볼륨 마운트로 덮어씌워짐)
COPY . .

# 데이터베이스 시딩용 JSON 파일들 명시적 복사 (시딩 보장)
COPY local_api_questions_data.json /app/
COPY local_api_individual_data.json /app/
COPY local_database_export.json /app/

# Python 경로 설정
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# 포트 노출
EXPOSE 8000

# 헬스체크
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=2 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# 개발 서버 실행
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"] 