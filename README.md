# Bank Dashboard - Backend API

FastAPI backend service for the Bank Dashboard application. Provides REST API endpoints for transaction management, analytics, and bank data.

## Tech Stack

- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **Uvicorn** - ASGI server

## Project Structure

```
backend/
├── app/
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── routers/         # API endpoints
│   ├── services/        # Business logic
│   ├── config.py        # Configuration
│   ├── database.py      # Database setup
│   └── main.py          # Application entry point
├── tests/               # Unit and integration tests
├── Dockerfile           # Container definition
└── requirements.txt     # Python dependencies
```

## Setup

### Local Development

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your database credentials

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

```bash
# Using docker-compose (from project root)
docker-compose up backend

# Or build and run directly
docker build -t bank-backend .
docker run -p 8000:8000 bank-backend
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Related Repositories

- **Frontend**: bank-dashboard-frontend
- **Commons**: bank-dashboard-commons (shared resources)
