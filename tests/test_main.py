from datetime import date

from fastapi.testclient import TestClient

from app.main import app, validate_cni

client = TestClient(app)


def test_valid_cni():
    assert validate_cni("123456789", date(2030, 1, 1), today=date(2026, 1, 1)) == []


def test_wrong_format():
    errors = validate_cni("12AB", date(2030, 1, 1), today=date(2026, 1, 1))
    assert "CNI number must be exactly 9 digits" in errors


def test_expired():
    errors = validate_cni("123456789", date(2020, 1, 1), today=date(2026, 1, 1))
    assert "CNI is expired" in errors


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_validate_endpoint():
    r = client.post("/validate", json={"cni_number": "123456789", "expiry_date": "2099-12-31"})
    assert r.status_code == 200
    assert r.json()["valid"] is True