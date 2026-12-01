from pydantic import BaseModel


class CursoNota(BaseModel):
    curso: str
    nota: int
    estado: bool


class AlumnoResponse(BaseModel):
    ok: bool = True
    dni: str
    alumno: str
    ciclo: str
    cursos: list[CursoNota]
    promedio: int
    estado: bool


class ErrorResponse(BaseModel):
    ok: bool = False
    tipo: str
    mensaje: str


class NotFoundResponse(ErrorResponse):
    tipo: str = "no_encontrado"
    mensaje: str = (
        "No se encontró ningún alumno con ese DNI. "
        "Comuníquese con los administradores para ser registrado."
    )


class ConsultaRequest(BaseModel):
    dni: str
    codigo: str


class LoginRequest(BaseModel):
    usuario: str
    password: str


class CambioPasswordRequest(BaseModel):
    actual: str
    nueva: str


class AdminEstado(BaseModel):
    ok: bool = True
    autenticado: bool
    usuario: str | None = None


class CodigoGenerado(BaseModel):
    dni: str
    nombre: str
    codigo: str


class ResumenCiclo(BaseModel):
    ciclo: str
    alumnos: int
    codigos_nuevos: int
    codigos_reutilizados: int


class ResumenImportacion(BaseModel):
    ok: bool = True
    ciclos: list[ResumenCiclo]
    codigos: list[CodigoGenerado]
    total_alumnos: int


class ResumenCodigos(BaseModel):
    ok: bool = True
    alumnos: int
    codigos: list[CodigoGenerado]
