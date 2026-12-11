import logging
from typing import Dict, Optional

from fastapi import HTTPException, status
from sqlalchemy import Engine
from sqlmodel import Session, select

from constants import (
    ABILITIES,
    ACCURACY,
    CATEGORY,
    EFFECT,
    EGG_ID,
    EGG_MOVES,
    EVOLUTIONS,
    GENERATION,
    GENERATIONS,
    HEIGHT,
    ID,
    IMAGE,
    LEVEL_ID,
    LEVEL_MOVES,
    MACHINE_ID,
    MACHINE_MOVES,
    NAME,
    POWER,
    POWER_POINTS,
    STATS,
    TYPE,
    TYPES,
    WEAKNESSES,
    WEIGHT,
)
from database.seed.csv_loader import (
    construct_database,
    create_generation_dictionary,
    create_move_methods_dictionary,
    create_pokemon_type_dictionary,
    extract_add_abilities,
    extract_type_weakness,
)
from models import (
    Ability,
    Generation,
    Method,
    Move,
    MoveGeneration,
    MoveType,
    Pokemon,
    PokemonAbility,
    PokemonEvolution,
    PokemonGeneration,
    PokemonMoveMethod,
    PokemonType,
    Type,
    TypeWeakness,
)

logger = logging.getLogger(__name__)


