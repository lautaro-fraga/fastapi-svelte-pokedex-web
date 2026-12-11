from typing import Optional

from pydantic import BaseModel, Field

from schemas.common import NamedEntity
from schemas.member import MemberResponse, MemberWithStats


class TeamBase(NamedEntity):
    generation: NamedEntity


class TeamResponse(TeamBase):
    members: list[MemberResponse] | None = []


class TeamDetail(TeamBase):
    members: list[MemberWithStats]


class TeamSummary(TeamBase):
    member_count: int


class TeamWrite(BaseModel):
    name: str
    generation_id: int


class TeamCreate(TeamWrite):
    pass


class TeamUpdate(TeamWrite):
    pass


class TeamFilters(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
