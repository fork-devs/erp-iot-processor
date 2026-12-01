from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.api.error_handlers import register_error_handlers


def _make_app() -> FastAPI:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/boom-auth")
    def boom_auth():
        raise HTTPException(status_code=401, detail="Invalid or expired authentication token")

    @app.get("/boom-internal")
    def boom_internal():
        raise RuntimeError("unexpected")

    return app


def test_error_handlers_respect_accept_language():
    client = TestClient(_make_app(), raise_server_exceptions=False)

    res_en = client.get("/boom-auth", headers={"Accept-Language": "en"})
    assert res_en.status_code == 401
    assert res_en.headers["Content-Language"] == "en"
    assert res_en.json()["title"] == "Unauthorized"
    assert res_en.json()["detail"] == "Invalid or expired authentication token"

    res_es = client.get("/boom-auth", headers={"Accept-Language": "es-PE,es;q=0.9"})
    assert res_es.status_code == 401
    assert res_es.headers["Content-Language"] == "es"
    assert res_es.json()["title"] == "No Autorizado"
    assert res_es.json()["detail"] == "Token de autenticacion invalido o expirado"

    res_internal_es = client.get("/boom-internal", headers={"Accept-Language": "es"})
    assert res_internal_es.status_code == 500
    assert res_internal_es.headers["Content-Language"] == "es"
    assert res_internal_es.json()["title"] == "Error Interno del Servidor"
