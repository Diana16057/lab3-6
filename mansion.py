# mansion.py


ROOM_DESCRIPTIONS = {
    "hall": "Вы в холле. Пыльно и тихо. У двери — свежие капли грязи.",
    "library": "Вы в библиотеке. Старые книги, запах пыли. На полу лежит перчатка с монограммой.",
    "study": "Вы в кабинете. Массивный стол, кресло. На столе — старинный ключ и пепельница.",
    "bedroom": "Вы в спальне. На тумбочке — письмо. Возле кровати — царапины на паркете.",
    "basement": "Вы в подвале. Сыро и темно. На стене — странные символы.",
    "attic": "Вы на чердаке. Паутина, коробки. В одной из них — карта с пометками.",
    "exit": "Вы у входной двери. Тяжёлая дубовая дверь заперта. В скважине — белый воск."
}

ROOM_NAMES_RU = {
    "hall": "холл",
    "library": "библиотека",
    "study": "кабинет",
    "bedroom": "спальня",
    "basement": "подвал",
    "attic": "чердак",
    "exit": "входная дверь"
}

# Все улики: текст -> комната, где её найти. Ключи совпадают с текстами,
# которые добавляет look_room.
CLUE_ROOMS = {
    "след": "hall",
    "пыль": "basement",
    "тень": "attic",
    "В библиотеке найдена перчатка с монограммой.": "library",
    "В кабинете в пепельнице сигарета с редким сортом табака.": "study",
    "Возле кровати в спальне свежие царапины на паркете.": "bedroom",
    "Замочная скважина входной двери залита воском.": "exit",
}
ALL_CLUES = list(CLUE_ROOMS)

# Состояние игры
clues = []
visited_rooms = set()
has_key = False
lantern_taken = False
letter_taken = False
map_taken = False


def add_clue(clues_list, clue_text):
    clues_list.append(clue_text)


def count_clues(clues_list):
    return len(clues_list)


def describe(room):
    return ROOM_DESCRIPTIONS.get(room, "Вы в неизвестной комнате. Вокруг темно и тихо.")


def visit_room(room):
    if room not in visited_rooms:
        visited_rooms.add(room)


def get_long_clues(clues_list):
    return [c for c in clues_list if len(c) > 5]


def get_short_clues(clues_list):
    return [c for c in clues_list if len(c) <= 5]



def format_clues(clues_list):
    return [f"Улика: {c}" for c in clues_list]


# --- Генераторы списков (лаб. 5) ---

def collected_clues(clues_list):
    """По all_clues: только собранные улики (в порядке ALL_CLUES)."""
    return [c for c in ALL_CLUES if c in clues_list]


def not_found_clues(clues_list):
    """С простым условием: улики, которых ещё нет в собранных."""
    return [c for c in ALL_CLUES if c not in clues_list]


def suspicious_rooms(clues_list, visited=None):
    """С полным условием: комнаты с неподобранными уликами.
    Непосещённые помечаются через условное выражение if/else."""
    if visited is None:
        visited = set()
    return [
        (ROOM_NAMES_RU[room] + " (ещё не осмотрена)") if room not in visited else ROOM_NAMES_RU[room]
        for room in ROOM_NAMES_RU
        if any(CLUE_ROOMS[c] == room and c not in clues_list for c in CLUE_ROOMS)
    ]


def clue_descriptions(clues_list):
    """Строки-описания улик с f-strings: найденные — короткие, остальные — длинные."""
    return [
        f"Улика: {c}" if c in clues_list
        else f"Улика «{c}» ещё не найдена — ищите в комнате «{ROOM_NAMES_RU[CLUE_ROOMS[c]]}»."
        for c in ALL_CLUES
    ]


# --- Логика перемещений и осмотра ---

def try_move(current_room, target_room, room_names):
    """Возвращает (new_room, message) или (None, error_message)."""
    if target_room not in room_names:
        return None, "Такой комнаты не существует."
    if current_room == "hall":
        allowed = ["library", "study", "bedroom", "basement", "attic", "exit"]
        if target_room in allowed:
            return target_room, f"Вы прошли в {room_names[target_room]}."
        return None, "Из холла можно пойти только в: библиотека, кабинет, спальня, подвал, чердак, выход."
    if target_room == "hall":
        return "hall", "Вы вернулись в холл."
    return None, "Отсюда можно вернуться только в холл (команда: иди холл)."


