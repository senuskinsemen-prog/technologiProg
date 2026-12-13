# Материалы: скриншоты и код

## Скриншоты

**Ферма и окно с кодом** — общий вид поля: слева деревья и кусты, полоса сена,
морковь, справа большой участок подсолнухов, в правом нижнем углу — квадрат тыкв.

![Ферма и код](screenshots/farm-world.png)

**Дерево технологий** — открытые улучшения и текущий прогресс.

![Дерево технологий](screenshots/tech-tree.png)

## Код

Полный текст программы: [`code/farm.py`](code/farm.py).

```python
SIZE = get_world_size()

# Зоны (колонки слева направо)
WOOD_COLS   = [0, 1]
HAY_COLS    = [2]
CARROT_COLS = [3]

# Квадрат для тыкв (правый нижний угол поля)
PUMPKIN_SIZE      = 6
PUMPKIN_START_COL = SIZE - PUMPKIN_SIZE
PUMPKIN_START_ROW = SIZE - PUMPKIN_SIZE
PUMPKIN_END_COL   = SIZE - 1
PUMPKIN_END_ROW   = SIZE - 1


def zone(col, row):
    if col in WOOD_COLS:
        return "wood"
    if col in HAY_COLS:
        return "hay"
    if col in CARROT_COLS:
        return "carrot"
    if (PUMPKIN_START_COL <= col <= PUMPKIN_END_COL and
        PUMPKIN_START_ROW <= row <= PUMPKIN_END_ROW):
        return "pumpkin"
    return "sunflower"

def plant_here(col, row):
    z = zone(col, row)
    if z == "wood":
        # шахматный порядок деревьев и кустов
        if (col + row) % 2 == 0:
            plant(Entities.Tree)
        else:
            plant(Entities.Bush)
    elif z == "carrot":
        plant(Entities.Carrot)
    elif z == "pumpkin":
        plant(Entities.Pumpkin)
    elif z == "sunflower":
        plant(Entities.Sunflower)


def farm_cell(col, row):
    z = zone(col, row)

    # СЕНО — только собираем
    if z == "hay":
        if can_harvest():
            harvest()
        return

    # Для всех остальных — вспашка
    if get_ground_type() == Grounds.Grassland:
        till()

    # ТЫКВЫ
    if z == "pumpkin":
        e = get_entity_type()
        if e == None:
            plant(Entities.Pumpkin)
            return
        if e == Entities.Dead_Pumpkin:
            harvest()
            plant(Entities.Pumpkin)
            return
        if can_harvest() and measure() > 1:
            # не тратим Fertilizer, если уже копим на Weird_Substance
            if num_items(Items.Weird_Substance) < 1000 and num_items(Items.Fertilizer) > 0:
                use_item(Items.Fertilizer)
            harvest()
            plant(Entities.Pumpkin)
        return

    # МОРКОВЬ
    if z == "carrot":
        if get_water() < 0.9 and num_items(Items.Water) > 0:
            use_item(Items.Water)
        if num_items(Items.Fertilizer) > 0:
            use_item(Items.Fertilizer)
        if can_harvest():
            harvest()
        plant(Entities.Carrot)
        return

    # ДЕРЕВО / КУСТ
    if z == "wood":
        if can_harvest():
            harvest()
        plant_here(col, row)
        return

    # ПОДСОЛНУХИ
    if can_harvest():
        harvest()
    plant(Entities.Sunflower)

# ==========================================
# ПРОХОД ПО ВСЕМУ ПОЛЮ
# ==========================================
def farm_world():
    for col in range(SIZE):
        for row in range(SIZE):
            farm_cell(col, row)
            move(North)
        move(East)


for col in range(SIZE):
    for row in range(SIZE):
        if zone(col, row) != "hay":
            if get_ground_type() == Grounds.Grassland:
                till()
        if get_entity_type() == None:
            plant_here(col, row)
        move(North)
    move(East)


while True:
    farm_world()
```
