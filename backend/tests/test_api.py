"""Integration tests for FastAPI schedule endpoint."""
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

BASE = {
    "principal": 100_000,
    "annual_rate": 0.06,
    "months": 12,
    "grace_months": 0,
    "grace_type": "none",
    "installment_type": "annuity",
}


def post(payload: dict) -> dict:
    r = client.post("/schedule", json=payload)
    assert r.status_code == 200, r.text
    return r.json()


class TestScheduleEndpoint:
    def test_annuity_returns_rows(self):
        data = post(BASE)
        assert len(data["rows"]) == 12

    def test_decreasing_returns_rows(self):
        data = post({**BASE, "installment_type": "decreasing"})
        assert len(data["rows"]) == 12

    def test_summary_totals(self):
        data = post(BASE)
        assert data["total_capital"] == pytest.approx(100_000, abs=0.10)
        assert data["total_payment"] > data["total_capital"]

    def test_grace_extends_schedule(self):
        data = post({**BASE, "grace_months": 3, "grace_type": "interest_only"})
        assert len(data["rows"]) == 15

    def test_grace_rows_flagged(self):
        data = post({**BASE, "grace_months": 3, "grace_type": "interest_only"})
        grace_rows = [r for r in data["rows"] if r["is_grace"]]
        normal_rows = [r for r in data["rows"] if not r["is_grace"]]
        assert len(grace_rows) == 3
        assert len(normal_rows) == 12

    def test_capitalization_grace(self):
        data = post({**BASE, "grace_months": 3, "grace_type": "capitalization"})
        grace = data["rows"][:3]
        assert all(r["payment"] == 0.0 for r in grace)

    def test_invalid_principal_rejected(self):
        r = client.post("/schedule", json={**BASE, "principal": -1})
        assert r.status_code == 422

    def test_invalid_rate_rejected(self):
        r = client.post("/schedule", json={**BASE, "annual_rate": 1.5})
        assert r.status_code == 422

    def test_grace_without_type_rejected(self):
        r = client.post("/schedule", json={**BASE, "grace_months": 3, "grace_type": "none"})
        assert r.status_code == 422

    def test_row_fields_present(self):
        data = post(BASE)
        row = data["rows"][0]
        for field in ("month", "payment", "capital", "interest", "balance", "is_grace"):
            assert field in row
