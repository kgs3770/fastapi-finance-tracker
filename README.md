# Personal Finance Tracker

A JWT-authenticated personal finance API built with **FastAPI**, **SQLAlchemy**,
and **SQLite**. Track income and expenses, organise them with categories, and
get monthly summaries — all through a clean, tested REST API.

[![CI](https://github.com/kgs3770/fastapi-finance-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/kgs3770/fastapi-finance-tracker/actions/workflows/ci.yml)

## Features

- **Authentication** — email/password registration, bcrypt password hashing,
  JWT (HS256) access tokens, OAuth2 password flow
- **Transactions** — create, read, update and delete income/expense entries
- **Categories** — per-user categories, scoped so users only see their own data
- **Filtering & pagination** — filter by kind, category and date range;
  `skip` / `limit` pagination (max 100 per page)
- **Monthly summaries** — total income, total expense, balance, transaction
  count and a per-category breakdown
- **Validation** — Pydantic v2 schemas: positive amounts, `income|expense`
  only, email format, minimum password length
- **Tests** — 17 pytest tests covering auth, CRUD, ownership, filtering and
  summaries, using an isolated in-memory SQLite database
- **CI** — GitHub Actions runs Ruff and pytest on every push and pull request
- **Docker** — production-style image plus `docker-compose` for one-command runs

## Architecture

```
                    ┌─────────────────────┐
                    │   FastAPI (app/main) │
                    │  routers: auth,      │
                    │  categories,          │
                    │  transactions, summary│
                    └──────────┬──────────┘
                               │  Depends(get_current_user)
                    ┌──────────▼──────────┐
                    │  SQLAlchemy 2.0 ORM  │
                    │  User · Category ·   │
                    │  Transaction         │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │   SQLite (finance.db)│
                    │   or DATABASE_URL    │
                    └─────────────────────┘
```

```
fastapi-finance-tracker/
├── app/
│   ├── main.py            # App factory, router wiring, /health
│   ├── config.py          # Env-based settings (SECRET_KEY, DATABASE_URL)
│   ├── database.py        # Engine, session factory, get_db dependency
│   ├── models.py          # User, Category, Transaction
│   ├── schemas.py         # Pydantic request/response models
│   ├── security.py        # bcrypt hashing, JWT create/decode
│   ├── auth.py            # get_current_user dependency
│   └── routers/
│       ├── auth.py        # POST /auth/register, POST /auth/login
│       ├── categories.py  # Category CRUD
│       ├── transactions.py# Transaction CRUD, filtering, pagination
│       └── summary.py     # GET /summary/monthly
├── tests/
│   ├── conftest.py        # In-memory DB, TestClient, auth fixtures
│   ├── test_auth.py
│   ├── test_transactions.py
│   └── test_summary.py
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

Every query is scoped by `user_id`, so one user can never read, update or
delete another user's transactions or categories (verified by test).

## Quick start

### Local (Python 3.12+)

```bash
git clone https://github.com/kgs3770/fastapi-finance-tracker.git
cd fastapi-finance-tracker
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open the interactive docs at <http://localhost:8000/docs>.

### Docker

```bash
docker compose up --build
# API at http://localhost:8000
```

### Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `SECRET_KEY` | `dev-secret-key-change-me-in-production` | JWT signing key — **set a long random value in production** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT lifetime |
| `DATABASE_URL` | `sqlite:///./finance.db` | SQLAlchemy URL, e.g. PostgreSQL |

## API examples

Register and log in:

```bash
curl -X POST http://localhost:8000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email": "alice@example.com", "password": "password123"}'

curl -X POST http://localhost:8000/auth/login \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'username=alice@example.com&password=password123'
# {"access_token": "<JWT>", "token_type": "bearer"}
export TOKEN="<JWT>"
```

Create a category and a transaction:

```bash
curl -X POST http://localhost:8000/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name": "Groceries"}'
# {"id": 1, "name": "Groceries", "user_id": 1}

curl -X POST http://localhost:8000/transactions \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"amount": "42.50", "kind": "expense", "date": "2026-01-15",
       "description": "Weekly shop", "category_id": 1}'
```

List with filters and pagination:

```bash
curl "http://localhost:8000/transactions?kind=expense&start_date=2026-01-01&end_date=2026-01-31&skip=0&limit=20" \
  -H "Authorization: Bearer $TOKEN"
```

Monthly summary:

```bash
curl "http://localhost:8000/summary/monthly?year=2026&month=1" \
  -H "Authorization: Bearer $TOKEN"
# {
#   "year": 2026, "month": 1,
#   "total_income": "2000.00", "total_expense": "150.00",
#   "balance": "1850.00", "transaction_count": 3,
#   "by_category": [{"category_id": 1, "category_name": "Groceries",
#                    "total": "120.00", "count": 1}]
# }
```

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/health` | — | Health check |
| `POST` | `/auth/register` | — | Register a user |
| `POST` | `/auth/login` | — | Get a JWT |
| `POST` / `GET` | `/categories` | ✅ | Create / list categories |
| `DELETE` | `/categories/{id}` | ✅ | Delete a category |
| `POST` / `GET` | `/transactions` | ✅ | Create / list (filtered, paginated) |
| `GET` / `PATCH` / `DELETE` | `/transactions/{id}` | ✅ | Read / update / delete one |
| `GET` | `/summary/monthly?year=&month=` | ✅ | Monthly totals + breakdown |

## Running tests

```bash
pip install -r requirements.txt
pytest -v
ruff check app tests
```

Tests run against an isolated in-memory SQLite database, so they never touch
`finance.db`.

## License

MIT — see [LICENSE](LICENSE).
