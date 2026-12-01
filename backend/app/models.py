from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Ciclo(Base):
    __tablename__ = "ciclos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)

    alumnos: Mapped[list["Alumno"]] = relationship(back_populates="ciclo")
    cursos: Mapped[list["Curso"]] = relationship(back_populates="ciclo")


class Alumno(Base):
    __tablename__ = "alumnos"

    dni: Mapped[str] = mapped_column(String(8), primary_key=True)
    nombres: Mapped[str] = mapped_column(String(200), nullable=False)
    ciclo_id: Mapped[int] = mapped_column(
        ForeignKey("ciclos.id"), nullable=False, index=True
    )
    codigo_hash: Mapped[str | None] = mapped_column(String(200), nullable=True)
    codigo_cifrado: Mapped[str | None] = mapped_column(String(200), nullable=True)
    codigo_activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    ciclo: Mapped["Ciclo"] = relationship(back_populates="alumnos")


class Curso(Base):
    __tablename__ = "cursos"
    __table_args__ = (
        UniqueConstraint("ciclo_id", "nombre", name="uq_cursos_ciclo_nombre"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ciclo_id: Mapped[int] = mapped_column(ForeignKey("ciclos.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)

    ciclo: Mapped["Ciclo"] = relationship(back_populates="cursos")
    notas: Mapped[list["Nota"]] = relationship(back_populates="curso")


class Nota(Base):
    __tablename__ = "notas"

    alumno_id: Mapped[str] = mapped_column(ForeignKey("alumnos.dni"), primary_key=True)
    curso_id: Mapped[int] = mapped_column(ForeignKey("cursos.id"), primary_key=True)
    nota: Mapped[Decimal] = mapped_column(Numeric(4, 2), nullable=False)

    curso: Mapped["Curso"] = relationship(back_populates="notas")


class Administrador(Base):
    __tablename__ = "administradores"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(200), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class Sesion(Base):
    __tablename__ = "sesiones"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    administrador_id: Mapped[int] = mapped_column(
        ForeignKey("administradores.id"), nullable=False, index=True
    )
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
