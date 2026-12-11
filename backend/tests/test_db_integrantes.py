import sys
import os

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

import pytest
from schemas.team import TeamWrite as EquipoUpsert
from schemas.member import (
    MemberCreate as IntegranteUpsert,
    MemberMoveCreate as MovimientoInput,
    MemberUpdate as IntegranteUpdateInput,
)
from database import Database
from sqlmodel import Session
from fastapi import HTTPException


@pytest.fixture
def db():
    return Database()


class TestDBIntegrante:
    def test_agregar_integrante_valido(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Team Test", id_generacion=1)
        )
        integrante = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )

        assert integrante.id == 1
        assert integrante.apodo == "Venus"
        assert integrante.pokemon.id == 3
        assert integrante.movimientos == []

    def test_agregar_integrante_equipo_lleno(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Team Lleno", id_generacion=1)
        )
        for i in range(6):
            db.agregar_integrante(
                session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo=f"N° {i}")
            )
        try:
            db.agregar_integrante(
                session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo=f"Error")
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "El equipo ya tiene 6 integrantes"

    def test_agregar_integrante_invalido(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Team Integrante Inválido", id_generacion=1)
        )
        try:
            db.agregar_integrante(
                session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo=f"Error")
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "El pokemon no es válido para esta generación"

    def test_agregar_movimiento_valido(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Mov", id_generacion=1)
        )
        integrante = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )
        movimiento = db.agregar_movimiento_a_integrante(
            session, equipo.id, integrante.id, MovimientoInput(id_movimiento=230)
        )

        assert movimiento[0].id == 230
        assert movimiento[0].nombre == "Dulce Aroma"

    def test_agregar_movimiento_integrante_lleno(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Mov", id_generacion=1)
        )
        integrante = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )
        db.agregar_movimiento_a_integrante(
            session, equipo.id, integrante.id, MovimientoInput(id_movimiento=22)
        )
        db.agregar_movimiento_a_integrante(
            session, equipo.id, integrante.id, MovimientoInput(id_movimiento=72)
        )
        db.agregar_movimiento_a_integrante(
            session, equipo.id, integrante.id, MovimientoInput(id_movimiento=79)
        )
        db.agregar_movimiento_a_integrante(
            session, equipo.id, integrante.id, MovimientoInput(id_movimiento=71)
        )
        try:
            db.agregar_movimiento_a_integrante(
                session, equipo.id, integrante.id, MovimientoInput(id_movimiento=230)
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "El integrante ya tiene 4 movimientos"

    def test_agregar_movimiento_inexistente(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Mov", id_generacion=1)
        )
        integrante = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )
        try:
            db.agregar_movimiento_a_integrante(
                session,
                equipo.id,
                integrante.id,
                MovimientoInput(id_movimiento=9999999),
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert (
                str(e.detail) == "Movimiento inválido"
            )

    def test_agregar_movimiento_invalido(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Mov", id_generacion=1)
        )
        integrante = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )
        try:
            db.agregar_movimiento_a_integrante(
                session, equipo.id, integrante.id, MovimientoInput(id_movimiento=1)
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Movimiento inválido"

    def test_editar_integrante_apodo_y_movimientos_ok(
        self, session: Session, db: Database
    ):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Editar", id_generacion=1)
        )
        integrante_viejo = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Ivy")
        )
        integrante_editado = db.editar_integrante_equipo(
            session,
            equipo.id,
            integrante_viejo.id,
            IntegranteUpdateInput(apodo="Venus", movimientos=[230]),
        )

        assert integrante_editado.apodo == "Venus"
        assert integrante_editado.movimientos[0].id == 230

    def test_editar_integrante_movimiento_extra(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Editar", id_generacion=1)
        )
        integrante_viejo = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )

        try:
            db.editar_integrante_equipo(
                session,
                equipo.id,
                integrante_viejo.id,
                IntegranteUpdateInput(apodo="", movimientos=[22, 71, 72, 79, 230]),
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Un integrante no puede tener más de 4 movimientos"

    def test_editar_integrante_movimiento_invalido(
        self, session: Session, db: Database
    ):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Editar", id_generacion=1)
        )
        integrante_viejo = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )

        try:
            db.editar_integrante_equipo(
                session,
                equipo.id,
                integrante_viejo.id,
                IntegranteUpdateInput(apodo="", movimientos=[1]),
            )
        except HTTPException as e:
            assert e.status_code == 400
            assert str(e.detail) == "Movimiento inválido"

    def test_eliminar_integrante_ok(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Eliminar", id_generacion=1)
        )
        integrante = db.agregar_integrante(
            session, equipo.id, IntegranteUpsert(id_pokemon=3, apodo="Venus")
        )
        eliminado = db.eliminar_integrante_equipo(session, equipo.id, integrante.id)

        assert eliminado.pokemon.id == 3
        assert eliminado.apodo == "Venus"

    def test_eliminar_integrante_fallido(self, session: Session, db: Database):
        equipo = db.add_equipo(
            session, EquipoUpsert(nombre="Test Eliminar", id_generacion=1)
        )

        try:
            db.eliminar_integrante_equipo(session, equipo.id, 1)
        except HTTPException as e:
            assert e.status_code == 404
            assert str(e.detail) == "Integrante not found"
