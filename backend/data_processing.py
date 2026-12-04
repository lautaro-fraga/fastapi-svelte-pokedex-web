import csv
from typing import Dict, Any, List, Tuple
import os
import sys
from constants import (
    LOCAL_LANGUAGE_ID,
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
)

GENERATION_NAMES = "generation_names.csv"
POKEMON_GENERATIONS = "pokemon_generations.csv"

POKEMON = "pokemon.csv"

POKEMON_TYPES = "pokemon_types.csv"
TYPE_NAMES = "type_names.csv"
TYPE_EFFICACY = "type_efficacy.csv"

POKEMON_STATS = "pokemon_stats.csv"
STAT_NAMES = "stat_names.csv"

POKEMON_ABILITIES = "pokemon_abilities.csv"
ABILITY_NAMES = "ability_names.csv"

POKEMON_EVOLUTIONS = "pokemon_evolutions.csv"

POKEMON_MOVES = "pokemon_moves.csv"
POKEMON_MOVE_METHODS = "pokemon_move_methods.csv"
MOVE_DAMAGE_CLASS_PROSE = "move_damage_class_prose.csv"
MOVE_EFFECT_PROSE = "move_effect_prose.csv"
MOVE_NAMES = "move_names.csv"
MOVES = "moves.csv"

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))


def create_dictionary_move_class_name() -> Dict[int, str]:
    """Crea y devuelve un diccionario de movimientos de la forma {ID_clase: nombre_clase}
    Ejemplo: {2: "físico"}"""
    movement_id_classname = {}
    path_class = os.path.join(SCRIPT_PATH, "data", MOVE_DAMAGE_CLASS_PROSE)
    # move_damage_class_id,local_language_id,name,description
    with open(path_class, encoding="utf-8") as csv_file:
        read_file = csv.reader(csv_file)
        for row in read_file:
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                class_id, class_name = int(row[0]), row[2]
                movement_id_classname[class_id] = class_name
    return movement_id_classname


def create_dictionary_move_class_effect() -> Dict[int, str]:
    """Crea y devuelve un diccionario para los movimientos de la forma {clave: valor},
    {movimiento_efecto_id: nombre_efecto}.
    Ejemplo: {39: "Causes a one-hit KO.}"""
    path_class_effect = os.path.join(SCRIPT_PATH, "data", MOVE_EFFECT_PROSE)
    # move_effect_id,local_language_id,short_effect,effect
    movement_effect = {}
    with open(path_class_effect, encoding="utf-8") as class_effect:
        read_class_effect = csv.reader(class_effect)
        for row in read_class_effect:
            if not row[0].isdigit():
                continue
            if row[1] == "9":  # No hay en español
                effect_id, efecto = int(row[0]), row[2]
                movement_effect[effect_id] = efecto
    return movement_effect


def create_dictionary_move_names() -> Dict[int, str]:
    """Crea y devuelve un diccionario para los movimientos de la forma {clave: valor},
    {movimiento_id: movimiento_nombre}.
    Ejemplo: {1: "Destructor"}"""
    path_move_names = os.path.join(SCRIPT_PATH, "data", MOVE_NAMES)
    # move_id,local_language_id,name
    movement_names = {}
    with open(path_move_names, encoding="utf-8") as move_names:
        read_move_names = csv.reader(move_names)
        for row in read_move_names:
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                move_id, nombre = int(row[0]), row[2]
                movement_names[move_id] = nombre
    return movement_names


