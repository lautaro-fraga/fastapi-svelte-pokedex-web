import os
import sys

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from schemas.team import (
    TeamSummary as EquipoShow,
    TeamResponse as Equipo,
    TeamWrite as EquipoUpsert,
)
from schemas.common import NamedEntity as basico
from schemas.member import MemberResponse as Integrante
from schemas.pokemon import PokemonSummary as Simple_Pokemon
from schemas.move import MoveResponse as Movimiento
from database.seed.csv_loader import construct_database

pokedex, movimientos = construct_database()
a = pokedex
b = movimientos
inverso_movimientos = {
    230: c[230],
    113: c[113],
    1: c[1],
    223: c[223],
    249: c[249],
    263: c[263],
    264: c[264],
}
inverso_tipos = {4: set([1]), 12: set([1])}
pokedex = {1: a[1], 891: a[891]}
dict_move = {
    1: b[1],
    113: b[113],
    230: b[230],
    223: b[223],
    249: b[249],
    263: b[263],
    264: b[264],
}


integrante = Integrante(
    id=1, apodo="UWU", pokemon=Simple_Pokemon(**(a[1])), movimientos=[]
)
lista_movimientos = []
for x in [223, 249, 263, 264]:
    lista_movimientos.append(Movimiento(**dict_move[x]))
generacion_2 = basico(id=2, nombre="Generación II")
team_rocket = Equipo(
    id=1, nombre="Team Rocket", generacion=generacion_2, integrantes=[]
)
team_rocket_upsert = EquipoUpsert(nombre="Team Rocket", id_generacion=2)
team_rocket_show = EquipoShow(
    id=1, nombre="Team Rocket", generacion=generacion_2, cant_integrantes=0
)

generacion_5 = basico(id=5, nombre="Generación V")
team_aqua = Equipo(id=2, nombre="Team Aqua", generacion=generacion_5, integrantes=[])
team_aqua_upsert = EquipoUpsert(nombre="Team Aqua", id_generacion=5)
team_aqua_show = EquipoShow(
    id=2, nombre="Team Aqua", generacion=generacion_5, cant_integrantes=0
)

team_gen8_upsert = EquipoUpsert(nombre="Team LLENO", id_generacion=8)
team_LLENO = Equipo(
    id=3,
    nombre="Team LLENO",
    generacion=basico(id=8, nombre="Generación VIII"),
    integrantes=[
        Integrante(
            id=i,
            apodo="UWU",
            pokemon=Simple_Pokemon(**(a[891])),
            movimientos=lista_movimientos,
        )
        for i in [1, 2, 3, 4, 5, 6]
    ],
)
team_BULBA = Equipo(
    id=4,
    nombre="Team BULBA",
    generacion=basico(id=8, nombre="Generación VIII"),
    integrantes=[
        Integrante(
            id=1,
            apodo="bulbasaurrrr",
            pokemon=Simple_Pokemon(**(a[1])),
            movimientos=[],
        )
    ],
)
team_KUBFU = Equipo(
    id=5,
    nombre="Team KUBFU",
    generacion=basico(id=8, nombre="Generación VIII"),
    integrantes=[
        Integrante(
            id=1,
            apodo="kubfu panda",
            pokemon=Simple_Pokemon(**(a[891])),
            movimientos=[],
        )
    ],
)
