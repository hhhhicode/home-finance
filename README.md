# Home Finance - 가정 재무 관리 웹앱

가정의 재무 상태를 종합적으로 관리하고, 미래 자산을 예측할 수 있는 웹 애플리케이션입니다.

## 프로젝트 소개

**Home Finance**는 개인 및 가족 단위(1~5명)의 재무 관리를 위한 올인원 솔루션입니다.

### 주요 기능
- **거래 내역 관리**: 수입/지출 기록 및 조회
- **예산 관리**: 월별 및 카테고리별 예산 설정 및 추적
- **자산 예측**: 현재 자산, 투자 수익(복리), 고정 수입/지출을 반영한 N월 후 자산 시뮬레이션
- **다중 사용자**: PIN 기반 간편 인증으로 가족 공동 관리 지원

---

## 기술 스택

### 백엔드
| 기술 | 설명 |
|------|------|
| **FastAPI** | 고성능 Python 웹 프레임워크 |
| **SQLAlchemy 2.0+** | 비동기 ORM (Async) |
| **Alembic** | 데이터베이스 마이그레이션 관리 |
| **Uvicorn** | ASGI 서버 |
| **Pydantic** | 데이터 검증 및 직렬화 |
| **Python-Jose** | JWT 인증 |

### 프론트엔드
| 기술 | 설명 |
|------|------|
| **React 19** | UI 라이브러리 |
| **TypeScript** | 타입 안전성 |
| **Vite** | 빠른 빌드 도구 |
| **Tailwind CSS v4** | 유틸리티 기반 CSS 프레임워크 |
| **Axios** | HTTP 클라이언트 |
| **React Router** | 클라이언트 라우팅 |
| **Recharts** | 데이터 시각화 |

### 데이터베이스
- **개발**: SQLite
- **프로덕션**: PostgreSQL 15+

---

## 시스템 요구사항

### 필수 설치
- **Python**: 3.11 이상
- **Node.js**: 20 이상
- **npm**: 10 이상 또는 **yarn**

### 선택 설치
- **PostgreSQL**: 프로덕션 환경에서만 필요
- **Docker**: 컨테이너 기반 배포

---

## 로컬 설정 및 실행

### 1. 프로젝트 클론

```bash
git clone <repository-url>
cd E:\code\home-finance
```

### 2. 백엔드 설정

#### 2.1 Python 가상환경 생성 및 활성화

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 2.2 의존성 설치

```bash
pip install -r requirements.txt
```

#### 2.3 환경변수 설정

`.env` 파일을 프로젝트 루트에 생성합니다:

