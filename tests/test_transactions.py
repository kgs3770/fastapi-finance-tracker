"""Transaction and category CRUD, filtering and pagination."""

from .conftest import make_transaction


def test_create_and_get_transaction(client, auth_headers, category):
    tx = make_transaction(client, auth_headers, category_id=category["id"], amount="42.50")
    assert tx["amount"] == "42.50" or float(tx["amount"]) == 42.50
    resp = client.get(f"/transactions/{tx['id']}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["description"] == "Weekly shop"


def test_create_transaction_rejects_negative_amount(client, auth_headers):
    resp = client.post(
        "/transactions",
        json={"amount": "-10.00", "kind": "expense", "date": "2026-01-15"},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_create_transaction_rejects_unknown_category(client, auth_headers):
    resp = client.post(
        "/transactions",
        json={
            "amount": "10.00",
            "kind": "expense",
            "date": "2026-01-15",
            "category_id": 9999,
        },
        headers=auth_headers,
    )
    assert resp.status_code == 404


def test_list_filter_by_kind_and_pagination(client, auth_headers):
    make_transaction(client, auth_headers, kind="income", amount="1000.00")
    make_transaction(client, auth_headers, kind="expense", amount="10.00")
    make_transaction(client, auth_headers, kind="expense", amount="20.00")

    resp = client.get("/transactions?kind=expense", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2
    assert all(item["kind"] == "expense" for item in resp.json())

    resp = client.get("/transactions?limit=1", headers=auth_headers)
    assert len(resp.json()) == 1


def test_update_and_delete_transaction(client, auth_headers):
    tx = make_transaction(client, auth_headers)
    resp = client.patch(
        f"/transactions/{tx['id']}",
        json={"amount": "75.00"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert float(resp.json()["amount"]) == 75.00

    resp = client.delete(f"/transactions/{tx['id']}", headers=auth_headers)
    assert resp.status_code == 204
    resp = client.get(f"/transactions/{tx['id']}", headers=auth_headers)
    assert resp.status_code == 404


def test_user_cannot_see_other_users_transactions(client, auth_headers):
    tx = make_transaction(client, auth_headers)
    client.post(
        "/auth/register",
        json={"email": "mallory@example.com", "password": "password123"},
    )
    resp = client.post(
        "/auth/login",
        data={"username": "mallory@example.com", "password": "password123"},
    )
    other = {"Authorization": f"Bearer {resp.json()['access_token']}"}
    resp = client.get(f"/transactions/{tx['id']}", headers=other)
    assert resp.status_code == 404


def test_category_crud(client, auth_headers):
    resp = client.post("/categories", json={"name": "Rent"}, headers=auth_headers)
    assert resp.status_code == 201
    cat_id = resp.json()["id"]

    resp = client.get("/categories", headers=auth_headers)
    assert resp.status_code == 200
    assert any(c["name"] == "Rent" for c in resp.json())

    resp = client.delete(f"/categories/{cat_id}", headers=auth_headers)
    assert resp.status_code == 204
