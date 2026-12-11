LOCAL_LANGUAGE_ID = "7"

ID = "id"
NAME = "name"
IMAGE = "image"
TYPE = "type"
TYPES = "types"
WEAKNESSES = "weaknesses"
GENERATION = "generation"
GENERATIONS = "generations"
HEIGHT = "height"
WEIGHT = "weight"
ABILITIES = "abilities"
STATS = "stats"
EVOLUTIONS = "evolutions"
PRE_EVOLUTIONS = "pre_evolutions"

EGG_POKEMON = "egg_pokemon"
EGG_MOVES = "egg_moves"
MACHINE_POKEMON = "machine_pokemon"
MACHINE_MOVES = "machine_moves"
LEVEL_POKEMON = "level_pokemon"
LEVEL_MOVES = "level_moves"

LEVEL_ID = 1
EGG_ID = 2
MACHINE_ID = 4

POWER = "power"
ACCURACY = "accuracy"
POWER_POINTS = "power_points"
CATEGORY = "category"
EFFECT = "effect"

ATTACK = "attack"
DEFENSE = "defense"
SPECIAL_ATTACK = "special_attack"
SPECIAL_DEFENSE = "special_defense"
HP = "hp"
SPEED = "speed"

NOT_AVAILABLE = "NOT AVAILABLE"

MOVE_METHOD_ID_TO_KEY = {
    LEVEL_ID: LEVEL_MOVES,
    EGG_ID: EGG_MOVES,
    MACHINE_ID: MACHINE_MOVES,
}

MOVE_METHOD_ID_TO_POKEMON_KEY = {
    LEVEL_ID: LEVEL_POKEMON,
    EGG_ID: EGG_POKEMON,
    MACHINE_ID: MACHINE_POKEMON,
}

STAT_ID_TO_KEY = {
    1: HP,
    2: ATTACK,
    3: DEFENSE,
    4: SPECIAL_ATTACK,
    5: SPECIAL_DEFENSE,
    6: SPEED,
}
