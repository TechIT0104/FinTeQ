from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

EMAIL = "guest@example.com"

def test_upsert_profile_and_watchlist():
    r = client.post("/api/user/upsert-profile", json={"email": EMAIL, "risk": 3, "horizon": "medium", "sectors": ["Tech"]})
    assert r.status_code == 200
    r = client.post("/api/user/watchlist/add", json={"email": EMAIL, "symbol": "TCS.NS"})
    assert r.status_code == 200
    r = client.get("/api/user/watchlist", params={"email": EMAIL})
    assert r.status_code == 200
    assert "TCS.NS" in r.json().get("symbols", [])
