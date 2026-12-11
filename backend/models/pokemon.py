from sqlmodel import Field, SQLModel


class Pokemon(SQLModel, table=True):
    __tablename__ = "pokemon"

    id: int = Field(primary_key=True)
    name: str = Field(unique=True)
    image: str = Field(unique=True)
    height: int
    weight: int
    attack: int
    defense: int
    special_attack: int
    special_defense: int
    hp: int
    speed: int


class PokemonEvolution(SQLModel, table=True):
    __tablename__ = "pokemon_evolution"

    pokemon_id: int = Field(primary_key=True)
    evolution_id: int = Field(foreign_key="pokemon.id", primary_key=True)


class Ability(SQLModel, table=True):
    __tablename__ = "ability"

    id: int = Field(primary_key=True)
    name: str


class Type(SQLModel, table=True):
    __tablename__ = "type"

    id: int = Field(primary_key=True)
    name: str = Field(unique=True)


class TypeWeakness(SQLModel, table=True):
    __tablename__ = "type_weakness"

    type_id: int = Field(foreign_key="type.id", primary_key=True)
    weakness_id: int = Field(foreign_key="type.id", primary_key=True)


class Generation(SQLModel, table=True):
    __tablename__ = "generation"

    id: int = Field(primary_key=True)
    name: str = Field(unique=True)


class Method(SQLModel, table=True):
    __tablename__ = "method"

    id: int = Field(primary_key=True)  # 1, 2, 4 -> level, egg, machine
    name: str = Field(unique=True)
