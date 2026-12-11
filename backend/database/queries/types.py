from sqlmodel import Session, select

from models import Type, TypeWeakness
from schemas.common import NamedEntity, TypeWithWeaknesses


class TypeQueries:
    def list_types(self, session: Session) -> list[TypeWithWeaknesses]:
        types = session.exec(select(Type).order_by(Type.id)).all()
        relations = session.exec(
            select(TypeWeakness.type_id, Type.id, Type.name).join(
                Type, Type.id == TypeWeakness.weakness_id
            )
        ).all()

        types_with_weaknesses = [
            TypeWithWeaknesses(id=item.id, name=item.name, weaknesses=[])
            for item in types
        ]

        for entry in types_with_weaknesses:
            for type_id, weakness_id, weakness_name in relations:
                if entry.id == type_id:
                    entry.weaknesses.append(
                        NamedEntity(id=weakness_id, name=weakness_name)
                    )

        return types_with_weaknesses
