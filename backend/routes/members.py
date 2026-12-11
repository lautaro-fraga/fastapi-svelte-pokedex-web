from fastapi import APIRouter, status

from core.dependencies import DatabaseDep, SessionDep
from schemas.common import ErrorResponse
from schemas.member import (
    MemberCreate,
    MemberMoveCreate,
    MemberResponse,
    MemberUpdate,
)

router = APIRouter()


@router.post("/", status_code=status.HTTP_201_CREATED)
def add_member(
    session: SessionDep,
    db: DatabaseDep,
    team_id: int,
    member_data: MemberCreate,
):
    return db.add_member(session, team_id, member_data)


@router.post("/{member_id}/moves", status_code=status.HTTP_201_CREATED)
def add_move(
    session: SessionDep,
    db: DatabaseDep,
    team_id: int,
    member_id: int,
    move_data: MemberMoveCreate,
):
    return db.add_move_to_member(session, team_id, member_id, move_data)


@router.put(
    "/{member_id}/",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def update_member(
    session: SessionDep,
    db: DatabaseDep,
    team_id: int,
    member_id: int,
    member_data: MemberUpdate,
) -> MemberResponse:
    return db.update_member(session, team_id, member_id, member_data)


@router.delete(
    "/{member_id}/",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def delete_member(
    session: SessionDep,
    db: DatabaseDep,
    team_id: int,
    member_id: int,
) -> MemberResponse:
    return db.delete_member(session, team_id, member_id)
