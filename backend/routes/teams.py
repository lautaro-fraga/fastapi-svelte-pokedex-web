from typing import Annotated

from fastapi import APIRouter, Query, status

from core.dependencies import DatabaseDep, SessionDep
from schemas.common import ErrorResponse
from schemas.team import (
    TeamCreate,
    TeamDetail,
    TeamFilters,
    TeamResponse,
    TeamSummary,
    TeamUpdate,
)

router = APIRouter()


@router.get("/teams/")
def list_teams(
    session: SessionDep,
    db: DatabaseDep,
    filters: Annotated[TeamFilters, Query()],
) -> list[TeamSummary]:
    return db.list_teams(session, filters)


@router.get(
    "/teams/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}}
)
def get_team(session: SessionDep, db: DatabaseDep, id: int) -> TeamDetail:
    return db.get_team_detail(session, id)


@router.post("/teams/", status_code=status.HTTP_201_CREATED)
def create_team(
    session: SessionDep, db: DatabaseDep, team_data: TeamCreate
) -> TeamDetail:
    return db.create_team(session, team_data)


@router.put(
    "/teams/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}}
)
def update_team(
    session: SessionDep, db: DatabaseDep, id: int, team_data: TeamUpdate
) -> TeamResponse:
    return db.update_team(session, id, team_data)


@router.delete(
    "/teams/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}}
)
def delete_team(session: SessionDep, db: DatabaseDep, id: int) -> TeamDetail:
    return db.delete_team(session, id)
