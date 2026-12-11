from sqlmodel import Field, SQLModel


class PokemonType(SQLModel, table=True):
    __tablename__ = "type_pokemon"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    type_id: int = Field(foreign_key="type.id", primary_key=True)


class PokemonAbility(SQLModel, table=True):
    __tablename__ = "ability_pokemon"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    ability_id: int = Field(foreign_key="ability.id", primary_key=True)


class PokemonGeneration(SQLModel, table=True):
    __tablename__ = "generation_pokemon"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", primary_key=True)


class PokemonMoveMethod(SQLModel, table=True):
    __tablename__ = "movements_method_pokemon"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    method_id: int = Field(foreign_key="method.id", primary_key=True)


class MoveGeneration(SQLModel, table=True):
    __tablename__ = "movements_generation"

    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", primary_key=True)


class MoveType(SQLModel, table=True):
    __tablename__ = "movements_types"

    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    type_id: int = Field(foreign_key="type.id", primary_key=True)
