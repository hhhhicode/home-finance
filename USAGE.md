# 가정 재무 관리 API 사용 가이드

> 이 문서는 개발 진행에 따라 지속적으로 업데이트됩니다.
>
> **마지막 업데이트**: 2026-02-04

---

## 목차

1. [빠른 시작](#1-빠른-시작)
2. [환경 설정](#2-환경-설정)
3. [API 인증](#3-api-인증)
4. [API 엔드포인트](#4-api-엔드포인트)
5. [사용 예시](#5-사용-예시)
6. [개발 환경](#6-개발-환경)
7. [문제 해결](#7-문제-해결)
8. [변경 이력](#8-변경-이력)

---

## 1. 빠른 시작

### 1.1 Docker로 실행 (권장)

```bash
# 저장소 클론
git clone <repository-url>
cd home-finance

# 환경 변수 설정
cp .env.example .env
# .env 파일에서 필수 항목 수정 (특히 SECRET_KEY)

# Docker Compose로 실행
docker-compose up -d

# API 접속 확인
curl http://localhost:8000/health
```

### 1.2 로컬에서 실행

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env

# 데이터베이스 마이그레이션
alembic upgrade head

# 서버 실행
uvicorn app.main:app --reload
```

**초기 접속 URL:**
- API 서버: http://localhost:8000
- Swagger UI 문서: http://localhost:8000/docs
- ReDoc 문서: http://localhost:8000/redoc

---

## 2. 환경 설정

### 2.1 필수 환경 변수

| 변수명 | 설명 | 예시 |
|--------|------|------|
| `DATABASE_URL` | PostgreSQL 연결 URL (비동기 드라이버 필수) | `postgresql+asyncpg://user:pass@localhost:5432/home_finance` |
| `SECRET_KEY` | JWT 토큰 서명 키 (최소 32자 권장) | `openssl rand -hex 32`로 생성 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access Token 만료 시간 (분) | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh Token 만료 시간 (일) | `7` |

### 2.2 선택적 환경 변수

| 변수명 | 설명 | 기본값 |
|--------|------|-------|
| `CORS_ORIGINS` | 허용된 CORS 출처 (쉼표 구분) | `http://localhost:3000` |

### 2.3 .env 파일 예시

```env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/home_finance
SECRET_KEY=your-very-secure-secret-key-here-min-32-chars-recommended
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### 2.4 프로덕션 환경 설정 주의사항

- **SECRET_KEY**: 강력한 무작위 문자열 생성
  ```bash
  openssl rand -hex 32
  ```
- **CORS_ORIGINS**: 실제 프론트엔드 도메인만 허용
- **DATABASE_URL**: 안전한 암호 사용, 방화벽 설정
- 환경 변수는 버전 관리에 포함하지 말 것

---

## 3. API 인증

### 3.1 사용자 등록

**엔드포인트:** `POST /api/auth/register`

**요청:**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "pin": "1234",
    "default_currency": "KRW"
  }'
```

**응답 (201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "default_currency": "KRW",
  "created_at": "2026-02-04T10:00:00",
  "updated_at": "2026-02-04T10:00:00"
}
```

**필드 설명:**
- `pin`: 사용자 PIN (4-20자)
- `default_currency`: 기본 통화 (기본값: KRW)

### 3.2 로그인

**엔드포인트:** `POST /api/auth/login`

**요청:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "pin": "1234"
  }'
```

**응답 (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3.3 토큰 갱신

**엔드포인트:** `POST /api/auth/refresh`

Access Token 만료 시 Refresh Token으로 새 Access Token 발급:

```bash
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "eyJ..."
  }'
```

### 3.4 PIN 변경

**엔드포인트:** `PUT /api/auth/pin`

```bash
curl -X PUT http://localhost:8000/api/auth/pin \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "old_pin": "1234",
    "new_pin": "5678"
  }'
```

### 3.5 현재 사용자 정보

**엔드포인트:** `GET /api/auth/me`

```bash
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 3.6 인증된 요청 방법

모든 인증이 필요한 엔드포인트에 Bearer 토큰 포함:

```bash
curl http://localhost:8000/api/assets \
  -H "Authorization: Bearer eyJ..."
```

---

## 4. API 엔드포인트

### 4.1 인증 (`/api/auth`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| POST | `/register` | 사용자 등록 | 불필요 |
| POST | `/login` | 로그인 (JWT 발급) | 불필요 |
| POST | `/refresh` | 토큰 갱신 | 불필요 |
| PUT | `/pin` | PIN 변경 | 필요 |
| GET | `/me` | 현재 사용자 정보 | 필요 |

### 4.2 거래 (`/api/transactions`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| GET | `/` | 거래 목록 (필터, 페이징) | 필요 |
| GET | `/{transaction_id}` | 거래 상세 | 필요 |
| POST | `/` | 거래 등록 | 필요 |
| PUT | `/{transaction_id}` | 거래 수정 | 필요 |
| DELETE | `/{transaction_id}` | 거래 삭제 | 필요 |
| GET | `/fixed` | 고정 거래 목록 | 필요 |

**쿼리 파라미터 (GET /):**
- `type` (INCOME/EXPENSE): 거래 유형 필터
- `category_id` (UUID): 카테고리 필터
- `start_date` (YYYY-MM-DD): 시작 날짜
- `end_date` (YYYY-MM-DD): 종료 날짜
- `is_fixed` (true/false): 고정 거래 여부
- `currency_code` (KRW/USD/...): 통화 필터
- `skip` (기본값: 0): 페이징 오프셋
- `limit` (기본값: 50, 최대: 100): 페이징 제한

### 4.3 자산 (`/api/assets`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| GET | `/` | 자산 목록 | 필요 |
| GET | `/summary` | 자산 총계 요약 | 필요 |
| GET | `/{asset_id}` | 자산 상세 | 필요 |
| POST | `/` | 자산 등록 | 필요 |
| PUT | `/{asset_id}` | 자산 수정 | 필요 |
| DELETE | `/{asset_id}` | 자산 삭제 | 필요 |

**자산 유형:**
- `CASH`: 현금/예금
- `STOCK`: 주식/펀드
- `OTHER`: 기타 (차량, 귀금속, 암호화폐 등)

### 4.4 예산 (`/api/budgets`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| GET | `/` | 예산 목록 | 필요 |
| GET | `/{year_month}` | 특정 월 예산 (형식: YYYY-MM) | 필요 |
| POST | `/` | 예산 설정 | 필요 |
| PUT | `/{budget_id}` | 예산 수정 | 필요 |
| DELETE | `/{budget_id}` | 예산 삭제 | 필요 |

### 4.5 카테고리 (`/api/categories`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| GET | `/` | 카테고리 목록 | 필요 |
| POST | `/` | 사용자 카테고리 추가 | 필요 |
| PUT | `/{category_id}` | 카테고리 수정 | 필요 |
| DELETE | `/{category_id}` | 카테고리 삭제 | 필요 |

**기본 카테고리:**
- **수입**: 급여, 보너스, 투자수익, 기타수입
- **지출**: 식비, 교통비, 주거비, 통신비, 의료비, 교육비, 여가, 쇼핑, 기타지출

**쿼리 파라미터:**
- `type` (INCOME/EXPENSE): 카테고리 유형 필터

### 4.6 통화 (`/api/currencies`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| GET | `/` | 지원 통화 목록 | 필요 |
| PUT | `/{currency_code}/rate` | 환율 업데이트 | 필요 |

**지원 통화:** KRW, USD, JPY, EUR 등

### 4.7 리포트 (`/api/reports`)

| Method | Endpoint | 설명 | 인증 필요 |
|--------|----------|------|----------|
| GET | `/monthly-trend` | 월별 수입/지출 추이 | 필요 |
| GET | `/category-ratio` | 카테고리별 지출 비율 | 필요 |
| GET | `/budget-vs-actual` | 예산 대비 실제 지출 | 필요 |
| GET | `/asset-forecast` | N월 후 자산 예측 | 필요 |

---

## 5. 사용 예시

### 5.1 사용자 등록 및 로그인

```bash
# 1단계: 사용자 등록
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "pin": "1234",
    "default_currency": "KRW"
  }')

USER_ID=$(echo $REGISTER_RESPONSE | jq -r '.id')
echo "사용자 ID: $USER_ID"

# 2단계: 로그인
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": \"$USER_ID\",
    \"pin\": \"1234\"
  }")

ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.access_token')
echo "Access Token: $ACCESS_TOKEN"
```

### 5.2 카테고리 조회

```bash
# 기본 카테고리 목록 조회
curl http://localhost:8000/api/categories \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 수입 카테고리만 조회
curl "http://localhost:8000/api/categories?type=INCOME" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 5.3 거래 등록

```bash
# 급여 수입 등록
curl -X POST http://localhost:8000/api/transactions \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category_id": "급여-카테고리-UUID",
    "type": "INCOME",
    "amount": "5000000.00",
    "currency_code": "KRW",
    "date": "2026-02-04",
    "memo": "2월 급여",
    "is_fixed": true
  }'

# 식비 지출 등록
curl -X POST http://localhost:8000/api/transactions \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category_id": "식비-카테고리-UUID",
    "type": "EXPENSE",
    "amount": "50000.00",
    "currency_code": "KRW",
    "date": "2026-02-04",
    "memo": "점심 식사",
    "is_fixed": false
  }'
```

### 5.4 거래 목록 조회 (필터)

```bash
# 2026년 1월 지출 내역 (50개씩 페이징)
curl "http://localhost:8000/api/transactions?type=EXPENSE&start_date=2026-01-01&end_date=2026-01-31&limit=50" \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 고정 수입만 조회
curl "http://localhost:8000/api/transactions/fixed?type=INCOME" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 5.5 자산 관리

```bash
# 자산 등록 (현금 예금)
curl -X POST http://localhost:8000/api/assets \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "국민은행 통장",
    "type": "CASH",
    "current_value": "10000000.00",
    "currency_code": "KRW",
    "annual_rate": "3.50",
    "memo": "월급 통장"
  }'

# 자산 등록 (주식)
curl -X POST http://localhost:8000/api/assets \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "국내 주식 포트폴리오",
    "type": "STOCK",
    "current_value": "5000000.00",
    "currency_code": "KRW",
    "annual_rate": "8.00",
    "memo": "예상 연수익률 8%"
  }'

# 자산 목록 조회
curl http://localhost:8000/api/assets \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 자산 총계 요약
curl "http://localhost:8000/api/assets/summary?base_currency=KRW" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 5.6 자산 예측

```bash
# 12개월 후 자산 예측 (기본 통화: KRW)
curl "http://localhost:8000/api/reports/asset-forecast?months=12&base_currency=KRW" \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 응답 예시:
# {
#   "base_currency": "KRW",
#   "current_total_assets": 50000000,
#   "forecast_months": 12,
#   "monthly_fixed_income": 5000000,
#   "monthly_fixed_expense": 1500000,
#   "monthly_avg_variable_expense": 2000000,
#   "forecasts": [
#     {"month": 1, "projected_assets": 51600000},
#     {"month": 2, "projected_assets": 53220000},
#     ...
#   ]
# }
```

**예측 공식:**
```
N월 후 총자산 = Σ(각 자산의 복리 성장)
              + Σ(월 고정 수입 × N)
              - Σ(월 고정 지출 × N)
              - (월 평균 변동 지출 × N)
```

복리 계산: `미래가값 = 현재가값 × (1 + 월이율)^개월수`

### 5.7 월별 수입/지출 추이

```bash
# 최근 12개월 추이 조회
curl "http://localhost:8000/api/reports/monthly-trend?months=12&base_currency=KRW" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 5.8 예산 설정 및 조회

```bash
# 2026년 2월 예산 설정
curl -X POST http://localhost:8000/api/budgets \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "year_month": "2026-02",
    "category_id": "식비-카테고리-UUID",
    "limit_amount": "500000.00",
    "currency_code": "KRW"
  }'

# 특정 월 예산 조회
curl "http://localhost:8000/api/budgets/2026-02" \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# 예산 vs 실제 지출 비교
curl "http://localhost:8000/api/reports/budget-vs-actual?year_month=2026-02&base_currency=KRW" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

---

## 6. 개발 환경

### 6.1 프로젝트 구조

```
home-finance/
├── app/
│   ├── api/                 # API 엔드포인트
│   │   ├── auth.py
│   │   ├── transactions.py
│   │   ├── assets.py
│   │   ├── budgets.py
│   │   ├── categories.py
│   │   ├── currencies.py
│   │   ├── reports.py
│   │   └── __init__.py
│   ├── models/              # SQLAlchemy ORM 모델
│   │   ├── user.py
│   │   ├── transaction.py
│   │   ├── asset.py
│   │   ├── budget.py
│   │   ├── category.py
│   │   ├── currency.py
│   │   └── __init__.py
│   ├── schemas/             # Pydantic 요청/응답 스키마
│   │   ├── user.py
│   │   ├── transaction.py
│   │   ├── asset.py
│   │   ├── budget.py
│   │   ├── category.py
│   │   ├── currency.py
│   │   ├── report.py
│   │   └── __init__.py
│   ├── services/            # 비즈니스 로직
│   │   ├── auth_service.py
│   │   ├── transaction_service.py
│   │   ├── asset_service.py
│   │   ├── budget_service.py
│   │   ├── category_service.py
│   │   ├── currency_service.py
│   │   ├── report_service.py
│   │   ├── forecast_service.py
│   │   └── __init__.py
│   ├── utils/               # 유틸리티 함수
│   │   ├── security.py      # JWT, 인증
│   │   ├── currency.py      # 통화 변환
│   │   └── __init__.py
│   ├── config.py            # 설정 (환경 변수)
│   ├── database.py          # DB 연결, 세션
│   └── main.py              # FastAPI 앱 진입점
├── alembic/                 # 데이터베이스 마이그레이션
│   ├── versions/
│   │   └── 001_initial_schema.py
│   ├── env.py
│   └── __init__.py
├── tests/                   # 테스트 코드
│   ├── test_auth.py
│   ├── test_transactions.py
│   ├── test_assets.py
│   ├── test_budgets.py
│   ├── test_reports.py
│   ├── conftest.py
│   └── __init__.py
├── docker-compose.yml       # Docker 환경 구성
├── Dockerfile               # 이미지 빌드 설정
├── requirements.txt         # Python 의존성
└── alembic.ini             # Alembic 설정
```

### 6.2 테스트 실행

```bash
# 전체 테스트 실행
pytest

# 상세 출력
pytest -v

# 특정 테스트 파일만 실행
pytest tests/test_auth.py -v

# 특정 테스트 함수만 실행
pytest tests/test_auth.py::test_register -v

# 커버리지 분석
pytest --cov=app tests/
```

### 6.3 데이터베이스 마이그레이션

```bash
# 현재 마이그레이션 상태 확인
alembic current

# 마이그레이션 히스토리 확인
alembic history

# 새 마이그레이션 생성 (자동 감지)
alembic revision --autogenerate -m "설명을 입력하세요"

# 마이그레이션 적용 (최신)
alembic upgrade head

# 특정 버전으로 적용
alembic upgrade <revision>

# 한 단계 롤백
alembic downgrade -1

# 특정 버전으로 롤백
alembic downgrade <revision>
```

### 6.4 로컬 개발 서버 실행 (Auto Reload)

```bash
# 기본 실행
uvicorn app.main:app --reload

# 특정 포트에서 실행
uvicorn app.main:app --reload --port 8001

# 모든 인터페이스에서 접근 가능하게
uvicorn app.main:app --reload --host 0.0.0.0
```

### 6.5 API 문서

서버 실행 후 자동으로 생성되는 대화형 문서에 접근 가능:

- **Swagger UI**: http://localhost:8000/docs
  - 모든 엔드포인트 테스트 가능
  - 요청/응답 스키마 시각화

- **ReDoc**: http://localhost:8000/redoc
  - 읽기 전용 API 문서
  - 더 나은 레이아웃과 검색

### 6.6 Code Style

프로젝트는 다음 규칙을 따릅니다:
- Python 3.13+
- FastAPI 모범 사례
- 타입 힌팅 필수
- Docstring: 영어/한국어 혼용

---

## 7. 문제 해결

### 7.1 일반적인 오류

| HTTP 상태 | 오류 메시지 | 원인 | 해결 방법 |
|-----------|-----------|------|----------|
| 400 | Bad Request | 요청 데이터 형식 오류 | 요청 JSON 형식과 필드명 확인 |
| 401 | Unauthorized | 토큰 없음/만료/무효 | 로그인 후 새 토큰으로 다시 시도 |
| 403 | Forbidden | 권한 없음 | 사용자 소유 데이터인지 확인 |
| 404 | Not Found | 리소스 없음 | 해당 ID가 존재하는지 확인 |
| 422 | Validation Error | 필드 검증 실패 | 필드값의 타입, 길이, 형식 확인 |
| 500 | Internal Server Error | 서버 오류 | 서버 로그 확인 |

**401 오류 해결:**
```bash
# 새 토큰 발급
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"user_id": "...", "pin": "..."}'

# 또는 Refresh Token으로 새 Access Token 발급
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "..."}'
```

### 7.2 데이터베이스 연결 오류

```bash
# Docker Compose 상태 확인
docker-compose ps

# PostgreSQL 로그 확인
docker-compose logs db

# PostgreSQL 재시작
docker-compose restart db

# 전체 재시작
docker-compose down
docker-compose up -d
```

**연결 문자열 확인:**
```
Format: postgresql+asyncpg://user:password@host:port/database
Example: postgresql+asyncpg://user:pass@localhost:5432/home_finance
```

### 7.3 마이그레이션 오류

```bash
# 마이그레이션 상태 확인
alembic current

# 실패한 마이그레이션 롤백
alembic downgrade -1

# 처음부터 다시 시작 (개발 환경에서만)
# 1. 데이터베이스 초기화
# 2. 모든 마이그레이션 다시 적용
alembic upgrade head
```

### 7.4 CORS 오류

**증상:** 브라우저 콘솔에서 CORS 오류 발생

**해결:**
1. `.env`의 `CORS_ORIGINS` 확인
2. 프론트엔드 도메인이 포함되어 있는지 확인
3. 쉼표로 구분된 올바른 형식인지 확인

```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://example.com
```

### 7.5 모듈 임포트 오류

```bash
# 의존성 재설치
pip install --upgrade pip
pip install -r requirements.txt

# 캐시 제거 후 설치
pip install --no-cache-dir -r requirements.txt
```

### 7.6 포트 이미 사용 중

```bash
# Linux/Mac: 포트 사용 프로세스 확인 및 종료
lsof -i :8000
kill -9 <PID>

# Windows: 포트 사용 프로세스 확인
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# 다른 포트 사용
uvicorn app.main:app --reload --port 8001
```

---

## 8. 변경 이력

| 버전 | 날짜 | 변경 내용 |
|------|------|----------|
| 1.0.0 | 2026-02-04 | 초기 문서 작성 - 기본 API 가이드, 환경 설정, 사용 예시 포함 |

---

## 향후 업데이트 예정

- [ ] 프론트엔드 연동 가이드 (React/Vue)
- [ ] 배포 가이드 (프로덕션 환경)
- [ ] 성능 최적화 팁 및 벤치마크
- [ ] 백업 및 복구 가이드
- [ ] 고급 쿼리 필터링 가이드
- [ ] 환율 동기화 자동화
- [ ] 데이터 내보내기 (CSV/Excel)

---

## 참고 문서

- [Backend Specification](./BACKEND-SPEC.md) - 상세 기술 사양
- [README](./README.md) - 프로젝트 개요
- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [PostgreSQL 공식 문서](https://www.postgresql.org/docs/)
- [SQLAlchemy 2.0 문서](https://docs.sqlalchemy.org/en/20/)

---

**이 문서에 오류가 있거나 개선이 필요하면 이슈를 등록해주세요.**
