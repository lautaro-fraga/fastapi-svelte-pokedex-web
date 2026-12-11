from typing import Optional

from pydantic import BaseModel, Field

from schemas.common import NamedEntity
from schemas.member import MemberResponse, MemberWithStats


class TeamBase(NamedEntity):
    generacion: NamedEntity


class TeamResponse(TeamBase):
    integrantes: list[MemberResponse] | None = []


class TeamDetail(TeamBase):
    integrantes: list[MemberWithStats]


class TeamSummary(TeamBase):
    cant_integrantes: int


class TeamWrite(BaseModel):
    nombre: str
    id_generacion: int


class TeamCreate(TeamWrite):
    pass


class TeamUpdate(TeamWrite):
    pass


class TeamFilters(BaseModel):
    id: Optional[str] = None
    nombre: Optional[str] = None
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
