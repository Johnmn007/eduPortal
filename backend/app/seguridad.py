import base64
import hashlib
import hmac
import secrets
from collections import defaultdict, deque
from functools import lru_cache
from time import monotonic

from cryptography.fernet import Fernet

from app.config import settings

ITERACIONES = 200_000
LIMITE_INTENTOS = 5
VENTANA_INTENTOS = 600

_intentos: dict[tuple, deque[float]] = defaultdict(deque)


def generar_codigo_numerico() -> str:
    longitud = settings.codigo_longitud
    return f"{secrets.randbelow(10 ** longitud):0{longitud}d}"


def crear_hash_secreto(secreto: str) -> str:
    salt = secrets.token_bytes(16)
    derivado = hashlib.pbkdf2_hmac(
        "sha256", secreto.encode("utf-8"), salt, ITERACIONES
    )
    return (
        f"pbkdf2_sha256${ITERACIONES}$"
        f"{base64.b64encode(salt).decode()}${derivado.hex()}"
    )


def verificar_secreto(secreto: str, guardado: str | None) -> bool:
    if not guardado:
        return False

    try:
        algoritmo, iteraciones, salt, esperado = guardado.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False

        derivado = hashlib.pbkdf2_hmac(
            "sha256",
            secreto.encode("utf-8"),
            base64.b64decode(salt),
            int(iteraciones),
        )
        return hmac.compare_digest(derivado.hex(), esperado)
    except (ValueError, TypeError):
        return False


@lru_cache
def _fernet() -> Fernet:
    if not settings.codigo_clave:
        raise RuntimeError("CODIGO_CLAVE no configurada")
    return Fernet(settings.codigo_clave.encode("utf-8"))


def cifrar_secreto(secreto: str) -> str:
    return _fernet().encrypt(secreto.encode("utf-8")).decode("utf-8")


def descifrar_secreto(cifrado: str | None) -> str:
    if not cifrado:
        return ""

    try:
        return _fernet().decrypt(cifrado.encode("utf-8")).decode("utf-8")
    except Exception:
        return ""


def crear_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _cola_activa(clave: tuple, ventana: int) -> deque[float]:
    ahora = monotonic()
    cola = _intentos[clave]

    while cola and ahora - cola[0] > ventana:
        cola.popleft()

    return cola


def esta_bloqueado(
    clave: tuple,
    limite: int = LIMITE_INTENTOS,
    ventana: int = VENTANA_INTENTOS,
) -> bool:
    return len(_cola_activa(clave, ventana)) >= limite


def registrar_fallo(
    clave: tuple,
    limite: int = LIMITE_INTENTOS,
    ventana: int = VENTANA_INTENTOS,
) -> bool:
    cola = _cola_activa(clave, ventana)
    cola.append(monotonic())
    return len(cola) >= limite


def limpiar_intentos(clave: tuple) -> None:
    _intentos.pop(clave, None)


def obtener_ip_cliente(request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        primero = forwarded.split(",")[0].strip()
        if primero:
            return primero
    return request.client.host if request.client else "desconocida"


def es_peticion_https(request) -> bool:
    proto = request.headers.get("x-forwarded-proto", "")
    if proto:
        return proto.split(",")[0].strip().lower() == "https"
    return request.url.scheme == "https"
