"""Local sample backend for Araven Proxy validation.

Wraps public DummyJSON APIs. Logout is local because DummyJSON has no logout.
"""

from __future__ import annotations

import secrets
from typing import Any

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

DUMMYJSON = "https://dummyjson.com"
app = FastAPI(title="Araven Proxy sample backend", docs_url=None, redoc_url=None)
_sessions: dict[str, dict[str, Any]] = {}


class LoginBody(BaseModel):
    username: str
    password: str


def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1].strip()
    if token not in _sessions:
        raise HTTPException(status_code=401, detail="Unknown or logged-out token")
    return token


@app.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}


@app.post("/login")
def login(body: LoginBody) -> dict[str, Any]:
    try:
        response = httpx.post(
            f"{DUMMYJSON}/auth/login",
            json={
                "username": body.username,
                "password": body.password,
                "expiresInMins": 30,
            },
            timeout=15,
        )
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"DummyJSON login failed: {exc}") from exc
    if response.status_code >= 400:
        raise HTTPException(status_code=401, detail="Login failed")
    payload = response.json()
    token = secrets.token_urlsafe(24)
    _sessions[token] = {
        "username": payload.get("username"),
        "accessToken": payload.get("accessToken"),
        "refreshToken": payload.get("refreshToken"),
    }
    return {
        "token": token,
        "username": payload.get("username"),
        "id": payload.get("id"),
    }


@app.post("/logout")
def logout(authorization: str | None = Header(default=None)) -> dict[str, bool]:
    token = _bearer(authorization)
    _sessions.pop(token, None)
    return {"ok": True}


@app.get("/me")
def me(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = _bearer(authorization)
    access = _sessions[token]["accessToken"]
    try:
        response = httpx.get(
            f"{DUMMYJSON}/auth/me",
            headers={"Authorization": f"Bearer {access}"},
            timeout=15,
        )
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"DummyJSON /auth/me failed: {exc}") from exc
    if response.status_code >= 400:
        raise HTTPException(status_code=401, detail="Session is not valid")
    data = response.json()
    return {
        "id": data.get("id"),
        "username": data.get("username"),
        "email": data.get("email"),
        "firstName": data.get("firstName"),
        "lastName": data.get("lastName"),
        "image": data.get("image"),
    }


@app.get("/products")
def products() -> dict[str, Any]:
    try:
        response = httpx.get(f"{DUMMYJSON}/products", params={"limit": 10}, timeout=15)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"DummyJSON products failed: {exc}") from exc
    payload = response.json()
    items = []
    for product in payload.get("products") or []:
        items.append(
            {
                "id": product.get("id"),
                "title": product.get("title"),
                "price": product.get("price"),
                "thumbnail": f"/products/{product.get('id')}/image",
            }
        )
    return {"products": items, "total": payload.get("total")}


@app.get("/products/{product_id}")
def product_detail(product_id: int) -> dict[str, Any]:
    try:
        response = httpx.get(f"{DUMMYJSON}/products/{product_id}", timeout=15)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"DummyJSON product failed: {exc}") from exc
    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail="DummyJSON product failed")
    product = response.json()
    return {
        "id": product.get("id"),
        "title": product.get("title"),
        "description": product.get("description"),
        "price": product.get("price"),
        "brand": product.get("brand"),
        "category": product.get("category"),
        "image": f"/products/{product_id}/image",
    }


@app.get("/products/{product_id}/image")
def product_image(product_id: int) -> Response:
    try:
        detail = httpx.get(f"{DUMMYJSON}/products/{product_id}", timeout=15)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"DummyJSON product failed: {exc}") from exc
    if detail.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")
    thumbnail = (detail.json() or {}).get("thumbnail")
    if not thumbnail:
        raise HTTPException(status_code=404, detail="Product image not found")
    try:
        image = httpx.get(thumbnail, timeout=15)
        image.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Image fetch failed: {exc}") from exc
    media = image.headers.get("content-type", "image/jpeg")
    return Response(content=image.content, media_type=media)
