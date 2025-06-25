# 빠른 시작 스크립트
Write-Host "🚀 온라인 리터러시 평가 시스템 빠른 시작" -ForegroundColor Green

# 기존 컨테이너 정리
Write-Host "📦 기존 컨테이너 정리 중..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml down --remove-orphans

# 백엔드만 먼저 빌드 및 실행
Write-Host "🔧 백엔드 빌드 및 실행 중..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml up --build -d backend

# 백엔드 준비 대기
Write-Host "⏳ 백엔드 준비 대기 중..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# 프론트엔드 빌드 및 실행
Write-Host "🎨 프론트엔드 빌드 및 실행 중..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml up --build -d frontend

# 상태 확인
Write-Host "📊 서비스 상태 확인..." -ForegroundColor Yellow
docker-compose -f docker-compose.dev.yml ps

Write-Host "✅ 시작 완료!" -ForegroundColor Green
Write-Host "🌐 프론트엔드: http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔧 백엔드 API: http://localhost:8000/docs" -ForegroundColor Cyan

# 브라우저 열기
Start-Process "http://localhost:3000" 