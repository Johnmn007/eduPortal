from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_session
from app.models import Administrador, Sesion
from app.seguridad import (
    crear_hash_secreto,
    crear_token,
    esta_bloqueado,
    hash_token,
    limpiar_intentos,
    registrar_fallo,
    verificar_secreto,
)

COOKIE_SESION = "sesion"
LIMITE_LOGIN = 5
VENTANA_LOGIN = 600


def _expirado(fecha: datetime) -> bool:
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=timezone.utc)
    return fecha <= datetime.now(timezone.utc)


async def asegurar_administrador(session: AsyncSession) -> None:
    if not settings.admin_password:
        return

    administrador = (
        await session.execute(
            select(Administrador).where(Administrador.usuario == settings.admin_user)
        )
    ).scalar_one_or_none()

    if administrador is not None:
        return

    session.add(
        Administrador(
            usuario=settings.admin_user,
            password_hash=crear_hash_secreto(settings.admin_password),
            activo=True,
        )
    )
    await session.commit()


def _extraer_token_sesion(request: Request) -> str | None:
    token = request.cookies.get(COOKIE_SESION)
    if token:
        return token

    autorizacion = request.headers.get("authorization", "")
    esquema, _, credencial = autorizacion.partition(" ")
    if esquema.lower() == "bearer" and credencial.strip():
        return credencial.strip()

    return None


async def obtener_administrador_sesion(
    request: Request, session: AsyncSession
) -> Administrador | None:
    token = _extraer_token_sesion(request)
    if not token:
        return None

    registro = await session.get(Sesion, hash_token(token))
    if registro is None or _expirado(registro.expira_en):
        return None

    administrador = await session.get(Administrador, registro.administrador_id)
    if administrador is None or not administrador.activo:
        return None

    return administrador


async def requerir_admin(
    request: Request, session: AsyncSession = Depends(get_session)
) -> Administrador:
    administrador = await obtener_administrador_sesion(request, session)
    if administrador is None:
        raise HTTPException(status_code=401, detail="Se requiere acceso administrativo")
    return administrador


async def iniciar_sesion(
    session: AsyncSession, usuario: str, password: str, ip: str
) -> tuple[Administrador, str] | None:
    clave = ("login", ip)

    if esta_bloqueado(clave, LIMITE_LOGIN, VENTANA_LOGIN):
        return None

    administrador = (
        await session.execute(
            select(Administrador).where(Administrador.usuario == usuario)
        )
    ).scalar_one_or_none()

    if administrador is None or not administrador.activo or not verificar_secreto(
        password, administrador.password_hash
    ):
        registrar_fallo(clave, LIMITE_LOGIN, VENTANA_LOGIN)
        return None

    if esta_bloqueado(clave, LIMITE_LOGIN, VENTANA_LOGIN):
        return None

    limpiar_intentos(clave)

    token = crear_token()
    session.add(
        Sesion(
            token_hash=hash_token(token),
            administrador_id=administrador.id,
            expira_en=datetime.now(timezone.utc)
            + timedelta(hours=settings.session_hours),
        )
    )
    await session.commit()

    return administrador, token


async def cerrar_sesion(request: Request, session: AsyncSession) -> None:
    token = _extraer_token_sesion(request)
    if token:
        registro = await session.get(Sesion, hash_token(token))
        if registro is not None:
            await session.delete(registro)
            await session.commit()