def create_movement_dictionary(
    generations_dict: Dict,
    effect_dict: Dict[int, str],
    classname_dict: Dict[int, str],
    type_dict: Dict[int, str],
    name_dict: Dict[int, str],
) -> Dict[int, Dict[str, Any]]:
    """Argumentos: diccionario de generaciones, efectos, tipos (sirve tanto para
    movimientos como pokemons) y nombres_movimientos.
    Crea y devuelve un diccionario general de movimientos del estilo:
    id_mov (1): {
    "Nombre": "Destructor"
    "Generación": (1, "Generación 1")
    "Tipo": (1, "Normal")
    ...
    }
    """
    movement_dictionary = {}
    path_moves = os.path.join(SCRIPT_PATH, "data", MOVES)
    # id,identifier,generation_id,type_id,power,pp,accuracy,priority,target_id,damage_class_id,effect_id,effect_chance,contest_type_id,contest_effect_id,super_contest_effect_id
    with open(path_moves, encoding="utf-8") as csv_file:
        read_moves = csv.reader(csv_file)
        for row in read_moves:
            if not row[0].isdigit():
                continue
            (
                movement_id,
                generation_id,
                type_id,
                power,
                power_points,
                accurary,
                damage_class_id,
                effect_id,
            ) = (
                int(row[0]),
                int(row[2]),
                int(row[3]),
                int(row[4]) if row[4].isdigit() else 0,
                int(row[5]) if row[5].isdigit() else 0,
                int(row[6]) if row[6].isdigit() else 0,
                int(row[9]),
                int(row[10]),
            )
            if type_id in type_dict:
                tipo_id, tipo_nombre, *rest = type_dict[type_id].values()
                new_type = {"id": tipo_id, NAME: tipo_nombre}
            else:
                new_type = "NO DISPONIBLE"
            movement_dictionary[movement_id] = {}
            movement_dictionary[movement_id].update(
                {
                    "id": movement_id,
                    NAME: name_dict.get(movement_id, "NO DISPONIBLE"),
                    GEN: generations_dict.get(generation_id, "NO DISPONIBLE"),
                    TYPE: new_type,
                    # type_dict.get(type_id, "NO DISPONIBLE"),
                    CLASS: classname_dict.get(damage_class_id, "NO DISPONIBLE"),
                    EFFECT: effect_dict.get(effect_id, "NO DISPONIBLE"),
                    ACCURACY: accurary,
                    POWER_POINTS: power_points,
                    POWER: power,
                }
            )
    return movement_dictionary


def create_move_methods_dictionary() -> Dict[int, str]:
    """Crea y devuelve un diccionario que contiene los ID de los move_methods
    y sus respectivos nombres o clasificaciones
    {1: "nivel"}"""
    path_pok_move_methods = os.path.join(SCRIPT_PATH, "data", POKEMON_MOVE_METHODS)
    # pokemon_move_method_id,local_language_id,name,description
    move_methods_dictionary = {}
    with open(path_pok_move_methods, encoding="utf-8") as csv_file:
        read_pok_move_methods = csv.reader(csv_file)
        for row in read_pok_move_methods:
            if not row[0].isdigit():
                continue
            if row[1] != LOCAL_LANGUAGE_ID:
                continue
            move_method_id, name = int(row[0]), row[2]
            move_methods_dictionary[move_method_id] = name
    return move_methods_dictionary


def add_moves_to_pokedex(
    pokemon_by_id: Dict[int, Dict[str, Any]],
    move_by_id: Dict[int, Dict[str, Any]],
    move_by_methods: Dict[int, str],
) -> Dict[int, Dict[str, Any]]:
    """Recibe el diccionario 'pokedex' y lo devuelve con los movimientos para cada
    pokemon por ID en función del método de aprendizaje, huevo, máquina o nivel.
    Para ello crea un nuevo diccionario para cada posible método (e.g: movimientos_
    nivel) cuyas claves serán set de todos los IDs de los movimientos.
    """
    path_pok_moves = os.path.join(SCRIPT_PATH, "data", POKEMON_MOVES)
    # pokemon_id,version_group_id,move_id,pokemon_move_method_id,level,order

    move_method_to_key = {
        "Huevo": EGG_MOVES,
        "Nivel": LEVEL_MOVES,
        "Máquina": MACHINE_MOVES,
    }

    with open(path_pok_moves, encoding="utf-8") as csv_file:
        read_pok_moves = csv.reader(csv_file)
        for row in read_pok_moves:
            if not row[0].isdigit():
                continue
            pokemon_id, move_id, move_method_id = int(row[0]), int(row[2]), int(row[3])
            if (
                pokemon_id not in pokemon_by_id
                or move_id not in move_by_id
                or move_method_id not in move_by_methods
            ):
                continue

            pokedex_access = pokemon_by_id[pokemon_id]

            method = move_method_to_key.get(move_by_methods[move_method_id])
            if method is None:
                continue

            pokedex_access[method] = pokemon_by_id[pokemon_id].get(method, set())
            pokedex_access[method].add(move_id)

    return pokemon_by_id


