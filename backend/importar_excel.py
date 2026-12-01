import asyncio
import os
from pathlib import Path

from app.database import AsyncSessionLocal, engine
from app.servicios.importador import cargar_libro, importar_libro

RUTA_POR_DEFECTO = Path(__file__).resolve().parents[1] / "NOTAS_20026_I (1).xlsx"


async def importar(ruta: Path | None = None):
    ruta = ruta or Path(os.getenv("EXCEL_PATH", RUTA_POR_DEFECTO))
    libro = cargar_libro(ruta)

    async with AsyncSessionLocal() as session:
        return await importar_libro(session, libro)


async def main() -> None:
    resumen = await importar()
    await engine.dispose()
    print(
        f"Importados {resumen.total_alumnos} alumnos; "
        f"{len(resumen.codigos)} códigos generados."
    )


if __name__ == "__main__":
    asyncio.run(main())
