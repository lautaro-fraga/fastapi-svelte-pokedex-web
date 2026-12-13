from typing import List, Optional, Tuple, Union

from sqlmodel import Session, select

from constants import (
    ACCURACY,
    CATEGORY,
    EFFECT,
    GENERATION,
    ID,
    MOVE_METHOD_ID_TO_POKEMON_KEY,
    NAME,
    POWER,
    POWER_POINTS,
    TYPE,
)
from models import (
    Generation,
    Method,
    Move,
    MoveGeneration,
    MoveType,
    Pokemon,
    PokemonMoveMethod,
    Type,
)
from schemas.common import NamedEntity
from schemas.move import MoveDetail, MoveResponse
from schemas.pokemon import PokemonForMove


class MoveQueries:
    def _move_select(self, *extra_columns):
        return (
            select(
                Move.id,
                Move.name,
                Generation.id,
                Generation.name,
                Type.id,
                Type.name,
                Move.category,
                Move.power,
                Move.accuracy,
                Move.power_points,
                Move.effect,
                *extra_columns,
            )
            .select_from(Move)
            .join(MoveGeneration, MoveGeneration.move_id == Move.id)
            .join(Generation, MoveGeneration.generation_id == Generation.id)
            .join(MoveType, MoveType.move_id == Move.id)
            .join(Type, Type.id == MoveType.type_id)
        )

    def build_moves(
        self, records, extended: bool = False
    ) -> List[Union[MoveResponse, MoveDetail]]:
        moves = {}
        for record in records:
            (
                move_id,
                move_name,
                gen_id,
                gen_name,
                type_id,
                type_name,
                category,
                power,
                accuracy,
                power_points,
                effect,
                *rest,
            ) = record
            generation = NamedEntity(id=gen_id, name=gen_name)
            move_type = NamedEntity(id=type_id, name=type_name)

            if move_id not in moves:
                moves[move_id] = {
                    ID: move_id,
                    NAME: move_name,
                    GENERATION: generation,
                    TYPE: move_type,
                    CATEGORY: category,
                    POWER: power,
                    ACCURACY: accuracy,
                    POWER_POINTS: power_points,
                    EFFECT: effect,
                }

            if extended and len(record) == 17:
                method_id, pokemon_id, pokemon_name, image, height, weight = rest
                pokemon = PokemonForMove(
                    id=pokemon_id,
                    name=pokemon_name,
                    image=image,
                    height=height,
                    weight=weight,
                )

                method_key = MOVE_METHOD_ID_TO_POKEMON_KEY.get(method_id)
                if method_key is None:
                    continue
                if method_key not in moves[move_id]:
                    moves[move_id][method_key] = []
                moves[move_id][method_key].append(pokemon)

        if extended:
            return [MoveDetail(**move) for move in moves.values()]
        return [MoveResponse(**move) for move in moves.values()]

    def query_moves(
        self,
        session: Session,
        offset: int,
        limit: int,
        partial_name: Optional[str] = None,
        type_id: Optional[int] = None,
        move_ids: Optional[Tuple[int, ...]] = None,
    ) -> List[MoveResponse]:
        if isinstance(move_ids, int):
            move_ids = (move_ids,)
        constraints = []
        if type_id is not None:
            constraints.append(MoveType.type_id == type_id)
        if partial_name is not None:
            constraints.append(Move.name.like(f"%{partial_name}%"))
        if move_ids is not None:
            constraints.append(Move.id.in_(tuple(move_ids)))
        query = (
            self._move_select()
            .where(*constraints)
            .order_by(Move.id)
            .limit(limit)
            .offset(offset)
        )
        rows = session.exec(query)
        return self.build_moves(rows)

    def get_move_detail(
        self, session: Session, move_id: Union[int, List[int]]
    ) -> List[MoveDetail]:
        if isinstance(move_id, int):
            move_ids = (move_id,)
        else:
            move_ids = tuple(move_id)

        query = (
            self._move_select(
                Method.id,
                Pokemon.id,
                Pokemon.name,
                Pokemon.image,
                Pokemon.height,
                Pokemon.weight,
            )
            .join(PokemonMoveMethod, PokemonMoveMethod.move_id == Move.id)
            .join(Method, PokemonMoveMethod.method_id == Method.id)
            .join(Pokemon, PokemonMoveMethod.pokemon_id == Pokemon.id)
            .order_by(Pokemon.id)
            .where(PokemonMoveMethod.move_id.in_(move_ids))
        )
        rows = session.exec(query)
        details = self.build_moves(rows, extended=True)
        if not details:
            simple_moves = self.query_moves(
                session, 0, len(move_ids), move_ids=move_ids
            )
            return [MoveDetail(**move.model_dump()) for move in simple_moves]
        return details

    def list_moves(
        self, session: Session, offset: int, limit: int
    ) -> List[MoveResponse]:
        return self.query_moves(session, limit=limit, offset=offset)
