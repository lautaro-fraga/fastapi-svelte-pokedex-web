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
    MemberMove,
    Move,
    MoveGeneration,
    MoveType,
    Pokemon,
    PokemonGeneration,
    PokemonMoveMethod,
)
from schemas.common import NamedEntity
from schemas.member import MemberCreate, MemberMoveCreate
from schemas.team import TeamDetail, TeamFilters, TeamSummary, TeamWrite


@pytest.fixture
def db():
    return Database()


class TestDatabase:
    def test_add(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        team = db.create_team(
            session, TeamWrite(name="Team Rocket", generation_id=2)
        )
        assert team.id == 1
        assert team.name == "Team Rocket"
        assert team.generation.id == 2
        assert team.generation.name == "Generación II"
        assert team.members == []

    def test_list_empty(self, session: Session, db: Database):
        filters = TeamFilters()
        assert db.list_teams(session, filters) == []

    def test_list_non_empty(self, session: Session, db: Database):
        filters = TeamFilters()
        session.add(Generation(id=2, name="Generación II"))
        session.add(Generation(id=5, name="Generación V"))

        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        db.create_team(session, TeamWrite(name="Team Aqua", generation_id=5))

        assert db.list_teams(session, filters) == [
            TeamSummary(
                id=1,
                name="Team Rocket",
                generation=NamedEntity(id=2, name="Generación II"),
                member_count=0,
            ),
            TeamSummary(
                id=2,
                name="Team Aqua",
                generation=NamedEntity(id=5, name="Generación V"),
                member_count=0,
            ),
        ]

    def test_get_generation(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        gen = db.get_generation(session, 2)
        assert gen.id == 2
        assert gen.name == "Generación II"

    def test_delete_valid(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        session.add(Generation(id=5, name="Generación V"))
        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        db.create_team(session, TeamWrite(name="Team Aqua", generation_id=5))

        filters = TeamFilters()
        team = db.delete_team(session, 2)
        assert team.id == 2
        assert team.name == "Team Aqua"
        assert team.generation.id == 5
        assert team.generation.name == "Generación V"
        assert team.members == []

        assert db.list_teams(session, filters) == [
            TeamSummary(
                id=1,
                name="Team Rocket",
                generation=NamedEntity(id=2, name="Generación II"),
                member_count=0,
            )
        ]

    def test_delete_non_existent(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))

        with pytest.raises(HTTPException, match="404: Team not found"):
            db.delete_team(session, 2)

    def test_update_valid(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        session.add(Generation(id=5, name="Generación V"))
        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        db.create_team(session, TeamWrite(name="Team Aqua", generation_id=5))

        updated_team = db.update_team(
            session, 2, TeamWrite(name="Team", generation_id=5)
        )

        assert updated_team.id == 2
        assert updated_team.name == "Team"
        assert updated_team.generation.id == 5
        assert updated_team.generation.name == "Generación V"
        assert updated_team.members == []

    def test_update_non_existent(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))

        with pytest.raises(HTTPException, match="404: Team not found"):
            db.update_team(session, 2, TeamWrite(name="Team", generation_id=3))

    def test_show_valid(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        team = db.create_team(
            session, TeamWrite(name="Team Rocket", generation_id=2)
        )
        assert db.get_team_detail(session, team.id) == TeamDetail(
            id=1,
            name="Team Rocket",
            generation=NamedEntity(id=2, name="Generación II"),
            members=[],
        )

    def test_show_invalid(self, session: Session, db: Database):
        session.add(Generation(id=2, name="Generación II"))
        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        with pytest.raises(HTTPException, match="404: Team not found"):
            db.get_team_detail(session, 2)

    def test_list_filters_by_name_and_id_and_member_count(
        self, session: Session, db: Database
    ):
        session.add(Generation(id=2, name="Generación II"))
        t1 = db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        db.create_team(session, TeamWrite(name="Team Aqua", generation_id=2))
        db.add_member(session, t1.id, MemberCreate(pokemon_id=3, nickname="Venus"))

        by_name = db.list_teams(session, TeamFilters(name="Rock"))
        assert len(by_name) == 1
        assert by_name[0].name == "Team Rocket"
        assert by_name[0].member_count == 1

        by_id = db.list_teams(session, TeamFilters(id="2"))
        assert len(by_id) == 1
        assert by_id[0].name == "Team Aqua"
        assert by_id[0].member_count == 0

    def test_duplicate_name_on_create_and_update_raises_400(
        self, session: Session, db: Database
    ):
        session.add(Generation(id=2, name="Generación II"))
        db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        t2 = db.create_team(session, TeamWrite(name="Team Aqua", generation_id=2))

        with pytest.raises(HTTPException) as exc_create:
            db.create_team(session, TeamWrite(name="Team Rocket", generation_id=2))
        assert exc_create.value.status_code == 400

        with pytest.raises(HTTPException) as exc_update:
            db.update_team(session, t2.id, TeamWrite(name="Team Rocket", generation_id=2))
        assert exc_update.value.status_code == 400

    def test_update_team_rejects_lower_generation_for_member_or_move(
        self, session: Session, db: Database
    ):
        session.add(Generation(id=2, name="Generación II"))
        session.add(Generation(id=5, name="Generación V"))
        gen5_mon = Pokemon(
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
        session.add(gen5_mon)
        session.add(PokemonGeneration(pokemon_id=591, generation_id=5))
        session.commit()

        team = db.create_team(session, TeamWrite(name="Gen5 Team", generation_id=5))
        db.add_member(session, team.id, MemberCreate(pokemon_id=591, nickname="Shroom"))

        with pytest.raises(HTTPException) as exc_mon:
            db.update_team(session, team.id, TeamWrite(name="Gen5 Team", generation_id=2))
        assert exc_mon.value.status_code == 400

        # Team with Gen 1 pokemon (id=3) learning a Gen 2 move (id=300)
        session.add(
            Move(
                id=300,
                name="Gen2 Move",
                category="físico",
                power=50,
                accuracy=100,
                power_points=10,
                effect="Test",
            )
        )
        session.add(MoveGeneration(move_id=300, generation_id=2))
        session.add(MoveType(move_id=300, type_id=12))
        session.add(PokemonMoveMethod(move_id=300, method_id=1, pokemon_id=3))
        session.commit()

        t_move = db.create_team(session, TeamWrite(name="Move Team", generation_id=2))
        m = db.add_member(session, t_move.id, MemberCreate(pokemon_id=3, nickname="Venus"))
        db.add_move_to_member(session, t_move.id, m.id, MemberMoveCreate(move_id=300))

        with pytest.raises(HTTPException) as exc_move:
            db.update_team(session, t_move.id, TeamWrite(name="Move Team", generation_id=1))
        assert exc_move.value.status_code == 400

    def test_delete_team_removes_member_move_rows(
        self, session: Session, db: Database
    ):
        from sqlmodel import select

        team = db.create_team(session, TeamWrite(name="Cascade Team", generation_id=1))
        member = db.add_member(session, team.id, MemberCreate(pokemon_id=3, nickname="Venus"))
        db.add_move_to_member(session, team.id, member.id, MemberMoveCreate(move_id=230))

        db.delete_team(session, team.id)
        remaining = session.exec(select(MemberMove)).all()
        assert remaining == []
