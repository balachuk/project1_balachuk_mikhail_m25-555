"""Utility functions used across the game.

This module contains helper logic not tied strictly to "player actions":
- room description output
- puzzles and treasure opening
- pseudo-random events and traps

The game is procedural: all state lives in the mutable dict `game_state`.
"""

from __future__ import annotations

import math

from labyrinth_game.constants import (
    ALTERNATIVE_ANSWERS,
    EVENT_CHANCE_MODULO,
    EVENT_TRIGGER_VALUE,
    EVENT_TYPES,
    PUZZLE_REWARDS,
    ROOMS,
    SIN_SEED_MULTIPLIER,
    SIN_SPREAD_MULTIPLIER,
    TRAP_DAMAGE_MODULO,
    TRAP_DEATH_THRESHOLD,
)


def _normalize_text(text: str) -> str:
    """Normalize user-entered text for comparison.

    - lowercase
    - trim
    - collapse multiple spaces
    """
    cleaned = text.strip().lower()
    return " ".join(cleaned.split())


def _safe_input(prompt: str) -> str:
    """Read input safely (without raising KeyboardInterrupt/EOFError)."""
    try:
        return input(prompt)
    except (KeyboardInterrupt, EOFError):
        print("\nВыход из игры.")
        return "quit"


def describe_current_room(game_state: dict) -> None:
    """Print details of the current room."""
    rooms = game_state.get("rooms", ROOMS)
    room_name = game_state.get("current_room", "entrance")
    room = rooms.get(room_name)

    if room is None:
        print("Вы находитесь в неизвестном месте.")
        return

    print(f"== {room_name.upper()} ==")
    print(room.get("description", ""))

    items = room.get("items", [])
    if items:
        print("Заметные предметы:", ", ".join(items))

    exits = room.get("exits", {})
    if exits:
        print("Выходы:", ", ".join(exits.keys()))

    if room.get("puzzle") is not None:
        print("Кажется, здесь есть загадка (используйте команду solve).")


def show_help(commands: dict) -> None:
    """Print list of available commands."""
    print("\nДоступные команды:")
    for cmd, desc in commands.items():
        print(f"  {cmd:<16} - {desc}")


def pseudo_random(seed: int, modulo: int) -> int:
    """Return deterministic pseudo-random integer in range [0, modulo)."""
    if modulo <= 0:
        return 0

    x = math.sin(seed * SIN_SEED_MULTIPLIER) * SIN_SPREAD_MULTIPLIER
    frac = x - math.floor(x)
    return int(frac * modulo)


def trigger_trap(game_state: dict) -> None:
    """Trigger a trap: player loses an item, or may lose the game."""
    print("Ловушка активирована! Пол стал дрожать...")

    inventory = game_state.get("player_inventory", [])
    seed = int(game_state.get("steps_taken", 0))

    if inventory:
        lost_index = pseudo_random(seed, len(inventory))
        lost_item = inventory.pop(lost_index)
        print(f"Ловушка срабатывает! Вы теряете предмет: {lost_item}")
        return

    damage_roll = pseudo_random(seed, TRAP_DAMAGE_MODULO)
    if damage_roll < TRAP_DEATH_THRESHOLD:
        print("Вы получили смертельный урон. Игра окончена.")
        game_state["game_over"] = True
    else:
        print("Вы уцелели, но едва держитесь на ногах.")


def random_event(game_state: dict) -> None:
    """Run low-probability deterministic random events."""
    seed = int(game_state.get("steps_taken", 0))
    if pseudo_random(seed, EVENT_CHANCE_MODULO) != EVENT_TRIGGER_VALUE:
        return

    event_type = pseudo_random(seed + 1, EVENT_TYPES)

    rooms = game_state.get("rooms", ROOMS)
    room_name = game_state.get("current_room", "entrance")
    room = rooms.get(room_name, {})

    if event_type == 0:
        if "coin" not in room.get("items", []):
            room.setdefault("items", []).append("coin")
        print("Вы находите на полу монетку.")

    elif event_type == 1:
        print("Вы слышите шорох в темноте...")
        inventory = game_state.get("player_inventory", [])
        if "sword" in inventory:
            print("Вы крепче сжимаете меч, и существо отступает.")

    elif event_type == 2:
        inventory = game_state.get("player_inventory", [])
        if room_name == "trap_room" and "torch" not in inventory:
            print("Вы чувствуете опасность под ногами...")
            trigger_trap(game_state)


def _is_correct_answer(user_answer: str, expected: str) -> bool:
    normalized_user = _normalize_text(user_answer)
    normalized_expected = _normalize_text(expected)

    accepted = {normalized_expected}
    accepted.update(
        _normalize_text(x) for x in ALTERNATIVE_ANSWERS.get(normalized_expected, [])
    )
    return normalized_user in accepted


def solve_puzzle(game_state: dict) -> None:
    """Attempt to solve a puzzle in the current room."""
    rooms = game_state.get("rooms", ROOMS)
    room_name = game_state.get("current_room", "entrance")
    room = rooms.get(room_name, {})

    puzzle = room.get("puzzle")
    if puzzle is None:
        print("Загадок здесь нет.")
        return

    question, expected_answer = puzzle
    print(question)

    user_answer = _safe_input("Ваш ответ: ")
    if _normalize_text(user_answer) in {"quit", "exit"}:
        game_state["game_over"] = True
        return

    if _is_correct_answer(user_answer, expected_answer):
        print("Верно! Загадка решена.")
        room["puzzle"] = None

        reward = PUZZLE_REWARDS.get(room_name)
        if reward:
            inventory = game_state.get("player_inventory", [])
            if reward not in inventory:
                inventory.append(reward)
                print(f"Вы получаете награду: {reward}")
        return

    print("Неверно. Попробуйте снова.")
    if room_name == "trap_room":
        trigger_trap(game_state)


def attempt_open_treasure(game_state: dict) -> None:
    """Try to open the treasure chest in treasure_room."""
    rooms = game_state.get("rooms", ROOMS)
    room_name = game_state.get("current_room")
    room = rooms.get(room_name, {})

    if room_name != "treasure_room":
        print("Здесь нет сундука.")
        return

    if "treasure_chest" not in room.get("items", []):
        print("Сундук уже открыт.")
        return

    inventory = game_state.get("player_inventory", [])
    if "treasure_key" in inventory:
        print("Вы применяете ключ, и замок щёлкает. Сундук открыт!")
        room["items"].remove("treasure_chest")
        print("В сундуке сокровище! Вы победили!")
        game_state["game_over"] = True
        return

    answer = _safe_input("Сундук заперт. Ввести код? (да/нет) ")
    if _normalize_text(answer) not in {"да", "yes", "y"}:
        print("Вы отступаете от сундука.")
        return

    code = _safe_input("Введите код: ")
    puzzle = room.get("puzzle")
    expected_code = puzzle[1] if puzzle else ""

    if _is_correct_answer(code, expected_code):
        print("Код верный. Замок открывается!")
        room["items"].remove("treasure_chest")
        print("В сундуке сокровище! Вы победили!")
        game_state["game_over"] = True
    else:
        print("Код неверный.")
