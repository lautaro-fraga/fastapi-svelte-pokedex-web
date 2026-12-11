from typing import List

from fastapi import HTTPException, status
from sqlmodel import Session, select

from models import Generation
from schemas.common import GenerationResponse, NamedEntity


class GenerationQueries:
    def list_generations(self, session: Session) -> List[GenerationResponse]:
        query = select(Generation.id, Generation.name).select_from(Generation)
        records = session.exec(query).all()
        return [
            GenerationResponse(id=gen_id, name=gen_name)
            for gen_id, gen_name, *_ in records
        ]

    def get_generation(self, session: Session, generation_id: int) -> NamedEntity:
        generation = session.exec(
            select(Generation).where(Generation.id == generation_id)
        ).first()

        if generation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Generation not found",
            )

        return NamedEntity(id=generation.id, name=generation.name)
