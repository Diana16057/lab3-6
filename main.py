import random

import storage
import mansion
from mansion import (ALL_CLUES, clues, visited_rooms, add_clue, count_clues,
                     describe, visit_room, try_move, look_room, take_item,
                     use_item, get_ending, format_clues, suspicious_rooms,show_help,ROOM_NAMES_RU)


COMMAND_MAP = {
    "иди": "go", "осмотри": "look", "возьми": "take", "используй": "use",
    "улики": "clues", "инвентарь": "inventory", "подозрительные": "suspicious",
    "сохранить": "save", "загрузить": "load", "помощь": "help", "выход": "exit"
}

ROOM_MAP = {
    "холл": "hall", "библиотека": "library", "кабинет": "study",
    "спальня": "bedroom", "подвал": "basement", "чердак": "attic", "выход": "exit"
}

current_room = "hall"
visit_room(current_room)  # стартовая комната сразу считается посещённой

print("Квест-детектив: Таинственный особняк")
print("Команды: иди [комната], осмотри, возьми [предмет], используй [предмет], улики, инвентарь, подозрительные, сохранить, загрузить, помощь, выход")
print(describe(current_room))

while True:
    try:
        command_input = input("> ").strip().lower()
    except EOFError:
        break
    if not command_input:
        continue

    parts = command_input.split()
    raw_command = parts[0]
    raw_arg = parts[1] if len(parts) > 1 else ""
    command = COMMAND_MAP.get(raw_command, raw_command)
    target_room = ROOM_MAP.get(raw_arg, raw_arg) if command == "go" else None

    # Случайные события (не при save/load — ошибка загрузки не должна тонуть в атмосфере)
    if command not in ["clues", "inventory", "help", "save", "load"] and random.random() < 0.3:
        print(random.choice([
            "Скрипнула половица где-то вдалеке.",
            "Хлопнула дверь на втором этаже.",
            "В темноте мелькнула тень.",
            "Тишину нарушает тихий шёпот."
        ]))

    if command == "help":
        show_help()

    elif command == "go":
        if not raw_arg:
            print("Используйте: иди [название комнаты]. Например: иди библиотека")
            continue
        new_room, message = try_move(current_room, target_room, ROOM_NAMES_RU)
        if new_room is not None:
            current_room = new_room
            visit_room(current_room)
        print(message)

    elif command == "look":
        look_room(current_room)

    elif command == "take":
        if not raw_arg:
            print("Используйте: возьми [предмет]. Например: возьми ключ")
            continue
        take_item(current_room, raw_arg)

    elif command == "use":
        if not raw_arg:
            print("Используйте: используй [предмет]")
            continue
        use_item(raw_arg)

    elif command == "clues":
        collected = mansion.collected_clues(clues)
        if collected:
            for line in format_clues(collected):
                print(line)
            print(f"Собрано улик: {count_clues(collected)} из {len(ALL_CLUES)}.")
        else:
            print("Улик пока нет. Осмотрите комнаты (осмотри).")


    elif command == "inventory":
        inv = mansion.get_inventory()
        print("В инвентаре: " + ", ".join(inv) if inv else "Инвентарь пуст.")

    elif command == "suspicious":
        rooms = suspicious_rooms(clues, visited_rooms)
        print("Подозрительные комнаты:", ", ".join(rooms) if rooms else "нет")

    elif command == "save":
        path = raw_arg or storage.SAVE_FILE
        storage.save_state({
            "current_room": current_room,
            "collected_clues": list(clues),
            "inventory": mansion.get_inventory(),
            "visited_rooms": sorted(visited_rooms),  # set в JSON не пишется
        }, path)
        print(f"Сохранено в «{path}».")

    elif command == "load":
        path = raw_arg or storage.SAVE_FILE
        try:
            data = storage.load_state(path)
        except ValueError as e:
            print("Ошибка загрузки:", e)  # битый файл не роняет игру
            continue
        mansion.set_state_data(data["collected_clues"], data["inventory"], data["visited_rooms"])
        current_room = data["current_room"]
        print(f"Загружено из «{path}». {describe(current_room)}")

    elif command == "exit":
        if current_room != "exit":
            print("Сначала дойдите до входной двери (команда: иди выход).")
        elif not mansion.has_key:
            print("Дверь заперта. Нужен ключ!")
        else:
            print(get_ending(count_clues(clues)))
            break

    else:
        print("Неизвестная команда. Введите 'помощь' для справки.")