from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alumno
from app.schemas import CodigoGenerado, ResumenCodigos
from app.seguridad import (
    cifrar_secreto,
    crear_hash_secreto,
    descifrar_secreto,
    generar_codigo_numerico,
)


async def renovar_codigos(session: AsyncSession) -> ResumenCodigos:
    alumnos = (await session.execute(select(Alumno))).scalars().all()
    codigos: list[CodigoGenerado] = []

    for alumno in alumnos:
        codigo = generar_codigo_numerico()
        alumno.codigo_hash = crear_hash_secreto(codigo)
        alumno.codigo_cifrado = cifrar_secreto(codigo)
        alumno.codigo_activo = True
        codigos.append(
            CodigoGenerado(dni=alumno.dni, nombre=alumno.nombres, codigo=codigo)
        )

    await session.commit()
    return ResumenCodigos(alumnos=len(alumnos), codigos=codigos)


async def listar_codigos(session: AsyncSession) -> ResumenCodigos:
    alumnos = (
        await session.execute(select(Alumno).order_by(Alumno.dni))
    ).scalars().all()

    return ResumenCodigos(
        alumnos=len(alumnos),
        codigos=[
            CodigoGenerado(
                dni=alumno.dni,
                nombre=alumno.nombres,
                codigo=descifrar_secreto(alumno.codigo_cifrado),
            )
            for alumno in alumnos
        ],
    )
