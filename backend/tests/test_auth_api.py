import os
os.environ.setdefault("AUTH_SECRET","test-secret")
from fastapi import FastAPI
from fastapi.testclient import TestClient
from auth import router
app=FastAPI();app.include_router(router);client=TestClient(app)
def test_register_login_me_flow():
 email="pilot-user@example.test"
 r=client.post("/api/auth/register",json={"email":email,"password":"strong-pass-123","role":"user"})
 assert r.status_code in (200,409)
 r=client.post("/api/auth/login",json={"email":email,"password":"strong-pass-123"});assert r.status_code==200
 token=r.json()["access_token"]
 me=client.get("/api/auth/me",headers={"Authorization":"Bearer "+token});assert me.status_code==200 and me.json()["email"]==email
 out=client.post("/api/auth/logout",headers={"Authorization":"Bearer "+token});assert out.status_code==200
 denied=client.get("/api/auth/me",headers={"Authorization":"Bearer "+token});assert denied.status_code==401


def test_public_registration_cannot_assign_staff_role_or_tenant():
 import uuid
 for role,venue_id in [("venue_owner",None),("venue_manager",123),("cashier",123),("user",123)]:
  email=f"{uuid.uuid4().hex}@example.test"
  response=client.post("/api/auth/register",json={"email":email,"password":"strong-pass-123","role":role,"venue_id":venue_id})
  assert response.status_code==403
  assert client.post("/api/auth/login",json={"email":email,"password":"strong-pass-123"}).status_code==401
