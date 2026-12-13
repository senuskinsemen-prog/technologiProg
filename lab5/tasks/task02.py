"""Задание 2. Соотношение чтений и записей.

По числу записей в секунду оценивается диапазон числа чтений:
на одну запись приходится от `low` до `high` чтений.
"""

LOW_RATIO = 100
HIGH_RATIO = 10000


def reads_per_second(writes, low=LOW_RATIO, high=HIGH_RATIO):
    """Возвращает (минимум чтений/с, максимум чтений/с)."""
    return writes * low, writes * high


def run():
    writes = 500
    low, high = reads_per_second(writes)
    print("Записей в секунду: {:,}".format(writes))
    print("Минимум чтений/с:  {:,}".format(low))
    print("Максимум чтений/с: {:,}".format(high))
    print("Средняя оценка:    {:,} чтений/с".format((low + high) // 2))
