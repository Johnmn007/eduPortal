import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.autenticacion import asegurar_administrador
from app.config import settings
from app.database import AsyncSessionLocal
from app.routers import admin, alumnos

logger = logging.getLogger("academico")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncSessionLocal() as session:
        await asegurar_administrador(session)
    yield


app = FastAPI(
    title="Sistema Académico IESTP Suiza", version="2.0", lifespan=lifespan
)

origenes_cors = settings.origenes_cors()
cors_regex = settings.cors_origin_regex.strip() or None
permite_credenciales = bool(
    (origenes_cors and "*" not in origenes_cors) or cors_regex
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_cors if (origenes_cors or cors_regex) else ["*"],
    allow_origin_regex=cors_regex,
    allow_credentials=permite_credenciales,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def manejar_validacion(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={
            "ok": False,
            "tipo": "validacion",
            "mensaje": "La solicitud contiene datos inválidos.",
        },
    )


@app.exception_handler(StarletteHTTPException)
async def manejar_http(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        contenido = {
            "ok": False,
            "tipo": "no_encontrado",
            "mensaje": "La página o el recurso solicitado no existe.",
        }
    elif exc.status_code in (401, 403):
        contenido = {
            "ok": False,
            "tipo": "credenciales",
            "mensaje": "Se requiere acceso administrativo.",
        }
    elif exc.status_code == 429:
        contenido = {
            "ok": False,
            "tipo": "intentos",
            "mensaje": "Demasiados intentos. Intente nuevamente en unos minutos.",
        }
    elif exc.status_code == 400:
        contenido = {
            "ok": False,
            "tipo": "validacion",
            "mensaje": str(exc.detail),
        }
    else:
        contenido = {
            "ok": False,
            "tipo": "servidor",
            "mensaje": "No se pudo completar la solicitud.",
        }

    return JSONResponse(
        status_code=exc.status_code,
        content=contenido,
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(Exception)
async def manejar_error_interno(request: Request, exc: Exception):
    logger.exception("Error no controlado al procesar %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "ok": False,
            "tipo": "servidor",
            "mensaje": "Ocurrió un error interno. Intente nuevamente más tarde.",
        },
    )


app.include_router(alumnos.router)
app.include_router(admin.router)


@app.get("/api/health", tags=["salud"])
async def health():
    return {"status": "ok"}
