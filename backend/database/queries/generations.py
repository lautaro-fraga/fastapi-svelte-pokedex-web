from typing import List

from fastapi import HTTPException
from sqlmodel import Session, select

from models import general as general_class
from models.sqlmodel import Generation


class GenerationQueries:
    def list_generaciones(self, session: Session) -> List[general_class.Generacion]:
        gen_query = select(Generation.id, Generation.nombre).select_from(Generation)
        records = session.exec(gen_query).all()
        generaciones = []
        for record in records:
            gen_id, gen_nombre, *rest = record
            gen = general_class.Generacion(id=gen_id, nombre=gen_nombre)
            generaciones.append(gen)
        return generaciones

    def find_gen(self, session: Session, gen_id: int) -> general_class.basico:
        generacion = session.exec(
            select(Generation).where(Generation.id == gen_id)
        ).first()

        if generacion is None:
            raise HTTPException(status_code=404, detail="Generación no encontrada")

        return general_class.basico(id=generacion.id, nombre=generacion.nombre)
