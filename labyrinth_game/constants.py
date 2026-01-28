"""Project constants (rooms map, commands, and gameplay tuning values).

The project is intentionally procedural (no classes). The game world is described
by dictionaries and lists.

Note: ROOMS is a *template*. To avoid cross-test contamination, main.py creates
an isolated per-run copy and stores it under game_state["rooms"].
"""

# --- Rooms template -----------------------------------------------------

ROOMS = {
    "entrance": {
        "description": (
            "Вы в темном входе лабиринта. Стены покрыты мхом. "
            "На полу лежит старый факел."
        ),
        "exits": {"north": "hall", "east": "trap_room"},
        "items": ["torch"],
        "puzzle": None,
    },
    "hall": {
        "description": (
            "Большой зал с эхом. По центру стоит пьедестал с запечатанным сундуком."
        ),
        "exits": {"south": "entrance", "west": "library", "north": "treasure_room"},
        "items": [],
        "puzzle": (
            'На пьедестале надпись: "Назовите число, которое идет после девяти". '
            "Введите ответ цифрой или словом.",
            "10",
        ),
    },
    "trap_room": {
        "description": (
            "Комната с хитрой плиточной поломкой. На стене видна надпись: "
            '"Осторожно — ловушка".'
        ),
        "exits": {"west": "entrance"},
        "items": ["rusty_key"],
        "puzzle": (
            "Система плит активна. Чтобы пройти, назовите слово "
            '"шаг" три раза подряд (введите "шаг шаг шаг")',
            "шаг шаг шаг",
        ),
    },
    "library": {
        "description": (
            "Пыльная библиотека. На полках старые свитки. Где-то здесь может "
            "быть ключ от сокровищницы."
        ),
        "exits": {"east": "hall", "north": "armory"},
        "items": ["ancient_book"],
        "puzzle": (
            "В одном свитке загадка: "
            '"Что растет, когда его съедают?" (ответ одно слово)',
            "резонанс",
        ),
    },
    "armory": {
        "description": (
            "Старая оружейная комната. На стене висит меч, рядом — небольшая "
            "бронзовая шкатулка."
        ),
        "exits": {"south": "library"},
        "items": ["sword", "bronze_box"],
        "puzzle": None,
    },
    "treasure_room": {
        "description": (
    "Комната, на столе большой сундук. "
    "Дверь заперта — нужен особый ключ."
),
        "exits": {"south": "hall"},
        "items": ["treasure_chest"],
        "puzzle": (
            "Дверь защищена кодом. Введите код (подсказка: это число пятикратного "
            "шага, 2*5= ? )",
            "10",
        ),
    },
}

# --- Commands shown to the player --------------------------------------

COMMANDS = {
    "go <direction>": "перейти в направлении (north/south/east/west)",
    "north/south/east/west": "движение без слова go",
    "look": "осмотреть текущую комнату",
    "take <item>": "поднять предмет",
    "use <item>": "использовать предмет из инвентаря",
    "inventory": "показать инвентарь",
    "solve": "попытаться решить загадку (или открыть сундук)",
    "help": "показать это сообщение",
    "quit": "выйти из игры",
}

DIRECTIONS = ("north", "south", "east", "west")

# --- Pseudo random generator constants ---------------------------------

SIN_SEED_MULTIPLIER = 12.9898
SIN_SPREAD_MULTIPLIER = 43758.5453

# --- Random events / traps tuning --------------------------------------

EVENT_CHANCE_MODULO = 10
EVENT_TRIGGER_VALUE = 0
EVENT_TYPES = 3

TRAP_DAMAGE_MODULO = 10
TRAP_DEATH_THRESHOLD = 3

# --- Puzzles ------------------------------------------------------------

ALTERNATIVE_ANSWERS = {
    "10": ["десять"],
}

PUZZLE_REWARDS = {
    "hall": "treasure_key",
    "trap_room": "coin",
    "library": None,
}
