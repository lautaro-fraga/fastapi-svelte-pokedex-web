from typing import List, Optional, Tuple, Union

from sqlmodel import Session, select

from constants import (
    ACCURACY,
    CLASS,
    EFFECT,
    GEN,
    ID,
    MOVE_METHOD_TO_POKEMON_KEY,
    NAME,
    POWER,
    POWER_POINTS,
    TYPE,
)
from models import (
    Generation,
    Method,
    MoveGeneration,
    MoveType,
    Movement,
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
                Movement.id,
                Movement.nombre,
                Generation.id,
                Generation.nombre,
                Type.id,
                Type.nombre,
                Movement.categoria,
                Movement.potencia,
                Movement.precision,
                Movement.puntos_de_poder,
                Movement.efecto,
                *extra_columns,
            )
            .select_from(Movement)
            .join(MoveGeneration, MoveGeneration.movement_id == Movement.id)
            .join(Generation, MoveGeneration.generation_id == Generation.id)
            .join(MoveType, MoveType.movement_id == Movement.id)
            .join(Type, Type.id == MoveType.type_id)
        )

    def build_movement(
        self, records, extended: bool = False
    ) -> List[Union[MoveResponse, MoveDetail]]:
        movimientos = {}
        for record in records:
            (
                move_id,
                move_name,
                gen_id,
                gen_name,
                type_id,
                type_nombre,
                category,
                potencia,
                precision,
                power_points,
                efecto,
                *rest,
            ) = record
            generation = NamedEntity(**{ID: gen_id, NAME: gen_name})
            tipo = NamedEntity(**{ID: type_id, NAME: type_nombre})

            if move_id not in movimientos:
                movimientos[move_id] = {
                    ID: move_id,
                    NAME: move_name,
                    GEN: generation,
                    TYPE: tipo,
                    CLASS: category,
                    POWER: potencia,
                    ACCURACY: precision,
                    POWER_POINTS: power_points,
                    EFFECT: efecto,
                }

            if extended and len(record) == 17:
                meth_nombre, p_id, p_name, p_img, p_alt, p_peso = rest
                pokemon = PokemonForMove(
                    id=p_id, nombre=p_name, imagen=p_img, altura=p_alt, peso=p_peso
                )

                method = MOVE_METHOD_TO_POKEMON_KEY.get(meth_nombre)
                if method not in movimientos[move_id]:
                    movimientos[move_id][method] = []
                movimientos[move_id][method].append(pokemon)

        if extended:
            return [MoveDetail(**mov) for mov in movimientos.values()]
        return [MoveResponse(**mov) for mov in movimientos.values()]

    def get_simple_movement(
        self,
        session: Session,
        offset: int,
        limit: int,
        partial: Optional[str] = None,
        tipo: Optional[int] = None,
        id: Optional[Tuple[int]] = None,
    ) -> List[MoveResponse]:
        if isinstance(id, int):
            id = tuple([id])
        constraints = []
        if tipo is not None:
            constraints.append(MoveType.type_id == tipo)
        if partial is not None:
            constraints.append(Movement.nombre.like(f"%{partial}%"))
        if id is not None:
            constraints.append(Movement.id.in_(tuple(id)))
        move_query = (
            self._move_select()
            .where(*constraints)
            .order_by(Movement.id)
            .limit(limit)
            .offset(offset)
        )
        rows = session.exec(move_query)
        return self.build_movement(rows)

    def get_extended_movement(
        self, session: Session, id: Union[int, List]
    ) -> List[MoveDetail]:
        if isinstance(id, int):
            id = [id]

        move_query = (
            self._move_select(
                Method.nombre,
                Pokemon.id,
                Pokemon.nombre,
                Pokemon.imagen,
                Pokemon.altura,
                Pokemon.peso,
            )
            .join(
                PokemonMoveMethod,
                PokemonMoveMethod.movement_id == Movement.id,
            )
            .join(Method, PokemonMoveMethod.method_id == Method.id)
            .join(Pokemon, PokemonMoveMethod.pokemon_id == Pokemon.id)
            .order_by(Pokemon.id)
            .where(PokemonMoveMethod.movement_id.in_(tuple(id)))
        )
        rows = session.exec(move_query)
        return self.build_movement(rows, True)

    def list_movements(
        self, session: Session, offset: int, limit: int
    ) -> List[MoveResponse]:
        return self.get_simple_movement(session, limit=limit, offset=offset)
