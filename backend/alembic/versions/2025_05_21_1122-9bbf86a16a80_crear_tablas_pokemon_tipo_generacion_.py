"""Crear tablas pokemon, tipo, generacion, habilidad y evolucion

Revision ID: 9bbf86a16a80
Revises:
Create Date: 2025-05-21 11:22:44.748384

"""

import os
from typing import Sequence, Union

from alembic import op
import sqlmodel as sq
from data_processing import TYPE_NAMES, GENERATION_NAMES, ABILITY_NAMES

# revision identifiers, used by Alembic.
revision: str = "9bbf86a16a80"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ID_HP = 1
ID_ATT = 2
ID_DEF = 3
ID_SPA = 4
ID_SPD = 5
ID_SPE = 6

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))


# Crea una tabla con los campos id y nombre y los llena con la información del archivo
def tabla_id_nombre(nombre: str) -> None:
    op.create_table(
        nombre,
        sq.Column("id", sq.Integer, primary_key=True),
        sq.Column("nombre", sq.Text, nullable=False),
    )


def tabla_pokemon() -> None:
    op.create_table(
        "pokemon",
        sq.Column("id", sq.Integer, primary_key=True),
        sq.Column("nombre", sq.Text, nullable=False),
        sq.Column("imagen", sq.Text, nullable=False),
        sq.Column("altura", sq.Integer, nullable=False),
        sq.Column("peso", sq.Integer, nullable=False),
        sq.Column("HP", sq.Integer, nullable=False),
        sq.Column("ataque", sq.Integer, nullable=False),
        sq.Column("defensa", sq.Integer, nullable=False),
        sq.Column("ataque_especial", sq.Integer, nullable=False),
        sq.Column("defensa_especial", sq.Integer, nullable=False),
        sq.Column("velocidad", sq.Integer, nullable=False),
    )


def tabla_evolucion() -> None:
    op.create_table(
        "pokemon_evolution",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("evolution_id", sq.Integer, primary_key=True),
        sq.ForeignKeyConstraint(["pokemon_id"], ["pokemon.id"]),
        sq.ForeignKeyConstraint(["evolution_id"], ["pokemon.id"]),
    )


def upgrade() -> None:
    """Upgrade schema."""
    tabla_id_nombre("type")
    tabla_id_nombre("generation")
    tabla_id_nombre("ability")
    tabla_pokemon()
    tabla_evolucion()


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("type")
    op.drop_table("generation")
    op.drop_table("ability")
    op.drop_table("pokemon_evolution")
    op.drop_table("pokemon")
