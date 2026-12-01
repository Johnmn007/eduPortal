import asyncio

from sqlalchemy import select

from app.database import AsyncSessionLocal, engine
from app.models import Alumno, Ciclo, Curso, Nota

CURSOS_POR_CICLO = {
    "I Ciclo": ["Matemáticas", "Comunicación", "Inglés"],
    "II Ciclo": ["Base de datos", "Programación", "Contabilidad", "Inglés"],
    "III Ciclo": ["Desarrollo web", "Redes", "Proyecto integrador"],
}

ALUMNOS = [
    {
        "dni": "12345678",
        "nombres": "Ana María Rojas Paredes",
        "ciclo": "I Ciclo",
        "notas": {"Matemáticas": 14, "Comunicación": 16, "Inglés": 13},
    },
    {
        "dni": "87654321",
        "nombres": "Luis Alberto Quispe Vargas",
        "ciclo": "I Ciclo",
        "notas": {"Matemáticas": 12.5, "Comunicación": 11, "Inglés": 14},
    },
    {
        "dni": "45678912",
        "nombres": "Carmen Rosa Medina Flores",
        "ciclo": "II Ciclo",
        "notas": {"Base de datos": 11, "Programación": 12, "Contabilidad": 10, "Inglés": 13},
    },
    {
        "dni": "22334455",
        "nombres": "Diego Fernando Vega Soto",
        "ciclo": "III Ciclo",
        "notas": {"Desarrollo web": 17, "Redes": 15, "Proyecto integrador": 18},
    },
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        ciclos: dict[str, int] = {}

        for nombre in CURSOS_POR_CICLO:
            ciclo = (
                await session.execute(select(Ciclo).where(Ciclo.nombre == nombre))
            ).scalar_one_or_none()
            if ciclo is None:
                ciclo = Ciclo(nombre=nombre)
                session.add(ciclo)
                await session.flush()
            ciclos[nombre] = ciclo.id

        cursos: dict[tuple[str, str], int] = {}
        for nombre_ciclo, nombres_cursos in CURSOS_POR_CICLO.items():
            for nombre_curso in nombres_cursos:
                clave = (nombre_ciclo, nombre_curso)
                curso = (
                    await session.execute(
                        select(Curso).where(
                            Curso.ciclo_id == ciclos[nombre_ciclo],
                            Curso.nombre == nombre_curso,
                        )
                    )
                ).scalar_one_or_none()
                if curso is None:
                    curso = Curso(ciclo_id=ciclos[nombre_ciclo], nombre=nombre_curso)
                    session.add(curso)
                    await session.flush()
                cursos[clave] = curso.id

        for alumno_seed in ALUMNOS:
            existe = (
                await session.execute(
                    select(Alumno).where(Alumno.dni == alumno_seed["dni"])
                )
            ).scalar_one_or_none()
            if existe is not None:
                continue

            alumno = Alumno(
                dni=alumno_seed["dni"],
                nombres=alumno_seed["nombres"],
                ciclo_id=ciclos[alumno_seed["ciclo"]],
            )
            session.add(alumno)

            for nombre_curso, nota in alumno_seed["notas"].items():
                session.add(
                    Nota(
                        alumno_id=alumno_seed["dni"],
                        curso_id=cursos[(alumno_seed["ciclo"], nombre_curso)],
                        nota=nota,
                    )
                )

        await session.commit()


async def main() -> None:
    await seed()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
