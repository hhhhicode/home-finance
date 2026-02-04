# 가정 재무 관리 웹앱 - 백엔드 사양서

> **버전**: 1.0.0
> **작성일**: 2026-02-04
> **기술 스택**: Python FastAPI + PostgreSQL

---

## 1. 프로젝트 개요

### 1.1 목적
가정의 재무 상태를 종합적으로 관리하고, 미래 자산을 예측할 수 있는 웹 애플리케이션의 백엔드 API 서버

### 1.2 대상 사용자
- 가족 공동 관리 (1~5명 규모의 개인/가족용)

### 1.3 핵심 차별화 기능
- **N월 후 자산 예측**: 현재 자산, 투자 수익(복리), 고정 수입/지출을 반영한 미래 자산 시뮬레이션

---

## 2. 기술 스택

| 구분     | 기술                                |
| ------ | --------------------------------- |
| 언어     | Python 3.13+                      |
| 프레임워크  | FastAPI                           |
| 데이터베이스 | PostgreSQL 15+                    |
| ORM    | SQLAlchemy 2.0 + Alembic (마이그레이션) |
| 인증     | 간단 PIN/비밀번호 (JWT 토큰)              |
| 컨테이너   | Docker + Docker Compose           |
| CI/CD  | GitHub Actions                    |
| 배포     | 자체 서버 (Docker)                    |

---

## 3. 기능 명세

### 3.1 MVP 핵심 기능

#### 3.1.1 수입/지출 기록
- 거래 내역 CRUD (생성, 조회, 수정, 삭제)
- 거래 유형: 수입(INCOME) / 지출(EXPENSE)
- 필수 필드: 금액, 날짜, 카테고리, 통화
- 선택 필드: 메모, 고정 여부(월 고정 수입/지출 표시)

#### 3.1.2 예산 설정/추적
- **월별 총 예산** 설정
- **카테고리별 예산** 설정
- 예산 대비 실제 지출 비교 조회
- 예산 초과 시 경고 데이터 제공

#### 3.1.3 자산 관리
자산 유형:

| 유형 | 설명 | 이율 적용 |
|------|------|----------|
| CASH | 현금/예금 | 선택적 |
| STOCK | 주식/펀드 | 예상 수익률 |
| OTHER | 기타 (차량, 귀금속, 암호화폐 등) | 선택적 |

각 자산별 필드:
- 자산명, 유형, 현재 가치, 통화
- 예상 연이율 (%) - 복리 계산용
- 메모

#### 3.1.4 투자 수익 계산
- **복리 계산** (월복리)
- 공식: `미래가치 = 현재가치 × (1 + 월이율)^개월수`
- 월이율 = 연이율 / 12

#### 3.1.5 N월 후 자산 예측
예측 공식:
```
N월 후 총자산 = Σ(각 자산의 복리 성장)
              + Σ(월 고정 수입 × N)
              - Σ(월 고정 지출 × N)
              - (월 평균 지출 × N)
```

입력 파라미터:
- N: 예측할 개월 수

출력:
- 월별 예상 자산 배열 (그래프용)
- 최종 예상 총자산

#### 3.1.6 카테고리 관리
- **기본 카테고리** 제공 (시스템 정의)
- **사용자 정의 카테고리** 추가/수정/삭제

기본 카테고리 예시:

| 유형 | 카테고리 |
|------|----------|
| 수입 | 급여, 보너스, 투자수익, 기타수입 |
| 지출 | 식비, 교통비, 주거비, 통신비, 의료비, 교육비, 여가, 쇼핑, 기타지출 |

#### 3.1.7 다중 통화 지원
- 지원 통화: KRW, USD, JPY, EUR 등
- 각 거래/자산별 통화 지정
- 리포트 시 기준 통화로 환산 (환율 API 또는 수동 입력)

### 3.2 리포트/통계 API

| 리포트 | 설명 | 엔드포인트 |
|--------|------|-----------|
| 월별 수입/지출 추이 | 최근 N개월 수입/지출 합계 | `GET /api/reports/monthly-trend` |
| 카테고리별 지출 비율 | 특정 기간 카테고리별 지출 비율 | `GET /api/reports/category-ratio` |
| 예산 대비 실제 지출 | 월별 예산 vs 실제 비교 | `GET /api/reports/budget-vs-actual` |
| N월 후 자산 예측 | 미래 자산 시뮬레이션 | `GET /api/reports/asset-forecast` |

### 3.3 후순위 기능
- 데이터 내보내기/백업 (CSV/JSON)

