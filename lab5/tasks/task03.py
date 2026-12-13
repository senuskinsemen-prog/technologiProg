"""Задание 3. Цепочка блоков.

Каждый блок хранит свой индекс, данные и хеш предыдущего блока.
Хеш блока считается от индекса, данных и хеша предыдущего блока, поэтому
подмена данных ломает хеш и обнаруживается проверкой целостности.
"""

import hashlib

ZERO_HASH = "0" * 64


class Block:
    def __init__(self, index, data, prev_hash):
        self.index = index
        self.data = data
        self.prev_hash = prev_hash
        self.hash = self.compute_hash()

    def compute_hash(self):
        raw = "{}|{}|{}".format(self.index, self.data, self.prev_hash)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def __repr__(self):
        return "Block({}, hash={}...)".format(self.index, self.hash[:12])


def build_chain(payloads):
    """Строит цепочку из списка данных, начиная с фиктивного нулевого хеша."""
    chain = []
    prev_hash = ZERO_HASH
    for index, data in enumerate(payloads):
        block = Block(index, data, prev_hash)
        chain.append(block)
        prev_hash = block.hash
    return chain


def is_valid(chain):
    """Проверяет, что хеши пересчитываются и ссылки на предыдущий блок целы."""
    prev_hash = ZERO_HASH
    for block in chain:
        if block.compute_hash() != block.hash:
            return False
        if block.prev_hash != prev_hash:
            return False
        prev_hash = block.hash
    return True


def run():
    chain = build_chain(["genesis", "tx-1", "tx-2"])
    for block in chain:
        print("Блок {}: hash={}... prev={}...".format(
            block.index, block.hash[:16], block.prev_hash[:16]))

    print("\nЦепочка валидна: {}".format(is_valid(chain)))

    saved = chain[1].data
    chain[1].data = "tx-999"
    print("После подмены данных в блоке 1 цепочка валидна: {}".format(
        is_valid(chain)))
    chain[1].data = saved
