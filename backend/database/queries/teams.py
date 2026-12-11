from typing import List

from fastapi import HTTPException, status
from sqlmodel import Session, delete, func, select

from models.equipos import Equipo, EquipoConStats, EquipoShow, EquipoUpsert
from models.integrantes import Integrante
from models.sqlmodel import (
    FiltrosEquipo,
    Generation_Pokemon,
    Member,
    Member_Movement,
    Movements_Generation,
    Team,
)


class TeamQueries:
    def list_equipos(self, session: Session, filters) -> list[EquipoShow]:
        query = self._build_list_query(filters)
        list_equipos = []

        members = session.exec(select(Member))
        team_count = {}
        for member in members:
            id = member.team_id
            if id not in team_count:
                team_count[id] = 1
                continue
            team_count[id] += 1

        equipos = session.exec(query)
        if not equipos:
            raise HTTPException(status_code=404, detail="Equipo no encontrado")
        for equipo in equipos:
            cant_integrantes = team_count[equipo.id] if equipo.id in team_count else 0
            list_equipos.append(
                EquipoShow(
                    id=equipo.id,
                    nombre=equipo.nombre,
                    generacion=self.find_gen(session, equipo.generation_id),
                    cant_integrantes=cant_integrantes,
                )
            )
        return list_equipos

    def existe_nombre_equipo(self, session: Session, nombre: str):
        for equipo in session.exec(select(Team)):
            if nombre == equipo.nombre:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un equipo con ese nombre",
                )

    def add_equipo(
        self, session: Session, equipo_a_crear: EquipoUpsert
    ) -> EquipoConStats:
        self.existe_nombre_equipo(session, equipo_a_crear.nombre)

        gen_verificada = self.find_gen(session, equipo_a_crear.id_generacion)

        equipo = Team(nombre=equipo_a_crear.nombre, generation_id=gen_verificada.id)
        session.add(equipo)
        session.commit()
        session.refresh(equipo)
        return EquipoConStats(
            id=session.exec(
                select(Team.id).where(Team.nombre == equipo_a_crear.nombre)
            ).first(),
            nombre=equipo_a_crear.nombre,
            generacion=self.find_gen(session, equipo_a_crear.id_generacion),
            integrantes=[],
        )

    def look_team_by_id(self, session: Session, id: int) -> Team:
        equipo = session.exec(select(Team).where(Team.id == id)).first()
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Equipo not found"
            )
        return equipo

    def show_equipo(self, session: Session, id: int) -> EquipoConStats:
        equipo = self.look_team_by_id(session, id)
        integrantes_con_stats = self.crear_integrantes_con_stats(session, id)
        equipo_con_stats = EquipoConStats(
            id=equipo.id,
            nombre=equipo.nombre,
            generacion=self.find_gen(session, equipo.generation_id),
            integrantes=integrantes_con_stats,
        )
        return equipo_con_stats

    def delete_equipo(self, session: Session, id) -> EquipoConStats:
        equipo_show = self.show_equipo(session, id=id)

        for member_movement in session.exec(
            select(Member_Movement)
            .join(Member, Member_Movement.member_id == Member.global_id)
            .where(Member.team_id == id)
        ):
            session.delete(member_movement)

        session.exec(delete(Member).where(Member.team_id == id))
        session.exec(delete(Team).where(Team.id == equipo_show.id))

        session.commit()
        return equipo_show

    def update_equipo(self, session: Session, id, nuevo_equipo: EquipoUpsert) -> Equipo:
        gen_verificada = self.find_gen(session, nuevo_equipo.id_generacion)
        equipo = self.look_team_by_id(session, id)

        try:
            integrantes = self.buscar_integrante(session, id_equipo=equipo.id)
        except HTTPException:
            integrantes = []

        ids_pokemons_integrantes = []
        integrantes_para_devolver: List[Integrante] = []

        for integrante in integrantes:
            ids_pokemons_integrantes.append(integrante.pokemon_id)
            integrantes_para_devolver.append(
                self.devolver_integrante(
                    session, equipo.id, id_integrante=integrante.id_within_team
                )
            )

        pokemon_id_min_gen = (
            session.exec(
                select(
                    Generation_Pokemon.pokemon_id,
                    func.min(Generation_Pokemon.generation_id.label("min_gen")),
                )
                .group_by(Generation_Pokemon.pokemon_id)
                .order_by(Generation_Pokemon.generation_id)
                .where(Generation_Pokemon.pokemon_id.in_(ids_pokemons_integrantes))
            ).all()
            if integrantes
            else []
        )

        for pok_id, min_gen in pokemon_id_min_gen:
            if min_gen > gen_verificada.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Los integrantes no son válidos para la generación ingresada",
                )

        for equipo in session.exec(select(Team)):
            if nuevo_equipo.nombre == equipo.nombre and id != equipo.id:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un equipo con ese nombre",
                )

        equipo.nombre = nuevo_equipo.nombre
        equipo.generation_id = gen_verificada.id
        for integrante in integrantes_para_devolver:
            for movimiento in integrante.movimientos:
                min_gen = session.exec(
                    select(Movements_Generation.generation_id).where(
                        Movements_Generation.movement_id == movimiento.id
                    )
                ).first()
                if min_gen > equipo.generation_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Los movimientos de los integrantes no son válidos para la generación ingresada",
                    )

        session.add(equipo)
        session.commit()
        session.refresh(equipo)

        return Equipo(
            id=equipo.id,
            nombre=equipo.nombre,
            generacion=gen_verificada,
            integrantes=integrantes_para_devolver,
        )

    def _build_list_query(self, filters: FiltrosEquipo):
        constraint = []
        if filters:
            for key, val in filters.model_dump(
                exclude=["limit", "offset"], exclude_none=True
            ).items():
                if key in ["nombre"]:
                    constraint.append(Team.nombre.like(f"%{val}%"))
                else:
                    constraint.append(getattr(Team, key) == val)
        query = (
            select(Team)
            .where(*constraint)
            .limit(filters.limit)
            .offset(filters.offset)
            .order_by(Team.id)
        )
        return query
