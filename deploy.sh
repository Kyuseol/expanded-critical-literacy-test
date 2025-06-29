#!/bin/bash

# 온라인 리터러시 평가 시스템 배포 스크립트

set -e  # 오류 발생 시 스크립트 중단

echo "🚀 온라인 리터러시 평가 시스템 배포를 시작합니다..."

# 1. Git 리포지토리 업데이트
echo "📦 소스 코드 업데이트 중..."
git pull origin main

# 2. 환경 변수 파일 확인
if [ ! -f .env ]; then
    echo "❌ .env 파일이 없습니다. env.production.example을 참고하여 .env 파일을 생성하세요."
    exit 1
fi

# 3. 기존 컨테이너 중지 및 제거
echo "🛑 기존 컨테이너 중지 중..."
docker-compose -f docker-compose.prod.yml down --remove-orphans

# 4. Docker 이미지 빌드
echo "🔨 Docker 이미지 빌드 중..."
docker-compose -f docker-compose.prod.yml build --no-cache

# 5. 사용하지 않는 Docker 이미지 정리
echo "🧹 사용하지 않는 Docker 이미지 정리 중..."
docker image prune -f

# 6. 컨테이너 시작
echo "🚀 컨테이너 시작 중..."
docker-compose -f docker-compose.prod.yml up -d

# 7. 서비스 상태 확인
echo "⏳ 서비스 시작 대기 중..."
sleep 30

# 8. 헬스 체크
echo "🔍 서비스 상태 확인 중..."
if curl -f http://localhost:8000/api/health > /dev/null 2>&1; then
    echo "✅ 백엔드 서비스가 정상적으로 시작되었습니다."
else
    echo "❌ 백엔드 서비스 시작에 실패했습니다."
    echo "로그 확인: docker-compose -f docker-compose.prod.yml logs backend"
fi

if curl -f http://localhost:80 > /dev/null 2>&1; then
    echo "✅ 프론트엔드 서비스가 정상적으로 시작되었습니다."
else
    echo "❌ 프론트엔드 서비스 시작에 실패했습니다."
    echo "로그 확인: docker-compose -f docker-compose.prod.yml logs frontend"
fi

# 9. 컨테이너 상태 출력
echo "📊 현재 컨테이너 상태:"
docker-compose -f docker-compose.prod.yml ps

echo "🎉 배포가 완료되었습니다!"
echo "📍 접속 주소:"
echo "   - 프론트엔드: http://localhost (또는 설정된 도메인)"
echo "   - 백엔드 API: http://localhost:8000/docs"
echo ""
echo "📋 유용한 명령어들:"
echo "   - 로그 확인: docker-compose -f docker-compose.prod.yml logs [서비스명]"
echo "   - 컨테이너 중지: docker-compose -f docker-compose.prod.yml down"
echo "   - 컨테이너 재시작: docker-compose -f docker-compose.prod.yml restart [서비스명]" 