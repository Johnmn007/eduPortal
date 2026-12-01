import os

os.environ.setdefault(
    "CODIGO_CLAVE", "DNiREOZ0NQemrWc57p7B-bROtOE4dFwlKq1_qwgbPL8="
)

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.database import Base, get_session
from app.main import app
from app.models import Administrador, Alumno, Ciclo, Curso, Nota
from app.seguridad import cifrar_secreto, crear_hash_secreto


@pytest_asyncio.fixture
async def client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        ciclo = Ciclo(nombre="I Ciclo")
        session.add(ciclo)
        await session.flush()

        cursos = [
            Curso(ciclo_id=ciclo.id, nombre=nombre)
            for nombre in ("Matemáticas", "Comunicación", "Inglés")
        ]
        session.add_all(cursos)
        await session.flush()

        aprobado = Alumno(
            dni="12345678",
            nombres="Ana María Rojas Paredes",
            ciclo_id=ciclo.id,
            codigo_hash=crear_hash_secreto("1111"),
            codigo_cifrado=cifrar_secreto("1111"),
        )
        desaprobado = Alumno(
            dni="45678912",
            nombres="Carmen Rosa Medina Flores",
            ciclo_id=ciclo.id,
            codigo_hash=crear_hash_secreto("2222"),
            codigo_cifrado=cifrar_secreto("2222"),
        )
        incompleto = Alumno(
            dni="99887766",
            nombres="Pedro Nolasco Torres",
            ciclo_id=ciclo.id,
            codigo_hash=crear_hash_secreto("3333"),
            codigo_cifrado=cifrar_secreto("3333"),
        )
        session.add_all([aprobado, desaprobado, incompleto])
        await session.flush()

        notas = {
            "12345678": {"Matemáticas": 14, "Comunicación": 16, "Inglés": 12.5},
            "45678912": {"Matemáticas": 11, "Comunicación": 12, "Inglés": 10},
            "99887766": {"Matemáticas": 17},
        }
        for curso in cursos:
            for dni, valores in notas.items():
                if curso.nombre in valores:
                    session.add(
                        Nota(
                            alumno_id=dni,
                            curso_id=curso.id,
                            nota=valores[curso.nombre],
                        )
                    )

        session.add(
            Administrador(
                usuario="admin", password_hash=crear_hash_secreto("clave-secreta")
            )
        )
        await session.commit()

    async def override_get_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client

    app.dependency_overrides.clear()
    await engine.dispose()
