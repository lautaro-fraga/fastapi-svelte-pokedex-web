"""Crear tablas equipo e integrante

Revision ID: 96c495bdb4ef
Revises: 96de2a1eb563
Create Date: 2025-05-21 11:23:33.742888

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "96c495bdb4ef"
down_revision: Union[str, None] = "96de2a1eb563"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "team",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.String, unique=True, nullable=False),
        sa.Column(
            "generation_id", sa.Integer, sa.ForeignKey("generation.id"), nullable=False
        ),
    )
    op.create_table(
        "member",
        sa.Column("global_id", sa.Integer, primary_key=True),
        sa.Column("team_id", sa.Integer, sa.ForeignKey("team.id"), nullable=False),
        sa.Column("id_within_team", sa.Integer, nullable=False),
        sa.Column("nickname", sa.String, nullable=False),
        sa.Column(
            "pokemon_id", sa.Integer, sa.ForeignKey("pokemon.id"), nullable=False
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("team")
    op.drop_table("member")
