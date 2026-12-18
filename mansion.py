import random

# --- Данные мира (константы) ---

ROOM_DESCRIPTIONS = {
    "холл": "Вы в холле. Пыльно и тихо. У двери — свежие капли грязи.",
    "библиотека": "Вы в библиотеке. Старые книги, запах пыли. На полу лежит перчатка с монограммой.",
    "кабинет": "Вы в кабинете. Массивный стол, кресло. На столе — старинный ключ и пепельница.",
    "спальня": "Вы в спальне. На тумбочке — письмо. Возле кровати — царапины на паркете.",
    "подвал": "Вы в подвале. Сыро и темно. На стене — странные символы.",
    "чердак": "Вы на чердаке. Паутина, коробки. В одной из них — карта с пометками.",
    "выход": "Вы у входной двери. Тяжёлая дубовая дверь заперта. В скважине — белый воск.",
}

EXITS = {
    "холл": ["библиотека", "кабинет", "спальня", "подвал", "чердак", "выход"],
    "библиотека": ["холл"],
    "кабинет": ["холл"],
    "спальня": ["холл"],
    "подвал": ["холл"],
    "чердак": ["холл"],
    "выход": ["холл"],
}

ITEMS = {
    "кабинет": ["ключ"],
    "подвал": ["фонарь"],
    "спальня": ["письмо"],
    "чердак": ["карта"],
}

CLUES = {
    "след": ("холл", "Вы заметили деталь: свежий след на полу!"),
    "книга": ("библиотека", "В библиотеке найдена перчатка с монограммой."),
    "сигарета": ("кабинет", "В кабинете в пепельнице сигарета с редким сортом табака."),
    "царапины": ("спальня", "Возле кровати в спальне свежие царапины на паркете."),
    "пыль": ("подвал", "Вы заметили деталь: толстый слой пыли на ящике!"),
    "тень": ("чердак", "Вы заметили деталь: странная тень в углу чердака!"),
    "воск": ("выход", "Замочная скважина входной двери залита воском."),
}
ALL_CLUES = list(CLUES)

KEY_NAME = "ключ"
EXIT_NAME = "выход"


# --- Классы ---

class Clue:
    def __init__(self, name, description):
        self.name = name
        self.description = description


class Player:
    def __init__(self):
        self.inventory = []
        self.clues = []

    def add_clue(self, clue):
        for c in self.clues:
            if c.name == clue.name:
                return False
        self.clues.append(clue)
        return True


class Room:
    def __init__(self, name, description, exits):
        self.name = name
        self.description = description
        self.exits = exits
        self.clue = None
        self.items = []

    def enter(self, player):
        return self.description


class LockedRoom(Room):
    def enter(self, player):
        return self.description + "\nДверь заперта. Нужен ключ."


