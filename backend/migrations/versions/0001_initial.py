"""Esquema inicial: ciclos, alumnos, cursos y notas

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-24
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "ciclos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )
    op.create_table(
        "alumnos",
        sa.Column("dni", sa.String(length=8), nullable=False),
        sa.Column("nombres", sa.String(length=200), nullable=False),
        sa.Column("ciclo_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["ciclo_id"], ["ciclos.id"]),
        sa.PrimaryKeyConstraint("dni"),
    )
    op.create_index("ix_alumnos_ciclo_id", "alumnos", ["ciclo_id"], unique=False)
    op.create_table(
        "cursos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ciclo_id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.ForeignKeyConstraint(["ciclo_id"], ["ciclos.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ciclo_id", "nombre", name="uq_cursos_ciclo_nombre"),
    )
    op.create_table(
        "notas",
        sa.Column("alumno_id", sa.String(length=8), nullable=False),
        sa.Column("curso_id", sa.Integer(), nullable=False),
        sa.Column("nota", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.ForeignKeyConstraint(["alumno_id"], ["alumnos.dni"]),
        sa.ForeignKeyConstraint(["curso_id"], ["cursos.id"]),
        sa.PrimaryKeyConstraint("alumno_id", "curso_id"),
    )


def downgrade() -> None:
    op.drop_table("notas")
    op.drop_table("cursos")
    op.drop_index("ix_alumnos_ciclo_id", table_name="alumnos")
    op.drop_table("alumnos")
    op.drop_table("ciclos")
