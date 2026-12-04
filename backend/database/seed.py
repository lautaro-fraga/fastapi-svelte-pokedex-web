import sys
import os
from sqlmodel import Session, select
from sqlalchemy import Engine
from typing import Dict, Optional
from data_processing import construct_database
import logging
from fastapi import HTTPException, status

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(0, ROOT)

from data_processing import (
    create_generation_dictionary,
    create_pokemon_type_dictionary,
    extract_type_weakness,
    create_move_methods_dictionary,
    extract_add_abilties,
)

from models.sqlmodel import (
    Pokemon,
    Pokemon_Evolution,
    Type_Pokemon,
    Movements_Method_Pokemon,
    Ability_Pokemon,
    Generation_Pokemon,
    Movement,
    Movements_Generation,
    Movements_Types,
    Generation,
    Ability,
    Type,
    Type_Weakness,
    Method,
)
from constants import (
    ID,
    NAME,
    IMAGE,
    TYPE,
    WEAKNESS,
    GEN,
    HEIGHT,
    WEIGHT,
    ABILITIES,
    STATS,
    EFFECT,
    EGG_MOVES,
    MACHINE_MOVES,
    LEVEL_MOVES,
    POWER,
    ACCURACY,
    POWER_POINTS,
    CLASS,
    EVOLUTIONS,
    LEVEL_ID,
    MACHINE_ID,
    EGG_ID,
)

logger = logging.getLogger(__name__)


