# 온라인 리터러시 평가 시스템 배포 스크립트 (Windows PowerShell)

param(
    [switch]$SkipGitPull = $false,
    [switch]$NoBuild = $false
)

# 오류 발생 시 스크립트 중단
$ErrorActionPreference = "Stop"

Write-Host "🚀 온라인 리터러시 평가 시스템 배포를 시작합니다..." -ForegroundColor Green

try {
    # 1. Git 리포지토리 업데이트
    if (-not $SkipGitPull) {
        Write-Host "📦 소스 코드 업데이트 중..." -ForegroundColor Yellow
        git pull origin main
        if ($LASTEXITCODE -ne 0) {
            throw "Git pull 실패"
        }
    }

    # 2. 환경 변수 파일 확인
    if (-not (Test-Path ".env")) {
        Write-Host "❌ .env 파일이 없습니다. env.production.example을 참고하여 .env 파일을 생성하세요." -ForegroundColor Red
        Write-Host "다음 명령으로 예시 파일을 복사할 수 있습니다:" -ForegroundColor Yellow
        Write-Host "Copy-Item env.production.example .env" -ForegroundColor Cyan
        exit 1
    }

    # 3. 기존 컨테이너 중지 및 제거
    Write-Host "🛑 기존 컨테이너 중지 중..." -ForegroundColor Yellow
    docker-compose -f docker-compose.prod.yml down --remove-orphans
    if ($LASTEXITCODE -ne 0) {
        Write-Host "⚠️ 기존 컨테이너 중지 중 오류가 발생했지만 계속 진행합니다." -ForegroundColor Yellow
    }

    # 4. Docker 이미지 빌드
    if (-not $NoBuild) {
        Write-Host "🔨 Docker 이미지 빌드 중..." -ForegroundColor Yellow
        docker-compose -f docker-compose.prod.yml build --no-cache
        if ($LASTEXITCODE -ne 0) {
            throw "Docker 이미지 빌드 실패"
        }

        # 5. 사용하지 않는 Docker 이미지 정리
        Write-Host "🧹 사용하지 않는 Docker 이미지 정리 중..." -ForegroundColor Yellow
        docker image prune -f
    }

    # 6. 컨테이너 시작
    Write-Host "🚀 컨테이너 시작 중..." -ForegroundColor Yellow
    docker-compose -f docker-compose.prod.yml up -d
    if ($LASTEXITCODE -ne 0) {
        throw "컨테이너 시작 실패"
    }

    # 7. 서비스 시작 대기
    Write-Host "⏳ 서비스 시작 대기 중..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30

    # 8. 헬스 체크
    Write-Host "🔍 서비스 상태 확인 중..." -ForegroundColor Yellow
    
    # 백엔드 헬스 체크
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/health" -TimeoutSec 10 -ErrorAction Stop
        Write-Host "✅ 백엔드 서비스가 정상적으로 시작되었습니다." -ForegroundColor Green
    }
    catch {
        Write-Host "❌ 백엔드 서비스 시작에 실패했습니다." -ForegroundColor Red
        Write-Host "로그 확인: docker-compose -f docker-compose.prod.yml logs backend" -ForegroundColor Yellow
    }

    # 프론트엔드 헬스 체크
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:80" -TimeoutSec 10 -ErrorAction Stop
        Write-Host "✅ 프론트엔드 서비스가 정상적으로 시작되었습니다." -ForegroundColor Green
    }
    catch {
        Write-Host "❌ 프론트엔드 서비스 시작에 실패했습니다." -ForegroundColor Red
        Write-Host "로그 확인: docker-compose -f docker-compose.prod.yml logs frontend" -ForegroundColor Yellow
    }

    # 9. 컨테이너 상태 출력
    Write-Host "📊 현재 컨테이너 상태:" -ForegroundColor Cyan
    docker-compose -f docker-compose.prod.yml ps

    Write-Host ""
    Write-Host "🎉 배포가 완료되었습니다!" -ForegroundColor Green
    Write-Host "📍 접속 주소:" -ForegroundColor Cyan
    Write-Host "   - 프론트엔드: http://localhost (또는 설정된 도메인)" -ForegroundColor White
    Write-Host "   - 백엔드 API: http://localhost:8000/docs" -ForegroundColor White
    Write-Host ""
    Write-Host "📋 유용한 명령어들:" -ForegroundColor Cyan
    Write-Host "   - 로그 확인: docker-compose -f docker-compose.prod.yml logs [서비스명]" -ForegroundColor White
    Write-Host "   - 컨테이너 중지: docker-compose -f docker-compose.prod.yml down" -ForegroundColor White
    Write-Host "   - 컨테이너 재시작: docker-compose -f docker-compose.prod.yml restart [서비스명]" -ForegroundColor White
}
catch {
    Write-Host ""
    Write-Host "❌ 배포 중 오류가 발생했습니다: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "🔧 문제 해결을 위한 디버깅 명령어들:" -ForegroundColor Yellow
    Write-Host "   - 컨테이너 상태: docker-compose -f docker-compose.prod.yml ps" -ForegroundColor White
    Write-Host "   - 백엔드 로그: docker-compose -f docker-compose.prod.yml logs backend" -ForegroundColor White
    Write-Host "   - 프론트엔드 로그: docker-compose -f docker-compose.prod.yml logs frontend" -ForegroundColor White
    Write-Host "   - 데이터베이스 로그: docker-compose -f docker-compose.prod.yml logs db" -ForegroundColor White
    exit 1
} 