```bash
# 데이터베이스 URL (로컬 개발용)
DATABASE_URL=sqlite+aiosqlite:///./home_finance.db

# 보안 설정
SECRET_KEY=your-secret-key-here-min-32-characters

# 토큰 만료 설정
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS 설정 (프론트엔드 주소)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**참고**: `.env.example`을 참조하여 작성할 수 있습니다.

#### 2.4 데이터베이스 마이그레이션

```bash
alembic upgrade head
```

#### 2.5 백엔드 서버 실행

```bash
uvicorn app.main:app --reload
```

백엔드 서버가 시작되면 다음 주소에서 접근 가능합니다:
- **API 서버**: http://localhost:8000
- **Swagger UI (API 문서)**: http://localhost:8000/docs
- **ReDoc (API 문서)**: http://localhost:8000/redoc

### 3. 프론트엔드 설정

#### 3.1 프로젝트 이동

```bash
cd frontend
```

#### 3.2 의존성 설치

```bash
npm install
```

또는 yarn 사용:
```bash
yarn install
```

#### 3.3 개발 서버 실행

```bash
npm run dev
```

또는 yarn 사용:
```bash
yarn dev
```

프론트엔드가 시작되면 다음 주소에서 접근 가능합니다:
- **웹앱**: http://localhost:5173

---

## 프로젝트 구조

```
home-finance/
├── app/                           # 백엔드 메인 디렉토리
│   ├── main.py                    # FastAPI 애플리케이션 진입점
│   ├── config.py                  # 환경 변수 및 설정
│   ├── database.py                # 데이터베이스 연결 설정
│   ├── api/                       # API 라우터
│   │   ├── auth.py               # 인증 엔드포인트
│   │   ├── transactions.py       # 거래 내역 엔드포인트
│   │   ├── budgets.py            # 예산 관리 엔드포인트
│   │   └── assets.py             # 자산 예측 엔드포인트
│   ├── models/                    # SQLAlchemy 데이터베이스 모델
│   ├── schemas/                   # Pydantic 요청/응답 스키마
│   ├── services/                  # 비즈니스 로직
│   └── utils/                     # 유틸리티 함수 (인증, 암호화 등)
│
├── frontend/                      # 프론트엔드 메인 디렉토리
│   ├── src/
│   │   ├── components/           # React 컴포넌트
│   │   ├── pages/                # 페이지 컴포넌트
│   │   ├── services/             # API 호출 서비스
│   │   ├── hooks/                # Custom React Hooks
│   │   ├── utils/                # 유틸리티 함수
│   │   └── App.tsx               # 메인 애플리케이션
│   ├── public/                    # 정적 파일
│   ├── package.json               # npm 의존성
│   ├── tsconfig.json              # TypeScript 설정
│   ├── vite.config.ts            # Vite 설정
│   └── tailwind.config.js        # Tailwind CSS 설정
│
├── alembic/                       # 데이터베이스 마이그레이션
│   ├── versions/                 # 마이그레이션 파일
│   └── env.py                    # Alembic 환경 설정
│
├── tests/                         # 테스트 디렉토리
│   ├── test_auth.py              # 인증 테스트
│   ├── test_transactions.py      # 거래 관련 테스트
│   └── test_budgets.py           # 예산 관련 테스트
│
├── requirements.txt               # Python 의존성
├── alembic.ini                    # Alembic 설정 파일
├── docker-compose.yml             # Docker Compose 설정
├── Dockerfile                     # Docker 이미지 빌드
└── README.md                      # 본 파일
```

---

## 환경변수 상세 설명

| 환경변수 | 값 예시 | 설명 |
|---------|--------|------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./home_finance.db` | 데이터베이스 연결 문자열. SQLite (로컬) 또는 PostgreSQL (프로덕션) |
| `SECRET_KEY` | `your-secret-key-min-32-chars` | JWT 서명용 비밀 키 (최소 32자) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | 액세스 토큰 만료 시간 (분) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | 리프레시 토큰 만료 시간 (일) |
| `CORS_ORIGINS` | `http://localhost:5173` | CORS 허용 출처 (쉼표로 구분) |

### 프로덕션 환경 설정 예시

PostgreSQL을 사용하는 경우:

```bash
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/home_finance
SECRET_KEY=production-secret-key-with-strong-random-chars
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=14
CORS_ORIGINS=https://yourdomain.com
```

---

## 주요 엔드포인트

### 인증 (Auth)

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| `POST` | `/api/auth/login` | PIN으로 로그인 |
| `POST` | `/api/auth/refresh` | 토큰 갱신 |
| `POST` | `/api/auth/logout` | 로그아웃 |

### 거래 (Transactions)

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| `GET` | `/api/transactions` | 거래 내역 조회 (필터/페이징 지원) |
| `POST` | `/api/transactions` | 새 거래 생성 |
| `GET` | `/api/transactions/{id}` | 특정 거래 조회 |
| `PUT` | `/api/transactions/{id}` | 거래 수정 |
| `DELETE` | `/api/transactions/{id}` | 거래 삭제 |

### 예산 (Budgets)

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| `GET` | `/api/budgets` | 예산 설정 조회 |
| `POST` | `/api/budgets` | 예산 생성 |
| `PUT` | `/api/budgets/{id}` | 예산 수정 |
| `DELETE` | `/api/budgets/{id}` | 예산 삭제 |

### 자산 예측 (Assets)

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| `GET` | `/api/assets/summary` | 현재 자산 요약 |
| `POST` | `/api/assets/forecast` | N월 후 자산 예측 |

더 자세한 API 문서는 http://localhost:8000/docs를 참조하세요.

---

## 개발 워크플로우

### 1. 새 기능 추가

```bash
# 1. 백엔드 브랜치 생성
git checkout -b feature/new-feature

# 2. 모델 정의 (app/models/)
# 3. 마이그레이션 생성
alembic revision --autogenerate -m "Add new feature"

# 4. 마이그레이션 실행
alembic upgrade head

# 5. 스키마 정의 (app/schemas/)
# 6. 비즈니스 로직 구현 (app/services/)
# 7. API 라우트 추가 (app/api/)

# 8. 테스트 작성 및 실행
pytest

# 9. 커밋 및 푸시
git add .
git commit -m "Add new feature"
git push origin feature/new-feature
```