def look_room(current_room):
    """Команда 'осмотри': описание комнаты + добавление улики."""
    found_clues = {
        "hall": ("след", "Вы заметили деталь: свежий след на полу!"),
        "basement": ("пыль", "Вы заметили деталь: толстый слой пыли на ящике!"),
        "attic": ("тень", "Вы заметили деталь: странная тень в углу чердака!"),
        "library": ("В библиотеке найдена перчатка с монограммой.", "Вы заметили деталь: перчатка с монограммой!"),
        "study": ("В кабинете в пепельнице сигарета с редким сортом табака.", "Вы заметили деталь: дорогая сигарета в пепельнице!"),
        "bedroom": ("Возле кровати в спальне свежие царапины на паркете.", "Вы заметили деталь: царапины на паркете у кровати!"),
        "exit": ("Замочная скважина входной двери залита воском.", "Вы заметили деталь: воск в замочной скважине!"),
    }
    print(describe(current_room))
    if current_room in found_clues:
        clue_text, msg = found_clues[current_room]
        if clue_text not in clues:
            add_clue(clues, clue_text)
            print(msg)
            return
    print("Здесь вы уже всё осмотрели.")


def take_item(current_room, item_name):
    """Команда 'возьми'. Возвращает True, если предмет взят."""
    global has_key, lantern_taken, letter_taken, map_taken
    item_name = item_name.lower()
    if current_room == "study" and item_name in ["ключ", "key"] and not has_key:
        has_key = True
        print("Вы взяли старинный ключ с гравировкой.")
        return True
    if current_room == "basement" and item_name in ["фонарь", "lantern"] and not lantern_taken:
        lantern_taken = True
        print("Вы подобрали ржавый фонарь.")
        return True
    if current_room == "bedroom" and item_name in ["письмо", "letter"] and not letter_taken:
        letter_taken = True
        print("Вы взяли пожелтевшее письмо.")
        return True
    if current_room == "attic" and item_name in ["карта", "map"] and not map_taken:
        map_taken = True
        print("Вы свернули пыльную карту.")
        return True
    print("Такого предмета здесь нет или вы уже взяли его.")
    return False


def use_item(item_name):
    """Команда 'используй'."""
    item_name = item_name.lower()
    if item_name in ["фонарь", "lantern"] and lantern_taken:
        print("Вы зажгли фонарь. Стало светлее, но всё равно жутковато.")
        return True
    if item_name in ["карта", "map"] and map_taken:
        print("На карте отмечены скрытые проходы. Похоже, в холле есть люк.")
        return True
    if item_name in ["письмо", "letter"] and letter_taken:
        print("Письмо написано неразборчиво, но в нём упоминается кто-то из прежних хозяев.")
        return True
    print("У вас нет этого предмета или его нельзя использовать сейчас.")
    return False


def get_ending(total_clues):
    """Текст финала в зависимости от числа улик."""
    if total_clues >= 6:
        return "Вы вставили ключ в замок. Щёлчок — и дверь открылась. Улики сложились в полную картину. Лучшая развязка!"
    if total_clues >= 3:
        return "Ключ повернулся в замке. Дверь распахнулась. Не все загадки разгаданы — история ещё не закончена."
    if total_clues >= 1:
        return "Дверь открылась. Улики лишь добавили вопросов. Особняк хранит свои тайны."
    return "Вы вышли, не поняв ничего. Особняк победил — стоит вернуться и осмотреть всё как следует."


# --- Сохранение/загрузка состояния (лаб. 5) ---

def get_inventory():
    """Инвентарь из флагов-предметов (для сохранения в JSON)."""
    inv = []
    if has_key:
        inv.append("ключ")
    if lantern_taken:
        inv.append("фонарь")
    if letter_taken:
        inv.append("письмо")
    if map_taken:
        inv.append("карта")
    return inv


def set_state_data(collected, inventory, visited):
    """Загружает состояние в модуль. clues[:] = ... меняет исходный список,
    чтобы ссылки из main.py и тестов не сломались."""
    global has_key, lantern_taken, letter_taken, map_taken
    clues[:] = collected
    has_key = "ключ" in inventory
    lantern_taken = "фонарь" in inventory
    letter_taken = "письмо" in inventory
    map_taken = "карта" in inventory
    visited_rooms.clear()
    visited_rooms.update(visited)


def show_help():
    print("Доступные команды:")
    print("  иди [холл, библиотека, кабинет, спальня, подвал, чердак, выход]")
    print("  осмотри — изучить комнату")
    print("  возьми [предмет] — подобрать вещь")
    print("  используй [предмет] — применить вещь")
    print("  улики — показать список улик")
    print("  инвентарь — показать вещи у вас")
    print("  подозрительные — комнаты с неподобранными уликами")
    print("  сохранить [файл] — сохранить расследование в JSON")
    print("  загрузить [файл] — загрузить расследование из JSON")
    print("  выход — завершить игру (если у двери и есть ключ)")



