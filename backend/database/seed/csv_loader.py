import csv
import sys
from typing import Any, Dict, List, Optional, Tuple

from constants import (
    ABILITIES,
    ACCURACY,
    CATEGORY,
    EFFECT,
    EVOLUTIONS,
    GENERATION,
    GENERATIONS,
    HEIGHT,
    ID,
    IMAGE,
    LOCAL_LANGUAGE_ID,
    MOVE_METHOD_ID_TO_KEY,
    NAME,
    NOT_AVAILABLE,
    POWER,
    POWER_POINTS,
    STAT_ID_TO_KEY,
    STATS,
    TYPE,
    TYPES,
    WEAKNESSES,
    WEIGHT,
)
from core.config import BACKEND_DIR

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

DATA_DIR = BACKEND_DIR / "data"


def create_dictionary_move_class_name() -> Dict[int, str]:
    """Build a mapping of {damage_class_id: localized_class_name}."""
    move_class_names: Dict[int, str] = {}
    path_class = DATA_DIR / MOVE_DAMAGE_CLASS_PROSE
    with open(path_class, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                class_id, class_name = int(row[0]), row[2]
                move_class_names[class_id] = class_name
    return move_class_names


def create_dictionary_move_class_effect() -> Dict[int, str]:
    """Build a mapping of {move_effect_id: short_effect_text}."""
    path_class_effect = DATA_DIR / MOVE_EFFECT_PROSE
    move_effects: Dict[int, str] = {}
    with open(path_class_effect, encoding="utf-8") as class_effect:
        for row in csv.reader(class_effect):
            if not row[0].isdigit():
                continue
            if row[1] == "9":  # English prose (not available in Spanish)
                effect_id, effect_text = int(row[0]), row[2]
                move_effects[effect_id] = effect_text
    return move_effects


def create_dictionary_move_names() -> Dict[int, str]:
    """Build a mapping of {move_id: localized_move_name}."""
    path_move_names = DATA_DIR / MOVE_NAMES
    move_names: Dict[int, str] = {}
    with open(path_move_names, encoding="utf-8") as move_names_file:
        for row in csv.reader(move_names_file):
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                move_id, move_name = int(row[0]), row[2]
                move_names[move_id] = move_name
    return move_names


def create_move_dictionary(
    generations_dict: Dict[int, Dict[str, Any]],
    effect_dict: Dict[int, str],
    classname_dict: Dict[int, str],
    type_dict: Dict[int, Dict[str, Any]],
    name_dict: Dict[int, str],
) -> Dict[int, Dict[str, Any]]:
    """Build the full dictionary of moves indexed by move ID."""
    move_dictionary: Dict[int, Dict[str, Any]] = {}
    path_moves = DATA_DIR / MOVES
    with open(path_moves, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            (
                move_id,
                generation_id,
                type_id,
                power,
                power_points,
                accuracy,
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
                resolved_type_id, resolved_type_name, *_ = type_dict[type_id].values()
                move_type: Any = {ID: resolved_type_id, NAME: resolved_type_name}
            else:
                move_type = NOT_AVAILABLE
            move_dictionary[move_id] = {
                ID: move_id,
                NAME: name_dict.get(move_id, NOT_AVAILABLE),
                GENERATION: generations_dict.get(generation_id, NOT_AVAILABLE),
                TYPE: move_type,
                CATEGORY: classname_dict.get(damage_class_id, NOT_AVAILABLE),
                EFFECT: effect_dict.get(effect_id, NOT_AVAILABLE),
                ACCURACY: accuracy,
                POWER_POINTS: power_points,
                POWER: power,
            }
    return move_dictionary


def create_move_methods_dictionary() -> Dict[int, str]:
    """Build a mapping of {move_method_id: localized_method_name}."""
    path_move_methods = DATA_DIR / POKEMON_MOVE_METHODS
    move_methods: Dict[int, str] = {}
    with open(path_move_methods, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            if row[1] != LOCAL_LANGUAGE_ID:
                continue
            move_method_id, method_name = int(row[0]), row[2]
            move_methods[move_method_id] = method_name
    return move_methods


def add_moves_to_pokedex(
    pokemon_by_id: Dict[int, Dict[str, Any]],
    move_by_id: Dict[int, Dict[str, Any]],
    move_methods: Dict[int, str],
) -> Dict[int, Dict[str, Any]]:
    """Attach move ID sets grouped by learn method (level, egg, machine) to each Pokemon."""
    path_pokemon_moves = DATA_DIR / POKEMON_MOVES
    with open(path_pokemon_moves, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            pokemon_id, move_id, move_method_id = int(row[0]), int(row[2]), int(row[3])
            if (
                pokemon_id not in pokemon_by_id
                or move_id not in move_by_id
                or move_method_id not in move_methods
            ):
                continue

            method_key = MOVE_METHOD_ID_TO_KEY.get(move_method_id)
            if method_key is None:
                continue

            entry = pokemon_by_id[pokemon_id]
            entry.setdefault(method_key, set()).add(move_id)

    return pokemon_by_id


def extract_add_evolutions(
    pokemon_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Attach direct evolution summaries to each Pokemon."""
    path_evolutions = DATA_DIR / POKEMON_EVOLUTIONS
    with open(path_evolutions, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            pokemon_id = int(row[0])
            evol_id = int(row[1])
            pokemon_by_id[pokemon_id].setdefault(EVOLUTIONS, []).append(
                {
                    ID: evol_id,
                    IMAGE: pokemon_by_id[evol_id][IMAGE],
                    NAME: pokemon_by_id[evol_id][NAME],
                }
            )
    return pokemon_by_id


def extract_add_abilities(
    pokemon_by_id: Optional[Dict[int, Dict[str, Any]]] = None,
) -> Tuple[Optional[Dict[int, Dict[str, Any]]], Dict[int, Dict[str, Any]]]:
    """Load abilities and optionally attach them to each Pokemon in pokemon_by_id."""
    path_ability_names = DATA_DIR / ABILITY_NAMES
    abilities_by_id: Dict[int, Dict[str, Any]] = {}
    with open(path_ability_names, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                ability_id = int(row[0])
                ability_name = row[2]
                abilities_by_id[ability_id] = {ID: ability_id, NAME: ability_name}

    path_pokemon_abilities = DATA_DIR / POKEMON_ABILITIES
    if pokemon_by_id is not None:
        with open(path_pokemon_abilities, encoding="utf-8") as csv_file:
            for row in csv.reader(csv_file):
                if not row[0].isdigit():
                    continue
                pokemon_id = int(row[0])
                ability_id = int(row[1])
                if pokemon_id not in pokemon_by_id:
                    continue
                pokemon_by_id[pokemon_id].setdefault(ABILITIES, []).append(
                    abilities_by_id[ability_id]
                )
    return pokemon_by_id, abilities_by_id


def extract_add_stats(
    pokemon_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Attach base stats keyed by English stat names to each Pokemon."""
    path_pokemon_stats = DATA_DIR / POKEMON_STATS
    with open(path_pokemon_stats, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            pokemon_id = int(row[0])
            stat_id = int(row[1])
            base_stat = int(row[2])
            if pokemon_id not in pokemon_by_id or stat_id not in STAT_ID_TO_KEY:
                continue
            pokemon_by_id[pokemon_id].setdefault(STATS, {})[
                STAT_ID_TO_KEY[stat_id]
            ] = base_stat
    return pokemon_by_id


def create_generation_dictionary() -> Dict[int, Dict[str, Any]]:
    """Build a mapping of {generation_id: {id, name}}."""
    path_generation_names = DATA_DIR / GENERATION_NAMES
    generations_by_id: Dict[int, Dict[str, Any]] = {}
    with open(path_generation_names, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if row[1] == LOCAL_LANGUAGE_ID:
                generation_id = int(row[0])
                generation_name = row[2]
                generations_by_id[generation_id] = {
                    ID: generation_id,
                    NAME: generation_name,
                }
    return generations_by_id


def add_generations_to_pokedex(
    pokemon_by_id: Dict[int, Dict[str, Any]],
    generations_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Attach generation entries to each Pokemon."""
    path_pokemon_generations = DATA_DIR / POKEMON_GENERATIONS
    with open(path_pokemon_generations, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            pokemon_id = int(row[0])
            generation_id = int(row[1])
            if (
                pokemon_id not in pokemon_by_id
                or generation_id not in generations_by_id
            ):
                continue
            pokemon_by_id[pokemon_id].setdefault(GENERATIONS, []).append(
                generations_by_id[generation_id]
            )
    return pokemon_by_id


def extract_basic_pokemon_info() -> Dict[int, Dict[str, Any]]:
    """Load basic Pokemon attributes (id, name, image, height, weight)."""
    file_path = DATA_DIR / POKEMON
    pokemon_by_id: Dict[int, Dict[str, Any]] = {}
    with open(file_path, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            pokemon_id = int(row[0])
            name = row[1]
            height = float(row[3]) / 10
            weight = float(row[4]) / 10
            image = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
            pokemon_by_id[pokemon_id] = {
                ID: pokemon_id,
                NAME: name,
                IMAGE: image,
                HEIGHT: height,
                WEIGHT: weight,
            }
    return pokemon_by_id


def create_pokemon_type_dictionary() -> Dict[int, Dict[str, Any]]:
    """Build a mapping of {type_id: {id, name}}."""
    name_path = DATA_DIR / TYPE_NAMES
    types_by_id: Dict[int, Dict[str, Any]] = {}
    with open(name_path, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            if row[1] == LOCAL_LANGUAGE_ID:
                type_id = int(row[0])
                type_name = row[2]
                types_by_id[type_id] = {ID: type_id, NAME: type_name}
    return types_by_id


def extract_type_weakness(
    types_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Attach 2x damage weaknesses to each type entry."""
    path_type_efficacy = DATA_DIR / TYPE_EFFICACY
    weaknesses_by_type: Dict[int, List[Dict[str, Any]]] = {}
    with open(path_type_efficacy, encoding="utf-8") as type_eff:
        for row in csv.reader(type_eff):
            if not row[0].isdigit():
                continue
            damage_type_id = int(row[0])
            target_type_id = int(row[1])
            damage_factor = int(row[2])
            if damage_factor == 200:
                weaknesses_by_type.setdefault(target_type_id, []).append(
                    {ID: damage_type_id, NAME: types_by_id[damage_type_id][NAME]}
                )

    for type_id in types_by_id:
        if type_id in weaknesses_by_type:
            types_by_id[type_id][WEAKNESSES] = weaknesses_by_type[type_id]
    return types_by_id


def add_pokemon_type_to_pokedex(
    pokemon_by_id: Dict[int, Dict[str, Any]],
    types_by_id: Dict[int, Dict[str, Any]],
) -> Dict[int, Dict[str, Any]]:
    """Attach types and weaknesses to each Pokemon."""
    type_path = DATA_DIR / POKEMON_TYPES
    with open(type_path, encoding="utf-8") as csv_file:
        for row in csv.reader(csv_file):
            if not row[0].isdigit():
                continue
            pokemon_id = int(row[0])
            type_id = int(row[1])
            if pokemon_id not in pokemon_by_id:
                continue
            pokemon_by_id[pokemon_id].setdefault(TYPES, []).append(types_by_id[type_id])
    return pokemon_by_id


def construct_database() -> Tuple[Dict[int, Dict[str, Any]], Dict[int, Dict[str, Any]]]:
    """Load and assemble the full Pokemon and move dictionaries from CSV files."""
    try:
        pokedex = extract_basic_pokemon_info()
        type_dict = create_pokemon_type_dictionary()
        generation_dict = create_generation_dictionary()
        type_weakness_dict = extract_type_weakness(type_dict)
        move_methods = create_move_methods_dictionary()

        pokedex = add_pokemon_type_to_pokedex(pokedex, type_weakness_dict)
        pokedex = add_generations_to_pokedex(pokedex, generation_dict)
        pokedex = extract_add_stats(pokedex)
        pokedex, _ = extract_add_abilities(pokedex)
        pokedex = extract_add_evolutions(pokedex)

        move_effect_dict = create_dictionary_move_class_effect()
        move_classname_dict = create_dictionary_move_class_name()
        move_names_dict = create_dictionary_move_names()
        move_dict = create_move_dictionary(
            generation_dict,
            move_effect_dict,
            move_classname_dict,
            type_weakness_dict,
            move_names_dict,
        )
        pokedex = add_moves_to_pokedex(pokedex, move_dict, move_methods)

        return pokedex, move_dict
    except FileNotFoundError:
        import traceback

        print("CSV file not found. Traceback:\n\n", traceback.format_exc())
    except KeyError:
        import traceback

        print("Key error while parsing CSV data. Traceback:\n\n", traceback.format_exc())
    except Exception:
        import traceback

        print(traceback.format_exc())
    sys.exit()
