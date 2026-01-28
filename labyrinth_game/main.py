#!/usr/bin/env python3
"""Entry point for the Labyrinth Treasure text adventure."""

from __future__ import annotations

from labyrinth_game.constants import COMMANDS, DIRECTIONS, ROOMS
from labyrinth_game.player_actions import (
    get_input,
    move_player,
    show_inventory,
    take_item,
    use_item,
)
from labyrinth_game.utils import (
    attempt_open_treasure,
    describe_current_room,
    show_help,
    solve_puzzle,
)


def _clone_rooms_template() -> dict:
    """Create an isolated copy of ROOMS (without importing copy)."""
    rooms_copy = {}
    for name, data in ROOMS.items():
        rooms_copy[name] = {
            "description": data.get("description", ""),
            "exits": dict(data.get("exits", {})),
            "items": list(data.get("items", [])),
            "puzzle": data.get("puzzle"),
        }
    return rooms_copy


def process_command(
    game_state: dict,
    command_line: str,
    commands: dict | None = None,
) -> None:
    """Parse one command line and apply the corresponding action."""
    if commands is None:
        commands = COMMANDS

    line = command_line.strip()
    if not line:
        return

    parts = line.split()
    cmd = parts[0].lower()
    arg = " ".join(parts[1:]).strip()

    if cmd in DIRECTIONS and not arg:
        move_player(game_state, cmd)
        return

    match cmd:
        case "look":
            describe_current_room(game_state)
        case "inventory":
            show_inventory(game_state)
        case "help":
            show_help(commands)
        case "go":
            if not arg:
                print("Куда идти?")
            else:
                move_player(game_state, arg)
        case "take":
            if not arg:
                print("Что взять?")
            else:
                take_item(game_state, arg)
        case "use":
            if not arg:
                print("Что использовать?")
            else:
                use_item(game_state, arg)
        case "solve":
            if game_state.get("current_room") == "treasure_room":
                attempt_open_treasure(game_state)
            else:
                solve_puzzle(game_state)
        case "quit" | "exit":
            print("Выход из игры.")
            game_state["game_over"] = True
        case _:
            print('Неизвестная команда. Введите "help", чтобы увидеть список команд.')


def main() -> None:
    """Start the game and run the main loop."""
    game_state = {
        "player_inventory": [],
        "current_room": "entrance",
        "game_over": False,
        "steps_taken": 0,
        "rooms": _clone_rooms_template(),
    }

    print("Добро пожаловать в Лабиринт сокровищ!")
    describe_current_room(game_state)

    while not game_state.get("game_over", False):
        command_line = get_input("> ")
        process_command(game_state, command_line)


if __name__ == "__main__":
    main()
