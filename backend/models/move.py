from sqlmodel import Field, SQLModel


class Movement(SQLModel, table=True):
    __tablename__ = "movement"

    id: int = Field(primary_key=True)
    nombre: str
    categoria: str
    potencia: int
    precision: int
    puntos_de_poder: int
    efecto: str
