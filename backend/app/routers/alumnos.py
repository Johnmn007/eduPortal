import re
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.crud import autenticar_y_buscar
from app.database import get_session
from app.schemas import AlumnoResponse, ConsultaRequest, ErrorResponse, NotFoundResponse
from app.seguridad import (
    esta_bloqueado,
    limpiar_intentos,
    obtener_ip_cliente,
    registrar_fallo,
)

router = APIRouter(prefix="/api", tags=["alumnos"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]
DNI_VALIDO = re.compile(r"^[0-9]{8}$")
CODIGO_VALIDO = re.compile(rf"^[0-9]{{{settings.codigo_longitud}}}$")
MENSAJE_BLOQUEO = "Demasiados intentos. Intente nuevamente en unos minutos."


@router.post(
    "/consultar",
    response_model=AlumnoResponse | ErrorResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
    },
)
async def consultar(
    datos: ConsultaRequest, request: Request, response: Response, session: SessionDep
):
    ip = obtener_ip_cliente(request)
    clave = ("consulta", ip, datos.dni)

    if esta_bloqueado(clave):
        response.status_code = 429
        return ErrorResponse(tipo="intentos", mensaje=MENSAJE_BLOQUEO)

    if not DNI_VALIDO.fullmatch(datos.dni) or not CODIGO_VALIDO.fullmatch(
        datos.codigo
    ):
        response.status_code = 400
        return ErrorResponse(
            tipo="validacion",
            mensaje=(
                "El DNI debe tener 8 dígitos y el código "
                f"{settings.codigo_longitud} dígitos, todos numéricos."
            ),
        )

    resultado = await autenticar_y_buscar(session, datos.dni, datos.codigo)

    if isinstance(resultado, NotFoundResponse):
        limpiar_intentos(clave)
        return resultado

    if resultado is None:
        if registrar_fallo(clave):
            response.status_code = 429
            return ErrorResponse(tipo="intentos", mensaje=MENSAJE_BLOQUEO)

        response.status_code = 401
        return ErrorResponse(tipo="codigo", mensaje="Código incorrecto.")

    limpiar_intentos(clave)
    return resultado
