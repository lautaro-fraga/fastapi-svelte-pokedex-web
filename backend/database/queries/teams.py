from typing import List

from fastapi import HTTPException, status
from sqlmodel import Session, delete, func, select

from models import (
    Member,
    MemberMove,
    MoveGeneration,
    PokemonGeneration,
    Team,
)
from schemas.member import MemberResponse
from schemas.team import (
    TeamDetail,
    TeamFilters,
    TeamResponse,
    TeamSummary,
    TeamWrite,
)


class TeamQueries:
    def list_teams(self, session: Session, filters: TeamFilters) -> list[TeamSummary]:
        query = self._build_list_query(filters)
        result = []

        members = session.exec(select(Member))
        team_count: dict[int, int] = {}
        for member in members:
            team_count[member.team_id] = team_count.get(member.team_id, 0) + 1

        teams = session.exec(query)
        if not teams:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Team not found"
            )
        for team in teams:
            member_count = team_count.get(team.id, 0)
            result.append(
                TeamSummary(
                    id=team.id,
                    name=team.name,
                    generation=self.get_generation(session, team.generation_id),
                    member_count=member_count,
                )
            )
        return result

    def ensure_team_name_available(self, session: Session, name: str) -> None:
        for team in session.exec(select(Team)):
            if name == team.name:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="A team with that name already exists",
                )

    def create_team(self, session: Session, team_data: TeamWrite) -> TeamDetail:
        self.ensure_team_name_available(session, team_data.name)

        verified_gen = self.get_generation(session, team_data.generation_id)

        team = Team(name=team_data.name, generation_id=verified_gen.id)
        session.add(team)
        session.commit()
        session.refresh(team)
        return TeamDetail(
            id=session.exec(select(Team.id).where(Team.name == team_data.name)).first(),
            name=team_data.name,
            generation=self.get_generation(session, team_data.generation_id),
            members=[],
        )

    def get_team_or_404(self, session: Session, team_id: int) -> Team:
        team = session.exec(select(Team).where(Team.id == team_id)).first()
        if team is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Team not found"
            )
        return team

    def get_team_detail(self, session: Session, team_id: int) -> TeamDetail:
        team = self.get_team_or_404(session, team_id)
        members_with_stats = self.build_members_with_stats(session, team_id)
        return TeamDetail(
            id=team.id,
            name=team.name,
            generation=self.get_generation(session, team.generation_id),
            members=members_with_stats,
        )

    def delete_team(self, session: Session, team_id: int) -> TeamDetail:
        team_detail = self.get_team_detail(session, team_id=team_id)

        for member_move in session.exec(
            select(MemberMove)
            .join(Member, MemberMove.member_id == Member.global_id)
            .where(Member.team_id == team_id)
        ):
            session.delete(member_move)

        session.exec(delete(Member).where(Member.team_id == team_id))
        session.exec(delete(Team).where(Team.id == team_detail.id))

        session.commit()
        return team_detail

    def update_team(
        self, session: Session, team_id: int, team_data: TeamWrite
    ) -> TeamResponse:
        team = self.get_team_or_404(session, team_id)
        verified_gen = self.get_generation(session, team_data.generation_id)

        try:
            members = self.list_members(session, team_id=team.id)
        except HTTPException:
            members = []

        member_pokemon_ids = []
        member_responses: List[MemberResponse] = []

        for member in members:
            member_pokemon_ids.append(member.pokemon_id)
            member_responses.append(
                self.build_member_response(
                    session, team.id, member_id=member.id_within_team
                )
            )

        pokemon_min_gens = (
            session.exec(
                select(
                    PokemonGeneration.pokemon_id,
                    func.min(PokemonGeneration.generation_id.label("min_gen")),
                )
                .group_by(PokemonGeneration.pokemon_id)
                .order_by(PokemonGeneration.generation_id)
                .where(PokemonGeneration.pokemon_id.in_(member_pokemon_ids))
            ).all()
            if members
            else []
        )

        for _, min_gen in pokemon_min_gens:
            if min_gen > verified_gen.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Team members are not valid for the selected generation",
                )

        for existing_team in session.exec(select(Team)):
            if team_data.name == existing_team.name and team_id != existing_team.id:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="A team with that name already exists",
                )

        team.name = team_data.name
        team.generation_id = verified_gen.id
        for member_resp in member_responses:
            for move in member_resp.moves:
                min_gen = session.exec(
                    select(MoveGeneration.generation_id).where(
                        MoveGeneration.move_id == move.id
                    )
                ).first()
                if min_gen > team.generation_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Member moves are not valid for the selected generation",
                    )

        session.add(team)
        session.commit()
        session.refresh(team)

        return TeamResponse(
            id=team.id,
            name=team.name,
            generation=verified_gen,
            members=member_responses,
        )

    def _build_list_query(self, filters: TeamFilters):
        constraints = []
        if filters:
            for key, val in filters.model_dump(
                exclude=["limit", "offset"], exclude_none=True
            ).items():
                if key in ["name"]:
                    constraints.append(Team.name.like(f"%{val}%"))
                else:
                    constraints.append(getattr(Team, key) == val)
        return (
            select(Team)
            .where(*constraints)
            .limit(filters.limit)
            .offset(filters.offset)
            .order_by(Team.id)
        )