class Seeder:
    def __init__(
        self,
        engine: Engine = None,
        pokedex: Optional[Dict] = None,
        moves_by_id: Optional[Dict] = None,
    ):
        if engine is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database not initialized correctly. Check seed procedure.",
            )
        self.pokemon_by_id: Optional[dict] = pokedex
        self.moves_by_id: Optional[dict] = moves_by_id
        self.engine: Engine = engine

    def is_pokemon_empty(self, session: Session) -> bool:
        return session.exec(select(Pokemon).limit(1)).first() is None

    def is_move_empty(self, session: Session) -> bool:
        return session.exec(select(Move).limit(1)).first() is None

    def is_generation_empty(self, session: Session) -> bool:
        return session.exec(select(Generation).limit(1)).first() is None

    def is_ability_empty(self, session: Session) -> bool:
        return session.exec(select(Ability).limit(1)).first() is None

    def is_type_empty(self, session: Session) -> bool:
        has_type = session.exec(select(Type).limit(1)).first()
        has_weakness = session.exec(select(TypeWeakness).limit(1)).first()
        return has_type is None or has_weakness is None

    def is_method_empty(self, session: Session) -> bool:
        return session.exec(select(Method).limit(1)).first() is None

    def seed_if_needed(self) -> None:
        need_to_commit = False
        with Session(self.engine).no_autoflush as session:
            pok_empty = self.is_pokemon_empty(session)
            move_empty = self.is_move_empty(session)
            gen_empty = self.is_generation_empty(session)
            ability_empty = self.is_ability_empty(session)
            type_empty = self.is_type_empty(session)
            method_empty = self.is_method_empty(session)

            if any(
                [
                    pok_empty,
                    move_empty,
                    gen_empty,
                    ability_empty,
                    type_empty,
                    method_empty,
                ]
            ):
                pokedex, moves_by_id, *_ = construct_database()
                self.moves_by_id = moves_by_id
                self.pokemon_by_id = pokedex
                need_to_commit = True

            if pok_empty:
                logger.warning("Pokemon tables are empty; seeding from CSV data.")
                self.seed_pokemon(session)

            if move_empty:
                logger.warning("Move tables are empty; seeding from CSV data.")
                self.seed_moves(session)

            if gen_empty:
                logger.warning("Generation table is empty; seeding from CSV data.")
                self.seed_generations(session)

            if ability_empty:
                logger.warning("Ability table is empty; seeding from CSV data.")
                self.seed_abilities(session)

            if type_empty:
                logger.warning("Type tables are empty; seeding from CSV data.")
                self.seed_types(session)

            if method_empty:
                logger.warning("Method table is empty; seeding from CSV data.")
                self.seed_methods(session)

            if need_to_commit:
                session.commit()

    is_db_seeded = seed_if_needed

    def seed_pokemon(self, session: Session) -> None:
        """Seed pokemon and their evolution, type, move, ability, and generation links."""
        for entry in self.pokemon_by_id.values():
            pokemon_id = entry[ID]
            pokemon = Pokemon(
                id=pokemon_id,
                name=entry[NAME],
                image=entry[IMAGE],
                height=entry[HEIGHT],
                weight=entry[WEIGHT],
                **entry[STATS],
            )
            session.add(pokemon)

            evolutions = entry.get(EVOLUTIONS)
            if evolutions is not None:
                for evol in evolutions:
                    session.add(
                        PokemonEvolution(pokemon_id=pokemon_id, evolution_id=evol[ID])
                    )

            for type_entry in entry[TYPES]:
                session.add(
                    PokemonType(pokemon_id=pokemon_id, type_id=type_entry[ID])
                )

            for method_key, method_id in [
                (LEVEL_MOVES, LEVEL_ID),
                (EGG_MOVES, EGG_ID),
                (MACHINE_MOVES, MACHINE_ID),
            ]:
                if method_key in entry:
                    for move_id in entry[method_key]:
                        session.add(
                            PokemonMoveMethod(
                                pokemon_id=pokemon_id,
                                move_id=move_id,
                                method_id=method_id,
                            )
                        )

            for ability_entry in entry[ABILITIES]:
                session.add(
                    PokemonAbility(
                        pokemon_id=pokemon_id, ability_id=ability_entry[ID]
                    )
                )

            generations = entry.get(GENERATIONS)
            if generations is not None:
                for gen in generations:
                    session.add(
                        PokemonGeneration(
                            pokemon_id=pokemon_id, generation_id=gen[ID]
                        )
                    )

    def seed_moves(self, session: Session) -> None:
        """Seed moves and their type and generation links."""
        for move_entry in self.moves_by_id.values():
            move_id = move_entry[ID]
            existing = session.exec(select(Move).where(Move.id == move_id)).first()
            if existing:
                continue

            session.add(
                Move(
                    id=move_id,
                    name=move_entry[NAME],
                    category=move_entry[CATEGORY],
                    power=move_entry[POWER],
                    accuracy=move_entry[ACCURACY],
                    power_points=move_entry[POWER_POINTS],
                    effect=move_entry[EFFECT],
                )
            )

            session.add(MoveType(move_id=move_id, type_id=move_entry[TYPE][ID]))
            session.add(
                MoveGeneration(
                    move_id=move_id, generation_id=move_entry[GENERATION][ID]
                )
            )

    def seed_generations(self, session: Session) -> None:
        """Seed the generation table."""
        for entry in create_generation_dictionary().values():
            session.add(Generation(id=entry[ID], name=entry[NAME]))

    def seed_abilities(self, session: Session) -> None:
        """Seed the ability table."""
        _, abilities = extract_add_abilities()
        for ability_entry in abilities.values():
            ability_id = ability_entry[ID]
            ability_name = ability_entry[NAME]
            existing = session.exec(
                select(Ability).where(
                    Ability.id == ability_id, Ability.name == ability_name
                )
            ).first()
            if existing:
                continue
            session.add(Ability(**ability_entry))

    def seed_types(self, session: Session) -> None:
        """Seed the type and type_weakness tables."""
        type_dict = create_pokemon_type_dictionary()
        weakness_dict = extract_type_weakness(type_dict)

        for entry in type_dict.values():
            session.add(Type(id=entry[ID], name=entry[NAME]))

        for entry in weakness_dict.values():
            type_id = entry[ID]
            if WEAKNESSES not in entry:
                continue
            for weakness in entry[WEAKNESSES]:
                session.add(TypeWeakness(type_id=type_id, weakness_id=weakness[ID]))

    def seed_methods(self, session: Session) -> None:
        """Seed the move learn method table."""
        for method_id, method_name in create_move_methods_dictionary().items():
            session.add(Method(id=method_id, name=method_name))


SeedDB = Seeder
