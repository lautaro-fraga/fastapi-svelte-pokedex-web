from fastapi import APIRouter

from routes import generations, members, moves, pokemon, teams, types

api_router = APIRouter()
api_router.include_router(generations.router, tags=["Generations"])
api_router.include_router(moves.router, tags=["Moves"])
api_router.include_router(pokemon.router, tags=["Pokemon"])
api_router.include_router(teams.router, tags=["Teams"])
api_router.include_router(
    members.router,
    prefix="/teams/{team_id}/members",
    tags=["Members"],
)
api_router.include_router(types.router, prefix="/types", tags=["Types"])
