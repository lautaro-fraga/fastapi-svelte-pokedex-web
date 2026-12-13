from typing import Annotated, Optional

from pydantic import BaseModel, Field, StringConstraints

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
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    generation_id: int


class TeamCreate(TeamWrite):
    pass


class TeamUpdate(TeamWrite):
    pass


class TeamFilters(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
