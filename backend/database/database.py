import sys
import os

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(0, ROOT)

from fastapi import HTTPException, status
from sqlmodel import Session, delete, select, func
from sqlalchemy.orm import aliased
from sqlalchemy.sql import text
from typing import Dict, Optional, List, Union, Tuple
from models.sqlmodel import (
    Pokemon,
    Pokemon_Evolution,
    Type_Pokemon,
    Ability_Pokemon,
    Generation_Pokemon,
    Movements_Method_Pokemon,
    Movement,
    Movements_Generation,
    Movements_Types,
    Type,
    Type_Weakness,
    Ability,
    Generation,
    Method,
    Member_Movement,
    FiltrosEquipo,
    Team,
    Member,
)
from models import pokemones as pok_class
from models import movimientos as mov_class
from models import general as general_class
from models.equipos import Equipo, EquipoShow, EquipoUpsert, EquipoConStats
from models.integrantes import (
    Integrante,
    IntegranteUpsert,
    MovimientoInput,
    IntegranteConStats,
    IntegranteUpdateInput,
)
from constants import (
    ID,
    NAME,
    IMAGE,
    TYPE,
    WEAKNESS,
    GEN,
    HEIGHT,
    WEIGHT,
    ABILITIES,
    STATS,
    EFFECT,
    EGG_MOVES,
    MACHINE_MOVES,
    LEVEL_MOVES,
    POWER,
    ACCURACY,
    POWER_POINTS,
    CLASS,
    EVOLUTIONS,
    INVOLUTIONS,
    ATAQUE,
    ATAQUE_SP,
    DEFENS_SP,
    DEFENSA,
    HP,
    VELOCIDAD,
    EGG_POKEMONS,
    MACHINE_POKEMONS,
    LEVEL_POKEMONS,
)

DETAILS = "details"
MOVE_METHOD_TO_KEY = {
    "Huevo": EGG_MOVES,
    "Nivel": LEVEL_MOVES,
    "Máquina": MACHINE_MOVES,
}
MOVE_METHOD_TO_POKEMON_KEY = {
    "Huevo": EGG_POKEMONS,
    "Nivel": LEVEL_POKEMONS,
    "Máquina": MACHINE_POKEMONS,
}


