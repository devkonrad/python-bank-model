
import pytest
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        test_client.post("/reset")
        yield test_client
        test_client.post("/reset")


def test_reset(client):
    response = client.post("/reset")

    assert response.status_code == 200


def test_get_balance_non_existing_account(client):
    response = client.get("/balance", params={"account_id": "1234"})

    assert response.status_code == 404
    assert response.json() == 0


def test_deposit_creates_account(client):
    response = client.post(
        "/event",
        json={
            "type": "deposit",
            "destination": "100",
            "amount": 10,
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "destination": {
            "id": "100",
            "balance": 10,
        }
    }


def test_deposit_into_existing_account(client):
    client.post(
        "/event",
        json={"type": "deposit", "destination": "100", "amount": 10},
    )

    response = client.post(
        "/event",
        json={"type": "deposit", "destination": "100", "amount": 10},
    )

    assert response.status_code == 201
    assert response.json()["destination"]["balance"] == 20


def test_get_balance_existing_account(client):
    client.post(
        "/event",
        json={"type": "deposit", "destination": "100", "amount": 20},
    )

    response = client.get("/balance", params={"account_id": "100"})

    assert response.status_code == 200
    assert response.json() == 20


def test_withdraw_from_non_existing_account(client):
    response = client.post(
        "/event",
        json={"type": "withdraw", "origin": "200", "amount": 10},
    )

    assert response.status_code == 404
    assert response.json() == 0


def test_withdraw_from_existing_account(client):
    client.post(
        "/event",
        json={"type": "deposit", "destination": "100", "amount": 20},
    )

    response = client.post(
        "/event",
        json={"type": "withdraw", "origin": "100", "amount": 5},
    )

    assert response.status_code == 201
    assert response.json() == {
        "origin": {
            "id": "100",
            "balance": 15,
        }
    }


def test_transfer_from_existing_account(client):
    client.post(
        "/event",
        json={"type": "deposit", "destination": "100", "amount": 15},
    )

    response = client.post(
        "/event",
        json={
            "type": "transfer",
            "origin": "100",
            "amount": 15,
            "destination": "300",
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "origin": {"id": "100", "balance": 0},
        "destination": {"id": "300", "balance": 15},
    }


def test_transfer_from_non_existing_account(client):
    response = client.post(
        "/event",
        json={
            "type": "transfer",
            "origin": "200",
            "amount": 15,
            "destination": "300",
        },
    )

    assert response.status_code == 404
    assert response.json() == 0