class Mansion:
    def __init__(self):
        self.player = Player()
        self.rooms = {}
        for name, text in ROOM_DESCRIPTIONS.items():
            if name == EXIT_NAME:
                self.rooms[name] = LockedRoom(name, text, EXITS[name])
            else:
                self.rooms[name] = Room(name, text, EXITS[name])
        for clue_name, (room, text) in CLUES.items():
            self.rooms[room].clue = Clue(clue_name, text)
        for room_name, items in ITEMS.items():
            self.rooms[room_name].items = list(items)
        self.current = self.rooms["холл"]
        self.visited = ["холл"]
        self.won = False

    # --- игровые действия ---

    def move(self, name):
        if name not in self.current.exits:
            return "Туда не пройти."
        room = self.rooms[name]
        self.current = room
        if name not in self.visited:
            self.visited.append(name)
        return f"Вы прошли в {name}."

    def look(self):
        room = self.current
        if room.clue is not None and self.player.add_clue(room.clue):
            return f"{room.description}\n{room.clue.description}"
        return f"{room.description}\nЗдесь вы уже всё осмотрели."

    def take(self, item=""):
        room = self.current
        if item:
            if item in room.items:
                room.items.remove(item)
                self.player.inventory.append(item)
                return f"Взято: {item}"
            return "Такого предмета здесь нет или вы уже взяли его."
        if room.items:
            taken = room.items.pop(0)
            self.player.inventory.append(taken)
            return f"Взято: {taken}"
        return "Здесь нечего взять."

    def use(self, item=""):
        if not item:
            if KEY_NAME in self.player.inventory:
                item = KEY_NAME
            else:
                return "Что использовать? Укажите предмет."
        if item not in self.player.inventory:
            return f"У вас нет предмета «{item}»."
        if item == KEY_NAME:
            return "Ключ пригодится у входной двери — наберите команду: выход."
        if item == "фонарь":
            return "Вы зажгли фонарь. Стало светлее, но всё равно жутковато."
        if item == "карта":
            return "На карте отмечены скрытые проходы. Похоже, в холле есть люк."
        if item == "письмо":
            return "Письмо написано неразборчиво, но в нём упоминается кто-то из прежних хозяев."
        return "Этот предмет нельзя использовать."

    def finish(self):
        if self.current.name != EXIT_NAME:
            return "Сначала дойдите до входной двери (команда: иди выход)."
        if KEY_NAME not in self.player.inventory:
            return "Дверь заперта. Нужен ключ!"
        self.won = True
        return self.get_ending()

    # --- методы лабы 5 ---

    def count_clues(self, clues_list=None):
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        return len(clues_list)

    def format_clues(self, clues_list=None):
        if clues_list is None:
            clues_list = self.collected_clues()
        return [f"Улика: {c}" for c in clues_list]

    def get_long_clues(self, clues_list=None):
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        return [c for c in clues_list if len(c) > 5]

    def get_short_clues(self, clues_list=None):
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        return [c for c in clues_list if len(c) <= 5]

    def collected_clues(self, clues_list=None):
        """Собранные улики в порядке ALL_CLUES."""
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        return [c for c in ALL_CLUES if c in clues_list]

    def not_found_clues(self, clues_list=None):
        """Улики, которых ещё нет в собранных."""
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        return [c for c in ALL_CLUES if c not in clues_list]

    def suspicious_rooms(self, clues_list=None, visited=None):
        """Комнаты с неподобранными уликами; непосещённые помечены."""
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        if visited is None:
            visited = set(self.visited)
        return [
            (room + " (ещё не осмотрена)") if room not in visited else room
            for room in ROOM_DESCRIPTIONS
            if any(CLUES[c][0] == room and c not in clues_list for c in CLUES)
        ]

    def clue_descriptions(self, clues_list=None):
        """Описания улик: найденные — коротко, остальные — с подсказкой."""
        if clues_list is None:
            clues_list = [c.name for c in self.player.clues]
        return [
            f"Улика: {c}" if c not in clues_list
            else f"Улика «{c}» ещё не найдена — ищите в комнате «{CLUES[c][0]}»."
            for c in ALL_CLUES
        ]

    def get_ending(self):
        """Текст финала по числу собранных улик (из лабы 5)."""
        total = len(self.collected_clues())
        if total >= 6:
            return "Вы вставили ключ в замок. Щёлчок — и дверь открылась. Улики сложились в полную картину. Лучшая развязка!"
        if total >= 3:
            return "Ключ повернулся в замке. Дверь распахнулась. Не все загадки разгаданы — история ещё не закончена."
        if total >= 1:
            return "Дверь открылась. Улики лишь добавили вопросов. Особняк хранит свои тайны."
        return "Вы вышли, не поняв ничего. Особняк победил — стоит вернуться и осмотреть всё как следует."

    # --- случайность (из main.py лабы 5) ---

    def random_event(self):
        return random.choice([
            "Скрипнула половица где-то вдалеке.",
            "Хлопнула дверь на втором этаже.",
            "В темноте мелькнула тень.",
            "Тишину нарушает тихий шёпот.",
        ])

    def random_clue(self):
        return random.choice(ALL_CLUES)

    # --- справка ---

    def show_help(self):
        rooms = ", ".join(ROOM_DESCRIPTIONS)
        print("Доступные команды:")
        print(f"  иди [{rooms}]")
        print("  осмотри — изучить комнату")
        print("  возьми [предмет] — подобрать вещь")
        print("  используй [предмет] — применить вещь")
        print("  улики — список улик")
        print("  инвентарь — вещи у вас")
        print("  подозрительные — комнаты с неподобранными уликами")
        print("  сохранить [файл] / загрузить [файл] — сейв")
        print("  выход — завершить игру")

    # --- сохранение ---

    def to_dict(self):
        return {
            "current_room": self.current.name,
            "collected_clues": [c.name for c in self.player.clues],
            "inventory": self.player.inventory,
            "visited_rooms": self.visited,
        }

    @classmethod
    def from_dict(cls, data):
        m = cls()
        m.player.inventory = list(data["inventory"])
        for name in data["collected_clues"]:
            m.player.add_clue(Clue(name, CLUES[name][1]))
        m.current = m.rooms[data["current_room"]]
        m.visited = list(data["visited_rooms"])
        m.won = False
        for room in m.rooms.values():
            room.items = [i for i in room.items if i not in m.player.inventory]
        return m







