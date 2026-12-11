import os
import sys

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from database.seed.csv_loader import construct_database
from schemas.common import NamedEntity
from schemas.member import MemberResponse
from schemas.move import MoveResponse
from schemas.pokemon import PokemonSummary
from schemas.team import TeamResponse, TeamSummary, TeamWrite

pokedex, moves = construct_database()
a = pokedex
b = moves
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

member = MemberResponse(
    id=1, nickname="UWU", pokemon=PokemonSummary(**(a[1])), moves=[]
)
move_list = [MoveResponse(**dict_move[x]) for x in [223, 249, 263, 264]]

generation_2 = NamedEntity(id=2, name="Generación II")
team_rocket = TeamResponse(
    id=1, name="Team Rocket", generation=generation_2, members=[]
)
team_rocket_upsert = TeamWrite(name="Team Rocket", generation_id=2)
team_rocket_show = TeamSummary(
    id=1, name="Team Rocket", generation=generation_2, member_count=0
)

generation_5 = NamedEntity(id=5, name="Generación V")
team_aqua = TeamResponse(id=2, name="Team Aqua", generation=generation_5, members=[])
team_aqua_upsert = TeamWrite(name="Team Aqua", generation_id=5)
team_aqua_show = TeamSummary(
    id=2, name="Team Aqua", generation=generation_5, member_count=0
)

team_gen8_upsert = TeamWrite(name="Team LLENO", generation_id=8)
team_full = TeamResponse(
    id=3,
    name="Team LLENO",
    generation=NamedEntity(id=8, name="Generación VIII"),
    members=[
        MemberResponse(
            id=i,
            nickname="UWU",
            pokemon=PokemonSummary(**(a[891])),
            moves=move_list,
        )
        for i in [1, 2, 3, 4, 5, 6]
    ],
)
team_bulba = TeamResponse(
    id=4,
    name="Team BULBA",
    generation=NamedEntity(id=8, name="Generación VIII"),
    members=[
        MemberResponse(
            id=1,
            nickname="bulbasaurrrr",
            pokemon=PokemonSummary(**(a[1])),
            moves=[],
        )
    ],
)
team_kubfu = TeamResponse(
    id=5,
    name="Team KUBFU",
    generation=NamedEntity(id=8, name="Generación VIII"),
    members=[
        MemberResponse(
            id=1,
            nickname="kubfu panda",
            pokemon=PokemonSummary(**(a[891])),
            moves=[],
        )
    ],
)
