from typing import List, Tuple

from fastapi import HTTPException, status
from sqlmodel import Session, delete, func, select

from models import (
    Member,
    MemberMove,
    MoveGeneration,
    Pokemon,
    PokemonGeneration,
    PokemonMoveMethod,
    Team,
)
from schemas.member import (
    MemberCreate,
    MemberMoveCreate,
    MemberResponse,
    MemberUpdate,
    MemberWithStats,
)
from schemas.move import MoveResponse


class MemberQueries:
    def build_members_with_stats(
        self, session: Session, team_id: int
    ) -> List[MemberWithStats]:
        members_with_stats = []
        for member in session.exec(
            select(Member)
            .where(Member.team_id == team_id)
            .order_by(Member.id_within_team)
        ):
            pokemon_with_stats = self.get_pokemon_with_stats(session, member.pokemon_id)
            move_ids = list(
                session.exec(
                    select(MemberMove.move_id).where(
                        MemberMove.member_id == member.global_id
                    )
                )
            )
            moves = self.query_moves(session, 0, 4, move_ids=tuple(move_ids))
            members_with_stats.append(
                MemberWithStats(
                    id=member.id_within_team,
                    nickname=member.nickname,
                    pokemon=pokemon_with_stats,
                    moves=moves,
                )
            )
        return members_with_stats

    def add_member(
        self, session: Session, team_id: int, member_data: MemberCreate
    ) -> MemberResponse:
        team = session.exec(select(Team).where(Team.id == team_id)).first()
        if not team:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Team not found")

        pokemon = self.get_pokemon_or_404(session, member_data.pokemon_id)

        existing_members = session.exec(
            select(Member).where(Member.team_id == team.id)
        ).all()

        if len(existing_members) >= 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Team already has 6 members",
            )

        min_generation_id = session.exec(
            select(func.min(PokemonGeneration.generation_id)).where(
                PokemonGeneration.pokemon_id == pokemon.id
            )
        ).one()

        if min_generation_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Pokemon is not available in any generation",
            )

        if min_generation_id > team.generation_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Pokemon is not valid for this generation",
            )

        slot_id = self.next_free_member_slot(existing_members)

        member = Member(
            team_id=team.id,
            id_within_team=slot_id,
            nickname=member_data.nickname,
            pokemon_id=pokemon.id,
        )
        session.add(member)
        session.commit()
        session.refresh(member)

        return self.build_member_response(session, team_id=team.id, member_id=slot_id)

    def next_free_member_slot(self, members: List[Member]) -> int:
        used_ids = {member.id_within_team for member in members}
        for slot in range(1, 7):
            if slot not in used_ids:
                return slot

    def list_members(self, session: Session, team_id: int) -> List[Member]:
        members = session.exec(
            select(Member).select_from(Member).where(Member.team_id == team_id)
        ).all()
        if not members:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
            )
        return members

    def get_member(self, session: Session, team_id: int, member_id: int) -> Member:
        member = session.exec(
            select(Member)
            .select_from(Member)
            .where(Member.team_id == team_id, Member.id_within_team == member_id)
        ).first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
            )
        return member

    def get_member_move_ids(
        self, session: Session, team_id: int, member_id: int
    ) -> Tuple[int, ...]:
        moves = session.exec(
            select(MemberMove.move_id)
            .select_from(MemberMove)
            .join(Member, Member.global_id == MemberMove.member_id)
            .where(
                Member.team_id == team_id,
                Member.id_within_team == member_id,
            )
        )
        if not moves:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Move not found"
            )
        return tuple(move_id for move_id in moves)

    def validate_moves_for_pokemon(
        self, session: Session, pokemon_id: int, move_ids: Tuple[int, ...]
    ) -> List[int]:
        valid_ids = session.exec(
            select(PokemonMoveMethod.move_id)
            .select_from(PokemonMoveMethod)
            .distinct()
            .where(
                PokemonMoveMethod.pokemon_id == pokemon_id,
                PokemonMoveMethod.move_id.in_(move_ids),
            )
        ).all()

        if not valid_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid move"
            )
        for move_id in move_ids:
            if move_id not in valid_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Move {move_id} is not valid for Pokemon {pokemon_id}",
                )
        return valid_ids

    def add_move_to_member(
        self,
        session: Session,
        team_id: int,
        member_id: int,
        move_data: MemberMoveCreate,
    ) -> List[MoveResponse]:
        member = self.get_member(session, team_id, member_id)

        member_move_ids = self.get_member_move_ids(session, team_id, member_id)

        if len(member_move_ids) >= 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Member already has 4 moves",
            )
        if move_data.move_id in member_move_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Member already knows this move",
            )

        pokemon = self.get_pokemon_or_404(session, member.pokemon_id)

        valid_ids = self.validate_moves_for_pokemon(
            session, pokemon.id, (move_data.move_id,)
        )
        self.validate_moves_for_team_generation(session, team_id, valid_ids)
        move_id = valid_ids[0]
        session.add(MemberMove(member_id=member.global_id, move_id=move_id))
        session.commit()
        return self.query_moves(session, 0, 1, move_ids=move_id)

    def validate_moves_for_team_generation(
        self, session: Session, team_id: int, move_ids: Tuple[int, ...]
    ) -> None:
        team_generation_id = session.exec(
            select(Team.generation_id).where(Team.id == team_id)
        ).first()
        for move_id in move_ids:
            min_gen = session.exec(
                select(MoveGeneration.generation_id).where(
                    MoveGeneration.move_id == move_id
                )
            ).first()
            if min_gen > team_generation_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Move does not belong to the team's generation",
                )

    def update_member(
        self,
        session: Session,
        team_id: int,
        member_id: int,
        member_data: MemberUpdate,
    ) -> MemberResponse:
        member = self.get_member(session, team_id, member_id)

        if member_data.moves is not None:
            if len(member_data.moves) > 4:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A member cannot have more than 4 moves",
                )

            if len(member_data.moves) != len(set(member_data.moves)):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A member cannot have the same move twice",
                )

            pokemon = self.build_simple_pokemon(session, 0, 1, member.pokemon_id)[0]

            valid_ids = []
            if member_data.moves != []:
                valid_ids = self.validate_moves_for_pokemon(
                    session, pokemon.id, member_data.moves
                )
                self.validate_moves_for_team_generation(session, team_id, valid_ids)

            session.exec(
                delete(MemberMove).where(MemberMove.member_id == member.global_id)
            )
            for move_id in valid_ids:
                session.add(MemberMove(member_id=member.global_id, move_id=move_id))

        if member_data.nickname is not None:
            member.nickname = member_data.nickname

        session.commit()
        session.refresh(member)

        return self.build_member_response(session, member.team_id, member.id_within_team)

    def delete_member(
        self, session: Session, team_id: int, member_id: int
    ) -> MemberResponse:
        member = self.get_member(session, team_id, member_id)
        deleted_member = self.build_member_response(
            session, team_id=team_id, member_id=member_id
        )
        session.exec(
            delete(MemberMove).where(
                MemberMove.member_id == member.global_id,
            )
        )
        session.delete(member)
        session.commit()

        return deleted_member

    def build_member_response(
        self, session: Session, team_id: int, member_id: int
    ) -> MemberResponse:
        member = self.get_member(session, team_id, member_id)
        pokemon = self.build_simple_pokemon(session, 0, 1, member.pokemon_id)
        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
            )
        pokemon_summary = pokemon[0]
        move_ids = self.get_member_move_ids(session, team_id, member_id)
        moves = []
        if move_ids:
            moves = self.query_moves(session, 0, 4, move_ids=move_ids)
        return MemberResponse(
            id=member.id_within_team,
            nickname=member.nickname,
            pokemon=pokemon_summary,
            moves=moves,
        )
