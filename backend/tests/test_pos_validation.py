from fastapi import FastAPI
from fastapi.testclient import TestClient
from uuid import uuid4
from pos_core import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)

def test_pos_validation():
    venue = int(uuid4().hex[:7], 16)
    product = {"venue_id": venue, "name": "Test", "category": "Test", "price": 12.5}
    assert client.post("/api/pos/products", json={**product, "price": -1}).status_code == 422
    response = client.post("/api/pos/products", json=product)
    assert response.status_code == 200
    pid = response.json()["id"]
    assert client.patch(f"/api/pos/products/{pid}", json={"price": -1}).status_code == 422
    order = {"venue_id": venue, "items": [{"product_id": pid, "qty": 2, "unit_price": 0}]}
    for qty in (0, -1, 1.5):
        assert client.post("/api/pos/orders", json={**order, "items": [{"product_id": pid, "qty": qty}]}).status_code == 422
    assert client.post("/api/pos/orders", json={**order, "items": []}).status_code == 422
    assert client.post("/api/pos/orders", json={**order, "venue_id": venue+1}).status_code == 400
    response = client.post("/api/pos/orders", json=order)
    assert response.status_code == 200
    assert response.json()["total"] == 25
    assert client.post(f"/api/pos/products/{pid}/sold-out").status_code == 200
    assert client.post("/api/pos/orders", json=order).status_code == 400
