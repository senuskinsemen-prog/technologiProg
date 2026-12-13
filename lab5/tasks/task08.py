"""Задание 8. Tangle (DAG-структура IOTA).

У каждой транзакции может быть несколько «родителей» — транзакций,
которые она подтверждает. Первые две транзакции считаются начальными.
"""

import random

INITIAL = 2


def build_tangle(n=6, seed=42):
    """Список родителей для каждой из n транзакций."""
    rng = random.Random(seed)
    tangle = []
    for index in range(n):
        if index < INITIAL:
            tangle.append([])
        else:
            tangle.append(sorted(rng.sample(range(index), 2)))
    return tangle


def approvals(tangle):
    """Сколько раз каждая транзакция была подтверждена."""
    counters = [0] * len(tangle)
    for parents in tangle:
        for parent in parents:
            counters[parent] += 1
    return counters


def run():
    tangle = build_tangle()
    print("Структура Tangle (транзакция -> подтверждает):")
    for index, parents in enumerate(tangle):
        if parents:
            print("  tx{} -> {}".format(index, parents))
        else:
            print("  tx{} -> — (начальная)".format(index))

    counters = approvals(tangle)
    print("\nЧисло подтверждений:")
    for index, count in enumerate(counters):
        print("  tx{}: {}".format(index, count))

    tips = [index for index, count in enumerate(counters) if count == 0]
    print("\nНеподтверждённые «кончики» (tips): {}".format(tips))
