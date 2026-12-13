"""Задание 4. Хеш-функция SHA-256.

Проверяется свойство лавинного эффекта: изменение одного символа во входной
строке полностью меняет дайджест.
"""

import hashlib

ORIGINAL = "blockchain"
MODIFIED = "blockchain!"


def sha256(text):
    """SHA-256 от строки в hex-виде."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def differing_bits(first, second):
    """Сколько битов различается у двух hex-дайджестов."""
    return bin(int(first, 16) ^ int(second, 16)).count("1")


def run():
    digest = sha256(ORIGINAL)
    print("SHA-256('{}') =".format(ORIGINAL))
    print(digest)

    other = sha256(MODIFIED)
    print("\nSHA-256('{}') =".format(MODIFIED))
    print(other)

    print("\nРазличается битов: {} из 256".format(
        differing_bits(digest, other)))
