from fastapi import APIRouter
from core.dependencies import DatabaseDep, SessionDep


router_tipos = APIRouter()


@router_tipos.get("/")
def get_tipos(db: DatabaseDep, session: SessionDep):
    return db.get_tipos(session)
