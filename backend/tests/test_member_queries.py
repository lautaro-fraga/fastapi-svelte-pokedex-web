import os
import sys

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database import Database
from models import (
    Generation,
    Move,
    MoveGeneration,
    MoveType,
    Pokemon,
    PokemonGeneration,
    PokemonMoveMethod,
)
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

    def test_freed_slot_ids_get_reused(self, session: Session, db: Database):
        team = db.create_team(session, TeamWrite(name="Slot Team", generation_id=1))
        m1 = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="One"))
        m2 = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="Two"))
        assert (m1.id, m2.id) == (1, 2)

        db.delete_member(session, team.id, 1)
        m_reused = db.add_member(
            session, team.id, MemberCreate(pokemon_id=3, nickname="Reused")
        )
        assert m_reused.id == 1

    def test_add_member_later_generation_raises_400(
        self, session: Session, db: Database
    ):
        session.add(Generation(id=5, name="Generación V"))
        session.add(
            Pokemon(
                id=591,
                name="amoonguss",
                image="url-591",
                height=0.6,
                weight=10.5,
                attack=85,
                defense=70,
                special_attack=85,
                special_defense=80,
                speed=30,
                hp=114,
            )
        )
        session.add(PokemonGeneration(pokemon_id=591, generation_id=5))
        session.commit()

        team = db.create_team(session, TeamWrite(name="Gen1 Team", generation_id=1))
        with pytest.raises(HTTPException) as exc_info:
            db.add_member(session, team.id, MemberCreate(pokemon_id=591, nickname="Late"))
        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Pokemon is not valid for this generation"

    def test_add_move_duplicate_and_later_generation(
        self, session: Session, db: Database
    ):
        session.add(Generation(id=2, name="Generación II"))
        session.add(
            Move(
                id=301,
                name="Late Move",
                category="físico",
                power=50,
                accuracy=100,
                power_points=10,
                effect="Test",
            )
        )
        session.add(MoveGeneration(move_id=301, generation_id=2))
        session.add(MoveType(move_id=301, type_id=12))
        session.add(PokemonMoveMethod(move_id=301, method_id=1, pokemon_id=3))
        session.commit()

        team = db.create_team(session, TeamWrite(name="Move Validation", generation_id=1))
        member = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="V"))
        db.add_move_to_member(session, team.id, member.id, MemberMoveCreate(move_id=230))

        with pytest.raises(HTTPException) as exc_dup:
            db.add_move_to_member(
                session, team.id, member.id, MemberMoveCreate(move_id=230)
            )
        assert exc_dup.value.status_code == 400
        assert exc_dup.value.detail == "Member already knows this move"

        with pytest.raises(HTTPException) as exc_gen:
            db.add_move_to_member(
                session, team.id, member.id, MemberMoveCreate(move_id=301)
            )
        assert exc_gen.value.status_code == 400
        assert exc_gen.value.detail == "Move does not belong to the team's generation"

    def test_update_member_duplicates_and_clear_moves(
        self, session: Session, db: Database
    ):
        team = db.create_team(session, TeamWrite(name="Update Moves", generation_id=1))
        member = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="V"))
        db.add_move_to_member(session, team.id, member.id, MemberMoveCreate(move_id=230))

        with pytest.raises(HTTPException) as exc_dup:
            db.update_member(
                session,
                team.id,
                member.id,
                MemberUpdate(nickname="V", moves=[230, 230]),
            )
        assert exc_dup.value.status_code == 400
        assert exc_dup.value.detail == "A member cannot have the same move twice"

        cleared = db.update_member(
            session, team.id, member.id, MemberUpdate(nickname="V2", moves=[])
        )
        assert cleared.nickname == "V2"
        assert cleared.moves == []

    def test_update_member_moves_none_keeps_moves(self, session: Session, db: Database):
        team = db.create_team(session, TeamWrite(name="None Moves", generation_id=1))
        member = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="V"))
        db.add_move_to_member(session, team.id, member.id, MemberMoveCreate(move_id=230))

        payload = MemberUpdate(nickname="V-Updated", moves=None)
        updated = db.update_member(session, team.id, member.id, payload)
        assert updated.nickname == "V-Updated"
        assert [m.id for m in updated.moves] == [230]

    def test_update_member_later_generation_move_raises_400_and_does_not_persist(
        self, session: Session, db: Database
    ):
        session.add(Generation(id=2, name="Generación II"))
        session.add(
            Move(
                id=168,
                name="Mismo Destino",
                category="estado",
                power=0,
                accuracy=0,
                power_points=5,
                effect="Test",
            )
        )
        session.add(MoveGeneration(move_id=168, generation_id=2))
        session.add(MoveType(move_id=168, type_id=12))
        session.add(PokemonMoveMethod(move_id=168, method_id=1, pokemon_id=3))
        session.commit()

        team = db.create_team(session, TeamWrite(name="Gen1 Move Check", generation_id=1))
        member = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="V"))
        db.add_move_to_member(session, team.id, member.id, MemberMoveCreate(move_id=230))

        with pytest.raises(HTTPException) as exc_info:
            db.update_member(
                session,
                team.id,
                member.id,
                MemberUpdate(nickname="Changed", moves=[168]),
            )
        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Move does not belong to the team's generation"

        detail = db.get_team_detail(session, team.id)
        assert detail.members[0].nickname == "V"
        assert [m.id for m in detail.members[0].moves] == [230]

    def test_add_member_no_generation_and_not_found(
        self, session: Session, db: Database
    ):
        session.add(
            Pokemon(
                id=10060,
                name="abomasnow-mega",
                image="url-10060",
                height=2.7,
                weight=185.0,
                attack=132,
                defense=105,
                special_attack=132,
                special_defense=105,
                speed=30,
                hp=90,
            )
        )
        session.commit()

        team = db.create_team(session, TeamWrite(name="Mega Check", generation_id=1))
        with pytest.raises(HTTPException) as exc_no_gen:
            db.add_member(
                session, team.id, MemberCreate(pokemon_id=10060, nickname="Mega")
            )
        assert exc_no_gen.value.status_code == 400
        assert exc_no_gen.value.detail == "Pokemon is not available in any generation"

        with pytest.raises(HTTPException) as exc_not_found:
            db.add_member(
                session, team.id, MemberCreate(pokemon_id=999999, nickname="Ghost")
            )
        assert exc_not_found.value.status_code == 404
        assert exc_not_found.value.detail == "Pokemon not found"
