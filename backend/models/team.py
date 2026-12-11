from sqlmodel import Field, SQLModel


class Team(SQLModel, table=True):
    __tablename__ = "team"

    id: int = Field(primary_key=True)
    name: str = Field(unique=True)
    generation_id: int = Field(foreign_key="generation.id")


class Member(SQLModel, table=True):
    __tablename__ = "member"

    global_id: int = Field(primary_key=True)
    team_id: int = Field(foreign_key="team.id")
    id_within_team: int
    nickname: str
    pokemon_id: int = Field(foreign_key="pokemon.id")


class MemberMove(SQLModel, table=True):
    __tablename__ = "member_move"

    move_id: int = Field(foreign_key="move.id", primary_key=True)
    member_id: int = Field(foreign_key="member.global_id", primary_key=True)
