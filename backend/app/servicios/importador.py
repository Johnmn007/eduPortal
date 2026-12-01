from decimal import Decimal, InvalidOperation
from pathlib import Path

import openpyxl
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alumno, Ciclo, Curso, Nota
from app.schemas import CodigoGenerado, ResumenCiclo, ResumenImportacion
from app.seguridad import (
    cifrar_secreto,
    crear_hash_secreto,
    generar_codigo_numerico,
)


def cargar_libro(origen: Path | bytes):
    return openpyxl.load_workbook(origen, data_only=True)


def normalizar_dni(valor) -> str | None:
    if valor is None:
        return None

    if isinstance(valor, float):
        texto = str(int(valor))
    else:
        texto = str(valor).strip()
        if texto.endswith(".0"):
            texto = texto[:-2]

    return texto.zfill(8) if texto.isdigit() else None


def normalizar_nota(valor) -> Decimal | None:
    if valor is None or valor == "":
        return None

    try:
        return Decimal(str(valor)).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None


async def obtener_ciclo(session: AsyncSession, nombre: str) -> Ciclo:
    ciclo = (
        await session.execute(select(Ciclo).where(Ciclo.nombre == nombre))
    ).scalar_one_or_none()

    if ciclo is None:
        ciclo = Ciclo(nombre=nombre)
        session.add(ciclo)
        await session.flush()

    return ciclo


async def obtener_curso(session: AsyncSession, ciclo_id: int, nombre: str) -> Curso:
    curso = (
        await session.execute(
            select(Curso).where(Curso.ciclo_id == ciclo_id, Curso.nombre == nombre)
        )
    ).scalar_one_or_none()

    if curso is None:
        curso = Curso(ciclo_id=ciclo_id, nombre=nombre)
        session.add(curso)
        await session.flush()

    return curso


async def importar_libro(session: AsyncSession, libro) -> ResumenImportacion:
    resumen = ResumenImportacion(ciclos=[], codigos=[], total_alumnos=0)

    for hoja in libro.worksheets:
        filas = hoja.iter_rows(values_only=True)
        encabezados = [
            str(valor).strip() if valor is not None else ""
            for valor in next(filas, ())
        ]
        columnas_curso = [
            indice
            for indice, nombre in enumerate(encabezados)
            if indice >= 2 and nombre
        ]

        nombre_ciclo = hoja.title.replace("_", " ").strip()
        ciclo = await obtener_ciclo(session, nombre_ciclo)

        anteriores = (
            await session.execute(
                select(Alumno).where(Alumno.ciclo_id == ciclo.id)
            )
        ).scalars().all()
        dnis_anteriores = [alumno.dni for alumno in anteriores]
        codigos_previos = {
            alumno.dni: (alumno.codigo_hash, alumno.codigo_cifrado)
            for alumno in anteriores
        }

        if dnis_anteriores:
            await session.execute(
                delete(Nota).where(Nota.alumno_id.in_(dnis_anteriores))
            )
            await session.execute(
                delete(Alumno).where(Alumno.dni.in_(dnis_anteriores))
            )
            await session.flush()

        cursos = {}
        for indice in columnas_curso:
            cursos[indice] = await obtener_curso(
                session, ciclo.id, encabezados[indice]
            )

        alumnos_ciclo = 0
        codigos_nuevos = 0
        codigos_reutilizados = 0

        for fila in filas:
            dni = normalizar_dni(fila[0] if fila else None)
            if dni is None:
                continue

            nombres = (
                str(fila[1]).strip()
                if len(fila) > 1 and fila[1] is not None
                else ""
            )

            alumno = await session.get(Alumno, dni)
            previo = (
                (alumno.codigo_hash, alumno.codigo_cifrado)
                if alumno is not None
                else codigos_previos.get(dni)
            )

            if previo and previo[0]:
                codigo_hash, codigo_cifrado = previo
                codigos_reutilizados += 1
            else:
                codigo = generar_codigo_numerico()
                codigo_hash = crear_hash_secreto(codigo)
                codigo_cifrado = cifrar_secreto(codigo)
                codigos_nuevos += 1
                resumen.codigos.append(
                    CodigoGenerado(dni=dni, nombre=nombres, codigo=codigo)
                )

            if alumno is None:
                alumno = Alumno(
                    dni=dni,
                    nombres=nombres,
                    ciclo_id=ciclo.id,
                    codigo_hash=codigo_hash,
                    codigo_cifrado=codigo_cifrado,
                )
                session.add(alumno)
            else:
                alumno.nombres = nombres
                alumno.ciclo_id = ciclo.id
                alumno.codigo_hash = codigo_hash
                alumno.codigo_cifrado = codigo_cifrado
                alumno.codigo_activo = True
                await session.execute(delete(Nota).where(Nota.alumno_id == dni))

            await session.flush()

            for indice, curso in cursos.items():
                nota = normalizar_nota(fila[indice] if indice < len(fila) else None)
                if nota is not None:
                    session.add(
                        Nota(alumno_id=dni, curso_id=curso.id, nota=nota)
                    )

            alumnos_ciclo += 1

        resumen.ciclos.append(
            ResumenCiclo(
                ciclo=nombre_ciclo,
                alumnos=alumnos_ciclo,
                codigos_nuevos=codigos_nuevos,
                codigos_reutilizados=codigos_reutilizados,
            )
        )
        resumen.total_alumnos += alumnos_ciclo

    await session.commit()
    return resumen
