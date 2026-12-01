"""Códigos de acceso, administradores y sesiones

Revision ID: 0002_admin_codigos
Revises: 0001_initial
Create Date: 2026-11-24
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "0002_admin_codigos"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "alumnos", sa.Column("codigo_hash", sa.String(length=200), nullable=True)
    )
    op.add_column(
        "alumnos",
        sa.Column(
            "codigo_activo",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
    )
    op.create_table(
        "administradores",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.String(length=200), nullable=False),
        sa.Column(
            "activo", sa.Boolean(), nullable=False, server_default=sa.true()
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("usuario"),
    )
    op.create_table(
        "sesiones",
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("administrador_id", sa.Integer(), nullable=False),
        sa.Column("expira_en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["administrador_id"], ["administradores.id"]),
        sa.PrimaryKeyConstraint("token_hash"),
    )
    op.create_index(
        "ix_sesiones_administrador_id", "sesiones", ["administrador_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_sesiones_administrador_id", table_name="sesiones")
    op.drop_table("sesiones")
    op.drop_table("administradores")
    op.drop_column("alumnos", "codigo_activo")
    op.drop_column("alumnos", "codigo_hash")
