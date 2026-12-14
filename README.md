# 개인 가계부 API (Personal Finance Tracker)

**FastAPI**, **SQLAlchemy**, **SQLite**로 만든 JWT 인증 기반 개인 가계부 API입니다.
수입과 지출을 기록하고, 카테고리로 분류하고, 월별 요약을 확인할 수 있습니다.
테스트로 검증된 깔끔한 REST API로 제공합니다.

## 주요 기능

- **인증** — 이메일/비밀번호 회원가입, bcrypt 비밀번호 해싱,
  JWT(HS256) 액세스 토큰, OAuth2 password flow
- **거래** — 수입/지출 내역 생성·조회·수정·삭제
- **카테고리** — 사용자별 카테고리, 본인 데이터만 보이도록 범위 제한
- **필터링·페이지네이션** — 종류·카테고리·기간 필터,
  `skip` / `limit` 페이지네이션(페이지당 최대 100개)
- **월별 요약** — 총수입, 총지출, 잔액, 거래 건수, 카테고리별 내역
- **검증** — Pydantic v2 스키마: 양수 금액, `income|expense`만 허용,
  이메일 형식, 최소 비밀번호 길이
- **테스트** — 인증, CRUD, 소유권, 필터, 요약을 다루는 pytest 테스트 17개,
  격리된 인메모리 SQLite 데이터베이스 사용
- **Docker** — 운영용 이미지와 `docker-compose`로 한 번에 실행

## 아키텍처

```
                    ┌─────────────────────┐
                    │   FastAPI (app/main) │
                    │  라우터: auth,       │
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
                    │   또는 DATABASE_URL   │
                    └─────────────────────┘
```

```
fastapi-finance-tracker/
├── app/
│   ├── main.py            # 앱 팩토리, 라우터 연결, /health
│   ├── config.py          # 환경변수 기반 설정 (SECRET_KEY, DATABASE_URL)
│   ├── database.py        # 엔진, 세션 팩토리, get_db 의존성
│   ├── models.py          # User, Category, Transaction
│   ├── schemas.py         # Pydantic 요청/응답 모델
│   ├── security.py        # bcrypt 해싱, JWT 생성/해독
│   ├── auth.py            # get_current_user 의존성
│   └── routers/
│       ├── auth.py        # POST /auth/register, POST /auth/login
│       ├── categories.py  # 카테고리 CRUD
│       ├── transactions.py# 거래 CRUD, 필터링, 페이지네이션
│       └── summary.py     # GET /summary/monthly
├── tests/
│   ├── conftest.py        # 인메모리 DB, TestClient, 인증 픽스처
│   ├── test_auth.py
│   ├── test_transactions.py
│   └── test_summary.py
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

모든 쿼리는 `user_id`로 범위가 제한되어, 다른 사용자의 거래나 카테고리를
읽거나 수정하거나 삭제할 수 없습니다(테스트로 검증).

## 빠른 시작

### 로컬 실행 (Python 3.12+)

```bash
git clone https://github.com/kgs3770/fastapi-finance-tracker.git
cd fastapi-finance-tracker
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

대화형 문서는 <http://localhost:8000/docs> 에서 확인할 수 있습니다.

### Docker 실행

```bash
docker compose up --build
# API 주소: http://localhost:8000
```

### 설정

| 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `SECRET_KEY` | `dev-secret-key-change-me-in-production` | JWT 서명 키 — **운영 환경에서는 길고 무작위한 값으로 설정하세요** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT 유효 시간 |
| `DATABASE_URL` | `sqlite:///./finance.db` | SQLAlchemy URL, 예: PostgreSQL |

## API 사용 예시

회원가입과 로그인:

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

카테고리와 거래 생성:

```bash
curl -X POST http://localhost:8000/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name": "식비"}'
# {"id": 1, "name": "식비", "user_id": 1}

curl -X POST http://localhost:8000/transactions \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"amount": "42.50", "kind": "expense", "date": "2026-01-15",
       "description": "주간 장보기", "category_id": 1}'
```

필터와 페이지네이션으로 목록 조회:

```bash
curl "http://localhost:8000/transactions?kind=expense&start_date=2026-01-01&end_date=2026-01-31&skip=0&limit=20" \
  -H "Authorization: Bearer $TOKEN"
```

월별 요약:

```bash
curl "http://localhost:8000/summary/monthly?year=2026&month=1" \
  -H "Authorization: Bearer $TOKEN"
# {
#   "year": 2026, "month": 1,
#   "total_income": "2000.00", "total_expense": "150.00",
#   "balance": "1850.00", "transaction_count": 3,
#   "by_category": [{"category_id": 1, "category_name": "식비",
#                    "total": "120.00", "count": 1}]
# }
```

| 메서드 | 엔드포인트 | 인증 | 설명 |
| --- | --- | --- | --- |
| `GET` | `/health` | — | 상태 확인 |
| `POST` | `/auth/register` | — | 회원가입 |
| `POST` | `/auth/login` | — | JWT 발급 |
| `POST` / `GET` | `/categories` | ✅ | 카테고리 생성 / 목록 |
| `DELETE` | `/categories/{id}` | ✅ | 카테고리 삭제 |
| `POST` / `GET` | `/transactions` | ✅ | 거래 생성 / 목록(필터, 페이지네이션) |
| `GET` / `PATCH` / `DELETE` | `/transactions/{id}` | ✅ | 거래 조회 / 수정 / 삭제 |
| `GET` | `/summary/monthly?year=&month=` | ✅ | 월별 합계 + 카테고리별 내역 |

## 테스트 실행

```bash
pip install -r requirements.txt
pytest -v
ruff check app tests
```

테스트는 격리된 인메모리 SQLite 데이터베이스에서 실행되어
`finance.db`에 영향을 주지 않습니다.

## 라이선스

MIT — [LICENSE](LICENSE) 참고
