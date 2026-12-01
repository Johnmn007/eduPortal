from io import BytesIO
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Request, Response, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.autenticacion import (
    COOKIE_SESION,
    LIMITE_LOGIN,
    VENTANA_LOGIN,
    cerrar_sesion,
    iniciar_sesion,
    obtener_administrador_sesion,
    requerir_admin,
)
from app.config import settings
from app.database import get_session
from app.schemas import (
    AdminEstado,
    CambioPasswordRequest,
    LoginRequest,
    ResumenCodigos,
    ResumenImportacion,
)
from app.seguridad import (
    crear_hash_secreto,
    es_peticion_https,
    esta_bloqueado,
    obtener_ip_cliente,
    verificar_secreto,
)
from app.servicios.codigos import listar_codigos, renovar_codigos
from app.servicios.importador import cargar_libro, importar_libro

router = APIRouter(prefix="/api/admin", tags=["administración"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]
AdminDep = Annotated[object, Depends(requerir_admin)]
TAMANO_MAXIMO = 10 * 1024 * 1024


@router.post("/login")
async def login(
    datos: LoginRequest, request: Request, session: SessionDep
) -> JSONResponse:
    ip = obtener_ip_cliente(request)

    if esta_bloqueado(("login", ip), LIMITE_LOGIN, VENTANA_LOGIN):
        return JSONResponse(
            status_code=429,
            content={
                "ok": False,
                "tipo": "intentos",
                "mensaje": "Demasiados intentos. Intente nuevamente en unos minutos.",
            },
        )

    resultado = await iniciar_sesion(
        session, datos.usuario.strip(), datos.password, ip
    )

    if resultado is None:
        return JSONResponse(
            status_code=401,
            content={
                "ok": False,
                "tipo": "credenciales",
                "mensaje": "Usuario o contraseña incorrectos.",
            },
        )

    administrador, token = resultado
    https = es_peticion_https(request)
    respuesta = JSONResponse(
        content={
            "ok": True,
            "autenticado": True,
            "usuario": administrador.usuario,
            "token": token,
        }
    )
    respuesta.set_cookie(
        COOKIE_SESION,
        token,
        max_age=settings.session_hours * 3600,
        httponly=True,
        samesite="none" if https else "lax",
        secure=https,
        path="/",
    )
    return respuesta


@router.post("/logout")
async def logout(request: Request, session: SessionDep, admin: AdminDep):
    await cerrar_sesion(request, session)
    https = es_peticion_https(request)
    respuesta = JSONResponse(content={"ok": True})
    respuesta.delete_cookie(
        COOKIE_SESION,
        path="/",
        samesite="none" if https else "lax",
        secure=https,
    )
    return respuesta


@router.post("/password")
async def cambiar_password(
    datos: CambioPasswordRequest, session: SessionDep, admin: AdminDep
):
    if not verificar_secreto(datos.actual, admin.password_hash):
        raise HTTPException(status_code=400, detail="La contraseña actual es incorrecta")

    if len(datos.nueva) < 8:
        raise HTTPException(
            status_code=400, detail="La nueva contraseña debe tener al menos 8 caracteres"
        )

    admin.password_hash = crear_hash_secreto(datos.nueva)
    await session.commit()
    return {"ok": True}


@router.get("/estado", response_model=AdminEstado)
async def estado(request: Request, session: SessionDep):
    administrador = await obtener_administrador_sesion(request, session)
    return AdminEstado(
        autenticado=administrador is not None,
        usuario=administrador.usuario if administrador else None,
    )


@router.post("/importar", response_model=ResumenImportacion)
async def importar(
    session: SessionDep,
    admin: AdminDep,
    archivo: UploadFile = File(...),
):
    nombre = (archivo.filename or "").lower()
    if not nombre.endswith((".xlsx", ".xlsm")):
        raise HTTPException(status_code=400, detail="El archivo debe ser un Excel .xlsx")

    contenido = await archivo.read(TAMANO_MAXIMO + 1)
    if len(contenido) > TAMANO_MAXIMO:
        raise HTTPException(status_code=400, detail="El archivo es demasiado grande")

    libro = cargar_libro(BytesIO(contenido))
    return await importar_libro(session, libro)


@router.get("/codigos", response_model=ResumenCodigos)
async def ver_codigos(session: SessionDep, admin: AdminDep):
    return await listar_codigos(session)


@router.post("/renovar-codigos", response_model=ResumenCodigos)
async def renovar(session: SessionDep, admin: AdminDep):
    return await renovar_codigos(session)