class Database:
    def __init__(self):
        pass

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
        """Se recibe la sesión, el diccionario temporal de pokemons y los ids en forma de Tupla.
        Se hace un SELECT QUERY mediante SQLModel y SQLAlchemy que extrae
        los tipos de los IDs recibidos. Los valores recibidos se agregan al
        diccionario recibido"""

        """SQL_query = SELECT tp.pokemon_id, t.id, t.nombre, w.id, w.nombre from type AS t
        JOIN type_weakness as tw ON t.id=tw.type_id
        JOIN type AS w ON w.id=tw.weakness_id
        JOIN type_pokemon AS tp ON tp.type_id = t.id
        WHERE tp.pokemon_id IN :ids;"""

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
        """Se recibe la sesión, el diccionario temporal de pokemons y los ids en forma de Tupla.
        Se hace un SELECT QUERY mediante SQLModel y SQLAlchemy que extrae
        las generaciones de los IDs recibidos. Los valores recibidos se agregan al
        diccionario recibido"""

        """SELECT gp.pokemon_id, g.id, g.nombre FROM generation AS g JOIN generation_pokemon AS
        gp ON gp.generation_id = g.id WHERE gp.pokemon_id IN :ids;"""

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
        """Se recibe la sesión, el diccionario temporal de pokemons y los ids en forma de Tupla.
        Se hace un SELECT QUERY mediante SQLModel y SQLAlchemy que extrae
        las habilidades de los IDs recibidos. Los valores recibidos se agregan al
        diccionario recibido"""

        """SELECT abp.pokemon_id, ab.id, ab.nombre FROM ability AS ab JOIN ability_pokemon AS abp
        ON abp.ability_id = ab.id WHERE abp.pokemon_id IN :ids;"""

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
        """Se recibe la sesión, el diccionario temporal de pokemons y los ids en forma de Tupla.
        Se hace un SELECT QUERY mediante SQLModel y SQLAlchemy que extrae
        las habilidades de los IDs recibidos. Los valores recibidos se agregan al
        diccionario recibido"""

        """SELECT mmp.pokemon_id, m.id, m.nombre, meth.nombre, g.id, g.nombre, t.id, t.nombre, m.categoria,
        m.potencia, m.precision, m.puntos_de_poder, m.efecto FROM movement AS m
        JOIN movements_method_pokemon AS mmp ON mmp.movement_id = m.id
        JOIN method AS meth ON mmp.method_id = meth.id
        JOIN movements_generation AS mg ON mg.movement_id = m.id
        JOIN generation AS g ON g.id = mg.generation_id
        JOIN movements_types AS mt ON mt.movement_id = m.id
        JOIN type t ON t.id = mt.type_id
        WHERE mmp.pokemon_id IN :ids;"""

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
                print(move)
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
        """Se recibe la sesión, el diccionario temporal de pokemons y los ids en forma de Tupla.
        Se hace un SELECT QUERY mediante SQLModel y SQLAlchemy que extrae
        las evolucion/es de los IDs recibidos. Los valores recibidos se agregan al
        diccionario recibido"""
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
        """Parámetros: sesión, offset (valor inicial del SEARCH), limit (cantidad de registros),
        id (None o tupla de los IDs a buscar)
        Si id es None, se presume que es un listado "libre", calculando los IDs como el rango entre
        offset y limit.
        Se devuelve una lista de Pokemons de clase "Simple", es decir, sin todos sus detalles
        (id, nombre, imagen, generación y tipos)
        """
        constraints = []
        if id is None:
            constraints.append(True)
        else:
            if isinstance(id, int):
                id = tuple([id])
            constraints.append(Pokemon.id.in_(id))
        pokemons: dict[int, any] = {}
        """SELECT p.id, p.nombre, p.imagen FROM pokemon as p WHERE p.id in :ids LIMIT :limit OFFSET :offset;"""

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
        """Parámetros: sesión, offset (valor inicial del SEARCH), limit (cantidad de registros),
        id (Tupla de los IDs a buscar; NO SE ADMITE NONE)

        Se utilizan funciones auxiliares para extraer registros de ciertas relaciones.

        Se devuelve una lista de Pokemons de con todos sus detalles (id, nombre, imagen, generación,
        altura, peso, tipos, evoluciones, habilidades, estadísticas, movimientos).
        En caso de recibir un ID no registrado, se devuelve una lista vacía"""

        """SELECT id, imagen, nombre, ataque, defensa, ataque_especial, defensa_especial, hp, velocidad
        FROM pokemon ORDER BY id LIMIT 1 OFFSET 0"""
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

        if len(retrieved_ids) == 0:  # No records found (unexistent id)
            return []
        self.add_pokemon_type_record_to_dict(session, pokemons, retrieved_ids)
        self.add_pokemon_generation_record_to_dict(session, pokemons, retrieved_ids)
        if pokemon_with_stats:
            return [pok_class.PokemonConStats(**pok) for pok in (pokemons.values())]
        self.add_pokemon_abilities_record_to_dict(session, pokemons, retrieved_ids)
        self.add_pokemon_movements_record_to_dict(session, pokemons, retrieved_ids)
        self.add_full_evolution_chain_record_to_dict(session, pokemons, retrieved_ids)
        return [pok_class.Pokemon(**pok) for pok in (pokemons.values())]

    def list_generaciones(self, session: Session) -> List[general_class.Generacion]:
        """Select QUERY a DB para extraer datos de generaciones, usados para
        construir una lista de class Generation, la cual se devuelve"""
        gen_query = select(Generation.id, Generation.nombre).select_from(Generation)
        records = session.exec(gen_query).all()
        generaciones = []
        for record in records:
            gen_id, gen_nombre, *rest = record
            gen = general_class.Generacion(id=gen_id, nombre=gen_nombre)
            generaciones.append(gen)
        return generaciones

    def list_pokemons(
        self, session: Session, offset: int, limit: int
    ) -> List[pok_class.Simple_Pokemon]:
        """Parámetros: sesión activa, offset y limit.
        Devuelve una lista de pokemons simples (función auxiliar: build_simple_pokemon)
        """
        pokemons = self.build_simple_pokemon(session, offset, limit, id=None)
        return pokemons

    def search_pok(self, session: Session, id: int) -> List[pok_class.Pokemon]:
        """Parámetros: sesión activa y un número, que se presume, como ID

        Se llama a otra función auxiliar para que busque ese ID: si se encuentra
        se devuelve un objeto de clase Pokemon, sino, una lista vacía"""
        try:
            int(id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The ID must be an integer",
            )
        # NO ES REALMENTE NECESARIO PORQUE FASTAPI LO HACE POR NOSOTROS PERO...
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
        """Parámetros: sesión activa, offset, limit, partial (supuesto nombre partial: str | None)
        y type (supuesto ID del tipo del pokemon: int | None).

        Esta función verifica que la clase de argumentos recibidos (partial, type) sean los
        correctos. En caso de ser None, se declara en el contrato que no se utilizan en la búsqueda.
        Luego se hará un Select QUERY para encontrar los IDs correspondientes que se utilizarán
        como argumento de una función auxiliar que construirá los objetos de Simple_Pokemon.
        Se devolverá una lista de los objetos mencionados, a menos que no se encuentre ninguno.
        En tal caso, ERROR 404, detalle: "Pokemon No Encontrado"
        """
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
            print("ASD", type)
            pok_query = pok_query.join(
                Type_Pokemon, Type_Pokemon.pokemon_id == Pokemon.id
            )
            constraints.append(Type_Pokemon.type_id == type)
        if partial is not None:
            print("ASD", partial)
            constraints.append(Pokemon.nombre.like(f"%{partial}%"))

        if constraints:
            pok_query = pok_query.where(*constraints)
        rows = session.exec(pok_query)
        for row in rows:
            id: int = row
            results.append(id)
        if not results:
            return []  # No results found
        ids = tuple(results)
        return self.build_simple_pokemon(session, offset=0, limit=limit, id=ids)

    def build_movement(
        self, records, extended: bool = False
    ) -> List[Union[mov_class.Movimiento, mov_class.Ext_Movement]]:
        """Parametros:
        - 'records': registros obtenidos en otras funciones, que se presumen correctos
        - 'extended': booleano que indica si el movimiento es completo o de datos limitados
        ----------------
        Se construye un objeto de dos posibles clases para Movimiento y se los devuelve en una lista
        Si los 'records' fueran vacíos (resultado de una búsqueda insatisfactoria), una lista vacía
        sera el resultado.
        """
        movimientos = {}
        for record in records:
            (
                move_id,
                move_name,
                gen_id,
                gen_name,
                type_id,
                type_nombre,
                category,
                potencia,
                precision,
                power_points,
                efecto,
                *rest,
            ) = record
            generation = general_class.basico(**{ID: gen_id, NAME: gen_name})
            tipo = general_class.basico(**{ID: type_id, NAME: type_nombre})

            if move_id not in movimientos:
                movimientos[move_id] = {
                    ID: move_id,
                    NAME: move_name,
                    GEN: generation,
                    TYPE: tipo,
                    CLASS: category,
                    POWER: potencia,
                    ACCURACY: precision,
                    POWER_POINTS: power_points,
                    EFFECT: efecto,
                }

            if extended and len(record) == 17:
                meth_nombre, p_id, p_name, p_img, p_alt, p_peso = rest
                pokemon = mov_class.Pokemon_for_movements(
                    id=p_id, nombre=p_name, imagen=p_img, altura=p_alt, peso=p_peso
                )

                method = MOVE_METHOD_TO_POKEMON_KEY.get(meth_nombre)
                if method not in movimientos[move_id]:
                    movimientos[move_id][method] = []
                movimientos[move_id][method].append(pokemon)

        if extended:
            return [mov_class.Ext_Movement(**mov) for mov in movimientos.values()]
        return [mov_class.Movimiento(**mov) for mov in movimientos.values()]

    def get_simple_movement(
        self,
        session: Session,
        offset: int,
        limit: int,
        partial: Optional[str] = None,
        tipo: Optional[int] = None,
        id: Optional[Tuple[int]] = None,
    ) -> List[mov_class.Movimiento]:
        """
        Procede con un SELECT QUERY sin constraint excepto el límite y offset. Los
        registros encontrados serán enviados a una función auxiliar que construirá
        los objetos de clase Movimiento (ordinario), que se devolverán en una lista (vacía
        en caso de no encontrar ningún movimiento por un OFFSET 'fuera de rango')
        """
        if isinstance(id, int):
            id = tuple([id])
        constraints = []
        if tipo is not None:
            constraints.append(Movements_Types.type_id == tipo)
        if partial is not None:
            constraints.append(Movement.nombre.like(f"%{partial}%"))
        if id is not None:
            constraints.append(Movement.id.in_(tuple(id)))
        move_query = (
            select(
                Movement.id,
                Movement.nombre,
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
            .join(Movements_Generation, Movements_Generation.movement_id == Movement.id)
            .join(Generation, Movements_Generation.generation_id == Generation.id)
            .join(Movements_Types, Movements_Types.movement_id == Movement.id)
            .join(Type, Type.id == Movements_Types.type_id)
            .where(*constraints)
            .order_by(Movement.id)
            .limit(limit)
            .offset(offset)
        )
        rows = session.exec(move_query)
        return self.build_movement(rows)

    def get_extended_movement(
        self, session: Session, id: Union[int, List]
    ) -> List[mov_class.Ext_Movement]:
        """Precondiciones: parametro id debe ser un número entero
        Procede con un SELECT QUERY filtrando por el argumento ID ingresado. Los
        registros encontrados serán enviados a una función auxiliar que construirá
        los objetos de clase Movimiento_Extendido, que se devolverán en una lista (vacía
        en caso de no encontrar ningún movimiento acorde)
        """
        if isinstance(id, int):
            id = [id]

        move_query = (
            select(
                Movement.id,
                Movement.nombre,
                Generation.id,
                Generation.nombre,
                Type.id,
                Type.nombre,
                Movement.categoria,
                Movement.potencia,
                Movement.precision,
                Movement.puntos_de_poder,
                Movement.efecto,
                Method.nombre,
                Pokemon.id,
                Pokemon.nombre,
                Pokemon.imagen,
                Pokemon.altura,
                Pokemon.peso,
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
            .join(Pokemon, Movements_Method_Pokemon.pokemon_id == Pokemon.id)
            .order_by(Pokemon.id)
            .where(Movements_Method_Pokemon.movement_id.in_(tuple(id)))
        )
        rows = session.exec(move_query)
        return self.build_movement(rows, True)

    def list_movements(
        self, session: Session, offset: int, limit: int
    ) -> List[mov_class.Movimiento]:
        """Se listan los movimientos sin filtrado excepto la cantidad por limit, offset"""
        return self.get_simple_movement(session, limit=limit, offset=offset)

    def crear_pokemon_con_stats(
        self, session: Session, id: int
    ) -> pok_class.PokemonConStats:
        pokemon = self.build_pokemon(
            session, 0, 1, id=tuple([id]), pokemon_with_stats=True
        )
        return pokemon[0]

    # -------------------------------- Equipos --------------------------------
    def list_equipos(self, session: Session, filters) -> list[EquipoShow]:
        query = self.__build_list_query(filters)
        list_equipos = []

        members = session.exec(select(Member))
        team_count = {}
        for member in members:
            id = member.team_id
            if id not in team_count:
                team_count[id] = 1
                continue
            team_count[id] += 1

        equipos = session.exec(query)
        if not equipos:
            raise HTTPException(status_code=404, detail="Equipo no encontrado")
        for equipo in equipos:
            cant_integrantes = team_count[equipo.id] if equipo.id in team_count else 0
            list_equipos.append(
                EquipoShow(
                    id=equipo.id,
                    nombre=equipo.nombre,
                    generacion=self.find_gen(session, equipo.generation_id),
                    cant_integrantes=cant_integrantes,
                )
            )
        return list_equipos

    def find_gen(self, session: Session, gen_id: int) -> general_class.basico:
        generacion = session.exec(
            select(Generation).where(Generation.id == gen_id)
        ).first()

        if generacion is None:
            raise HTTPException(status_code=404, detail="Generación no encontrada")

        return general_class.basico(id=generacion.id, nombre=generacion.nombre)

    def existe_nombre_equipo(self, session: Session, nombre: str):
        for equipo in session.exec(select(Team)):
            if nombre == equipo.nombre:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un equipo con ese nombre",
                )

    def add_equipo(
        self, session: Session, equipo_a_crear: EquipoUpsert
    ) -> EquipoConStats:
        self.existe_nombre_equipo(session, equipo_a_crear.nombre)

        gen_verificada = self.find_gen(session, equipo_a_crear.id_generacion)

        equipo = Team(nombre=equipo_a_crear.nombre, generation_id=gen_verificada.id)
        session.add(equipo)
        session.commit()
        session.refresh(equipo)
        return EquipoConStats(
            id=session.exec(
                select(Team.id).where(Team.nombre == equipo_a_crear.nombre)
            ).first(),
            nombre=equipo_a_crear.nombre,
            generacion=self.find_gen(session, equipo_a_crear.id_generacion),
            integrantes=[],
        )

    def look_team_by_id(self, session: Session, id: int) -> Team:
        equipo = session.exec(select(Team).where(Team.id == id)).first()
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Equipo not found"
            )
        return equipo

    def show_equipo(self, session: Session, id: int) -> EquipoConStats:
        equipo = self.look_team_by_id(session, id)
        integrantes_con_stats = self.crear_integrantes_con_stats(session, id)
        equipo_con_stats = EquipoConStats(
            id=equipo.id,
            nombre=equipo.nombre,
            generacion=self.find_gen(session, equipo.generation_id),
            integrantes=integrantes_con_stats,
        )
        return equipo_con_stats

    def delete_equipo(self, session: Session, id) -> EquipoConStats:
        equipo_show = self.show_equipo(session, id=id)

        for member_movement in session.exec(
            select(Member_Movement)
            .join(Member, Member_Movement.member_id == Member.global_id)
            .where(Member.team_id == id)
        ):
            session.delete(member_movement)

        session.exec(delete(Member).where(Member.team_id == id))
        session.exec(delete(Team).where(Team.id == equipo_show.id))

        session.commit()
        return equipo_show

    def update_equipo(self, session: Session, id, nuevo_equipo: EquipoUpsert) -> Equipo:
        gen_verificada = self.find_gen(session, nuevo_equipo.id_generacion)
        equipo = self.look_team_by_id(session, id)

        try:
            integrantes = self.buscar_integrante(session, id_equipo=equipo.id)
        except HTTPException:
            integrantes = []

        ids_pokemons_integrantes = []
        integrantes_para_devolver: List[Integrante] = []

        for integrante in integrantes:
            ids_pokemons_integrantes.append(integrante.pokemon_id)
            integrantes_para_devolver.append(
                self.devolver_integrante(
                    session, equipo.id, id_integrante=integrante.id_within_team
                )
            )

        pokemon_id_min_gen = (
            session.exec(
                select(
                    Generation_Pokemon.pokemon_id,
                    func.min(Generation_Pokemon.generation_id.label("min_gen")),
                )
                .group_by(Generation_Pokemon.pokemon_id)
                .order_by(Generation_Pokemon.generation_id)
                .where(Generation_Pokemon.pokemon_id.in_(ids_pokemons_integrantes))
            ).all()
            if integrantes
            else []
        )

        for pok_id, min_gen in pokemon_id_min_gen:
            if min_gen > gen_verificada.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Los integrantes no son válidos para la generación ingresada",
                )

        for equipo in session.exec(select(Team)):
            if nuevo_equipo.nombre == equipo.nombre and id != equipo.id:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un equipo con ese nombre",
                )

        equipo.nombre = nuevo_equipo.nombre
        equipo.generation_id = gen_verificada.id
        for integrante in integrantes_para_devolver:
            for movimiento in integrante.movimientos:
                min_gen = session.exec(select(Movements_Generation.generation_id).where(Movements_Generation.movement_id == movimiento.id)).first()
                if min_gen > equipo.generation_id:
                    raise HTTPException(
                        status.HTTP_400_BAD_REQUEST,
                        detail="Los movimientos de los integrantes no son válidos para la generación ingresada",
                    )

        session.add(equipo)
        session.commit()
        session.refresh(equipo)

        return Equipo(
            id=equipo.id,
            nombre=equipo.nombre,
            generacion=gen_verificada,
            integrantes=integrantes_para_devolver,
        )

    def __build_list_query(self, filters: FiltrosEquipo):
        constraint = []
        if filters:
            for key, val in filters.model_dump(
                exclude=["limit", "offset"], exclude_none=True
            ).items():
                if key in ["nombre"]:
                    constraint.append(Team.nombre.like(f"%{val}%"))
                else:
                    constraint.append(getattr(Team, key) == val)
        query = (
            select(Team)
            .where(*constraint)
            .limit(filters.limit)
            .offset(filters.offset)
            .order_by(Team.id)
        )
        return query

    # -------------------------------- Integrantes --------------------------------
    def buscar_pokemon(self, session: Session, id_pokemon: int) -> Pokemon:
        pokemon = session.exec(select(Pokemon).where(Pokemon.id == id_pokemon)).first()

        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
            )
        return pokemon

    def crear_integrantes_con_stats(
        self, session: Session, team_id: int
    ) -> List[IntegranteConStats]:
        integrantes_con_stats = []
        for integrante in session.exec(
            select(Member)
            .where(Member.team_id == team_id)
            .order_by(Member.id_within_team)
        ):
            pokemon_con_stats = self.crear_pokemon_con_stats(
                session, integrante.pokemon_id
            )
            ids_movimientos = list(
                session.exec(
                    select(Member_Movement.movement_id).where(
                        Member_Movement.member_id == integrante.global_id
                    )
                )
            )
            movimientos = self.get_simple_movement(
                session, 0, 4, id=tuple(ids_movimientos)
            )
            integrante_con_stats = IntegranteConStats(
                id=integrante.id_within_team,
                apodo=integrante.nickname,
                pokemon=pokemon_con_stats,
                movimientos=movimientos,
            )
            integrantes_con_stats.append(integrante_con_stats)
        return integrantes_con_stats

    def agregar_integrante(
        self, session: Session, id_equipo: int, integrante_nuevo: IntegranteUpsert
    ) -> Integrante:

        equipo = session.exec(select(Team).where(Team.id == id_equipo)).first()
        if not equipo:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Equipo not found")

        pokemon_y_min_gen = session.exec(
            select(Pokemon, Generation_Pokemon.generation_id)
            .join(Generation_Pokemon, Pokemon.id == Generation_Pokemon.pokemon_id)
            .where(Pokemon.id == integrante_nuevo.id_pokemon)
        ).first()

        if not pokemon_y_min_gen:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
            )
        pokemon, min_generation_id = pokemon_y_min_gen

        integrantes_existentes = session.exec(
            select(Member).where(Member.team_id == equipo.id)
        ).all()

        if len(integrantes_existentes) >= 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El equipo ya tiene 6 integrantes",
            )

        if min_generation_id > equipo.generation_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El pokemon no es válido para esta generación",
            )

        id_integrante = self.obtener_id_integrante(integrantes_existentes)

        integrante = Member(
            team_id=equipo.id,
            id_within_team=id_integrante,
            nickname=integrante_nuevo.apodo,
            pokemon_id=pokemon.id,
        )
        session.add(integrante)
        session.commit()
        session.refresh(integrante)

        integrante_a_devolver = self.devolver_integrante(
            session, id_equipo=equipo.id, id_integrante=id_integrante
        )
        return integrante_a_devolver

    def obtener_id_integrante(self, integrantes: List[Member]) -> int:
        ids_usados = {integrante.id_within_team for integrante in integrantes}
        for i in range(1, 7):
            if i not in ids_usados:
                return i

    def obtener_gen_min_pokemon(self, gens: List) -> int:
        return min(gen.id for gen in gens)

    def buscar_integrante(
        self, session: Session, id_equipo: int, id_integrante: Optional[int] = None
    ) -> Union[Member, List[Member]]:
        flex_constraint = [Member.team_id == id_equipo]
        busqueda_individual = False
        if isinstance(id_integrante, int):
            flex_constraint.append(Member.id_within_team == id_integrante)
            busqueda_individual = True

        records = session.exec(
            select(Member).select_from(Member).where(*flex_constraint)
        )

        if not busqueda_individual:
            integrantes = records.all()
            if not integrantes:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
                )
            return integrantes

        else:
            integrante = records.first()
            if not integrante:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
                )
            return integrante

    def buscar_movimientos_de_integrante(
        self, session: Session, id_equipo: int, id_integrante: int
    ) -> Tuple[int]:
        movimientos = session.exec(
            select(Member_Movement.movement_id)
            .select_from(Member_Movement)
            .join(Member, Member.global_id == Member_Movement.member_id)
            .where(
                Member.team_id == id_equipo,
                Member.id_within_team == id_integrante,
            )
        )
        if not movimientos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento not found"
            )
        return tuple([id for id in movimientos])

    def verificar_movimientos_validos_para_id(
        self, session: Session, pokemon_id: int, movimiento_ids: Tuple[int]
    ) -> Tuple[int]:

        ids_validos = session.exec(
            select(Movements_Method_Pokemon.movement_id)
            .select_from(Movements_Method_Pokemon)
            .distinct()
            .where(
                Movements_Method_Pokemon.pokemon_id == pokemon_id,
                Movements_Method_Pokemon.movement_id.in_(movimiento_ids),
            )
        ).all()

        if not ids_validos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Movimiento inválido"
            )
        for id in movimiento_ids:
            if id not in ids_validos:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"El movimiento {id} no es válido para el Pokémon {pokemon_id}",
                )
        return ids_validos

    def agregar_movimiento_a_integrante(
        self,
        session: Session,
        id_equipo: int,
        id_integrante: int,
        movimiento_input: MovimientoInput,
    ) -> mov_class.Movimiento:

        integrante = self.buscar_integrante(session, id_equipo, id_integrante)

        id_movimientos_integrante = self.buscar_movimientos_de_integrante(
            session, id_equipo, id_integrante
        )

        if len(id_movimientos_integrante) >= 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante ya tiene 4 movimientos",
            )
        if movimiento_input.id_movimiento in id_movimientos_integrante:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante ya tiene ese movimiento",
            )

        pokemon = self.buscar_pokemon(session, integrante.pokemon_id)

        ids = self.verificar_movimientos_validos_para_id(
            session, pokemon.id, tuple([movimiento_input.id_movimiento])
        )
        self.verificar_movimientos_validos_para_equipo(session, id_equipo, ids)
        mov_id = ids[0]
        session.add(Member_Movement(member_id=integrante.global_id, movement_id=mov_id))
        session.commit()
        return self.get_simple_movement(session, 0, 1, id=mov_id)

    def verificar_movimientos_validos_para_equipo(
        self, session: Session, id_equipo: int, ids_movimientos: Tuple[int]
    ):
        id_gen_equipo = session.exec(
            select(Team.generation_id).where(Team.id == id_equipo)
        ).first()
        for id in ids_movimientos:
            min_gen = session.exec(
                select(Movements_Generation.generation_id).where(
                    Movements_Generation.movement_id == id
                )
            ).first()
            if min_gen > id_gen_equipo:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El movimiento no es de la generación del equipo",
                )

    def editar_integrante_equipo(
        self,
        session: Session,
        id_equipo: int,
        id_integrante: int,
        integrante_actualizado: IntegranteUpdateInput,
    ) -> Integrante:

        member = self.buscar_integrante(session, id_equipo, id_integrante)

        if integrante_actualizado.apodo is not None:
            member.nickname = integrante_actualizado.apodo

        if integrante_actualizado.movimientos is not None:
            if len(integrante_actualizado.movimientos) > 4:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Un integrante no puede tener más de 4 movimientos",
                )

        if len(integrante_actualizado.movimientos) != len(
            set(integrante_actualizado.movimientos)
        ):
            # elemento repetido
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El integrante NO puede tener dos veces el mismo movimiento",
            )

        pokemon = self.build_simple_pokemon(session, 0, 1, member.pokemon_id)[0]

        ids_validos = []
        if not integrante_actualizado.movimientos == []:
            ids_validos = self.verificar_movimientos_validos_para_id(
                session, pokemon.id, integrante_actualizado.movimientos
            )

        session.exec(
            delete(Member_Movement).where(Member_Movement.member_id == member.global_id)
        )
        print("ids validos: ", ids_validos)
        for id_movimiento in ids_validos:
            session.add(
                Member_Movement(member_id=member.global_id, movement_id=id_movimiento)
            )

        session.commit()
        session.refresh(member)

        integrante_a_devolver = self.devolver_integrante(
            session, member.team_id, member.id_within_team
        )
        return integrante_a_devolver

    def eliminar_integrante_equipo(
        self, session: Session, id_equipo: int, id_integrante: int
    ) -> Integrante:
        member = self.buscar_integrante(session, id_equipo, id_integrante)
        integrante_borrado = self.devolver_integrante(
            session, id_equipo=id_equipo, id_integrante=id_integrante
        )
        session.exec(
            delete(Member_Movement).where(
                Member_Movement.member_id == member.global_id,
            )
        )
        session.delete(member)
        session.commit()

        return integrante_borrado

    def devolver_integrante(
        self, session: Session, id_equipo: int, id_integrante: int
    ) -> Integrante:
        member = self.buscar_integrante(session, id_equipo, id_integrante)
        pokemon = self.build_simple_pokemon(session, 0, 1, member.pokemon_id)
        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
            )
        pokemon = pokemon[0]
        ids_movimientos = self.buscar_movimientos_de_integrante(
            session, id_equipo, id_integrante
        )
        movimientos = []
        if ids_movimientos:
            movimientos = self.get_simple_movement(session, 0, 4, id=ids_movimientos)
        integrante = Integrante(
            id=member.id_within_team,
            apodo=member.nickname,
            pokemon=pokemon,
            movimientos=movimientos,
        )
        return integrante

    # ------------------------------------- Parte 3 ---------------------------------------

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
