from sqlmodel import Field, SQLModel


class PokemonType(SQLModel, table=True):
    __tablename__ = "pokemon_type"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    type_id: int = Field(foreign_key="type.id", primary_key=True)


class PokemonAbility(SQLModel, table=True):
    __tablename__ = "pokemon_ability"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    ability_id: int = Field(foreign_key="ability.id", primary_key=True)


class PokemonGeneration(SQLModel, table=True):
    __tablename__ = "pokemon_generation"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", primary_key=True)


class PokemonMoveMethod(SQLModel, table=True):
    __tablename__ = "pokemon_move_method"

    pokemon_id: int = Field(foreign_key="pokemon.id", primary_key=True)
    move_id: int = Field(foreign_key="move.id", primary_key=True)
    method_id: int = Field(foreign_key="method.id", primary_key=True)


class MoveGeneration(SQLModel, table=True):
    __tablename__ = "move_generation"

    move_id: int = Field(foreign_key="move.id", primary_key=True)
    generation_id: int = Field(foreign_key="generation.id", primary_key=True)


class MoveType(SQLModel, table=True):
    __tablename__ = "move_type"

    move_id: int = Field(foreign_key="move.id", primary_key=True)
    type_id: int = Field(foreign_key="type.id", primary_key=True)
