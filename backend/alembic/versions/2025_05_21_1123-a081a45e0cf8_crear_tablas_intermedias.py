"""Crear tablas intermedias

Revision ID: a081a45e0cf8
Revises: 96c495bdb4ef
Create Date: 2025-05-21 11:23:56.837259

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a081a45e0cf8"
down_revision: Union[str, None] = "96c495bdb4ef"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "ability_pokemon",
        sa.Column(
            "pokemon_id", sa.Integer, sa.ForeignKey("pokemon.id"), primary_key=True
        ),
        sa.Column(
            "ability_id", sa.Integer, sa.ForeignKey("ability.id"), primary_key=True
        ),
    )

    op.create_table(
        "type_weakness",
        sa.Column("type_id", sa.Integer, sa.ForeignKey("type.id"), primary_key=True),
        sa.Column(
            "weakness_id", sa.Integer, sa.ForeignKey("type.id"), primary_key=True
        ),
    )

    op.create_table(
        "method",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.String, nullable=False),
    )

    op.create_table(
        "member_movement",
        sa.Column(
            "movement_id", sa.Integer, sa.ForeignKey("movement.id"), primary_key=True
        ),
        sa.Column(
            "member_id", sa.Integer, sa.ForeignKey("member.global_id"), primary_key=True
        ),
    )

    op.create_table(
        "movements_method_pokemon",
        sa.Column(
            "pokemon_id", sa.Integer, sa.ForeignKey("pokemon.id"), primary_key=True
        ),
        sa.Column(
            "movement_id", sa.Integer, sa.ForeignKey("movement.id"), primary_key=True
        ),
        sa.Column(
            "method_id", sa.Integer, sa.ForeignKey("method.id"), primary_key=True
        ),
    )

    op.create_table(
        "generation_pokemon",
        sa.Column(
            "pokemon_id", sa.Integer, sa.ForeignKey("pokemon.id"), primary_key=True
        ),
        sa.Column(
            "generation_id",
            sa.Integer,
            sa.ForeignKey("generation.id"),
            primary_key=True,
        ),
    )

    op.create_table(
        "type_pokemon",
        sa.Column(
            "pokemon_id", sa.Integer, sa.ForeignKey("pokemon.id"), primary_key=True
        ),
        sa.Column("type_id", sa.Integer, sa.ForeignKey("type.id"), primary_key=True),
    )

    op.create_table(
        "movements_generation",
        sa.Column(
            "movement_id", sa.Integer, sa.ForeignKey("movement.id"), primary_key=True
        ),
        sa.Column(
            "generation_id",
            sa.Integer,
            sa.ForeignKey("generation.id"),
            primary_key=True,
        ),
    )

    op.create_table(
        "movements_types",
        sa.Column(
            "movement_id", sa.Integer, sa.ForeignKey("movement.id"), primary_key=True
        ),
        sa.Column("type_id", sa.Integer, sa.ForeignKey("type.id"), primary_key=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("movements_types")
    op.drop_table("movements_generation")
    op.drop_table("type_pokemon")
    op.drop_table("generation_pokemon")
    op.drop_table("movements_method_pokemon")
    op.drop_table("member_movement")
    op.drop_table("method")
    op.drop_table("type_weakness")
    op.drop_table("pokemon_ability")
