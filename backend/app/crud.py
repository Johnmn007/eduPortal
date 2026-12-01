from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alumno, Ciclo, Curso, Nota
from app.schemas import AlumnoResponse, CursoNota, NotFoundResponse
from app.seguridad import verificar_secreto


def redondear(valor: Decimal) -> int:
    return int(Decimal(valor).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


async def _construir_respuesta(
    session: AsyncSession, dni: str, ciclo_id: int, nombre_ciclo: str, nombre: str
) -> AlumnoResponse:
    filas = (
        await session.execute(
            select(Curso.nombre, func.coalesce(Nota.nota, 0))
            .outerjoin(
                Nota, and_(Nota.curso_id == Curso.id, Nota.alumno_id == dni)
            )
            .where(Curso.ciclo_id == ciclo_id)
            .order_by(Curso.id)
        )
    ).all()

    cursos: list[CursoNota] = []
    suma = 0

    for nombre_curso, nota in filas:
        nota_entera = redondear(nota)
        cursos.append(
            CursoNota(
                curso=nombre_curso,
                nota=nota_entera,
                estado=nota_entera >= 13,
            )
        )
        suma += nota_entera

    promedio = redondear(Decimal(suma) / len(cursos)) if cursos else 0

    return AlumnoResponse(
        dni=dni,
        alumno=nombre,
        ciclo=nombre_ciclo,
        cursos=cursos,
        promedio=promedio,
        estado=promedio >= 13,
    )


async def buscar_alumno(
    session: AsyncSession, dni: str
) -> AlumnoResponse | NotFoundResponse:
    resultado = (
        await session.execute(
            select(Alumno, Ciclo.nombre)
            .join(Ciclo, Alumno.ciclo_id == Ciclo.id)
            .where(Alumno.dni == dni)
        )
    ).first()

    if resultado is None:
        return NotFoundResponse()

    registro, nombre_ciclo = resultado

    return await _construir_respuesta(
        session, dni, registro.ciclo_id, nombre_ciclo, registro.nombres
    )


async def autenticar_y_buscar(
    session: AsyncSession, dni: str, codigo: str
) -> AlumnoResponse | NotFoundResponse | None:
    resultado = (
        await session.execute(
            select(Alumno, Ciclo.nombre)
            .join(Ciclo, Alumno.ciclo_id == Ciclo.id)
            .where(Alumno.dni == dni)
        )
    ).first()

    if resultado is None:
        return NotFoundResponse()

    registro, nombre_ciclo = resultado

    if not registro.codigo_activo or not verificar_secreto(
        codigo, registro.codigo_hash
    ):
        return None

    return await _construir_respuesta(
        session, dni, registro.ciclo_id, nombre_ciclo, registro.nombres
    )
