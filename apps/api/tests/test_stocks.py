from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_quote_stub():
    r = client.get("/api/stocks/quote", params={"symbol": "TCS.NS"})
    assert r.status_code == 200
    body = r.json()
    assert body["symbol"] == "TCS.NS"
    assert "price" in body


def test_history_stub():
    r = client.get("/api/stocks/history", params={"symbol": "TCS.NS", "range": "7d"})
    assert r.status_code == 200
    body = r.json()
    assert body["symbol"] == "TCS.NS"
    assert isinstance(body["points"], list)


def test_recommendations_stub():
    r = client.post("/api/recommendations", json={"symbols": ["TCS.NS", "INFY.NS"], "risk_appetite": 3})
    assert r.status_code == 200
    body = r.json()
    assert "results" in body
    assert len(body["results"]) == 2