### 3.4 제외 기능 (구현하지 않음)
- 정기 거래 자동화
- 다중 사용자 권한 관리
- 은행 계좌 연동 (오픈뱅킹)
- 영수증 OCR
- 부동산 자산 관리

---

## 4. 데이터 모델

### 4.1 ERD 개요

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│    User     │     │  Category   │     │   Currency  │
├─────────────┤     ├─────────────┤     ├─────────────┤
│ id (PK)     │     │ id (PK)     │     │ code (PK)   │
│ pin_hash    │     │ name        │     │ name        │
│ created_at  │     │ type        │     │ symbol      │
│ updated_at  │     │ is_system   │     │ exchange_rate│
└─────────────┘     │ user_id(FK) │     └─────────────┘
       │            └─────────────┘
       │                   │
       ▼                   ▼
┌─────────────────────────────────────┐
│            Transaction              │
├─────────────────────────────────────┤
│ id (PK)                             │
│ user_id (FK)                        │
│ category_id (FK)                    │
│ type (INCOME/EXPENSE)               │
│ amount                              │
│ currency_code (FK)                  │
│ date                                │
│ memo                                │
│ is_fixed (월 고정 여부)              │
│ created_at                          │
│ updated_at                          │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│              Asset                  │
├─────────────────────────────────────┤
│ id (PK)                             │
│ user_id (FK)                        │
│ name                                │
│ type (CASH/STOCK/OTHER)             │
│ current_value                       │
│ currency_code (FK)                  │
│ annual_rate (연이율 %)               │
│ memo                                │
│ created_at                          │
│ updated_at                          │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│              Budget                 │
├─────────────────────────────────────┤
│ id (PK)                             │
│ user_id (FK)                        │
│ category_id (FK, nullable)          │
│ year_month (YYYY-MM)                │
│ amount                              │
│ currency_code (FK)                  │
│ created_at                          │
│ updated_at                          │
└─────────────────────────────────────┘
```

### 4.2 테이블 상세

#### User
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | UUID | Primary Key |
| pin_hash | VARCHAR(255) | PIN 해시값 |
| default_currency | VARCHAR(3) | 기본 통화 코드 |
| created_at | TIMESTAMP | 생성일시 |
| updated_at | TIMESTAMP | 수정일시 |

#### Category
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | UUID | Primary Key |
| user_id | UUID | FK (nullable, 시스템 카테고리는 null) |
| name | VARCHAR(50) | 카테고리명 |
| type | ENUM | INCOME / EXPENSE |
| is_system | BOOLEAN | 시스템 기본 카테고리 여부 |
| icon | VARCHAR(50) | 아이콘 이름 (선택) |
| created_at | TIMESTAMP | 생성일시 |

#### Transaction
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | UUID | Primary Key |
| user_id | UUID | FK → User |
| category_id | UUID | FK → Category |
| type | ENUM | INCOME / EXPENSE |
| amount | DECIMAL(15,2) | 금액 |
| currency_code | VARCHAR(3) | 통화 코드 |
| date | DATE | 거래 날짜 |
| memo | TEXT | 메모 (선택) |
| is_fixed | BOOLEAN | 월 고정 거래 여부 |
| created_at | TIMESTAMP | 생성일시 |
| updated_at | TIMESTAMP | 수정일시 |

#### Asset
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | UUID | Primary Key |
| user_id | UUID | FK → User |
| name | VARCHAR(100) | 자산명 |
| type | ENUM | CASH / STOCK / OTHER |
| current_value | DECIMAL(15,2) | 현재 가치 |
| currency_code | VARCHAR(3) | 통화 코드 |
| annual_rate | DECIMAL(5,2) | 연이율 (%) |
| memo | TEXT | 메모 (선택) |
| created_at | TIMESTAMP | 생성일시 |
| updated_at | TIMESTAMP | 수정일시 |

#### Budget
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | UUID | Primary Key |
| user_id | UUID | FK → User |
| category_id | UUID | FK → Category (nullable = 총 예산) |
| year_month | VARCHAR(7) | YYYY-MM 형식 |
| amount | DECIMAL(15,2) | 예산 금액 |
| currency_code | VARCHAR(3) | 통화 코드 |
| created_at | TIMESTAMP | 생성일시 |
| updated_at | TIMESTAMP | 수정일시 |

#### Currency
| 컬럼 | 타입 | 설명 |
|------|------|------|
| code | VARCHAR(3) | Primary Key (KRW, USD 등) |
| name | VARCHAR(50) | 통화명 |
| symbol | VARCHAR(5) | 기호 (₩, $, ¥ 등) |
| exchange_rate | DECIMAL(10,4) | 기준 통화 대비 환율 |
| updated_at | TIMESTAMP | 환율 갱신일시 |

---

## 5. API 명세

### 5.1 인증 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/auth/register` | 사용자 등록 (PIN 설정) |
| POST | `/api/auth/login` | 로그인 (JWT 발급) |
| POST | `/api/auth/refresh` | 토큰 갱신 |
| PUT | `/api/auth/pin` | PIN 변경 |

