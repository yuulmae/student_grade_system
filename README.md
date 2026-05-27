# 학생 성적 관리 시스템

> 중간고사 프로젝트 - Node.js + MySQL + Docker Compose + Nginx

---

## 시스템 개요

학생 정보 및 과목별 성적을 등록·조회·수정·삭제(CRUD)하고, 평균 점수와 등급(A~F)을 자동 산출하는 웹 기반 관리 시스템입니다.

---

## 기술 스택

| 계층 | 기술 |
|------|------|
| Frontend | HTML / Vanilla JavaScript (fetch API) |
| Backend | Node.js + Express |
| Database | MySQL 8.0 |
| Infrastructure | Docker Compose + Nginx |

---

## 아키텍처 설계

```
[Browser]
    │  HTTP 요청 (포트 80)
    ▼
[grade_frontend] ── Nginx 컨테이너
    │  REST API 호출 (포트 8080)
    ▼
[grade_backend] ── Node.js + Express 컨테이너
    │  SQL 쿼리
    ▼
[grade_db] ── MySQL 8.0 컨테이너
    │  데이터 영구 저장
    ▼
[Docker Volume: db_data]
```

컨테이너 간 통신은 Docker 내부 `grade_network` (브릿지)로 격리됩니다.
DB 데이터는 Named Volume(`db_data`)으로 컨테이너 재시작 후에도 보존됩니다.

---

## DB 설계

### students 테이블

| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INT AUTO_INCREMENT PK | 식별자 |
| name | VARCHAR(50) NOT NULL | 학생 이름 |
| student_no | VARCHAR(20) UNIQUE | 학번 (중복 불가) |
| created_at | DATETIME DEFAULT NOW() | 등록일시 |

### scores 테이블

| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INT AUTO_INCREMENT PK | 식별자 |
| student_id | INT NOT NULL FK | students.id 참조 |
| subject | VARCHAR(50) NOT NULL | 과목명 |
| score | INT NOT NULL | 점수 (0~100) |

> `ON DELETE CASCADE`: 학생 삭제 시 해당 학생의 성적도 자동 삭제

---

## REST API 명세

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | /api/students | 전체 학생 목록 조회 (가나다 정렬) |
| POST | /api/students | 학생 등록 |
| PUT | /api/students/:id | 학생 정보 수정 |
| DELETE | /api/students/:id | 학생 삭제 (성적 CASCADE) |
| POST | /api/scores | 성적 입력 |
| PUT | /api/scores/:id | 성적 수정 |
| GET | /api/results | 학생별 과목 점수 + 평균 + 등급 조회 |

---

## 등급 계산 알고리즘

```
평균 점수 → 등급
90점 이상  → A
80점 이상  → B
70점 이상  → C
60점 이상  → D
60점 미만  → F
```

백엔드(`server.js`)의 `calculateGrade()` 함수와 프론트엔드(`index.html`)의 `calcGrade()` 함수가 동일한 기준을 사용합니다.

---

## 실행 방법

### 사전 요구사항

- Docker Desktop (또는 Docker Engine + docker-compose)
- 포트 80, 8080, 3306 사용 가능해야 함

### 실행 명령

```bash
# 처음 실행 (이미지 빌드 포함)
docker-compose up --build -d

# 재실행 (이미지 변경 없을 때)
docker-compose up -d

# 종료 (데이터 보존)
docker-compose down

# 종료 + 데이터 초기화
docker-compose down -v
```

### 접속 주소

| 서비스 | 주소 |
|--------|------|
| 웹 화면 | http://localhost |
| 백엔드 API | http://localhost:8080/api |

---

## 주요 구현 포인트 (수업 내용 적용)

### 1. Docker Compose로 멀티 컨테이너 구성
- 3개 컨테이너(frontend / backend / db)를 `docker-compose.yml` 하나로 관리
- `depends_on` + `healthcheck`로 DB 준비 완료 후 backend 시작 보장

### 2. Named Volume으로 데이터 영속성 확보
- `db_data` 볼륨 → 컨테이너 재시작해도 학생/성적 데이터 유지

### 3. 환경변수로 설정 분리
- DB 접속 정보를 docker-compose.yml의 `environment`에서 주입
- 코드에 비밀번호 하드코딩 없이 `process.env.DB_PASSWORD` 참조

### 4. DB 연결 풀(Connection Pool)
- `mysql2/promise`의 `createPool()`로 연결 재사용 → 성능 향상
- Docker 특성상 DB가 늦게 올라올 수 있어 최대 10회 재시도 로직 구현

### 5. CRUD 완전 구현
- Create: POST /api/students, POST /api/scores
- Read: GET /api/students, GET /api/results (JOIN + GROUP 집계)
- Update: PUT /api/students/:id, PUT /api/scores/:id
- Delete: DELETE /api/students/:id (CASCADE)

### 6. SQL JOIN으로 평균·등급 서버사이드 계산
- `students LEFT JOIN scores`로 단일 쿼리에 모든 데이터 조회
- 서버에서 학생별 그룹핑 후 `Array.reduce()`로 평균 계산

### 7. 한국어 인코딩 (utf8mb4)
- MySQL 서버, DB, 테이블, 컬럼 모두 `utf8mb4_unicode_ci` 설정
- `SET NAMES utf8mb4` 쿼리로 커넥션별 인코딩 강제 적용

---

## 트러블슈팅

### 문제 1: 결과 조회에서 데이터가 `undefined`로 표시
- **원인**: API 응답 필드명(`student_name`, `scores[]`)과 프론트엔드 변수명(`r.name`, `r.subject`) 불일치
- **해결**: API 응답 구조를 확인하고 프론트 코드의 필드명을 일치시킴

### 문제 2: 코드 수정 후 화면이 변경되지 않음
- **원인**: `frontend` 컨테이너는 Nginx가 빌드 시 파일을 COPY하는 방식 → `docker-compose up -d`만으로는 구 이미지 사용
- **해결**: 파일 수정 후 반드시 `docker-compose up --build -d` 실행

### 문제 3: 한국어 학생 이름이 깨짐
- **원인**: MySQL 기본 인코딩(latin1)으로 연결되어 한글 저장 불가
- **해결**: docker-compose 서버 옵션 + init.sql + 커넥션 모두 utf8mb4 설정

---

## 프로젝트 구조

```
student-grade-system/
├── docker-compose.yml      # 컨테이너 오케스트레이션
├── README.md               # 설계 문서 (현재 파일)
├── backend/
│   ├── Dockerfile          # Node.js 이미지 빌드
│   ├── package.json        # 의존성 (express, mysql2, cors)
│   └── server.js           # REST API 서버
├── frontend/
│   ├── Dockerfile          # Nginx 이미지 빌드 (index.html COPY)
│   └── index.html          # SPA 프론트엔드
└── db/
    └── init.sql            # DB 초기화 (테이블 생성 + 샘플 데이터)
```
