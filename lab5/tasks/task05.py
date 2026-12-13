"""Задание 5. Proof-of-Work (майнинг).

Требуется подобрать nonce так, чтобы хеш строки data+nonce начинался
с `difficulty` нулей. Оценивается зависимость числа попыток от сложности.
"""

import hashlib
import time


def mine(data, difficulty, max_nonce=5_000_000):
    """Возвращает (nonce, хеш, время в секундах) или (None, None, время)."""
    prefix = "0" * difficulty
    started = time.perf_counter()
    for nonce in range(max_nonce + 1):
        candidate = "{}{}".format(data, nonce)
        digest = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
        if digest.startswith(prefix):
            return nonce, digest, time.perf_counter() - started
    return None, None, time.perf_counter() - started


def run():
    nonce, digest, elapsed = mine("block1", 4)
    print("difficulty=4 -> nonce={}, hash={}".format(nonce, digest))
    print("Время поиска: {:.4f} с".format(elapsed))

    print("\nЗависимость числа попыток от сложности:")
    for difficulty in range(1, 5):
        nonce, digest, elapsed = mine("block1", difficulty)
        print("  difficulty={} -> nonce={:>8}, {:>8.4f} с, hash={}...".format(
            difficulty, nonce, elapsed, digest[:12]))
