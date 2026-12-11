from pydantic import BaseModel


class NamedEntity(BaseModel):
    id: int
    name: str


GenerationResponse = NamedEntity


class TypeWithWeaknesses(NamedEntity):
    weaknesses: list[NamedEntity]


class ErrorResponse(BaseModel):
    detail: str
