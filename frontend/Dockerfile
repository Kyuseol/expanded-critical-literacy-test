# 개발 환경용 Dockerfile (최적화)
FROM node:18-alpine

WORKDIR /app

# package.json과 package-lock.json 복사 (캐시 최적화)
COPY package*.json ./

# 의존성 설치
RUN npm install --silent

# 소스 코드 복사 (개발 환경에서는 볼륨 마운트로 덮어씌워짐)
COPY . .

# 환경 변수 설정
ENV CHOKIDAR_USEPOLLING=true
ENV WATCHPACK_POLLING=true
ENV WDS_SOCKET_PORT=0
ENV NODE_ENV=development
ENV CI=false

# 포트 노출
EXPOSE 3000

# React 개발 서버 실행
CMD ["npm", "start"] 