import re
from typing import Dict, List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import aliased
from sqlalchemy.sql import text
from sqlmodel import Session, select

from constants import (
    ABILITIES,
    ATTACK,
    DEFENSE,
    EGG_MOVES,
    EVOLUTIONS,
    GENERATIONS,
    HEIGHT,
    HP,
    ID,
    IMAGE,
    LEVEL_MOVES,
    MACHINE_MOVES,
    MOVE_METHOD_ID_TO_KEY,
    NAME,
    PRE_EVOLUTIONS,
    SPECIAL_ATTACK,
    SPECIAL_DEFENSE,
    SPEED,
    STATS,
    TYPES,
    WEAKNESSES,
    WEIGHT,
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
    PokemonGeneration,
    PokemonMoveMethod,
    PokemonType,
    Type,
    TypeWeakness,
)
from schemas.common import NamedEntity
from schemas.move import MoveResponse
from schemas.pokemon import (
    PokemonDetail,
    PokemonEvolution,
    PokemonSummary,
    PokemonWithStats,
)


class PokemonQueries:
    def add_pokemon_records_to_dict(self, records, pokemon_map: Dict[int, any]) -> Dict:
        for row in records:
            pokemon_id, name, image, *rest = row
            pokemon_map[pokemon_id] = {
                ID: pokemon_id,
                NAME: name,
                IMAGE: image,
                GENERATIONS: [],
                TYPES: [],
            }
            if len(row) == 11:
                height, weight, attack, defense, sp_atk, sp_def, hp, speed = rest
                pokemon_map[pokemon_id].update(
                    {
                        HEIGHT: height,
                        WEIGHT: weight,
                        EVOLUTIONS: [],
                        PRE_EVOLUTIONS: [],
                        STATS: {
                            ATTACK: attack,
                            DEFENSE: defense,
                            SPECIAL_ATTACK: sp_atk,
                            SPECIAL_DEFENSE: sp_def,
                            HP: hp,
                            SPEED: speed,
                        },
                        ABILITIES: [],
                        EGG_MOVES: [],
                        LEVEL_MOVES: [],
                        MACHINE_MOVES: [],
                    }
                )

    def add_pokemon_type_record_to_dict(
        self, session: Session, pokemon_map: Dict, pokemon_ids: Tuple[int, ...]
    ):
        weakness = aliased(Type)
        type_query = (
            select(
                PokemonType.pokemon_id,
                Type.id,
                Type.name,
                TypeWeakness.weakness_id,
                weakness.name,
            )
            .select_from(Type)
            .join(TypeWeakness, Type.id == TypeWeakness.type_id)
            .join(weakness, TypeWeakness.weakness_id == weakness.id)
            .join(PokemonType, Type.id == PokemonType.type_id)
            .where(PokemonType.pokemon_id.in_(pokemon_ids))
        )

        rows = session.exec(type_query).all()
        for row in rows:
            pokemon_id, type_id, type_name, weakness_id, weakness_name = row
            weakness_entry = {ID: weakness_id, NAME: weakness_name}

            seen_type = False
            for existing_type in pokemon_map[pokemon_id][TYPES]:
                if type_id == existing_type[ID]:
                    existing_type[WEAKNESSES].append(weakness_entry)
                    seen_type = True
                    break
            if not seen_type:
                pokemon_map[pokemon_id][TYPES].append(
                    {ID: type_id, NAME: type_name, WEAKNESSES: [weakness_entry]}
                )
        return pokemon_map

    def add_pokemon_generation_record_to_dict(
        self, session: Session, pokemon_map: Dict, pokemon_ids: Tuple[int, ...]
    ):
        gen_query = (
            select(PokemonGeneration.pokemon_id, Generation.id, Generation.name)
            .select_from(Generation)
            .join(PokemonGeneration, Generation.id == PokemonGeneration.generation_id)
            .where(PokemonGeneration.pokemon_id.in_(pokemon_ids))
        )

        generations = session.exec(gen_query).all()
        for pokemon_id, gen_id, gen_name in generations:
            pokemon_map[pokemon_id][GENERATIONS].append({ID: gen_id, NAME: gen_name})

    def add_pokemon_abilities_record_to_dict(
        self, session: Session, pokemon_map: Dict, pokemon_ids: Tuple[int, ...]
    ):
        ability_query = (
            select(PokemonAbility.pokemon_id, Ability.id, Ability.name)
            .select_from(Ability)
            .join(PokemonAbility, Ability.id == PokemonAbility.ability_id)
            .where(PokemonAbility.pokemon_id.in_(pokemon_ids))
        )
        abilities = session.exec(ability_query).all()

        for pokemon_id, ability_id, ability_name in abilities:
            pokemon_map[pokemon_id][ABILITIES].append(
                {ID: ability_id, NAME: ability_name}
            )

    def add_pokemon_moves_record_to_dict(
        self, session: Session, pokemon_map: Dict, pokemon_ids: Tuple[int, ...]
    ):
        move_query = (
            select(
                PokemonMoveMethod.pokemon_id,
                Move.id,
                Move.name,
                Method.id,
                Generation.id,
                Generation.name,
                Type.id,
                Type.name,
                Move.category,
                Move.power,
                Move.accuracy,
                Move.power_points,
                Move.effect,
            )
            .select_from(Move)
            .join(PokemonMoveMethod, PokemonMoveMethod.move_id == Move.id)
            .join(Method, PokemonMoveMethod.method_id == Method.id)
            .join(MoveGeneration, MoveGeneration.move_id == Move.id)
            .join(Generation, MoveGeneration.generation_id == Generation.id)
            .join(MoveType, MoveType.move_id == Move.id)
            .join(Type, Type.id == MoveType.type_id)
            .where(PokemonMoveMethod.pokemon_id.in_(pokemon_ids))
            .order_by(Move.name)
        )

        rows = session.exec(move_query).all()

        for row in rows:
            if len(row) != 13:
                continue
            (
                pokemon_id,
                move_id,
                move_name,
                method_id,
                gen_id,
                gen_name,
                type_id,
                type_name,
                category,
                power,
                accuracy,
                power_points,
                effect,
            ) = row

            method_key = MOVE_METHOD_ID_TO_KEY.get(method_id)
            if method_key is None:
                continue
            generation = NamedEntity(id=gen_id, name=gen_name)
            move_type = NamedEntity(id=type_id, name=type_name)

            move = MoveResponse(
                id=move_id,
                name=move_name,
                generation=generation,
                type=move_type,
                category=category,
                power=power,
                accuracy=accuracy,
                power_points=power_points,
                effect=effect,
            )

            pokemon_map[pokemon_id][method_key].append(move)

    def add_full_evolution_chain_record_to_dict(
        self, session: Session, pokemon_map: Dict, pokemon_ids: Tuple[int, ...]
    ):
        if isinstance(pokemon_ids, int):
            pokemon_ids = (pokemon_ids, 0)
        placeholders = ", ".join(f":id_{i}" for i in range(len(pokemon_ids)))
        params = {f"id_{i}": pid for i, pid in enumerate(pokemon_ids)}

        ancestor_query = text(
            f"""
        WITH RECURSIVE ancestors(pokemon_id, original_id) AS (
            SELECT pokemon_id, evolution_id AS original_id
            FROM pokemon_evolution
            WHERE evolution_id IN ({placeholders})
            UNION ALL
            SELECT e.pokemon_id, a.original_id
            FROM pokemon_evolution e
            JOIN ancestors a ON e.evolution_id = a.pokemon_id
        )
        SELECT a.original_id, p.id, p.name, p.image
        FROM pokemon p
        JOIN ancestors a ON p.id = a.pokemon_id;
        """
        )
        descendant_query = text(
            f"""
        WITH RECURSIVE descendants(original_id, evolution_id) AS (
            SELECT pokemon_id AS original_id, evolution_id
            FROM pokemon_evolution
            WHERE pokemon_id IN ({placeholders})
            UNION ALL
            SELECT d.original_id, e.evolution_id
            FROM pokemon_evolution e
            JOIN descendants d ON e.pokemon_id = d.evolution_id
        )
        SELECT d.original_id, p.id, p.name, p.image
        FROM pokemon p
        JOIN descendants d ON p.id = d.evolution_id;
        """
        )
        descendants = session.exec(descendant_query, params=params).all()
        ancestors = session.exec(ancestor_query, params=params).all()
        for row in ancestors:
            if len(row) != 4:
                continue
            pokemon_id, evol_id, evol_name, evol_image = row
            pokemon_map[pokemon_id][PRE_EVOLUTIONS].append(
                PokemonEvolution(id=evol_id, name=evol_name, image=evol_image)
            )
        for row in descendants:
            if len(row) != 4:
                continue
            pokemon_id, evol_id, evol_name, evol_image = row
            pokemon_map[pokemon_id][EVOLUTIONS].append(
                PokemonEvolution(id=evol_id, name=evol_name, image=evol_image)
            )

    def build_simple_pokemon(
        self,
        session: Session,
        offset: int,
        limit: int,
        pokemon_ids: Optional[Tuple[int, ...]] = None,
    ) -> List[PokemonSummary]:
        constraints = []
        if pokemon_ids is None:
            constraints.append(True)
        else:
            if isinstance(pokemon_ids, int):
                pokemon_ids = (pokemon_ids,)
            constraints.append(Pokemon.id.in_(pokemon_ids))
        pokemon_map: dict[int, any] = {}

        query = (
            select(Pokemon.id, Pokemon.name, Pokemon.image)
            .select_from(Pokemon)
            .where(*constraints)
            .limit(limit)
            .offset(offset)
        )

        rows = session.exec(query).all()
        self.add_pokemon_records_to_dict(rows, pokemon_map)
        retrieved_ids = tuple(pokemon_map.keys())

        self.add_pokemon_type_record_to_dict(session, pokemon_map, retrieved_ids)
        self.add_pokemon_generation_record_to_dict(session, pokemon_map, retrieved_ids)

        return [PokemonSummary(**entry) for entry in pokemon_map.values()]

    def build_pokemon(
        self,
        session: Session,
        offset: int,
        limit: int,
        pokemon_ids: Tuple[int, ...],
        with_stats_only: bool = False,
    ) -> List[PokemonDetail]:
        pokemon_map: dict[int, any] = {}
        if isinstance(pokemon_ids, int):
            pokemon_ids = (pokemon_ids,)

        query = (
            select(
                Pokemon.id,
                Pokemon.name,
                Pokemon.image,
                Pokemon.height,
                Pokemon.weight,
                Pokemon.attack,
                Pokemon.defense,
                Pokemon.special_attack,
                Pokemon.special_defense,
                Pokemon.hp,
                Pokemon.speed,
            )
            .select_from(Pokemon)
            .where(Pokemon.id.in_(pokemon_ids))
            .order_by(Pokemon.id)
            .limit(limit)
            .offset(offset)
        )
        rows = session.exec(query).all()
        self.add_pokemon_records_to_dict(rows, pokemon_map)
        retrieved_ids = tuple(pokemon_map.keys())

        if not retrieved_ids:
            return []
        self.add_pokemon_type_record_to_dict(session, pokemon_map, retrieved_ids)
        self.add_pokemon_generation_record_to_dict(session, pokemon_map, retrieved_ids)
        if with_stats_only:
            return [PokemonWithStats(**entry) for entry in pokemon_map.values()]
        self.add_pokemon_abilities_record_to_dict(session, pokemon_map, retrieved_ids)
        self.add_pokemon_moves_record_to_dict(session, pokemon_map, retrieved_ids)
        self.add_full_evolution_chain_record_to_dict(
            session, pokemon_map, retrieved_ids
        )
        return [PokemonDetail(**entry) for entry in pokemon_map.values()]

    def list_pokemon(
        self, session: Session, offset: int, limit: int
    ) -> List[PokemonSummary]:
        return self.build_simple_pokemon(session, offset, limit, pokemon_ids=None)

    def get_pokemon(self, session: Session, pokemon_id: int) -> List[PokemonDetail]:
        try:
            int(pokemon_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The ID must be an integer",
            )
        return self.build_pokemon(session, offset=0, limit=2, pokemon_ids=(pokemon_id,))

    def search_pokemon(
        self,
        session: Session,
        offset: int,
        limit: int,
        partial_name: Optional[str],
        type_id: Optional[int],
    ) -> List[PokemonSummary]:
        results: List[int] = []
        constraints = []
        if partial_name is not None:
            cleaned_name = partial_name.strip()
            if not re.fullmatch(r"[^\W_]+(?:[ '.\-]+[^\W_]+)*", cleaned_name):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Partial name -{partial_name}- is invalid (ONLY alphabetical characters)",
                )
        query = (
            select(Pokemon.id)
            .select_from(Pokemon)
            .order_by(Pokemon.id)
            .limit(limit)
            .offset(offset)
        )

        if type_id is not None:
            query = query.join(PokemonType, PokemonType.pokemon_id == Pokemon.id)
            constraints.append(PokemonType.type_id == type_id)
        if partial_name is not None:
            constraints.append(Pokemon.name.like(f"%{cleaned_name}%"))

        if constraints:
            query = query.where(*constraints)
        rows = session.exec(query)
        for row_id in rows:
            results.append(row_id)
        if not results:
            return []
        return self.build_simple_pokemon(
            session, offset=0, limit=limit, pokemon_ids=tuple(results)
        )

    def get_pokemon_with_stats(
        self, session: Session, pokemon_id: int
    ) -> PokemonWithStats:
        pokemon = self.build_pokemon(
            session, 0, 1, pokemon_ids=(pokemon_id,), with_stats_only=True
        )
        return pokemon[0]

    def get_pokemon_or_404(self, session: Session, pokemon_id: int) -> Pokemon:
        pokemon = session.exec(select(Pokemon).where(Pokemon.id == pokemon_id)).first()

        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
            )
        return pokemon
