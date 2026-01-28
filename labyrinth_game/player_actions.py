"""Functions that directly change player's state: movement, inventory, items."""

from __future__ import annotations

from labyrinth_game.constants import DIRECTIONS, ROOMS
from labyrinth_game.utils import describe_current_room, random_event


def _normalize_item_name(item_name: str) -> str:
    """Normalize item name from user input to internal id (snake_case)."""
    return "_".join(item_name.strip().lower().split())


def get_input(prompt: str = "> ") -> str:
    """Safely read user input for the main game loop."""
    try:
        return input(prompt)
    except (KeyboardInterrupt, EOFError):
        print("\nВыход из игры.")
        return "quit"


def show_inventory(game_state: dict) -> None:
    """Print player inventory."""
    inventory = game_state.get("player_inventory", [])
    if not inventory:
        print("Инвентарь пуст.")
        return
    print("Инвентарь:", ", ".join(inventory))


def move_player(game_state: dict, direction: str) -> None:
    """Move player to another room if possible."""
    direction = direction.strip().lower()
    if direction not in DIRECTIONS:
        print("Нельзя пойти в этом направлении.")
        return

    rooms = game_state.get("rooms", ROOMS)
    current_room = game_state.get("current_room", "entrance")
    room = rooms.get(current_room, {})
    exits = room.get("exits", {})

    if direction not in exits:
        print("Нельзя пойти в этом направлении.")
        return

    next_room = exits[direction]

    if next_room == "treasure_room":
        inventory = game_state.get("player_inventory", [])
        if "rusty_key" in inventory:
            print(
    "Вы используете найденный ключ, чтобы открыть путь в комнату сокровищ."
)
        else:
            print("Дверь заперта. Нужен ключ, чтобы пройти дальше.")
            return

    game_state["current_room"] = next_room
    game_state["steps_taken"] = int(game_state.get("steps_taken", 0)) + 1

    describe_current_room(game_state)
    random_event(game_state)


def take_item(game_state: dict, item_name: str) -> None:
    """Pick up an item from the current room."""
    item_id = _normalize_item_name(item_name)

    if item_id == "treasure_chest":
        print("Вы не можете поднять сундук, он слишком тяжелый.")
        return

    rooms = game_state.get("rooms", ROOMS)
    room_name = game_state.get("current_room", "entrance")
    room = rooms.get(room_name, {})
    items = room.get("items", [])

    if item_id not in items:
        print("Такого предмета здесь нет.")
        return

    inventory = game_state.get("player_inventory", [])
    inventory.append(item_id)
    items.remove(item_id)
    print(f"Вы подняли: {item_id}")


def use_item(game_state: dict, item_name: str) -> None:
    """Use an item from inventory (has unique effects for some items)."""
    item_id = _normalize_item_name(item_name)
    inventory = game_state.get("player_inventory", [])

    if item_id not in inventory:
        print("У вас нет такого предмета.")
        return

    if item_id == "torch":
        print("Факел освещает путь. Стало светлее.")
        return

    if item_id == "sword":
        print("Вы чувствуете уверенность, держа меч.")
        return

    if item_id == "bronze_box":
        if "rusty_key" not in inventory:
            print("Вы открываете бронзовую шкатулку и находите внутри rusty_key!")
            inventory.append("rusty_key")
        return

    print("Вы не знаете, как использовать этот предмет.")
