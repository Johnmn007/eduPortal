"""Código cifrado para consulta administrativa

Revision ID: 0003_codigo_cifrado
Revises: 0002_admin_codigos
Create Date: 2026-11-25
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "0003_codigo_cifrado"
down_revision: Union[str, None] = "0002_admin_codigos"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "alumnos",
        sa.Column("codigo_cifrado", sa.String(length=200), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("alumnos", "codigo_cifrado")
