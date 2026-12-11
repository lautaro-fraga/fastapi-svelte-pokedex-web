from sqlmodel import Session, select

from models import general as general_class
from models.sqlmodel import Type, Type_Weakness


class TypeQueries:
    def get_tipos(self, session: Session) -> list[general_class.Tipos]:
        tipos = session.exec(select(Type).order_by(Type.id)).all()
        relaciones = session.exec(
            select(Type_Weakness.type_id, Type.id, Type.nombre).join(
                Type, Type.id == Type_Weakness.weakness_id
            )
        ).all()

        tipos_con_debilidades = []
        for tipo in tipos:
            tipos_con_debilidades.append(
                general_class.Tipos(id=tipo.id, nombre=tipo.nombre, debilidades=[])
            )

        for tipo in tipos_con_debilidades:
            for id_tipo, id_debilidad, nombre_debilidad in relaciones:
                if tipo.id == id_tipo:
                    tipo.debilidades.append(
                        general_class.basico(id=id_debilidad, nombre=nombre_debilidad)
                    )

        return tipos_con_debilidades
