"""Crear tabla movimiento

Revision ID: 96de2a1eb563
Revises: 9bbf86a16a80
Create Date: 2025-05-21 11:23:11.970731

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "96de2a1eb563"
down_revision: Union[str, None] = "9bbf86a16a80"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "movement",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.String, nullable=False),
        sa.Column("categoria", sa.String, nullable=False),
        sa.Column("potencia", sa.Integer, nullable=False),
        sa.Column("precision", sa.Integer, nullable=False),
        sa.Column("puntos_de_poder", sa.Integer, nullable=False),
        sa.Column("efecto", sa.String, nullable=False),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("movement")
