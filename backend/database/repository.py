from database.queries import (
    GenerationQueries,
    MemberQueries,
    MoveQueries,
    PokemonQueries,
    TeamQueries,
    TypeQueries,
)


class Database(
    PokemonQueries,
    MoveQueries,
    GenerationQueries,
    TypeQueries,
    TeamQueries,
    MemberQueries,
):
    pass
