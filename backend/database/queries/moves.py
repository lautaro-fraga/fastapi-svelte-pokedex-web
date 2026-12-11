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
from models import general as general_class
from models import movimientos as mov_class
from models.sqlmodel import (
    Generation,
    Method,
    Movement,
    Movements_Generation,
    Movements_Method_Pokemon,
    Movements_Types,
    Pokemon,
    Type,
)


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
            .join(Movements_Generation, Movements_Generation.movement_id == Movement.id)
            .join(Generation, Movements_Generation.generation_id == Generation.id)
            .join(Movements_Types, Movements_Types.movement_id == Movement.id)
            .join(Type, Type.id == Movements_Types.type_id)
        )

    def build_movement(
        self, records, extended: bool = False
    ) -> List[Union[mov_class.Movimiento, mov_class.Ext_Movement]]:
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
            generation = general_class.basico(**{ID: gen_id, NAME: gen_name})
            tipo = general_class.basico(**{ID: type_id, NAME: type_nombre})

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
                pokemon = mov_class.Pokemon_for_movements(
                    id=p_id, nombre=p_name, imagen=p_img, altura=p_alt, peso=p_peso
                )

                method = MOVE_METHOD_TO_POKEMON_KEY.get(meth_nombre)
                if method not in movimientos[move_id]:
                    movimientos[move_id][method] = []
                movimientos[move_id][method].append(pokemon)

        if extended:
            return [mov_class.Ext_Movement(**mov) for mov in movimientos.values()]
        return [mov_class.Movimiento(**mov) for mov in movimientos.values()]

    def get_simple_movement(
        self,
        session: Session,
        offset: int,
        limit: int,
        partial: Optional[str] = None,
        tipo: Optional[int] = None,
        id: Optional[Tuple[int]] = None,
    ) -> List[mov_class.Movimiento]:
        if isinstance(id, int):
            id = tuple([id])
        constraints = []
        if tipo is not None:
            constraints.append(Movements_Types.type_id == tipo)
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
    ) -> List[mov_class.Ext_Movement]:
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
                Movements_Method_Pokemon,
                Movements_Method_Pokemon.movement_id == Movement.id,
            )
            .join(Method, Movements_Method_Pokemon.method_id == Method.id)
            .join(Pokemon, Movements_Method_Pokemon.pokemon_id == Pokemon.id)
            .order_by(Pokemon.id)
            .where(Movements_Method_Pokemon.movement_id.in_(tuple(id)))
        )
        rows = session.exec(move_query)
        return self.build_movement(rows, True)

    def list_movements(
        self, session: Session, offset: int, limit: int
    ) -> List[mov_class.Movimiento]:
        return self.get_simple_movement(session, limit=limit, offset=offset)
