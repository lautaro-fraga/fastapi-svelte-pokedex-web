import os
import sys

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database import Database
from models import Generation
from schemas.common import NamedEntity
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
