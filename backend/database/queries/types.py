from sqlmodel import Session, select

from models import Type, TypeWeakness
from schemas.common import NamedEntity, TypeWithWeaknesses


class TypeQueries:
    def get_tipos(self, session: Session) -> list[TypeWithWeaknesses]:
        tipos = session.exec(select(Type).order_by(Type.id)).all()
        relaciones = session.exec(
            select(TypeWeakness.type_id, Type.id, Type.nombre).join(
                Type, Type.id == TypeWeakness.weakness_id
            )
        ).all()

        tipos_con_debilidades = []
        for tipo in tipos:
            tipos_con_debilidades.append(
                TypeWithWeaknesses(id=tipo.id, nombre=tipo.nombre, debilidades=[])
            )

        for tipo in tipos_con_debilidades:
            for id_tipo, id_debilidad, nombre_debilidad in relaciones:
                if tipo.id == id_tipo:
                    tipo.debilidades.append(
                        NamedEntity(id=id_debilidad, nombre=nombre_debilidad)
                    )

        return tipos_con_debilidades
