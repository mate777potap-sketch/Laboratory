# ============================================================
# RPG ГРА: АЛХІМІК
# Монолітна версія (все в одному файлі)
# ============================================================

import random
import sys

# ============================================================
# БЛОК 1: КОНСТАНТИ (config)
# ============================================================
POTION_SLOTS = 10          # слотів під зілля
INGREDIENT_SLOTS = 25      # слотів під інгредієнти
POTION_STACK = 10          # стак зіль
INGREDIENT_STACK = 25      # стак інгредієнтів
INGREDIENTS_PER_DAY = 5    # +інгредієнтів/день
MAX_DAYS = 30              # ліміт днів
WIN_GOLD = 5000            # ціль золота


# ============================================================
# БЛОК 2: ВИНЯТКИ (exceptions)
# ============================================================
class AlchemistError(Exception):
    """Базовий виняток гри."""
    pass


class InventoryFullError(AlchemistError):
    """Інвентар переповнений."""
    pass


class IngredientNotFoundError(AlchemistError):
    """Інгредієнт не знайдено."""
    pass


class RecipeNotFoundError(AlchemistError):
    """Рецепт не знайдено."""
    pass


class NotEnoughIngredientsError(AlchemistError):
    """Недостатньо інгредієнтів."""
    pass


class InvalidInputError(AlchemistError):
    """Некоректне введення."""
    pass


# ============================================================
# БЛОК 3: ДАНІ — ІНГРЕДІЄНТИ (data/ingredients.py)
# ============================================================
PREFIXES = [
    "Вогняний", "Крижаний", "Тіньовий", "Світлий", "Отруйний",
    "Цілющий", "Місячний", "Сонячний", "Гнилий", "Зоряний"
]

BASES_1 = [
    "корінь", "лист", "квіт", "гриб", "кристал",
    "порошок", "смола", "пелюстка", "спора", "мінерал"
]

BASES_2 = [
    "ядро", "стебло", "кора", "мох", "луска",
    "пір'я", "кіготь", "вусик", "пилок", "сфера"
]


def build_ingredients_pool():
    """Формує словник {id: назва} з 200 інгредієнтів."""
    pool = {}
    i = 0
    for p in PREFIXES:
        for b in BASES_1:
            pool[f"ing_{i:03d}"] = f"{p} {b}"
            i += 1
    for p in PREFIXES:
        for b in BASES_2:
            pool[f"ing_{i:03d}"] = f"{p} {b}"
            i += 1
    return pool


INGREDIENTS = build_ingredients_pool()  # 200 елементів


# ============================================================
# БЛОК 4: ДАНІ — ЗІЛЛЯ (data/potions.py)
# ============================================================
POTION_TYPES = [
    "Зілля сили", "Зілля здоров'я", "Зілля мани",
    "Зілля невидимості", "Зілля швидкості", "Антидот",
    "Еліксир мудрості", "Зілля вогню", "Зілля льоду",
    "Зілля ночі"
]

LEVELS = ["I", "II", "III", "IV", "V"]


def build_potions_pool():
    """Формує словник {id: назва} з 50 зіль."""
    pool = {}
    i = 0
    for p in POTION_TYPES:
        for lvl in LEVELS:
            pool[f"pot_{i:03d}"] = f"{p} {lvl}"
            i += 1
    return pool


POTIONS = build_potions_pool()  # 50 елементів

# Ціна залежить від рівня: I=50, II=75, III=100, IV=125, V=150
POTION_PRICES = {
    pid: 50 + (int(pid.split("_")[1]) % 5) * 25
    for pid in POTIONS
}


# ============================================================
# БЛОК 5: ДАНІ — РЕЦЕПТИ (data/recipes.py)
# ============================================================
def build_recipes():
    """Кожне зілля = 2 випадкових інгредієнти."""
    recipes = {}
    ing_ids = list(INGREDIENTS.keys())
    for pid in POTIONS.keys():
        recipes[pid] = random.sample(ing_ids, 2)
    return recipes


random.seed(42)  # фіксуємо рецепти для повторюваності
RECIPES = build_recipes()


# ============================================================
# БЛОК 6: СТАК (core/stack.py)
# ============================================================
class Stack:
    """Один стак предметів (обмежений max_stack)."""

    def __init__(self, item_id, max_stack):
        self.item_id = item_id
        self.max_stack = max_stack
        self.count = 0

    def add(self, qty):
        """Додає qty предметів. Повертає залишок, що не вліз."""
        space = self.max_stack - self.count
        added = min(space, qty)
        self.count += added
        return qty - added

    def remove(self, qty):
        """Видаляє qty предметів."""
        if qty > self.count:
            raise ValueError("Недостатньо предметів у стаку")
        self.count -= qty

    def is_full(self):
        return self.count >= self.max_stack

    def is_empty(self):
        return self.count == 0


