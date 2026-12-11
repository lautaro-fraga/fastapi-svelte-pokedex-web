import os
import sys

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database import Database
from schemas.member import MemberCreate, MemberMoveCreate, MemberUpdate
from schemas.team import TeamWrite


@pytest.fixture
def db():
    return Database()


class TestDBMember:
    def test_add_member_valid(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Team Test", generation_id=1)
        )
        member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )

        assert member.id == 1
        assert member.nickname == "Venus"
        assert member.pokemon.id == 3
        assert member.moves == []

    def test_add_member_team_full(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Team Full", generation_id=1)
        )
        for i in range(6):
            db.add_member(
                session, team.id, MemberCreate(pokemon_id=3, nickname=f"No. {i}")
            )
        try:
            db.add_member(
                session, team.id, MemberCreate(pokemon_id=3, nickname="Error")
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Team already has 6 members"

    def test_add_member_invalid(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Team Invalid Member", generation_id=1)
        )
        try:
            db.add_member(
                session, team.id, MemberCreate(pokemon_id=3, nickname="Error")
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Pokemon is not valid for this generation"

    def test_add_move_valid(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Move", generation_id=1)
        )
        member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )
        moves = db.add_move_to_member(
            session, team.id, member.id, MemberMoveCreate(move_id=230)
        )

        assert moves[0].id == 230
        assert moves[0].name == "Dulce Aroma"

    def test_add_move_member_full(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Move", generation_id=1)
        )
        member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )
        db.add_move_to_member(
            session, team.id, member.id, MemberMoveCreate(move_id=22)
        )
        db.add_move_to_member(
            session, team.id, member.id, MemberMoveCreate(move_id=72)
        )
        db.add_move_to_member(
            session, team.id, member.id, MemberMoveCreate(move_id=79)
        )
        db.add_move_to_member(
            session, team.id, member.id, MemberMoveCreate(move_id=71)
        )
        try:
            db.add_move_to_member(
                session, team.id, member.id, MemberMoveCreate(move_id=230)
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Member already has 4 moves"

    def test_add_move_non_existent(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Move", generation_id=1)
        )
        member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )
        try:
            db.add_move_to_member(
                session,
                team.id,
                member.id,
                MemberMoveCreate(move_id=9999999),
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Invalid move"

    def test_add_move_invalid(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Move", generation_id=1)
        )
        member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )
        try:
            db.add_move_to_member(
                session, team.id, member.id, MemberMoveCreate(move_id=1)
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Invalid move"

    def test_update_member_nickname_and_moves_ok(
        self, session: Session, db: Database
    ):
        team = db.create_team(
            session, TeamWrite(name="Test Update", generation_id=1)
        )
        old_member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Ivy")
        )
        updated_member = db.update_member(
            session,
            team.id,
            old_member.id,
            MemberUpdate(nickname="Venus", moves=[230]),
        )

        assert updated_member.nickname == "Venus"
        assert updated_member.moves[0].id == 230

    def test_update_member_extra_move(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Update", generation_id=1)
        )
        old_member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )

        try:
            db.update_member(
                session,
                team.id,
                old_member.id,
                MemberUpdate(nickname="", moves=[22, 71, 72, 79, 230]),
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "A member cannot have more than 4 moves"

    def test_update_member_invalid_move(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Update", generation_id=1)
        )
        old_member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )

        try:
            db.update_member(
                session,
                team.id,
                old_member.id,
                MemberUpdate(nickname="", moves=[1]),
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Invalid move"

    def test_delete_member_ok(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Delete", generation_id=1)
        )
        member = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Venus")
        )
        deleted = db.delete_member(session, team.id, member.id)

        assert deleted.pokemon.id == 3
        assert deleted.nickname == "Venus"

    def test_delete_member_failed(self, session: Session, db: Database):
        team = db.create_team(
            session, TeamWrite(name="Test Delete", generation_id=1)
        )

        try:
            db.delete_member(session, team.id, 1)
        except HTTPException as e:
            assert e.status_code == 404
            assert str(e.detail) == "Member not found"