def extract_add_evolutions(
    pokemon_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Recibe y devuelve el diccionario "pokedex" con las evoluciones de cada ID
    del pokedex dentro de un diccionario de "id", imagen y nombre del pokemon-evo
    lución."""
    path_pok_evolutions = os.path.join(SCRIPT_PATH, "data", POKEMON_EVOLUTIONS)
    # id,evolution_id /// 1 evolution per id
    with open(path_pok_evolutions, encoding="utf-8") as csv_file:
        read_pok_evolutions = csv.reader(csv_file)
        for row in read_pok_evolutions:
            if not row[0].isdigit():
                continue
            id = int(row[0])
            evol_id = int(row[1])
            pokemon_by_id[id][EVOLUTIONS] = pokemon_by_id[id].get(EVOLUTIONS, [])
            pokemon_by_id[id][EVOLUTIONS].append(
                {
                    "id": evol_id,
                    IMAGE: pokemon_by_id[evol_id][IMAGE],
                    NAME: pokemon_by_id[evol_id][NAME],
                }
            )
    return pokemon_by_id


def extract_add_abilties(
    pokemon_by_id: Dict[int, Dict[str, Any]] = None,
) -> List[Dict[int, Dict[str, Any]]]:
    """Recibe y devuelve el diccionario "pokedex" con las habilidades para cada ID de
    pokemon, junto con el diccionario de habilidades {id: id, nombre: nombre}
    Accede a dos archivos como constantes de donde se extrae el nombre de la habilidad
    en base a su ID y el propio ID del pokemon a quien le corresponse esa habilidad."""
    path_abilities_name = os.path.join(SCRIPT_PATH, "data", ABILITY_NAMES)
    # ability_id,local_language_id,name
    temp_dict = {}  # id: (id, name)
    with open(path_abilities_name, encoding="utf-8") as csv_file:
        read_abilities_name = csv.reader(csv_file)
        for row in read_abilities_name:
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                abil_id = int(row[0])
                abil_name = row[2]
                temp_dict[abil_id] = {"id": abil_id, NAME: abil_name}
    path_pok_abilities = os.path.join(SCRIPT_PATH, "data", POKEMON_ABILITIES)
    if pokemon_by_id is not None:
        # pokemon_id,ability_id,is_hidden,slot
        with open(path_pok_abilities, encoding="utf-8") as csv_file:
            read_pok_abilities = csv.reader(csv_file)
            for row in read_pok_abilities:
                if not row[0].isdigit():
                    continue
                pok_id = int(row[0])
                ability_id = int(row[1])
                if pok_id not in pokemon_by_id:
                    continue
                pokemon_by_id[pok_id][ABILITIES] = pokemon_by_id[pok_id].get(
                    ABILITIES, []
                )
                pokemon_by_id[pok_id][ABILITIES].append(temp_dict[ability_id])
    return pokemon_by_id, temp_dict


def extract_add_stats(
    pokemon_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Recibe y devuelve el diccionario "pokedex" con las estadísticas para cada ID de
    pokemon.
    Accede a dos archivos como constantes de donde se extrae el nombre de la estadística
    y su valor, para finalmente agregarlos al diccionario acorde al ID del pokemon

    Ejemplo clave-valor dentro del diccionario pokedex: id_pokemon: {
    "ataque": 10
    "defensa": 10...}"""

    path_stat_names = os.path.join(SCRIPT_PATH, "data", STAT_NAMES)
    # stat_id,local_language_id,name
    dict_idstat_name = {}  # {id_stat: "nombre"}
    with open(path_stat_names, encoding="utf-8") as csv_file:
        read_file = csv.reader(csv_file)
        for row in read_file:
            if row[1] == LOCAL_LANGUAGE_ID:  # first line omitted
                stat_id = int(row[0])
                stat_name = row[2]
                dict_idstat_name[stat_id] = stat_name

    path_pok_stats = os.path.join(SCRIPT_PATH, "data", POKEMON_STATS)
    # pokemon_id,stat_id,base_stat,effort
    with open(path_pok_stats, encoding="utf-8") as csv_file:
        read_pokstats = csv.reader(csv_file)
        for row in read_pokstats:
            if not row[0].isdigit():
                continue
            pokemon_id = int(row[0])
            id_stat = int(row[1])
            base_stat = int(row[2])
            if pokemon_id not in pokemon_by_id:
                continue
            pokemon_by_id[pokemon_id][STATS] = pokemon_by_id[pokemon_id].get(STATS, {})
            pokemon_by_id[pokemon_id][STATS][dict_idstat_name[id_stat]] = base_stat
    return pokemon_by_id


def create_generation_dictionary() -> Dict[int, Dict[str, Any]]:
    """No recibe ningún argumento. Crea y devuelve un diccionario para los nombres de las
    generaciones: {clave: valor}, {id_generación: {id: id_generación, nombre: nombre_generación}}.
    Ejemplo: {1: ("id": 1, "nombre": "Generación I")}
    """
    path_generation_names = os.path.join(SCRIPT_PATH, "data", GENERATION_NAMES)
    # generation_id,local_language_id,name

    dict_generaciones = {}  # {id_generación: (id, nombre)}
    with open(path_generation_names, encoding="utf-8") as csv_file:
        read_file = csv.reader(csv_file)
        for row in read_file:
            if row[1] == LOCAL_LANGUAGE_ID:
                generation_id = int(row[0])
                generation_name = row[2]
                dict_generaciones[generation_id] = {
                    "id": generation_id,
                    NAME: generation_name,
                }
    return dict_generaciones


def add_generations_to_pokedex(
    pokemon_by_id: Dict[int, Dict[str, Any]],
    dict_generaciones: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Recibe dos argumentos: diccionario "pokedex" y el diccionario de las generaciones.
    Modifica y devuelve el "pokedex", agregando la clave "Generación" y su valor, un
    diccionario del estilo {id: id_generación, nombre: nombre_generación}
    para cada pokemon en el "pokedex"

    Ejemplo: {1: {
    "nombre": "bulbasaur"
    ...
    "generación": {"id": 1, "nombre": "Generación I")...}
    }
    }"""
    path_pok_generations = os.path.join(SCRIPT_PATH, "data", POKEMON_GENERATIONS)
    # pokemon_id,generation_id
    with open(path_pok_generations, encoding="utf-8") as csv_file:
        read_file1 = csv.reader(csv_file)
        for row in read_file1:
            if not row[0].isdigit():
                continue
            generation_id1 = int(row[1])
            pokemon_id = int(row[0])
            if (
                pokemon_id not in pokemon_by_id
                or generation_id1 not in dict_generaciones
            ):
                continue
            pokemon_by_id[pokemon_id][GEN] = pokemon_by_id[pokemon_id].get(GEN, [])
            pokemon_by_id[pokemon_id][GEN].append(dict_generaciones[generation_id1])
    return pokemon_by_id


def extract_basic_pokemon_info() -> Dict[int, Dict[str, Any]]:
    """Crea y devuelve un diccionario con los datos más básicos de los pokemons. La clave
    es el ID, mientras que los valores: nombre, imagen, altura, y peso."""
    file_path = os.path.join(SCRIPT_PATH, "data", POKEMON)
    # id,identifier,species_id,height,weight,base_experience,order,is_default
    pokemon_by_id = {}
    with open(file_path, encoding="utf-8") as csv_file:
        read_file = csv.reader(csv_file)
        for row in read_file:
            if not row[0].isdigit():
                continue
            id = int(row[0])
            name = row[1]
            height = float(row[3]) / 10
            weight = float(row[4]) / 10
            image = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{id}.png"
            pokemon_by_id[id] = {
                "id": id,
                NAME: name,
                IMAGE: image,
                HEIGHT: height,
                WEIGHT: weight,
            }
    return pokemon_by_id


def create_pokemon_type_dictionary() -> Dict[int, Dict[str, Any]]:
    """Crea y devuelve un diccionario cuya clave es el número de tipo, y su valor, una
    tupla del Número y su Nombre. Ejemplo: {1: [1, "normal"]}"""
    name_path = os.path.join(SCRIPT_PATH, "data", TYPE_NAMES)
    # type_id,local_language_id,name
    name_type = {}  # type_id: (type_id, name) /// después garbage collctor
    with open(name_path, encoding="utf-8") as csv_file:
        read_file = csv.reader(csv_file)
        for row in read_file:
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                type_id = int(row[0])
                type_name = row[2]
                name_type[type_id] = {"id": type_id, NAME: type_name}
    return name_type


def extract_type_weakness(
    name_type: Dict[int, Dict[str, Any]],
) -> Dict[int, List[Tuple[str, str, Tuple[int, str]]]]:
    """Recibe el diccionario tipo_id: [id, nombre], le agrega tuplas de las debilidades
    de ese tipo de pokemon, de la forma (id, nombre) y
    devuelve ese mismo diccionario modificado"""
    path_type_efficacy = os.path.join(SCRIPT_PATH, "data", TYPE_EFFICACY)
    # damage_type_id,target_type_id,damage_factor
    with open(path_type_efficacy, encoding="utf-8") as type_eff:
        weaknesses_type_name = {}  # type_id: [(weakness_id, name), (w_id, name)...]
        read_type_eff = csv.reader(type_eff)
        for row in read_type_eff:
            if not row[0].isdigit():
                continue
            dam_type_id = int(row[0])
            tar_type_id = int(row[1])
            dam_factor = int(row[2])
            if dam_factor == 200:  # 200% percent more damage from dam_ty to tar_ty
                weaknesses_type_name[tar_type_id] = weaknesses_type_name.get(
                    tar_type_id, []
                )
                weaknesses_type_name[tar_type_id].append(
                    {"id": dam_type_id, NAME: name_type[dam_type_id][NAME]}
                )

    for type in name_type:  # type_id: {"id": type_id, NAME: type_name}
        if type in weaknesses_type_name:
            name_type[type][WEAKNESS] = weaknesses_type_name[type]
    return name_type


def add_pokemon_type_to_pokedex(
    pokemon_by_id: Dict[int, Dict[str, Any]], name_type: Dict[int, List[str]]
) -> Tuple[Dict[int, Dict[str, Any]], Dict[int, List[int]]]:
    """Recibe el diccionario pokedex general al que le agrega a cada ID de pokemon, su
    tipo y debilidad. Devuelve ésta última versión del diccionario"""
    type_path = os.path.join(SCRIPT_PATH, "data", POKEMON_TYPES)
    # pokemon_id,type_id,slot
    with open(type_path, encoding="utf-8") as csv_file:
        read_file1 = csv.reader(csv_file)
        for row in read_file1:
            if not row[0].isdigit():
                continue
            id_OF_type = int(row[1])
            pokemon_id = int(row[0])
            if pokemon_id not in pokemon_by_id:
                continue
            pokemon_by_id[pokemon_id][TYPE] = pokemon_by_id[pokemon_id].get(TYPE, [])
            pokemon_by_id[pokemon_id][TYPE].append(name_type[id_OF_type])
    return pokemon_by_id


def construct_database() -> Tuple[Dict[int, Dict[str, Any]], Dict[int, Dict[str, Any]]]:
    """Esta función utilizará todas las anteriores, sin recibir ningún argumento, y
    devolverá el pokedex finalizado (los movimientos sin sus detalles),
    el diccionario de los movimientos"""
    try:
        pokedex = extract_basic_pokemon_info()
        type_dict = create_pokemon_type_dictionary()
        generation_dictionary = create_generation_dictionary()
        type_weakness_dict = extract_type_weakness(type_dict)
        move_methods = create_move_methods_dictionary()

        pokedex = add_pokemon_type_to_pokedex(pokedex, type_weakness_dict)
        pokedex = add_generations_to_pokedex(pokedex, generation_dictionary)
        pokedex = extract_add_stats(pokedex)
        pokedex, ability_dictionary = extract_add_abilties(pokedex)
        pokedex = extract_add_evolutions(pokedex)

        move_effect_dict = create_dictionary_move_class_effect()
        move_classname_dict = create_dictionary_move_class_name()
        move_names_dict = create_dictionary_move_names()
        move_dict = create_movement_dictionary(
            generation_dictionary,
            move_effect_dict,
            move_classname_dict,
            type_weakness_dict,
            move_names_dict,
        )
        pokedex = add_moves_to_pokedex(pokedex, move_dict, move_methods)

        return pokedex, move_dict
    except FileNotFoundError:
        import traceback

        print("Archivo no fue hallado. Revisar TRACEBACK\n\n", traceback.format_exc())
    except KeyError:
        import traceback

        print("ERROR DE KEYS. Revisar TRACEBACK\n\n", traceback.format_exc())
    except Exception:
        import traceback

        print(traceback.format_exc())
    sys.exit()
