# Node.js 18 경량 이미지 사용
FROM node:18-alpine

# 컨테이너 내 작업 디렉토리 설정
WORKDIR /app

# package.json 먼저 복사 후 의존성 설치
# (소스코드 변경 시 npm install을 다시 하지 않도록 레이어 캐싱 활용)
COPY package.json .
RUN npm install --production

# 소스코드 복사
COPY server.js .

# 포트 노출
EXPOSE 8080

# 서버 실행
CMD ["node", "server.js"]
