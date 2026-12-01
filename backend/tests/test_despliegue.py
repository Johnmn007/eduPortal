from starlette.requests import Request

from app.autenticacion import _extraer_token_sesion
from app.config import Settings
from app.seguridad import es_peticion_https, obtener_ip_cliente


def _request_simulado(scheme="http", headers=None, client_host="10.0.0.5"):
    raw_headers = [
        (k.lower().encode("latin-1"), v.encode("latin-1"))
        for k, v in (headers or {}).items()
    ]
    return Request(
        {
            "type": "http",
            "scheme": scheme,
            "method": "GET",
            "path": "/api/health",
            "headers": raw_headers,
            "client": (client_host, 12345),
        }
    )


def test_normaliza_database_url_para_asyncpg():
    s1 = Settings(database_url="postgres://user:pass@host:5432/db")
    s2 = Settings(database_url="postgresql://user:pass@host:5432/db")
    s3 = Settings(database_url="postgresql+asyncpg://user:pass@host:5432/db")

    assert s1.database_url == "postgresql+asyncpg://user:pass@host:5432/db"
    assert s2.database_url == "postgresql+asyncpg://user:pass@host:5432/db"
    assert s3.database_url == "postgresql+asyncpg://user:pass@host:5432/db"


def test_parsea_origenes_cors():
    s = Settings(cors_origins=" https://app.vercel.app/ , http://localhost:5173 ")
    assert s.origenes_cors() == ["https://app.vercel.app", "http://localhost:5173"]


def test_extrae_ip_y_esquema_desde_proxy():
    req = _request_simulado(
        scheme="http",
        headers={"x-forwarded-for": "203.0.113.10, 10.0.0.1", "x-forwarded-proto": "https"},
    )
    assert obtener_ip_cliente(req) == "203.0.113.10"
    assert es_peticion_https(req) is True

    req_local = _request_simulado(scheme="http", headers={}, client_host="127.0.0.1")
    assert obtener_ip_cliente(req_local) == "127.0.0.1"
    assert es_peticion_https(req_local) is False


def test_extrae_token_de_cookie_o_bearer():
    req_cookie = _request_simulado(headers={"cookie": "sesion=tok-cookie"})
    req_bearer = _request_simulado(headers={"authorization": "Bearer tok-bearer"})
    req_vacio = _request_simulado()

    assert _extraer_token_sesion(req_cookie) == "tok-cookie"
    assert _extraer_token_sesion(req_bearer) == "tok-bearer"
    assert _extraer_token_sesion(req_vacio) is None


async def test_admin_soporta_bearer_token_y_forwarded_headers(client):
    login = await client.post(
        "/api/admin/login",
        json={"usuario": "admin", "password": "clave-secreta"},
        headers={"x-forwarded-proto": "https", "x-forwarded-for": "203.0.113.10"},
    )
    assert login.status_code == 200
    token = login.json()["token"]
    assert token

    # Simula un cliente cross-origin sin cookies usando Authorization: Bearer
    client.cookies.clear()
    estado = await client.get(
        "/api/admin/estado",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert estado.status_code == 200
    assert estado.json()["autenticado"] is True
    assert estado.json()["usuario"] == "admin"

    logout = await client.post(
        "/api/admin/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logout.status_code == 200

    estado_final = await client.get(
        "/api/admin/estado",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert estado_final.json()["autenticado"] is False
