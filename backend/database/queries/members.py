from typing import List, Optional, Tuple, Union

from fastapi import HTTPException, status
from sqlmodel import Session, delete, select

from models import movimientos as mov_class
from models.integrantes import (
    Integrante,
    IntegranteConStats,
    IntegranteUpdateInput,
    IntegranteUpsert,
    MovimientoInput,
)
from models.sqlmodel import (
    Generation_Pokemon,
    Member,
    Member_Movement,
    Movements_Generation,
    Movements_Method_Pokemon,
    Pokemon,
    Team,
)


class MemberQueries:
    def crear_integrantes_con_stats(
        self, session: Session, team_id: int
    ) -> List[IntegranteConStats]:
        integrantes_con_stats = []
        for integrante in session.exec(
            select(Member)
            .where(Member.team_id == team_id)
            .order_by(Member.id_within_team)
        ):
            pokemon_con_stats = self.crear_pokemon_con_stats(
                session, integrante.pokemon_id
            )
            ids_movimientos = list(
                session.exec(
                    select(Member_Movement.movement_id).where(
                        Member_Movement.member_id == integrante.global_id
                    )
                )
            )
            movimientos = self.get_simple_movement(
                session, 0, 4, id=tuple(ids_movimientos)
            )
            integrante_con_stats = IntegranteConStats(
                id=integrante.id_within_team,
                apodo=integrante.nickname,
                pokemon=pokemon_con_stats,
                movimientos=movimientos,
            )
            integrantes_con_stats.append(integrante_con_stats)
        return integrantes_con_stats

    def agregar_integrante(
        self, session: Session, id_equipo: int, integrante_nuevo: IntegranteUpsert
    ) -> Integrante:
        equipo = session.exec(select(Team).where(Team.id == id_equipo)).first()
        if not equipo:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Equipo not found")

        pokemon_y_min_gen = session.exec(
            select(Pokemon, Generation_Pokemon.generation_id)
            .join(Generation_Pokemon, Pokemon.id == Generation_Pokemon.pokemon_id)
            .where(Pokemon.id == integrante_nuevo.id_pokemon)
        ).first()

        if not pokemon_y_min_gen:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
            )
        pokemon, min_generation_id = pokemon_y_min_gen

        integrantes_existentes = session.exec(
            select(Member).where(Member.team_id == equipo.id)
        ).all()

        if len(integrantes_existentes) >= 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El equipo ya tiene 6 integrantes",
            )

        if min_generation_id > equipo.generation_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El pokemon no es válido para esta generación",
            )

        id_integrante = self.obtener_id_integrante(integrantes_existentes)

        integrante = Member(
            team_id=equipo.id,
            id_within_team=id_integrante,
            nickname=integrante_nuevo.apodo,
            pokemon_id=pokemon.id,
        )
        session.add(integrante)
        session.commit()
        session.refresh(integrante)

        integrante_a_devolver = self.devolver_integrante(
            session, id_equipo=equipo.id, id_integrante=id_integrante
        )
        return integrante_a_devolver

    def obtener_id_integrante(self, integrantes: List[Member]) -> int:
        ids_usados = {integrante.id_within_team for integrante in integrantes}
        for i in range(1, 7):
            if i not in ids_usados:
                return i

    def buscar_integrante(
        self, session: Session, id_equipo: int, id_integrante: Optional[int] = None
    ) -> Union[Member, List[Member]]:
        flex_constraint = [Member.team_id == id_equipo]
        busqueda_individual = False
        if isinstance(id_integrante, int):
            flex_constraint.append(Member.id_within_team == id_integrante)
            busqueda_individual = True

        records = session.exec(
            select(Member).select_from(Member).where(*flex_constraint)
        )

        if not busqueda_individual:
            integrantes = records.all()
            if not integrantes:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
                )
            return integrantes

        else:
            integrante = records.first()
            if not integrante:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
                )
            return integrante

    def buscar_movimientos_de_integrante(
        self, session: Session, id_equipo: int, id_integrante: int
    ) -> Tuple[int]:
        movimientos = session.exec(
            select(Member_Movement.movement_id)
            .select_from(Member_Movement)
            .join(Member, Member.global_id == Member_Movement.member_id)
            .where(
                Member.team_id == id_equipo,
                Member.id_within_team == id_integrante,
            )
        )
        if not movimientos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento not found"
            )
        return tuple([id for id in movimientos])

    def verificar_movimientos_validos_para_id(
        self, session: Session, pokemon_id: int, movimiento_ids: Tuple[int]
    ) -> Tuple[int]:
        ids_validos = session.exec(
            select(Movements_Method_Pokemon.movement_id)
            .select_from(Movements_Method_Pokemon)
            .distinct()
            .where(
                Movements_Method_Pokemon.pokemon_id == pokemon_id,
                Movements_Method_Pokemon.movement_id.in_(movimiento_ids),
            )
        ).all()

        if not ids_validos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Movimiento inválido"
            )
        for id in movimiento_ids:
            if id not in ids_validos:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"El movimiento {id} no es válido para el Pokémon {pokemon_id}",
                )
        return ids_validos

    def agregar_movimiento_a_integrante(
        self,
        session: Session,
        id_equipo: int,
        id_integrante: int,
        movimiento_input: MovimientoInput,
    ) -> mov_class.Movimiento:
        integrante = self.buscar_integrante(session, id_equipo, id_integrante)

        id_movimientos_integrante = self.buscar_movimientos_de_integrante(
            session, id_equipo, id_integrante
        )

        if len(id_movimientos_integrante) >= 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante ya tiene 4 movimientos",
            )
        if movimiento_input.id_movimiento in id_movimientos_integrante:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante ya tiene ese movimiento",
            )

        pokemon = self.buscar_pokemon(session, integrante.pokemon_id)

        ids = self.verificar_movimientos_validos_para_id(
            session, pokemon.id, tuple([movimiento_input.id_movimiento])
        )
        self.verificar_movimientos_validos_para_equipo(session, id_equipo, ids)
        mov_id = ids[0]
        session.add(Member_Movement(member_id=integrante.global_id, movement_id=mov_id))
        session.commit()
        return self.get_simple_movement(session, 0, 1, id=mov_id)

    def verificar_movimientos_validos_para_equipo(
        self, session: Session, id_equipo: int, ids_movimientos: Tuple[int]
    ):
        id_gen_equipo = session.exec(
            select(Team.generation_id).where(Team.id == id_equipo)
        ).first()
        for id in ids_movimientos:
            min_gen = session.exec(
                select(Movements_Generation.generation_id).where(
                    Movements_Generation.movement_id == id
                )
            ).first()
            if min_gen > id_gen_equipo:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El movimiento no es de la generación del equipo",
                )

    def editar_integrante_equipo(
        self,
        session: Session,
        id_equipo: int,
        id_integrante: int,
        integrante_actualizado: IntegranteUpdateInput,
    ) -> Integrante:
        member = self.buscar_integrante(session, id_equipo, id_integrante)

        if integrante_actualizado.apodo is not None:
            member.nickname = integrante_actualizado.apodo

        if integrante_actualizado.movimientos is not None:
            if len(integrante_actualizado.movimientos) > 4:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Un integrante no puede tener más de 4 movimientos",
                )

        if len(integrante_actualizado.movimientos) != len(
            set(integrante_actualizado.movimientos)
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante NO puede tener dos veces el mismo movimiento",
            )

        pokemon = self.build_simple_pokemon(session, 0, 1, member.pokemon_id)[0]

        ids_validos = []
        if not integrante_actualizado.movimientos == []:
            ids_validos = self.verificar_movimientos_validos_para_id(
                session, pokemon.id, integrante_actualizado.movimientos
            )

        session.exec(
            delete(Member_Movement).where(Member_Movement.member_id == member.global_id)
        )
        for id_movimiento in ids_validos:
            session.add(
                Member_Movement(member_id=member.global_id, movement_id=id_movimiento)
            )

        session.commit()
        session.refresh(member)

        integrante_a_devolver = self.devolver_integrante(
            session, member.team_id, member.id_within_team
        )
        return integrante_a_devolver

    def eliminar_integrante_equipo(
        self, session: Session, id_equipo: int, id_integrante: int
    ) -> Integrante:
        member = self.buscar_integrante(session, id_equipo, id_integrante)
        integrante_borrado = self.devolver_integrante(
            session, id_equipo=id_equipo, id_integrante=id_integrante
        )
        session.exec(
            delete(Member_Movement).where(
                Member_Movement.member_id == member.global_id,
            )
        )
        session.delete(member)
        session.commit()

        return integrante_borrado

    def devolver_integrante(
        self, session: Session, id_equipo: int, id_integrante: int
    ) -> Integrante:
        member = self.buscar_integrante(session, id_equipo, id_integrante)
        pokemon = self.build_simple_pokemon(session, 0, 1, member.pokemon_id)
        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
            )
        pokemon = pokemon[0]
        ids_movimientos = self.buscar_movimientos_de_integrante(
            session, id_equipo, id_integrante
        )
        movimientos = []
        if ids_movimientos:
            movimientos = self.get_simple_movement(session, 0, 4, id=ids_movimientos)
        integrante = Integrante(
            id=member.id_within_team,
            apodo=member.nickname,
            pokemon=pokemon,
            movimientos=movimientos,
        )
        return integrante
