"""Web dashboard route (`/`) and its coexistence with the JSON API."""

from .conftest import make_transaction


def test_dashboard_html_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("text/html")
    html = res.text
    for needle in [
        "finance-tracker",
        "로그인",
        "회원가입",
        "총수입",
        "총지출",
        "순저축",
        "거래 건수",
        "카테고리별 지출 분석",
        "거래 내역",
        "거래 추가",
        "localStorage",
        "/summary/monthly",
        "/transactions",
        "demo@example.com",
    ]:
        assert needle in html, f"대시보드 HTML에 '{needle}' 누락"
    # 외부 CDN 없이 순수 HTML/CSS/SVG/JS로 오프라인 렌더링되어야 한다.
    assert "http://" not in html
    assert "https://" not in html
    assert "cdn." not in html.lower()


def test_dashboard_auth_flow_backend_still_works(client, auth_headers, category):
    """대시보드가 호출하는 API 흐름(로그인→카테고리→거래→월별 요약)이 그대로 동작한다."""
    login = client.post(
        "/auth/login",
        data={"username": "alice@example.com", "password": "password123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    make_transaction(
        client,
        headers,
        kind="expense",
        amount="52.00",
        date="2026-12-04",
        category_id=category["id"],
        description="마트 장보기",
    )
    make_transaction(client, headers, kind="income", amount="1000.00", date="2026-12-01")

    txs = client.get(
        "/transactions?start_date=2026-12-01&end_date=2026-12-31&limit=100",
        headers=headers,
    )
    assert txs.status_code == 200
    assert len(txs.json()) == 2

    summary = client.get("/summary/monthly?year=2026&month=12", headers=headers)
    assert summary.status_code == 200
    assert float(summary.json()["total_income"]) == 1000.00
    assert float(summary.json()["total_expense"]) == 52.00
    assert float(summary.json()["balance"]) == 948.00
    assert summary.json()["transaction_count"] == 2


def test_root_does_not_shadow_existing_routes(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/transactions").status_code == 401
    assert client.get("/openapi.json").status_code == 200
