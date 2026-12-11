from typing import List

from fastapi import HTTPException
from sqlmodel import Session, select

from models import Generation
from schemas.common import GenerationResponse, NamedEntity


class GenerationQueries:
    def list_generaciones(self, session: Session) -> List[GenerationResponse]:
        gen_query = select(Generation.id, Generation.nombre).select_from(Generation)
        records = session.exec(gen_query).all()
        generaciones = []
        for record in records:
            gen_id, gen_nombre, *rest = record
            gen = GenerationResponse(id=gen_id, nombre=gen_nombre)
            generaciones.append(gen)
        return generaciones

    def find_gen(self, session: Session, gen_id: int) -> NamedEntity:
        generacion = session.exec(
            select(Generation).where(Generation.id == gen_id)
        ).first()

        if generacion is None:
            raise HTTPException(status_code=404, detail="Generación no encontrada")

        return NamedEntity(id=generacion.id, nombre=generacion.nombre)
