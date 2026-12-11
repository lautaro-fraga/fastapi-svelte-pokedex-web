from sqlmodel import Field, SQLModel


class Move(SQLModel, table=True):
    __tablename__ = "move"

    id: int = Field(primary_key=True)
    name: str
    category: str
    power: int
    accuracy: int
    power_points: int
    effect: str
