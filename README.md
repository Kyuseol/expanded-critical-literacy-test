# 온라인 리터러시 평가 시스템

온라인 리터러시 평가 시스템은 학생들의 디지털 리터러시 능력을 평가하기 위한 웹 애플리케이션입니다.

## 🏗️ 아키텍처

- **백엔드**: Python (FastAPI) + SQLite/PostgreSQL
- **프론트엔드**: React.js + Material UI
- **테스트**: pytest (백엔드), Jest + React Testing Library (프론트엔드)
- **배포**: Docker + Docker Compose
- **CI/CD**: GitHub Actions

## 🚀 빠른 시작

### 1. Node.js 설치 (필수)

프론트엔드 실행을 위해 Node.js가 필요합니다:

1. [Node.js 공식 사이트](https://nodejs.org/ko)에서 LTS 버전 다운로드
2. 설치 후 PowerShell/터미널 재시작
3. 설치 확인: `node --version` 및 `npm --version`

### 2. 백엔드 실행

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. 프론트엔드 실행

```bash
cd frontend
npm install
npm start
```

### 4. 환경 변수 설정

백엔드 디렉토리에 `.env` 파일 생성:

```env
# 환경 설정 (development, staging, production)
ENVIRONMENT=development

# 데이터베이스 설정
DATABASE_URL=sqlite:///./literacy.db
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

## 🧪 테스트 실행

### 백엔드 테스트

```bash
cd backend
python -m pytest tests/ -v --cov=app
```

### 프론트엔드 테스트

```bash
cd frontend
npm test
# 또는 커버리지 포함
npm run test:coverage
```

## 🔧 개발 도구

### 코드 품질 검사

**백엔드:**
```bash
cd backend
flake8 app/ --max-line-length=88
black app/
isort app/
```

**프론트엔드:**
```bash
cd frontend
npm run lint
npm run lint:fix
```

### 보안 검사

```bash
# 백엔드
cd backend
bandit -r app/

# 프론트엔드
cd frontend
npm audit
```

## 🐳 Docker 실행

### 개발 환경

```bash
docker-compose up --build
```

### 테스트 환경

```bash
docker-compose -f docker-compose.test.yml up --build
```

### 프로덕션 환경

```bash
docker-compose -f docker-compose.prod.yml up --build -d
```

## 🌐 웹 배포 가이드

### 🚀 빠른 배포 (권장)

1. **환경 변수 설정**
   ```bash
   cp env.production.example .env
   # .env 파일을 편집하여 실제 값으로 수정
   ```

2. **배포 스크립트 실행**
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

### 🏗️ 수동 배포

1. **서버 준비**
   - Docker 및 Docker Compose 설치
   - Git 설치
   - 포트 80, 8000, 5432 개방

2. **소스 코드 클론**
   ```bash
   git clone https://github.com/your-username/literacy.git
   cd literacy
   ```

3. **환경 변수 설정**
   ```bash
   cp env.production.example .env
   nano .env  # 실제 값으로 수정
   ```

4. **데이터베이스 초기화**
   ```bash
   # PostgreSQL 데이터 마이그레이션 (필요시)
   docker-compose -f docker-compose.prod.yml up db -d
   # 기존 데이터가 있다면 migrate_postgres_to_sqlite_docker.py 실행
   ```

5. **애플리케이션 시작**
   ```bash
   docker-compose -f docker-compose.prod.yml up --build -d
   ```

### ☁️ 클라우드 배포 옵션

#### AWS EC2 배포
1. **EC2 인스턴스 생성** (Ubuntu 20.04 LTS, t3.medium 권장)
2. **보안 그룹 설정** (포트 80, 443, 22 개방)
3. **도메인 연결** (Route 53 또는 외부 DNS)
4. **SSL 인증서** (Let's Encrypt 또는 AWS Certificate Manager)

#### DigitalOcean Droplet 배포
1. **Droplet 생성** (Ubuntu, $20/월 이상 권장)
2. **도메인 연결**
3. **방화벽 설정**
4. **SSL 인증서 설치**

#### Google Cloud Platform 배포
1. **Compute Engine 인스턴스 생성**
2. **네트워크 설정**
3. **도메인 연결**
4. **HTTPS 설정**

### 🔒 SSL/HTTPS 설정

#### Let's Encrypt 사용 (무료)
```bash
# Certbot 설치
sudo apt update
sudo apt install certbot python3-certbot-nginx

# 인증서 발급
sudo certbot --nginx -d your-domain.com

# 자동 갱신 설정
sudo crontab -e
# 다음 줄 추가: 0 12 * * * /usr/bin/certbot renew --quiet
```

#### Nginx 설정 (HTTPS)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # 나머지 설정은 frontend/nginx.conf 참조
}
```

### 📊 모니터링 및 유지보수

#### 로그 확인
```bash
# 전체 서비스 로그
docker-compose -f docker-compose.prod.yml logs

# 특정 서비스 로그
docker-compose -f docker-compose.prod.yml logs backend
docker-compose -f docker-compose.prod.yml logs frontend
docker-compose -f docker-compose.prod.yml logs db
```

#### 백업
```bash
# 데이터베이스 백업
docker exec literacy-db-1 pg_dump -U literacy_user literacy_db > backup_$(date +%Y%m%d).sql

# 자동 백업 스크립트 (crontab)
0 2 * * * /path/to/backup_script.sh
```

#### 업데이트
```bash
# 소스 코드 업데이트
git pull origin main

# 서비스 재시작
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up --build -d
```

### 🎯 성능 최적화

#### 프론트엔드
- Nginx 압축 활성화
- 정적 파일 캐싱
- CDN 사용 (CloudFlare 등)

#### 백엔드
- Gunicorn 워커 수 조정
- 데이터베이스 연결 풀 최적화
- Redis 캐싱 (선택사항)

#### 데이터베이스
- 인덱스 최적화
- 정기적인 VACUUM 실행
- 연결 수 모니터링

## 🌍 환경별 설정

### 개발 환경 (Development)
- CORS: 모든 로컬 포트 허용
- 로깅: DEBUG 레벨
- 데이터베이스: SQLite

### 스테이징 환경 (Staging)
- CORS: 스테이징 도메인 + 로컬 포트
- 로깅: INFO 레벨
- 데이터베이스: PostgreSQL

### 프로덕션 환경 (Production)
- CORS: 실제 도메인만 허용
- 로깅: WARNING 레벨
- 데이터베이스: PostgreSQL
- 보안 강화 설정

환경 변수 `ENVIRONMENT`로 설정 변경:
```env
ENVIRONMENT=production  # development, staging, production
```

## 📊 CI/CD 파이프라인

GitHub Actions를 통한 자동화된 CI/CD:

1. **테스트**: 백엔드/프론트엔드 단위 테스트
2. **코드 품질**: Linting, 포맷팅 검사
3. **보안 검사**: Bandit, npm audit
4. **빌드 테스트**: Docker 이미지 빌드
5. **배포**: main 브랜치 푸시 시 자동 배포

## 📁 프로젝트 구조

```
literacy/
├── backend/                 # FastAPI 백엔드
│   ├── app/
│   │   ├── api/            # API 라우터
│   │   ├── core/           # 설정 및 보안
│   │   ├── db/             # 데이터베이스 연결
│   │   ├── models/         # SQLAlchemy 모델
│   │   └── schemas/        # Pydantic 스키마
│   ├── tests/              # 테스트 코드
│   │   ├── unit/           # 단위 테스트
│   │   ├── integration/    # 통합 테스트
│   │   └── fixtures/       # 테스트 데이터
│   └── requirements.txt
├── frontend/               # React 프론트엔드
│   ├── src/
│   │   ├── components/     # 재사용 컴포넌트
│   │   ├── pages/          # 페이지 컴포넌트
│   │   ├── services/       # API 서비스
│   │   ├── contexts/       # React Context
│   │   └── __tests__/      # 테스트 코드
│   └── package.json
├── .github/workflows/      # GitHub Actions
└── docker-compose.yml      # Docker 설정
```

## 🔒 보안 가이드라인

1. **환경 변수**: 민감한 정보는 환경 변수로 관리
2. **CORS**: 환경별로 적절한 도메인만 허용
3. **JWT**: 토큰 기반 인증 사용
4. **의존성**: 정기적인 보안 업데이트

## 📚 API 문서

백엔드 실행 후 다음 URL에서 API 문서 확인:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤝 기여 가이드

1. 브랜치 생성: `git checkout -b feature/새기능`
2. 테스트 작성 (TDD)
3. 코드 작성 및 테스트 통과
4. 코드 품질 검사 통과
5. Pull Request 생성

## 📞 지원

문제가 발생하면 GitHub Issues에 등록해주세요.

---

*마지막 업데이트: 2025-06-13* 