### 5.2 거래 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/transactions` | 거래 목록 조회 (필터, 페이징) |
| GET | `/api/transactions/{id}` | 거래 상세 조회 |
| POST | `/api/transactions` | 거래 등록 |
| PUT | `/api/transactions/{id}` | 거래 수정 |
| DELETE | `/api/transactions/{id}` | 거래 삭제 |
| GET | `/api/transactions/fixed` | 고정 거래 목록 조회 |

### 5.3 자산 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/assets` | 자산 목록 조회 |
| GET | `/api/assets/{id}` | 자산 상세 조회 |
| POST | `/api/assets` | 자산 등록 |
| PUT | `/api/assets/{id}` | 자산 수정 |
| DELETE | `/api/assets/{id}` | 자산 삭제 |
| GET | `/api/assets/summary` | 자산 총계 요약 |

### 5.4 예산 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/budgets` | 예산 목록 조회 |
| GET | `/api/budgets/{year-month}` | 특정 월 예산 조회 |
| POST | `/api/budgets` | 예산 설정 |
| PUT | `/api/budgets/{id}` | 예산 수정 |
| DELETE | `/api/budgets/{id}` | 예산 삭제 |

### 5.5 카테고리 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/categories` | 카테고리 목록 조회 |
| POST | `/api/categories` | 사용자 카테고리 추가 |
| PUT | `/api/categories/{id}` | 카테고리 수정 |
| DELETE | `/api/categories/{id}` | 카테고리 삭제 |

### 5.6 리포트 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/reports/monthly-trend` | 월별 수입/지출 추이 |
| GET | `/api/reports/category-ratio` | 카테고리별 지출 비율 |
| GET | `/api/reports/budget-vs-actual` | 예산 대비 실제 지출 |
| GET | `/api/reports/asset-forecast` | N월 후 자산 예측 |

### 5.7 통화 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/currencies` | 지원 통화 목록 |
| PUT | `/api/currencies/{code}/rate` | 환율 수동 업데이트 |

---

## 6. 자산 예측 알고리즘

### 6.1 입력 데이터
```python
class ForecastInput:
    months: int  # 예측 개월 수 (N)
    base_currency: str  # 결과 통화
```

### 6.2 계산 로직
```python
def calculate_asset_forecast(user_id: UUID, months: int) -> List[MonthlyForecast]:
    # 1. 현재 총 자산 조회 (통화 환산)
    assets = get_user_assets(user_id)

    # 2. 월 고정 수입/지출 조회
    fixed_income = get_fixed_transactions(user_id, type=INCOME)
    fixed_expense = get_fixed_transactions(user_id, type=EXPENSE)

    # 3. 최근 6개월 평균 지출 계산 (고정 지출 제외)
    avg_variable_expense = calculate_avg_variable_expense(user_id, months=6)

    # 4. 월별 예측 계산
    forecasts = []
    for month in range(1, months + 1):
        # 각 자산의 복리 성장
        asset_value = sum(
            asset.value * (1 + asset.monthly_rate) ** month
            for asset in assets
        )

        # 누적 현금 흐름
        cash_flow = (fixed_income - fixed_expense - avg_variable_expense) * month

        total = asset_value + cash_flow
        forecasts.append(MonthlyForecast(month=month, value=total))

    return forecasts
```

### 6.3 출력 데이터
```json
{
  "base_currency": "KRW",
  "current_total_assets": 50000000,
  "forecast_months": 12,
  "monthly_fixed_income": 5000000,
  "monthly_fixed_expense": 1500000,
  "monthly_avg_variable_expense": 2000000,
  "forecasts": [
    { "month": 1, "projected_assets": 51600000 },
    { "month": 2, "projected_assets": 53220000 },
    ...
    { "month": 12, "projected_assets": 70500000 }
  ]
}
```

---

## 7. 프로젝트 구조