### 2. 프론트엔드 개발

```bash
# 1. 브랜치 생성
git checkout -b feature/new-ui

# 2. 컴포넌트 개발 (frontend/src/components/)
# 3. 페이지 추가 (frontend/src/pages/)
# 4. API 서비스 추가 (frontend/src/services/)

# 5. 개발 서버에서 테스트
npm run dev

# 6. 빌드 및 타입 체크
npm run build

# 7. 커밋 및 푸시
git add .
git commit -m "Add new UI feature"
git push origin feature/new-ui
```

### 3. 테스트 실행

```bash
# 백엔드 테스트
pytest

# 커버리지 리포트
pytest --cov=app tests/

# 프론트엔드 린트
cd frontend
npm run lint
```

---

## 데이터베이스 마이그레이션

### 새 마이그레이션 생성

```bash
# 자동으로 모델 변경사항을 감지하여 마이그레이션 생성
alembic revision --autogenerate -m "Add new table or column"
```

### 마이그레이션 적용

```bash
# 최신 버전으로 업그레이드
alembic upgrade head

# 특정 버전으로 다운그레이드
alembic downgrade -1
```

### 마이그레이션 상태 확인

```bash
alembic current
alembic history
```

---

## 빌드 및 배포

### 프론트엔드 빌드

```bash
cd frontend
npm run build
# dist/ 디렉토리에 빌드 파일 생성
```

### Docker를 사용한 배포

```bash
# Docker 이미지 빌드
docker build -t home-finance:latest .

# Docker Compose로 전체 스택 실행
docker-compose up -d
```

---

## 인증 설명

Home Finance는 PIN 기반 간편 인증을 사용합니다.

### 로그인 플로우

1. 사용자가 PIN 입력
2. 서버에서 PIN 검증
3. JWT 토큰 발급 (액세스 + 리프레시)
4. 클라이언트에서 토큰 저장 및 사용

### 토큰 관리

- **액세스 토큰**: 30분 (API 요청 시 사용)
- **리프레시 토큰**: 7일 (새 액세스 토큰 발급 시 사용)

액세스 토큰 만료 시 리프레시 토큰으로 새 토큰을 자동 갱신합니다.

---

## 문제 해결

### 포트 충돌

포트 8000(백엔드) 또는 5173(프론트엔드)가 이미 사용 중인 경우:

```bash
# 백엔드 포트 변경
uvicorn app.main:app --reload --port 8001

# 프론트엔드 포트 변경
npm run dev -- --port 5174
```

### 데이터베이스 리셋

개발 중 데이터베이스를 초기화해야 하는 경우:

```bash
# SQLite 데이터베이스 파일 삭제
rm home_finance.db

# 마이그레이션 재실행
alembic upgrade head
```

### 의존성 문제

의존성 설치 중 문제 발생 시:

```bash
# Python 캐시 삭제 및 재설치
pip cache purge
pip install -r requirements.txt --force-reinstall

# npm 캐시 삭제 및 재설치
cd frontend
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### CORS 오류

프론트엔드에서 백엔드 API 호출 시 CORS 오류 발생:

1. `.env` 파일의 `CORS_ORIGINS` 확인
2. 프론트엔드 URL이 포함되어 있는지 확인
3. 예: `CORS_ORIGINS=http://localhost:5173`

---

## 기여 가이드

### 코드 스타일

- **Python**: PEP 8
- **TypeScript/JavaScript**: ESLint 설정 준수
- **Git**: Conventional Commits 규칙 따르기

### PR 체크리스트

- [ ] 관련 테스트 작성 및 통과
- [ ] 백엔드: 타입 체크 통과 (`mypy` 등)
- [ ] 프론트엔드: 린트 통과 (`npm run lint`)
- [ ] 커밋 메시지가 명확함
- [ ] 문서 업데이트 완료

---

## 라이선스

[라이선스 정보 추가]

---

## 추가 리소스

- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [React 공식 문서](https://react.dev/)
- [SQLAlchemy 공식 문서](https://docs.sqlalchemy.org/)
- [Tailwind CSS 공식 문서](https://tailwindcss.com/)

---

## 연락처 및 지원

문제 또는 제안사항이 있으면 이슈를 등록하거나 메일로 연락해주세요.

**마지막 업데이트**: 2026년 2월
