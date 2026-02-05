<!-- Generated: 2026-02-05 | Updated: 2026-02-05 -->

# home-finance

## Purpose

가정의 재무 상태를 종합적으로 관리하고 미래 자산을 예측하는 웹 애플리케이션. Python FastAPI 백엔드와 React TypeScript 프론트엔드로 구성된 모노레포 구조.

## Key Files

| File | Description |
|------|-------------|
| `BACKEND-SPEC.md` | 백엔드 API 전체 사양서 (데이터 모델, API 명세, 알고리즘) |
| `USAGE.md` | API 사용 가이드 |
| `README.md` | 프로젝트 소개 및 시작 가이드 |
| `docker-compose.yml` | Docker 컨테이너 오케스트레이션 |
| `Dockerfile` | API 서버 Docker 이미지 정의 |
| `requirements.txt` | Python 의존성 |
| `alembic.ini` | Alembic 마이그레이션 설정 |
| `.env.example` | 환경 변수 템플릿 |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `app/` | FastAPI 백엔드 애플리케이션 코드 (see `app/AGENTS.md`) |
| `frontend/` | React TypeScript 프론트엔드 (see `frontend/AGENTS.md`) |
| `alembic/` | 데이터베이스 마이그레이션 스크립트 (see `alembic/AGENTS.md`) |
| `tests/` | 백엔드 테스트 스위트 (see `tests/AGENTS.md`) |
| `.github/` | GitHub Actions CI/CD 워크플로우 (see `.github/AGENTS.md`) |

## For AI Agents

### Working In This Directory

- 프로젝트 루트에서는 설정 파일만 수정
- 코드 변경은 `app/` 또는 `frontend/` 내에서 진행
- `BACKEND-SPEC.md`를 참고하여 API 규격 준수

### Testing Requirements

```bash
# 백엔드 테스트
pytest

# 프론트엔드 테스트
cd frontend && npm test
```

### Common Patterns

- 백엔드: Layered Architecture (API → Service → Model)
- 인증: JWT 토큰 기반 (PIN 로그인)
- 데이터 검증: Pydantic 스키마
- 통화 환산: 기준 통화(KRW) 대비 환율 적용

### Key Business Logic

1. **N월 후 자산 예측**: 복리 계산 + 고정 수입/지출 + 평균 변동 지출
2. **예산 관리**: 월별 총 예산 및 카테고리별 예산 설정
3. **다중 통화**: KRW, USD, JPY, EUR, CNY 지원

## Dependencies

### Backend (Python)
- FastAPI - 웹 프레임워크
- SQLAlchemy 2.0 - ORM
- Alembic - 마이그레이션
- PostgreSQL 15+ - 데이터베이스
- bcrypt - PIN 해싱
- PyJWT - 토큰 인증

### Frontend (React)
- React 18 - UI 프레임워크
- TypeScript - 타입 안전성
- Vite - 빌드 도구

### Infrastructure
- Docker & Docker Compose
- GitHub Actions (CI/CD)

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (React)                  │
│                   localhost:5173                     │
└─────────────────────┬───────────────────────────────┘
                      │ HTTP/REST
┌─────────────────────▼───────────────────────────────┐
│                  Backend (FastAPI)                   │
│                   localhost:8000                     │
├─────────────────────────────────────────────────────┤
│  API Layer    │  Service Layer  │  Model Layer      │
│  (Routers)    │  (Business)     │  (SQLAlchemy)     │
└─────────────────────┬───────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│                PostgreSQL Database                   │
│                   localhost:5432                     │
└─────────────────────────────────────────────────────┘
```

<!-- MANUAL: Any manually added notes below this line are preserved on regeneration -->
