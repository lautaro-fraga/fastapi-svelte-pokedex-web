import sys
import os
from typing import Annotated

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from fastapi import HTTPException
from database import Database
import pytest
from schemas.team import (
    TeamDetail as EquipoConStats,
    TeamSummary as EquipoShow,
    TeamWrite as EquipoUpsert,
    TeamFilters as FiltrosEquipo,
)
from schemas.common import NamedEntity as basico
from models import Generation
from sqlmodel import SQLModel, Session, create_engine
from tests.mock_utils import mock_session as session


@pytest.fixture
def db():
    return Database()


class TestDatabase:
    def test_add(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Team Rocket", id_generacion=2)
        )
        assert equipo.id == 1
        assert equipo.nombre == "Team Rocket"
        assert equipo.generacion.id == 2
        assert equipo.generacion.nombre == "Generación II"
        assert equipo.integrantes == []

    def test_list_vacio(self, session: Session, db: Database):
        filtros = FiltrosEquipo()
        assert db.list_equipos(session, filtros) == []

    def test_list_no_vacio(self, session: Session, db: Database):
        filtros = FiltrosEquipo()
        session.add(Generation(id=2, nombre="Generación II"))
        session.add(Generation(id=5, nombre="Generación V"))

        db.add_equipo(session, EquipoUpsert(nombre="Team Rocket", id_generacion=2))
        db.add_equipo(session, EquipoUpsert(nombre="Team Aqua", id_generacion=5))

        assert db.list_equipos(session, filtros) == [
            EquipoShow(
                id=1,
                nombre="Team Rocket",
                generacion=basico(id=2, nombre="Generación II"),
                cant_integrantes=0,
            ),
            EquipoShow(
                id=2,
                nombre="Team Aqua",
                generacion=basico(id=5, nombre="Generación V"),
                cant_integrantes=0,
            ),
        ]

    def test_find_gen(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        gen = db.find_gen(session, 2)
        assert gen.id == 2
        assert gen.nombre == "Generación II"

    def test_delete_valido(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        session.add(Generation(id=5, nombre="Generación V"))
        db.add_equipo(session, EquipoUpsert(nombre="Team Rocket", id_generacion=2))
        db.add_equipo(session, EquipoUpsert(nombre="Team Aqua", id_generacion=5))

        filtros = FiltrosEquipo()
        equipo = db.delete_equipo(session, 2)
        assert equipo.id == 2
        assert equipo.nombre == "Team Aqua"
        assert equipo.generacion.id == 5
        assert equipo.generacion.nombre == "Generación V"
        assert equipo.integrantes == []

        assert db.list_equipos(session, filtros) == [
            EquipoShow(
                id=1,
                nombre="Team Rocket",
                generacion=basico(id=2, nombre="Generación II"),
                cant_integrantes=0,
            )
        ]

    def test_delete_no_existente(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        db.add_equipo(session, EquipoUpsert(nombre="Team Rocket", id_generacion=2))

        with pytest.raises(HTTPException, match="404: Equipo not found"):
            db.delete_equipo(session, 2)

    def test_update_valido(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        session.add(Generation(id=5, nombre="Generación V"))
        db.add_equipo(session, EquipoUpsert(nombre="Team Rocket", id_generacion=2))
        db.add_equipo(session, EquipoUpsert(nombre="Team Aqua", id_generacion=5))

        equipo_actualizado = db.update_equipo(
            session, 2, EquipoUpsert(nombre="Equipo", id_generacion=5)
        )

        assert equipo_actualizado.id == 2
        assert equipo_actualizado.nombre == "Equipo"
        assert equipo_actualizado.generacion.id == 5
        assert equipo_actualizado.generacion.nombre == "Generación V"
        assert equipo_actualizado.integrantes == []

    def test_update_no_existente(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        db.add_equipo(session, EquipoUpsert(nombre="Team Rocket", id_generacion=2))

        with pytest.raises(HTTPException, match="404: Equipo not found"):
            db.update_equipo(session, 2, EquipoUpsert(nombre="Equipo", id_generacion=3))

    def test_show_valido(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Team Rocket", id_generacion=2)
        )
        assert db.show_equipo(session, equipo.id) == EquipoConStats(
            id=1,
            nombre="Team Rocket",
            generacion=basico(id=2, nombre="Generación II"),
            integrantes=[],
        )

    def test_show_invalido(self, session: Session, db: Database):
        session.add(Generation(id=2, nombre="Generación II"))
        db.add_equipo(session, EquipoUpsert(nombre="Team Rocket", id_generacion=2))
        with pytest.raises(HTTPException, match="404: Equipo not found"):
            db.show_equipo(session, 2)
