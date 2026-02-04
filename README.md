# Home Finance Backend API

가정 재무 관리 웹앱 백엔드 API

## Requirements

- Python 3.13+
- PostgreSQL 15+
- Docker & Docker Compose

## Setup

1. Clone the repository
2. Copy `.env.example` to `.env` and update values:
   ```bash
   cp .env.example .env
   ```

3. Run with Docker Compose:
   ```bash
   docker-compose up -d
   ```

4. Access the API:
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## Development

1. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run locally:
   ```bash
   uvicorn app.main:app --reload
   ```

## Project Structure

```
home-finance/
├── app/
│   ├── api/          # API endpoints
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic schemas
│   ├── services/     # Business logic
│   ├── utils/        # Utility functions
│   ├── config.py     # Configuration
│   ├── database.py   # Database setup
│   └── main.py       # FastAPI application
├── alembic/          # Database migrations
├── tests/            # Test suite
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Testing

```bash
pytest
```

## Database Migrations

```bash
# Generate migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```
