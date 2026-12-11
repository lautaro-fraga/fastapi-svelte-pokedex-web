from fastapi import APIRouter

from routes import equipos, generaciones, integrantes, movimientos, pokemones, tipos

api_router = APIRouter()
api_router.include_router(generaciones.router_generación, tags=["Generaciones"])
api_router.include_router(movimientos.router_mov, tags=["Movimientos"])
api_router.include_router(pokemones.router_pok, tags=["Pokemons"])
api_router.include_router(equipos.router_equipo, tags=["Equipos"])
api_router.include_router(
    integrantes.router_int,
    prefix="/equipos/{id_equipo}/integrantes",
    tags=["integrantes"],
)
api_router.include_router(tipos.router_tipos, prefix="/tipos", tags=["Tipos"])