class SeedDB:
    def __init__(
        self,
        engine: Engine = None,
        pokedex: Optional[Dict] = None,
        dic_movimientos: Optional[Dict] = None,
    ):
        if engine is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database not initialized correctly. Check SEED procedure.",
            )
        self.pokemons: dict = pokedex
        self.movimientos: dict = dic_movimientos
        self.engine: Engine = engine

    def is_db_pokemon_seeded(self, session: Session) -> bool:
        result = session.exec(select(Pokemon).limit(1)).first()
        return result is None

    def is_db_movement_seeded(self, session: Session) -> bool:
        result = session.exec(select(Movement).limit(1)).first()
        return result is None

    def is_db_generation_seeded(self, session: Session) -> bool:
        result = session.exec(select(Generation).limit(1)).first()
        return result is None

    def is_db_ability_seeded(self, session: Session) -> bool:
        result = session.exec(select(Ability).limit(1)).first()
        return result is None

    def is_db_type_seeded(self, session: Session) -> bool:
        result = session.exec(select(Type).limit(1)).first()
        result2 = session.exec(select(Type_Weakness).limit(1)).first()
        return result is None or result2 is None

    def is_db_method_seeded(self, session: Session) -> bool:
        result = session.exec(select(Method).limit(1)).first()
        return result is None

    def is_db_seeded(self):
        need_to_commit = False
        with Session(self.engine).no_autoflush as session:
            pok_s = self.is_db_pokemon_seeded(session)
            mov_s = self.is_db_movement_seeded(session)
            gen_s = self.is_db_generation_seeded(session)
            abi_s = self.is_db_ability_seeded(session)
            type_s = self.is_db_type_seeded(session)
            meth_s = self.is_db_method_seeded(session)
            if any([pok_s, mov_s, gen_s, abi_s, type_s, meth_s]):
                pokedex, movimientos, *rest = construct_database()
                self.movimientos = movimientos
                self.pokemons = pokedex
                need_to_commit = True
            if pok_s:
                logger.warning(
                    "Pokemon-related-relations are empty, proceeding with seed"
                )
                self.seed_pokemon(session)

            if mov_s:
                logger.warning(
                    "Movement-related-relations are empty, proceeding with seed"
                )
                self.seed_movement(session)

            if gen_s:
                logger.warning(
                    "Generation-related-relations are empty, proceeding with seed"
                )
                self.seed_generation(session)

            if abi_s:
                logger.warning(
                    "Ability-related-relations are empty, proceeding with seed"
                )
                self.seed_ability(session)

            if type_s:
                logger.warning("Type-related-relations are empty, proceeding with seed")
                self.seed_types(session)

            if meth_s:
                logger.warning(
                    "Method-related-relations are empty, proceeding with seed"
                )
                self.seed_methods(session)
            if need_to_commit:
                session.commit()

    def seed_pokemon(self, session: Session):
        """Agrega los datos del diccionario general a las relaciones: pokemon,
        pokemon-ability, pokemon-evolution, pokemon-generation, pokemon-tipo,
        y pokemon-movimiento-método"""
        for p in self.pokemons.values():
            (
                p_id,
                p_nombre,
                p_imagen,
                p_altura,
                p_peso,
                p_tipos,
                p_gen,
                p_stats,
                p_hab,
                p_evol,
            ) = (
                p[ID],
                p[NAME],
                p[IMAGE],
                p[HEIGHT],
                p[WEIGHT],
                p[TYPE],
                p.get(GEN),
                p[STATS],
                p[ABILITIES],
                p.get(EVOLUTIONS),
            )
            pokemon = Pokemon(
                id=p_id,
                nombre=p_nombre,
                imagen=p_imagen,
                altura=p_altura,
                peso=p_peso,
                **p_stats
            )
            session.add(pokemon)

            if p_evol is not None:
                for evol in p_evol:
                    evolution = Pokemon_Evolution(
                        pokemon_id=p_id, evolution_id=evol[ID]
                    )
                    session.add(evolution)

            for tipo in p_tipos:
                tipo_pokemon = Type_Pokemon(pokemon_id=p_id, type_id=tipo[ID])
                session.add(tipo_pokemon)

            for method, method_id in [
                (LEVEL_MOVES, LEVEL_ID),
                (EGG_MOVES, EGG_ID),
                (MACHINE_MOVES, MACHINE_ID),
            ]:
                if method in p:
                    for move_id in p[method]:
                        instance = Movements_Method_Pokemon(
                            pokemon_id=p_id, movement_id=move_id, method_id=method_id
                        )
                        session.add(instance)

            for habilidad in p_hab:
                tipo_pokemon = Ability_Pokemon(
                    pokemon_id=p_id, ability_id=habilidad[ID]
                )
                session.add(tipo_pokemon)

            if p_gen is not None:
                for gen in p_gen:
                    tipo_pokemon = Generation_Pokemon(
                        pokemon_id=p_id, generation_id=gen[ID]
                    )
                    session.add(tipo_pokemon)

    def seed_movement(self, session: Session):
        """Agrega los datos del diccionario general a las relaciones: movimiento,
        movimiento-tipo, movimiento-generacion"""
        for mov in self.movimientos.values():
            (
                mov_id,
                mov_name,
                mov_gen,
                mov_type,
                mov_class,
                mov_effect,
                mov_prec,
                mov_power_points,
                mov_power,
            ) = (
                mov[ID],
                mov[NAME],
                mov[GEN],
                mov[TYPE],
                mov[CLASS],
                mov[EFFECT],
                mov[ACCURACY],
                mov[POWER_POINTS],
                mov[POWER],
            )
            existing = session.exec(
                select(Movement).where(Movement.id == mov_id)
            ).first()
            if existing:
                continue

            move_for_db = Movement(
                id=mov_id,
                nombre=mov_name,
                categoria=mov_class,
                potencia=mov_power,
                precision=mov_prec,
                puntos_de_poder=mov_power_points,
                efecto=mov_effect,
            )
            session.add(move_for_db)

            mov_type_id = mov_type[ID]
            movID_typeID = Movements_Types(movement_id=mov_id, type_id=mov_type_id)
            session.add(movID_typeID)

            mov_gen_id = mov_gen[ID]
            movID_genID = Movements_Generation(
                movement_id=mov_id, generation_id=mov_gen_id
            )
            session.add(movID_genID)

    def seed_generation(self, session: Session):
        """Agrega los datos del diccionario general a las relaciones: generation"""
        gen_dict = create_generation_dictionary()
        for el in gen_dict.values():
            id, nombre = el[ID], el[NAME]
            session.add(Generation(id=id, nombre=nombre))

    def seed_ability(self, session: Session):
        """Agrega los datos del diccionario general a las relaciones: ability"""
        none, abils = extract_add_abilties()
        for ab in abils.values():
            ab_id = ab[ID]
            ab_name = ab[NAME]
            existing = session.exec(
                select(Ability).where(Ability.id == ab_id, Ability.nombre == ab_name)
            ).first()
            if existing:
                continue

            session.add(Ability(**ab))

    def seed_types(self, session: Session):
        """Agrega los datos del diccionario general a las relaciones: type, type_weakness"""
        type_dict = create_pokemon_type_dictionary()
        weakness_dict = extract_type_weakness(type_dict)

        for el in type_dict.values():
            id, nombre = el[ID], el[NAME]
            session.add(Type(id=id, nombre=nombre))

        for dict in weakness_dict.values():
            tipo_id = dict[ID]
            if WEAKNESS not in dict:
                continue
            debilidades = dict[WEAKNESS]
            for debilidad in debilidades:
                deb_id = debilidad[ID]
                session.add(Type_Weakness(type_id=tipo_id, weakness_id=deb_id))

    def seed_methods(self, session: Session):
        """Agrega los datos del diccionario general a las relaciones: methods"""
        for id1, method in create_move_methods_dictionary().items():
            method_for_db = Method(id=id1, nombre=method)
            session.add(method_for_db)