# ============================================================
# БЛОК 7: ІНВЕНТАРІ (core/inventory.py)
# ============================================================
class PotionInventory:
    """Інвентар під зілля: 10 слотів, стак = 10."""

    def __init__(self, slots, stack_size):
        self.slots = slots
        self.stack_size = stack_size
        self.data = {}  # potion_id -> Stack

    def add_potion(self, potion_id, qty=1):
        try:
            if potion_id in self.data:
                leftover = self.data[potion_id].add(qty)
                if leftover:
                    raise InventoryFullError("Стак зілля переповнений")
                return
            if len(self.data) >= self.slots:
                raise InventoryFullError("Немає вільного слоту під зілля")
            self.data[potion_id] = Stack(potion_id, self.stack_size)
            self.data[potion_id].add(qty)
        except InventoryFullError:
            raise

    def remove_potion(self, potion_id, qty=1):
        try:
            if potion_id not in self.data:
                raise KeyError(f"Зілля {potion_id} немає в інвентарі")
            self.data[potion_id].remove(qty)
            if self.data[potion_id].is_empty():
                del self.data[potion_id]
        except KeyError:
            raise

    def free_slots(self):
        return self.slots - len(self.data)

    def is_full(self):
        return len(self.data) >= self.slots and all(
            s.is_full() for s in self.data.values()
        )


class IngredientInventory:
    """Інвентар під інгредієнти: 25 слотів, стак = 25."""

    def __init__(self, slots, stack_size):
        self.slots = slots
        self.stack_size = stack_size
        self.data = {}  # ingredient_id -> Stack

    def add(self, ing_id, qty=1):
        try:
            if ing_id in self.data:
                leftover = self.data[ing_id].add(qty)
                if leftover:
                    raise InventoryFullError(
                        f"Стак {ing_id} переповнений, залишок {leftover}"
                    )
                return
            if len(self.data) >= self.slots:
                raise InventoryFullError("Немає вільного слоту під інгредієнт")
            self.data[ing_id] = Stack(ing_id, self.stack_size)
            self.data[ing_id].add(qty)
        except InventoryFullError:
            raise

    def remove(self, ing_id, qty=1):
        try:
            if ing_id not in self.data:
                raise KeyError(f"Інгредієнт {ing_id} відсутній")
            self.data[ing_id].remove(qty)
            if self.data[ing_id].is_empty():
                del self.data[ing_id]
        except KeyError:
            raise

    def has(self, ing_id, qty=1):
        return ing_id in self.data and self.data[ing_id].count >= qty

    def free_slots(self):
        return self.slots - len(self.data)

    def total_items(self):
        return sum(s.count for s in self.data.values())


# ============================================================
# БЛОК 8: ГРАВЕЦЬ (entities/player.py)
# ============================================================
class Player:
    """Головний герой-алхімік."""

    def __init__(self):
        self.gold = 0
        self.potions = PotionInventory(POTION_SLOTS, POTION_STACK)
        self.ingredients = IngredientInventory(
            INGREDIENT_SLOTS, INGREDIENT_STACK
        )

    def has_gold(self, amount):
        return self.gold >= amount

    def add_gold(self, amount):
        if amount < 0:
            raise ValueError("Не можна додати від'ємне золото")
        self.gold += amount


# ============================================================
# БЛОК 9: АЛХІМІЯ (core/alchemy.py)
# ============================================================
def brew(player, potion_id):
    """Варить зілля за рецептом."""
    try:
        if potion_id not in RECIPES:
            raise RecipeNotFoundError(f"Рецепт для {potion_id} невідомий")

        recipe = RECIPES[potion_id]
        for ing in recipe:
            if not player.ingredients.has(ing, 1):
                raise NotEnoughIngredientsError(f"Немає інгредієнта {ing}")

        # Спочатку перевіряємо місце під зілля
        try:
            player.potions.add_potion(potion_id, 1)
        except InventoryFullError:
            print("[!] Немає місця в інвентарі зіль — варіння скасовано")
            return False

        # Списуємо інгредієнти
        for ing in recipe:
            player.ingredients.remove(ing, 1)

        print(f"[+] Зварено: {POTIONS[potion_id]}")
        return True
    except (RecipeNotFoundError, NotEnoughIngredientsError):
        raise


# ============================================================
# БЛОК 10: ЕКОНОМІКА (core/economy.py)
# ============================================================
def sell_all(player):
    """Продає всі зілля з інвентаря."""
    try:
        total = 0
        for pid, stack in list(player.potions.data.items()):
            total += stack.count * POTION_PRICES[pid]
            del player.potions.data[pid]
        player.gold += total
        print(f"[+] Продано зіль на {total} золота. Баланс: {player.gold}")
        return total
    except Exception as e:
        print(f"[!] Помилка продажу: {e}")
        raise


