from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def test_health():
    response=client.get("/api/v1/health")
    assert response.status_code==200
    assert response.json()["status"]=="ok"

def test_forecast_endpoint():
    response=client.post("/api/v1/forecast",json={"current_balance":4200,"daily_spending":145,"reserve_floor":500,"days":30,"income_events":[{"day":10,"amount":2500,"label":"Client payment"}]})
    assert response.status_code==200
    assert response.json()["currency"]=="ZAR"
    assert len(response.json()["points"])==30
    assert response.json()["points"][9]["income"]==2500

def test_income_outside_period_rejected():
    response=client.post("/api/v1/forecast",json={"current_balance":1000,"daily_spending":20,"reserve_floor":100,"days":14,"income_events":[{"day":20,"amount":300}]})
    assert response.status_code==422

def test_negative_balance_rejected():
    response=client.post("/api/v1/forecast",json={"current_balance":-1,"daily_spending":20,"reserve_floor":100,"days":14,"income_events":[]})
    assert response.status_code==422
