from typing import Dict, List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import aliased
from sqlalchemy.sql import text
from sqlmodel import Session, select

from constants import (
    ABILITIES,
    ATAQUE,
    ATAQUE_SP,
    DEFENSA,
    DEFENS_SP,
    EGG_MOVES,
    EVOLUTIONS,
    GEN,
    HEIGHT,
    HP,
    ID,
    IMAGE,
    INVOLUTIONS,
    LEVEL_MOVES,
    MACHINE_MOVES,
    MOVE_METHOD_TO_KEY,
    NAME,
    STATS,
    TYPE,
    VELOCIDAD,
    WEAKNESS,
    WEIGHT,
)
from models import general as general_class
from models import movimientos as mov_class
from models import pokemones as pok_class
from models.sqlmodel import (
    Ability,
    Ability_Pokemon,
    Generation,
    Generation_Pokemon,
    Method,
    Movement,
    Movements_Generation,
    Movements_Method_Pokemon,
    Movements_Types,
    Pokemon,
    Type,
    Type_Pokemon,
    Type_Weakness,
)


class PokemonQueries:
    def add_pokemon_records_to_dict(self, records, pokemons: Dict[int, any]) -> Dict:
        for row in records:
            p_id, nombre, imagen, *rest = row
            pokemons[p_id] = {
                ID: p_id,
                NAME: nombre,
                IMAGE: imagen,
                GEN: [],
                TYPE: [],
            }
            if len(row) == 11:
                altura, peso, ataque, defensa, sp_at, sp_df, hp, vel = rest
                pokemons[p_id].update(
                    {
                        HEIGHT: altura,
                        WEIGHT: peso,
                        EVOLUTIONS: [],
                        INVOLUTIONS: [],
                        STATS: {
                            ATAQUE: ataque,
                            DEFENSA: defensa,
                            ATAQUE_SP: sp_at,
                            DEFENS_SP: sp_df,
                            HP: hp,
                            VELOCIDAD: vel,
                        },
                        ABILITIES: [],
                        EGG_MOVES: [],
                        LEVEL_MOVES: [],
                        MACHINE_MOVES: [],
                    }
                )

    def add_pokemon_type_record_to_dict(
        self, session: Session, pokemons: Dict, id: Tuple[int]
    ):
        weakness = aliased(Type)
        type_query = (
            select(
                Type_Pokemon.pokemon_id,
                Type.id,
                Type.nombre,
                Type_Weakness.weakness_id,
                weakness.nombre,
            )
            .select_from(Type)
            .join(Type_Weakness, Type.id == Type_Weakness.type_id)
            .join(weakness, Type_Weakness.weakness_id == weakness.id)
            .join(Type_Pokemon, Type.id == Type_Pokemon.type_id)
            .where(Type_Pokemon.pokemon_id.in_(id))
        )

        types = session.exec(type_query).all()
        for type in types:
            p_id, t_id, t_nombre, w_id, w_nombre = type
            debilidad = {ID: w_id, NAME: w_nombre}
            tipo = {ID: t_id, NAME: t_nombre, WEAKNESS: [debilidad]}

            seen_weakness = False
            for i in pokemons[p_id][TYPE]:
                if t_id == i[ID]:
                    i[WEAKNESS].append(debilidad)
                    seen_weakness = True
                    break
            if not seen_weakness:
                tipo = {ID: t_id, NAME: t_nombre, WEAKNESS: [debilidad]}
                pokemons[p_id][TYPE].append(tipo)
        return pokemons

    def add_pokemon_generation_record_to_dict(
        self, session: Session, pokemons: Dict, id: Tuple[int]
    ):
        gen_query = (
            select(Generation_Pokemon.pokemon_id, Generation.id, Generation.nombre)
            .select_from(Generation)
            .join(Generation_Pokemon, Generation.id == Generation_Pokemon.generation_id)
            .where(Generation_Pokemon.pokemon_id.in_(id))
        )

        generations = session.exec(gen_query).all()
        for gen in generations:
            p_id, gen_id, gen_name = gen
            generation = {ID: gen_id, NAME: gen_name}
            pokemons[p_id][GEN].append(generation)

    def add_pokemon_abilities_record_to_dict(
        self, session: Session, pokemons: Dict, id: Tuple[int]
    ):
        abil_query = (
            select(Ability_Pokemon.pokemon_id, Ability.id, Ability.nombre)
            .select_from(Ability)
            .join(Ability_Pokemon, Ability.id == Ability_Pokemon.ability_id)
            .where(Ability_Pokemon.pokemon_id.in_(id))
        )
        abilities = session.exec(abil_query).all()

        for abil in abilities:
            p_id, ab_id, ab_name = abil
            ability = {ID: ab_id, NAME: ab_name}
            pokemons[p_id][ABILITIES].append(ability)

    def add_pokemon_movements_record_to_dict(
        self, session: Session, pokemons: Dict, id: Tuple[int]
    ):
        move_query = (
            select(
                Movements_Method_Pokemon.pokemon_id,
                Movement.id,
                Movement.nombre,
                Method.nombre,
                Generation.id,
                Generation.nombre,
                Type.id,
                Type.nombre,
                Movement.categoria,
                Movement.potencia,
                Movement.precision,
                Movement.puntos_de_poder,
                Movement.efecto,
            )
            .select_from(Movement)
            .join(
                Movements_Method_Pokemon,
                Movements_Method_Pokemon.movement_id == Movement.id,
            )
            .join(Method, Movements_Method_Pokemon.method_id == Method.id)
            .join(Movements_Generation, Movements_Generation.movement_id == Movement.id)
            .join(Generation, Movements_Generation.generation_id == Generation.id)
            .join(Movements_Types, Movements_Types.movement_id == Movement.id)
            .join(Type, Type.id == Movements_Types.type_id)
            .where(Movements_Method_Pokemon.pokemon_id.in_(id))
            .order_by(Movement.nombre)
        )

        movements = session.exec(move_query).all()

        for move in movements:
            if not len(move) == 13:
                continue
            (
                p_id,
                move_id,
                move_name,
                meth_name,
                gen_id,
                gen_name,
                type_id,
                type_nombre,
                category,
                potencia,
                precision,
                power_points,
                efecto,
            ) = move

            method = MOVE_METHOD_TO_KEY.get(meth_name)
            generation = general_class.basico(**{ID: gen_id, NAME: gen_name})
            tipo = general_class.basico(**{ID: type_id, NAME: type_nombre})

            movimiento = mov_class.Movimiento(
                id=move_id,
                nombre=move_name,
                generaciones=generation,
                tipos=tipo,
                categoria=category,
                potencia=potencia,
                precision=precision,
                puntos_de_poder=power_points,
                efecto=efecto,
            )

            pokemons[p_id][method].append(movimiento)

    def add_full_evolution_chain_record_to_dict(
        self, session: Session, pokemons: Dict, id: Tuple[int]
    ):
        if isinstance(id, int):
            id = tuple([id, 0])
        placeholders = ", ".join(f":id_{i}" for i in range(len(id)))
        params = {f"id_{i}": id_ for i, id_ in enumerate(id)}

        antecesor_query = text(
            f"""
        WITH RECURSIVE ancestors(pokemon_id, original_id) AS (SELECT pokemon_id, evolution_id AS original_id 
        FROM pokemon_evolution WHERE evolution_id IN ({placeholders})
        UNION ALL SELECT e.pokemon_id, a.original_id FROM pokemon_evolution e JOIN ancestors a ON e.evolution_id = a.pokemon_id)
        SELECT a.original_id, p.id, p.nombre, p.imagen FROM pokemon p JOIN ancestors a ON p.id = a.pokemon_id;
        """
        )
        descendant_query2 = text(
            f"""
        WITH RECURSIVE 
        descendants(original_id, evolution_id) AS (SELECT pokemon_id AS original_id, evolution_id FROM pokemon_evolution WHERE pokemon_id IN 
        ({placeholders})
        UNION ALL SELECT d.original_id, e.evolution_id
        FROM pokemon_evolution e    JOIN descendants d ON e.pokemon_id = d.evolution_id) 
        SELECT d.original_id, p.id, p.nombre, p.imagen FROM pokemon p JOIN descendants d ON p.id = d.evolution_id;
        """
        )
        descendants = session.exec(descendant_query2, params=params).all()
        antecesors = session.exec(antecesor_query, params=params).all()
        for evol in antecesors:
            if not len(evol) == 4:
                continue
            p_id, evol_id, evol_nombre, evol_imagen = evol
            evolution = pok_class.Evolution(
                id=evol_id, nombre=evol_nombre, imagen=evol_imagen
            )
            pokemons[p_id][INVOLUTIONS].append(evolution)
        for evol in descendants:
            if not len(evol) == 4:
                continue
            p_id, evol_id, evol_nombre, evol_imagen = evol
            evolution = pok_class.Evolution(
                id=evol_id, nombre=evol_nombre, imagen=evol_imagen
            )
            pokemons[p_id][EVOLUTIONS].append(evolution)

    def build_simple_pokemon(
        self, session: Session, offset: int, limit: int, id: Optional[Tuple[int]] = None
    ) -> List[pok_class.Simple_Pokemon]:
        constraints = []
        if id is None:
            constraints.append(True)
        else:
            if isinstance(id, int):
                id = tuple([id])
            constraints.append(Pokemon.id.in_(id))
        pokemons: dict[int, any] = {}

        pok_query = (
            select(Pokemon.id, Pokemon.nombre, Pokemon.imagen)
            .select_from(Pokemon)
            .where(*constraints)
            .limit(limit)
            .offset(offset)
        )

        rows = session.exec(pok_query).all()
        self.add_pokemon_records_to_dict(rows, pokemons)
        retrieved_ids = tuple(pokemons.keys())

        self.add_pokemon_type_record_to_dict(session, pokemons, retrieved_ids)
        self.add_pokemon_generation_record_to_dict(session, pokemons, retrieved_ids)

        return [pok_class.Simple_Pokemon(**pok) for pok in (pokemons.values())]

    def build_pokemon(
        self,
        session: Session,
        offset: int,
        limit: int,
        id: Tuple[int],
        pokemon_with_stats: bool = False,
    ) -> List[pok_class.Pokemon]:
        pokemons: dict[int, any] = {}
        if isinstance(id, int):
            id = tuple([id])

        pok_query = (
            select(
                Pokemon.id,
                Pokemon.nombre,
                Pokemon.imagen,
                Pokemon.altura,
                Pokemon.peso,
                Pokemon.Ataque,
                Pokemon.Defensa,
                Pokemon.Ataque_Especial,
                Pokemon.Defensa_Especial,
                Pokemon.HP,
                Pokemon.Velocidad,
            )
            .select_from(Pokemon)
            .where(Pokemon.id.in_(id))
            .order_by(Pokemon.id)
            .limit(limit)
            .offset(offset)
        )
        rows = session.exec(pok_query).all()
        self.add_pokemon_records_to_dict(rows, pokemons)
        retrieved_ids = tuple(pokemons.keys())

        if len(retrieved_ids) == 0:
            return []
        self.add_pokemon_type_record_to_dict(session, pokemons, retrieved_ids)
        self.add_pokemon_generation_record_to_dict(session, pokemons, retrieved_ids)
        if pokemon_with_stats:
            return [pok_class.PokemonConStats(**pok) for pok in (pokemons.values())]
        self.add_pokemon_abilities_record_to_dict(session, pokemons, retrieved_ids)
        self.add_pokemon_movements_record_to_dict(session, pokemons, retrieved_ids)
        self.add_full_evolution_chain_record_to_dict(session, pokemons, retrieved_ids)
        return [pok_class.Pokemon(**pok) for pok in (pokemons.values())]

    def list_pokemons(
        self, session: Session, offset: int, limit: int
    ) -> List[pok_class.Simple_Pokemon]:
        pokemons = self.build_simple_pokemon(session, offset, limit, id=None)
        return pokemons

    def search_pok(self, session: Session, id: int) -> List[pok_class.Pokemon]:
        try:
            int(id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The ID must be an integer",
            )
        pokemon = self.build_pokemon(session, offset=0, limit=2, id=tuple([id]))
        return pokemon

    def flexible_search_pok(
        self,
        session: Session,
        offset: int,
        limit: int,
        partial: Optional[str],
        type: Optional[int],
    ) -> List[pok_class.Simple_Pokemon]:
        results: List[int] = []
        constraints = []
        if partial is not None:
            if not partial.isalpha():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Partial name -{partial}- is invalid (ONLY alphabetical characters)",
                )
        pok_query = (
            select(Pokemon.id)
            .select_from(Pokemon)
            .order_by(Pokemon.id)
            .limit(limit)
            .offset(offset)
        )

        if type is not None:
            pok_query = pok_query.join(
                Type_Pokemon, Type_Pokemon.pokemon_id == Pokemon.id
            )
            constraints.append(Type_Pokemon.type_id == type)
        if partial is not None:
            constraints.append(Pokemon.nombre.like(f"%{partial}%"))

        if constraints:
            pok_query = pok_query.where(*constraints)
        rows = session.exec(pok_query)
        for row in rows:
            id: int = row
            results.append(id)
        if not results:
            return []
        ids = tuple(results)
        return self.build_simple_pokemon(session, offset=0, limit=limit, id=ids)

    def crear_pokemon_con_stats(
        self, session: Session, id: int
    ) -> pok_class.PokemonConStats:
        pokemon = self.build_pokemon(
            session, 0, 1, id=tuple([id]), pokemon_with_stats=True
        )
        return pokemon[0]

    def buscar_pokemon(self, session: Session, id_pokemon: int) -> Pokemon:
        pokemon = session.exec(select(Pokemon).where(Pokemon.id == id_pokemon)).first()

        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
            )
        return pokemon
