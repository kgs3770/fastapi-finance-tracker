"""Monthly summary endpoint."""

from .conftest import make_transaction


def test_monthly_summary_totals(client, auth_headers, category):
    make_transaction(client, auth_headers, kind="income", amount="2000.00", date="2026-02-01")
    make_transaction(
        client,
        auth_headers,
        kind="expense",
        amount="120.00",
        date="2026-02-10",
        category_id=category["id"],
    )
    make_transaction(client, auth_headers, kind="expense", amount="30.00", date="2026-02-20")
    # A transaction in another month must not be counted.
    make_transaction(client, auth_headers, kind="expense", amount="999.00", date="2026-03-01")

    resp = client.get("/summary/monthly?year=2026&month=2", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert float(data["total_income"]) == 2000.00
    assert float(data["total_expense"]) == 150.00
    assert float(data["balance"]) == 1850.00
    assert data["transaction_count"] == 3
    groceries = next(item for item in data["by_category"] if item["category_name"] == "Groceries")
    assert float(groceries["total"]) == 120.00
    assert groceries["count"] == 1


def test_monthly_summary_empty_month(client, auth_headers):
    resp = client.get("/summary/monthly?year=2026&month=6", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert float(data["total_income"]) == 0
    assert float(data["total_expense"]) == 0
    assert float(data["balance"]) == 0
    assert data["transaction_count"] == 0
    assert data["by_category"] == []


def test_monthly_summary_requires_auth(client):
    resp = client.get("/summary/monthly?year=2026&month=2")
    assert resp.status_code == 401


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
