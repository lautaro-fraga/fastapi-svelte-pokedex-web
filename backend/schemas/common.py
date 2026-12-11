from pydantic import BaseModel


class NamedEntity(BaseModel):
    id: int
    nombre: str


GenerationResponse = NamedEntity


class TypeWithWeaknesses(NamedEntity):
    debilidades: list[NamedEntity]


class ErrorResponse(BaseModel):
    detail: str