```
home-finance-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 앱 진입점
│   ├── config.py               # 설정 관리
│   ├── database.py             # DB 연결
│   │
│   ├── models/                 # SQLAlchemy 모델
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── transaction.py
│   │   ├── asset.py
│   │   ├── budget.py
│   │   ├── category.py
│   │   └── currency.py
│   │
│   ├── schemas/                # Pydantic 스키마
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── transaction.py
│   │   ├── asset.py
│   │   ├── budget.py
│   │   ├── category.py
│   │   ├── currency.py
│   │   └── report.py
│   │
│   ├── api/                    # API 라우터
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── transactions.py
│   │   ├── assets.py
│   │   ├── budgets.py
│   │   ├── categories.py
│   │   ├── currencies.py
│   │   └── reports.py
│   │
│   ├── services/               # 비즈니스 로직
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── transaction_service.py
│   │   ├── asset_service.py
│   │   ├── budget_service.py
│   │   ├── forecast_service.py # 자산 예측 로직
│   │   └── report_service.py
│   │
│   └── utils/                  # 유틸리티
│       ├── __init__.py
│       ├── security.py         # PIN 해싱, JWT
│       └── currency.py         # 환율 변환
│
├── alembic/                    # DB 마이그레이션
│   ├── versions/
│   └── env.py
│
├── tests/                      # 테스트
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_transactions.py
│   ├── test_assets.py
│   ├── test_budgets.py
│   └── test_reports.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── alembic.ini
├── .env.example
├── .github/
│   └── workflows/
│       └── deploy.yml          # GitHub Actions
└── README.md
```

---

## 8. 배포 구성

### 8.1 Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/home_finance
    depends_on:
      - db

  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=home_finance

volumes:
  postgres_data:
```

### 8.2 GitHub Actions 배포 플로우
1. `main` 브랜치 푸시 시 트리거
2. Docker 이미지 빌드
3. 자체 서버로 SSH 배포
4. Docker Compose 재시작

---

## 9. 보안 고려사항

| 항목 | 구현 방식 |
|------|----------|
| PIN 저장 | bcrypt 해싱 |
| 인증 | JWT (Access Token + Refresh Token) |
| HTTPS | 리버스 프록시 (Nginx) 레벨에서 처리 |
| SQL Injection | SQLAlchemy ORM 사용 |
| CORS | 허용 도메인 명시 |

---

## 10. 개발 마일스톤

| 단계 | 내용 | 산출물 |
|------|------|--------|
| 1 | 프로젝트 초기화 + DB 설정 | Docker, DB 마이그레이션 |
| 2 | 인증 API | 로그인, JWT |
| 3 | 거래/카테고리 CRUD | 수입/지출 기록 |
| 4 | 자산 관리 API | 자산 CRUD |
| 5 | 예산 관리 API | 예산 설정/조회 |
| 6 | 리포트 API | 통계, 그래프 데이터 |
| 7 | 자산 예측 기능 | 핵심 알고리즘 |
| 8 | 다중 통화 지원 | 환율 변환 |
| 9 | 테스트 + 배포 | CI/CD 파이프라인 |

---

## 부록 A: 기본 카테고리 시드 데이터

```sql
-- 수입 카테고리
INSERT INTO categories (id, name, type, is_system) VALUES
  (uuid_generate_v4(), '급여', 'INCOME', true),
  (uuid_generate_v4(), '보너스', 'INCOME', true),
  (uuid_generate_v4(), '투자수익', 'INCOME', true),
  (uuid_generate_v4(), '기타수입', 'INCOME', true);

-- 지출 카테고리
INSERT INTO categories (id, name, type, is_system) VALUES
  (uuid_generate_v4(), '식비', 'EXPENSE', true),
  (uuid_generate_v4(), '교통비', 'EXPENSE', true),
  (uuid_generate_v4(), '주거비', 'EXPENSE', true),
  (uuid_generate_v4(), '통신비', 'EXPENSE', true),
  (uuid_generate_v4(), '의료비', 'EXPENSE', true),
  (uuid_generate_v4(), '교육비', 'EXPENSE', true),
  (uuid_generate_v4(), '여가', 'EXPENSE', true),
  (uuid_generate_v4(), '쇼핑', 'EXPENSE', true),
  (uuid_generate_v4(), '기타지출', 'EXPENSE', true);
```

## 부록 B: 기본 통화 시드 데이터

```sql
INSERT INTO currencies (code, name, symbol, exchange_rate) VALUES
  ('KRW', '대한민국 원', '₩', 1.0000),
  ('USD', '미국 달러', '$', 1350.0000),
  ('JPY', '일본 엔', '¥', 9.0000),
  ('EUR', '유로', '€', 1450.0000),
  ('CNY', '중국 위안', '¥', 185.0000);
```
