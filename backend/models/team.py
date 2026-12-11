from sqlmodel import Field, SQLModel


class Team(SQLModel, table=True):
    __tablename__ = "team"

    id: int = Field(primary_key=True)
    nombre: str = Field(unique=True)
    generation_id: int = Field(foreign_key="generation.id")


class Member(SQLModel, table=True):
    __tablename__ = "member"

    global_id: int = Field(primary_key=True)
    team_id: int = Field(foreign_key="team.id")
    id_within_team: int
    nickname: str
    pokemon_id: int = Field(foreign_key="pokemon.id")


class MemberMovement(SQLModel, table=True):
    __tablename__ = "member_movement"

    movement_id: int = Field(foreign_key="movement.id", primary_key=True)
    member_id: int = Field(foreign_key="member.global_id", primary_key=True)
