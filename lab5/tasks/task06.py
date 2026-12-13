"""Задание 6. Дерево Меркла.

Корень дерева — хеш, который зависит от всех транзакций блока.
При нечётном числе элементов последний хеш дублируется.
"""

import hashlib


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def merkle_levels(txs):
    """Список уровней дерева: от хешей транзакций до корня."""
    if not txs:
        return []

    level = [sha(tx) for tx in txs]
    levels = [level]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        level = [sha(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels


def merkle_root(txs):
    """Корневой хеш набора транзакций."""
    levels = merkle_levels(txs)
    return levels[-1][0] if levels else ""


def run():
    txs = ["tx1", "tx2", "tx3", "tx4"]
    root = merkle_root(txs)
    print("Транзакции: {}".format(txs))
    print("Merkle root: {}".format(root))

    for number, level in enumerate(merkle_levels(txs)):
        print("  уровень {}: {}".format(number, [h[:8] + "..." for h in level]))

    tampered = ["tx1", "tx2", "tx3", "tx4*"]
    print("\nКорень после подмены tx4: {}".format(merkle_root(tampered)))
    print("Корень изменился: {}".format(merkle_root(tampered) != root))
