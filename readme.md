# FastAPI Posts API

A REST API learning project using FastAPI, SQLAlchemy, Pydantic v2, SQLite/PostgreSQL, JWT authentication and Alembic.

## Features
- User registration with hashed passwords and duplicate-email protection
- OAuth2 password flow with JWT access tokens
- Post create/read/partial-update/delete operations
- Post ownership authorization
- Pagination and title search
- Add/remove votes with duplicate-vote protection
- Health endpoint, OpenAPI docs, automated tests and GitHub Actions CI

## Local setup
Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`. SQLite is the default, so PostgreSQL is not required for local learning. To use PostgreSQL, set:
```text
DATABASE_URL=postgresql+psycopg2://username:password@localhost:5432/fastapi_posts
```
Set a strong random `SECRET_KEY` before deployment. Do not commit `.env`.

## Database migrations
```bash
alembic upgrade head
```
After changing SQLAlchemy models:
```bash
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
```

## Run
```bash
uvicorn app.main:app --reload
```
Docs: http://127.0.0.1:8000/docs  
Health: http://127.0.0.1:8000/health

## API endpoints
All application routes are under `/api/v1`.

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/users/` | No | Register |
| GET | `/users/{user_id}` | No | Public user details |
| GET | `/users/me` | Bearer | Current user |
| POST | `/auth/token` | No | Login |
| GET | `/posts/?offset=0&limit=10&search=text` | No | List/search |
| GET | `/posts/mine` | Bearer | Your posts |
| POST | `/posts/` | Bearer | Create post |
| GET | `/posts/{post_id}` | No | Read post |
| PATCH | `/posts/{post_id}` | Owner | Partial update |
| DELETE | `/posts/{post_id}` | Owner | Delete |
| POST | `/votes/` | Bearer | Add/remove vote |

Login expects form fields `username` (email) and `password`. Vote JSON: `{"post_id": 1, "direction": 1}` adds a vote; direction `0` removes it.

## Tests
```bash
pytest
```
The integration tests use isolated in-memory SQLite and do not need a PostgreSQL server.

## Project structure
```text
app/
  main.py          # App setup, middleware, routes, health check
  config.py        # Environment settings
  database.py      # SQLAlchemy engine, sessions, DB dependency
  models.py        # Database tables and relationships
  schemas.py       # Pydantic request/response validation
  oauth2.py        # JWT and authenticated-user dependency
  utils.py         # Password hashing
  routers/         # Auth, users, posts and votes
tests/             # API integration tests
alembic/           # Database migrations
.github/workflows/ # CI pipeline
```

## Important design decisions
- Routers handle HTTP requests; models define persisted data; schemas validate and serialize API data.
- A database session is created per request and always closed.
- Passwords are never returned by API response schemas.
- Ownership is checked before update/delete operations.
- The app does not create tables automatically at startup. Alembic controls schema changes.
- The example secret and wildcard CORS policy are development defaults. Restrict origins and use managed secrets/HTTPS in production.