def estimate_inventory_value(player):
    """Оцінює вартість усіх зіль в інвентарі."""
    try:
        return sum(
            stack.count * POTION_PRICES[pid]
            for pid, stack in player.potions.data.items()
        )
    except Exception as e:
        print(f"[!] Помилка оцінки: {e}")
        return 0


# ============================================================
# БЛОК 11: ЦИКЛ ДНЯ (core/day_cycle.py)
# ============================================================
def start_day(player):
    """На початку дня видає +5 випадкових інгредієнтів."""
    try:
        added = 0
        for _ in range(INGREDIENTS_PER_DAY):
            ing = random.choice(list(INGREDIENTS.keys()))
            try:
                player.ingredients.add(ing, 1)
                added += 1
            except InventoryFullError:
                print("[!] Інвентар інгредієнтів переповнений, частину втрачено")
                break
        print(f"[+] Новий день. Отримано {added} інгредієнтів.")
    except Exception as e:
        print(f"[!] Помилка старту дня: {e}")


# ============================================================
# БЛОК 12: МАГАЗИН (entities/shop.py)
# ============================================================
def end_of_day_shop(player):
    """Магазин у кінці дня — продає всі зілля."""
    try:
        print("\n=== Кінець дня: продаж зіль ===")
        if not player.potions.data:
            print("[i] Немає зіль для продажу")
            return 0
        return sell_all(player)
    except Exception as e:
        print(f"[!] Помилка магазину: {e}")
        return 0


# ============================================================
# БЛОК 13: UI (ui/menu.py + ui/messages.py)
# ============================================================
def print_header(day, gold):
    print("\n" + "=" * 45)
    print(f"  ДЕНЬ {day} | Золото: {gold}")
    print("=" * 45)


def print_menu():
    print("\n1. Показати зілля")
    print("2. Показати інгредієнти")
    print("3. Показати рецепти")
    print("4. Зварити зілля")
    print("5. Завершити день (продаж)")
    print("0. Вихід з гри")


def print_win(gold, day):
    print("\n" + "🏆" * 15)
    print(f"ПЕРЕМОГА! Ви заробили {gold} золота за {day} днів!")
    print("🏆" * 15)


def print_lose(gold, day):
    print("\n" + "💀" * 15)
    print(f"ПОРАЗКА. {day} днів минуло, золото: {gold}")
    print("💀" * 15)


def show_potions(player):
    print("\n-- Зілля в інвентарі --")
    if not player.potions.data:
        print("Порожньо")
        return
    for pid, st in player.potions.data.items():
        print(f"  {pid} | {POTIONS[pid]}: {st.count}/{st.max_stack} "
              f"(ціна {POTION_PRICES[pid]})")


def show_ingredients(player):
    print("\n-- Інгредієнти --")
    if not player.ingredients.data:
        print("Порожньо")
        return
    for iid, st in player.ingredients.data.items():
        print(f"  {iid} | {INGREDIENTS[iid]}: {st.count}/{st.max_stack}")


def show_recipes():
    print("\n-- Доступні рецепти --")
    for pid, ings in RECIPES.items():
        names = ", ".join(INGREDIENTS[i] for i in ings)
        print(f"  {pid} | {POTIONS[pid]} <- {names}")


# ============================================================
# БЛОК 14: ГОЛОВНА ЛОГІКА (main.py)
# ============================================================
def check_end(player, day):
    """Перевіряє умови завершення гри."""
    if player.gold >= WIN_GOLD:
        print_win(player.gold, day)
        return True
    if day >= MAX_DAYS:
        print_lose(player.gold, day)
        return True
    return False


def play_day(player, day):
    """Один ігровий день. Повертає False, якщо гравець вийшов."""
    start_day(player)
    while True:
        print_menu()
        try:
            choice = input("> ").strip()
        except EOFError:
            return False

        if choice == "0":
            print("Вихід з гри.")
            return False
        elif choice == "1":
            show_potions(player)
        elif choice == "2":
            show_ingredients(player)
        elif choice == "3":
            show_recipes()
        elif choice == "4":
            pid = input("ID зілля (напр. pot_000): ").strip()
            try:
                brew(player, pid)
            except Exception as e:
                print(f"[!] Помилка варіння: {e}")
        elif choice == "5":
            end_of_day_shop(player)
            return True
        else:
            print("[!] Невірний вибір")
    return True


def main():
    try:
        player = Player()
        day = 1
        while True:
            print_header(day, player.gold)
            if not play_day(player, day):
                break
            if check_end(player, day):
                break
            day += 1
    except KeyboardInterrupt:
        print("\nГру перервано користувачем.")
    except Exception as e:
        print(f"[!] Критична помилка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()