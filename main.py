import random

import storage
from mansion import Mansion


m = Mansion()
print("Квест-детектив: Таинственный особняк")
print(m.current.description)

while True:
    try:
        line = input("> ").strip().lower()
    except EOFError:
        break
    if not line:
        continue

    parts = line.split()
    command = parts[0]
    arg = parts[1] if len(parts) > 1 else ""

    if command not in ["улики", "инвентарь", "помощь", "сохранить", "загрузить", "выход"] \
            and random.random() < 0.3:
        print(m.random_event())

    if command == "помощь":
        m.show_help()

    elif command == "иди":
        if not arg:
            print("Используйте: иди [название комнаты]")
            continue
        print(m.move(arg))

    elif command == "осмотри":
        print(m.look())

    elif command == "возьми":
        if not arg:
            print("Используйте: возьми [предмет]")
            continue
        print(m.take(arg))

    elif command == "используй":
        print(m.use(arg))

    elif command == "улики":
        collected = m.collected_clues()
        if collected:
            for out in m.format_clues(collected):
                print(out)
            print(f"Собрано улик: {m.count_clues(collected)} из {m.count_clues(m.collected_clues()) + m.count_clues(m.not_found_clues())}.")
        else:
            print("Улик пока нет. Осмотрите комнаты (осмотри).")

    elif command == "инвентарь":
        inv = m.player.inventory
        print("В инвентаре: " + ", ".join(inv) if inv else "Инвентарь пуст.")

    elif command == "подозрительные":
        rooms = m.suspicious_rooms()
        print("Подозрительные комнаты:", ", ".join(rooms) if rooms else "нет")

    elif command == "сохранить":
        path = arg or storage.SAVE_FILE
        storage.save(m, path)
        print(f"Сохранено в «{path}».")

    elif command == "загрузить":
        path = arg or storage.SAVE_FILE
        try:
            m = storage.load(path)
        except ValueError as e:
            print("Ошибка загрузки:", e)
            continue
        print(f"Загружено из «{path}». {m.current.description}")

    elif command == "выход":
        print(m.finish())
        if m.won:
            break

    else:
        print("Неизвестная команда. Введите 'помощь' для справки.")




