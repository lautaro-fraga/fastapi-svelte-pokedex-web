from __future__ import annotations
from typing import List, Optional
from sqlmodel import Field, Relationship, SQLModel
import os

from models.general import basico
from models.integrantes import Integrante

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))


class Pokemon(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str = Field(unique=True)
    imagen: str = Field(unique=True)
    altura: int
    peso: int
    Ataque: int
    Defensa: int
    Ataque_Especial: int
    Defensa_Especial: int
    HP: int
    Velocidad: int


class Pokemon_Evolution(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True)
    evolution_id: int = Field(foreign_key="pokemon.id", primary_key=True)


class Ability(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str


class Type(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str = Field(unique=True)


class Type_Weakness(SQLModel, table=True):
    type_id: int = Field(foreign_key="type.id", primary_key=True)
    weakness_id: int = Field(foreign_key="type.id", primary_key=True)


class Method(SQLModel, table=True):
    id: int = Field(primary_key=True)  # 1,2,4 -> level, egg, machine
    nombre: str = Field(unique=True)


class Movement(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str
    categoria: str
    potencia: int
    precision: int
    puntos_de_poder: int
    efecto: str


class Generation(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str = Field(unique=True)


class Team(SQLModel, table=True):
    id: int = Field(primary_key=True)
    nombre: str = Field(unique=True)
    generation_id: int = Field(foreign_key="generation.id")


class Member(SQLModel, table=True):
    global_id: int = Field(primary_key=True)
    team_id: int = Field(foreign_key="team.id")
    id_within_team: int
    nickname: str
    pokemon_id: int = Field(foreign_key="pokemon.id")


class Member_Movement(SQLModel, table=True):
    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    member_id: int = Field(foreign_key="member.global_id", primary_key=True)


class Movements_Method_Pokemon(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    method_id: int = Field(foreign_key="method.id", primary_key=True)


class Generation_Pokemon(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", primary_key=True)


class Ability_Pokemon(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    ability_id: int = Field(foreign_key="ability.id", primary_key=True)


class Type_Pokemon(SQLModel, table=True):
    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    type_id: int = Field(foreign_key="type.id", primary_key=True)


class Movements_Generation(SQLModel, table=True):
    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", primary_key=True)


class Movements_Types(SQLModel, table=True):
    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    type_id: int = Field(foreign_key="generation.id", primary_key=True)


class FiltrosEquipo(SQLModel):
    id: Optional[str] | None = None
    nombre: Optional[str] | None = None
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)


class MemberWithRelationships(Member):
    team: Optional["TeamWithRelationships"] = Relationship(back_populates="members")
    movements: List["MovementWithRelationships"] = Relationship(
        back_populates="members", link_model=Member_Movement
    )


class MovementWithRelationships(Movement):
    members: List["MemberWithRelationships"] = Relationship(
        back_populates="movements", link_model=Member_Movement
    )
    pokemons: List["PokemonWithRelationships"] = Relationship(
        back_populates="movements", link_model=Movements_Method_Pokemon
    )
    generations: List["GenerationsWithRelationships"] = Relationship(
        back_populates="movements", link_model=Movements_Generation
    )
    types: List["TypeWithRelationships"] = Relationship(
        back_populates="movements", link_model=Movements_Types
    )


class TeamWithRelationships(Team):
    members: List["MemberWithRelationships"] = Relationship(back_populates="team")


class PokemonWithRelationships(Pokemon):
    generations: List["GenerationsWithRelationships"] = Relationship(
        back_populates="pokemons", link_model=Generation_Pokemon
    )
    movements: List["MovementWithRelationships"] = Relationship(
        back_populates="pokemons", link_model=Movements_Method_Pokemon
    )
    abilities: List["AbilityWithRelationships"] = Relationship(
        back_populates="pokemons", link_model=Ability_Pokemon
    )
    types: List["TypeWithRelationships"] = Relationship(
        back_populates="pokemons", link_model=Type_Pokemon
    )


class GenerationsWithRelationships(Generation):
    pokemons: List["PokemonWithRelationships"] = Relationship(
        back_populates="generations", link_model=Generation_Pokemon
    )
    movements: List["MovementWithRelationships"] = Relationship(
        back_populates="generations", link_model=Movements_Generation
    )


class TypeWithRelationships(Type):
    movements: List["MovementWithRelationships"] = Relationship(
        back_populates="types", link_model=Movements_Types
    )
    pokemons: List["PokemonWithRelationships"] = Relationship(
        back_populates="types", link_model=Type_Pokemon
    )


class AbilityWithRelationships(Ability):
    pokemons: List["PokemonWithRelationships"] = Relationship(
        back_populates="abilities", link_model=Ability_Pokemon
    )


class MethodWithRelationships(Method):
    pokemons: List["PokemonWithRelationships"] = Relationship(
        back_populates="methods", link_model=Movements_Method_Pokemon
    )
