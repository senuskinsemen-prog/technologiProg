#!/usr/bin/env python3
"""Практическое занятие №2 (П.Н. Советов, РТУ МИРЭА).

Вариант 1. Решения заданий 1-8 с демонстрацией работы.

Запуск:
    python practical_2.py            # демонстрация всех решений
    python practical_2.py --pep8     # проверка фрагментов PEP 8
    python practical_2.py --game     # интерактивная текстовая игра

Требуется Python 3.10+ (int.bit_count, functools.cache, match-синтаксис
не используется намеренно, чтобы файл читался в любом редакторе).
"""

from __future__ import annotations

import argparse
import os
import random
import re
import string
import sys
import tempfile
import warnings
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import groupby
from pathlib import Path

# =========================================================================
# 1. Форматирование кода: нарушения PEP 8
# =========================================================================

PEP8_BAD = {
    "E211": 'word = "test"\nprint (word)\n',
    "E225": "total=2+3\n",
    "E231": "pair = (1,2)\n",
    "E251": "def greet(name = 'x'):\n    return name\n",
    "E302": "def first():\n    return 1\n\ndef second():\n    return 2\n",
    "E701": "if True: print('yes')\n",
    "E702": "a = 1; b = 2\n",
    "E711": "value = None\nif value == None:\n    print('none')\n",
    "E712": "flag = True\nif flag == True:\n    print('true')\n",
}

PEP8_GOOD = {
    "E211": 'word = "test"\nprint(word)\n',
    "E225": "total = 2 + 3\n",
    "E231": "pair = (1, 2)\n",
    "E251": "def greet(name='x'):\n    return name\n",
    "E302": "def first():\n    return 1\n\n\ndef second():\n    return 2\n",
    "E701": "if True:\n    print('yes')\n",
    "E702": "a = 1\nb = 2\n",
    "E711": "value = None\nif value is None:\n    print('none')\n",
    "E712": "flag = True\nif flag:\n    print('true')\n",
}


def check_pep8() -> dict[str, list[str]]:
    """Проверяет «плохие» фрагменты и показывает найденные коды ошибок."""
    try:
        import pycodestyle
    except ImportError:
        print("Установите pycodestyle: pip install pycodestyle")
        return {}

    found: dict[str, list[str]] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for expected, source in PEP8_BAD.items():
            path = Path(tmp) / f"{expected.lower()}.py"
            path.write_text(source, encoding="utf-8")
            style = pycodestyle.StyleGuide(quiet=True)
            report = style.check_files([str(path)])
            codes = [message.split()[0] for message in report.messages]
            found[expected] = codes
            print(f"{expected}: {codes or 'не найдено'}")

        print("\nИсправленные фрагменты:")
        for expected, source in PEP8_GOOD.items():
            path = Path(tmp) / f"{expected.lower()}_fixed.py"
            path.write_text(source, encoding="utf-8")
            style = pycodestyle.StyleGuide(quiet=True)
            report = style.check_files([str(path)])
            status = "OK" if not report.messages else report.messages
            print(f"{expected}: {status}")
    return found


# =========================================================================
# 2. Некоторые особенности языка
# =========================================================================


def task_2_1() -> list[int]:
    """Разбирает загадочное выражение ``[0xfor _ in 'abc']``.

    Токенизатор читает начало как ``0xf`` (15), а затем слово ``or``.
    Получается ``[0xf or _ in 'abc']``, то есть ``[15 or (_ in 'abc')]``:
    у ``or`` приоритет ниже, чем у ``in``, поэтому список содержит
    единственный элемент — истинное число 15. Итерируемого цикла здесь нет.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = eval("0xfor _ in 'abc'")  # noqa: S307 - демонстрация
    print(f"[0xfor _ in 'abc'] -> {result}")
    return result


def only_keyword(*, value: int) -> int:
    """Принимает только именованный аргумент.

    Символ ``*`` в объявлении делает все последующие параметры
    именованными, поэтому позиционный вызов даёт TypeError.
    """
    return value


def task_2_2() -> None:
    print(f"only_keyword(value=5) = {only_keyword(value=5)}")
    try:
        only_keyword(5)  # type: ignore[call-arg]
    except TypeError as error:
        print(f"only_keyword(5) -> TypeError: {error}")


def task_2_3() -> None:
    """Демонстрация кэширования малых чисел и интернирования строк."""
    a = 1
    b = 1
    # int("300000") не даёт константе склеиться с соседней при компиляции
    c = int("300000")
    d = int("300000")
    print(f"a is b = {a is b}, c is d = {c is d}")

    first, second = "py", "py"
    joined = "".join(["p", "y"])
    print(f"a is b = {first is second}, a == c = {first == joined}, "
          f"a is c = {first is joined}")
    print("Малые int (-5..256) кэшируются, строковые литералы "
          "интернируются; результат join() — новый объект.")


def task_2_4() -> str:
    """Укорачивает выбор строки до выражения длиной 13 символов.

    Строку-склейку храним в переменной, а во второй строке остаётся
    только срез (функции и методы не используются).
    """
    index = 1
    words = "muchcodewow"
    chosen = words[index * 4:index * 4 + 4]
    print(chosen)
    return chosen


def task_2_5() -> None:
    """Показывает разницу между list.__iadd__ и list.__add__."""
    items = ["a", "b", "c"]
    items += "d"
    print(items)

    try:
        items = items + "d"
    except TypeError as error:
        print(f"lst + 'd' -> TypeError: {error}")

    try:
        items += 42
    except TypeError as error:
        print(f"lst += 42 -> TypeError: {error}")


# =========================================================================
# 3. Однострочники
# =========================================================================


def to_numbers(seq: list[str]) -> list[int]:
    return list(map(int, seq))


def count_unique(seq: list) -> int:
    return len(set(seq))


def reverse_sequence(seq: list | str) -> list | str:
    return seq[::-1]


def find_indexes(seq: list, target) -> list[int]:
    return [index for index, item in enumerate(seq) if item == target]


def sum_even_indexes(seq: list[int]) -> int:
    return sum(seq[::2])


def longest_string(seq: list[str]) -> str:
    return max(seq, key=len)


def is_harshad(number: int) -> bool:
    return number % sum(int(digit) for digit in str(number)) == 0


def random_text(max_length: int) -> str:
    alphabet = string.ascii_letters + string.digits
    length = random.randint(0, max_length)
    return "".join(random.choices(alphabet, k=length))


def rle_encode(text: str) -> list[tuple[str, int]]:
    return [(char, sum(1 for _ in group)) for char, group in groupby(text)]


def task_3() -> None:
    print(f"3.1 {to_numbers(['1', '2', '3'])}")
    print(f"3.2 {count_unique([1, 2, 2, 3])}")
    print(f"3.3 {reverse_sequence([1, 2, 3, 4])} / {reverse_sequence('abc')}")
    print(f"3.4 {find_indexes([1, 2, 1, 3, 1], 1)}")
    print(f"3.5 {sum_even_indexes([10, 20, 30, 40, 50])}")
    print(f"3.6 {longest_string(['a', 'bbb', 'cc'])}")
    print(f"3.7 18 -> {is_harshad(18)}, 19 -> {is_harshad(19)}")
    random.seed(1)
    print(f"3.8 {random_text(12)!r}")
    print(f"3.9 {rle_encode('ABBCCCDEF')}")


# =========================================================================
# 4. Ассорти из небольших задач
# =========================================================================

FACULTIES = ("ИВБО", "ИКБО", "ИНБО")
GROUPS_PER_FACULTY = 8
ADMISSION_YEAR = 21


def generate_groups() -> list[str]:
    """Генерирует названия групп в формате сайта ЦАП."""
    return [
        f"{faculty}-{number:02d}-{ADMISSION_YEAR}"
        for faculty in FACULTIES
        for number in range(1, GROUPS_PER_FACULTY + 1)
    ]


def my_print(*args, sep: str = " ", end: str = "\n", file=None) -> None:
    """Упрощённый аналог print() поверх sys.stdout.write()."""
    stream = file if file is not None else sys.stdout
    stream.write(sep.join(str(arg) for arg in args) + end)
    stream.flush()


TEA_MASK = 0xFFFFFFFF
TEA_DELTA = 0x9E3779B9
TEA_KEY = [0, 4, 5, 1]
TEA_CIPHERTEXT = (
    "E3238557 6204A1F8 E6537611 174E5747 "
    "5D954DA8 8C2DFE97 2911CB4C 2CB7C66B "
    "E7F185A0 C7E3FA40 42419867 374044DF "
    "2519F07D 5A0C24D4 F4A960C5 31159418 "
    "F2768EC7 AEAF14CF 071B2C95 C9F22699 "
    "FFB06F41 2AC90051 A53F035D 830601A7 "
    "EB475702 183BAA6F 12626744 9B75A72F "
    "8DBFBFEC 73C1A46E FFB06F41 2AC90051 "
    "97C5E4E9 B1C26A21 DD4A3463 6B71162F "
    "8C075668 7975D565 6D95A700 7272E637"
)


def tea_decrypt_block(left: int, right: int, key: list[int]) -> tuple[int, int]:
    """Расшифровка одного 64-битного блока TEA (32 раунда)."""
    total = 0xC6EF3720
    for _ in range(32):
        right = (right - ((((left << 4) + key[2]) & TEA_MASK)
                          ^ ((left + total) & TEA_MASK)
                          ^ ((left >> 5) + key[3]))) & TEA_MASK
        left = (left - ((((right << 4) + key[0]) & TEA_MASK)
                        ^ ((right + total) & TEA_MASK)
                        ^ ((right >> 5) + key[1]))) & TEA_MASK
        total = (total - TEA_DELTA) & TEA_MASK
    return left, right


def tea_decrypt_message(ciphertext: str, key: list[int]) -> str:
    """Расшифровывает сообщение и декодирует UTF-32BE."""
    words = [int(word, 16) for word in ciphertext.split()]
    raw = bytearray()
    for index in range(0, len(words), 2):
        left, right = tea_decrypt_block(words[index], words[index + 1], key)
        raw.extend(left.to_bytes(4, "big"))
        raw.extend(right.to_bytes(4, "big"))
    return raw.decode("utf-32-be").strip("\x00")


def task_4() -> None:
    print("4.1:", generate_groups()[:5], "...")
    my_print("4.2: my_print", "работает", "как print", sep=" | ")
    message = tea_decrypt_message(TEA_CIPHERTEXT, TEA_KEY)
    print(f"4.3: {message}")


# =========================================================================
# 5. Редакционное расстояние
# =========================================================================


def ham_dist_naive(first: int, second: int) -> int:
    """Наивное расстояние Хэмминга: побитовое сравнение."""
    distance = 0
    while first or second:
        distance += (first & 1) != (second & 1)
        first >>= 1
        second >>= 1
    return distance


def ham_dist(first: int, second: int) -> int:
    """Однострочная версия через bit_count (Python 3.10+)."""
    return (first ^ second).bit_count()


REPETITION_MESSAGE = [
    815608, 2064837, 2093080, 2063879, 196608, 2067983, 10457031,
    1830912, 2067455, 2093116, 1044928, 2064407, 6262776, 2027968,
    4423680, 2068231, 2068474, 1999352, 1019903, 2093113, 2068439,
    2064455, 1831360, 1936903, 2067967, 2068456,
]


def encode_val(width: int, repeat: int, value: int) -> int:
    """Кодирует значение повтором каждого бита ``repeat`` раз."""
    bits = "".join(
        ("1" if (value >> shift) & 1 else "0") * repeat
        for shift in range(width - 1, -1, -1)
    )
    return int(bits, 2)


def decode_val(width: int, repeat: int, packed: int) -> int:
    """Декодирует значение мажоритарным голосованием по триплетам."""
    bits = bin(packed)[2:].zfill(width * repeat)
    result = 0
    for index in range(width):
        group = bits[index * repeat:(index + 1) * repeat]
        result = (result << 1) | (group.count("1") * 2 > repeat)
    return result


def decode_repetition_message(values: list[int]) -> str:
    raw = bytes(decode_val(8, 3, value) for value in values)
    return raw.decode("utf-8")


@cache
def lev_dist(first: str, second: str) -> int:
    """Расстояние Левенштейна (рекурсивно, с мемоизацией)."""
    if not first:
        return len(second)
    if not second:
        return len(first)
    if first[0] == second[0]:
        return lev_dist(first[1:], second[1:])
    return 1 + min(
        lev_dist(first[1:], second),
        lev_dist(first, second[1:]),
        lev_dist(first[1:], second[1:]),
    )


@cache
def _lev_ops(first: str, second: str) -> tuple[str, ...]:
    if not first:
        return ("вставка",) * len(second)
    if not second:
        return ("удаление",) * len(first)
    if first[0] == second[0]:
        return _lev_ops(first[1:], second[1:])
    variants = (
        ("удаление",) + _lev_ops(first[1:], second),
        ("вставка",) + _lev_ops(first, second[1:]),
        ("замена",) + _lev_ops(first[1:], second[1:]),
    )
    return min(variants, key=len)


def lev_dist_ops(first: str, second: str) -> list[str]:
    """Список операций, переводящих первую строку во вторую."""
    return list(_lev_ops(first, second))


def _edit_script(source: str, target: str) -> list[tuple[str, int, int]]:
    """Скрипт редактирования: (операция, позиция в источнике, позиция в цели)."""
    rows, cols = len(source), len(target)
    table = [[0] * (cols + 1) for _ in range(rows + 1)]
    for row in range(rows + 1):
        table[row][0] = row
    for col in range(cols + 1):
        table[0][col] = col
    for row in range(1, rows + 1):
        for col in range(1, cols + 1):
            table[row][col] = min(
                table[row - 1][col] + 1,
                table[row][col - 1] + 1,
                table[row - 1][col - 1] + (source[row - 1] != target[col - 1]),
            )

    script: list[tuple[str, int, int]] = []
    row, col = rows, cols
    while row or col:
        if row and col and table[row][col] == table[row - 1][col - 1] + (
                source[row - 1] != target[col - 1]):
            if source[row - 1] != target[col - 1]:
                script.append(("replace", row - 1, col - 1))
            row, col = row - 1, col - 1
        elif row and table[row][col] == table[row - 1][col] + 1:
            script.append(("delete", row - 1, 0))
            row -= 1
        else:
            script.append(("insert", row, col - 1))
            col -= 1
    script.reverse()
    return script


def lev_dist_gen(source: str, target: str) -> list[str]:
    """Порождает команды Python, превращающие список x в список y.

    Команды выполняются с конца: правка правой части списка не сдвигает
    индексы элементов, которые ещё предстоит изменить.
    """
    commands: list[str] = []
    for kind, row, col in reversed(_edit_script(source, target)):
        if kind == "replace":
            commands.append(f"x[{row}] = y[{col}]")
        elif kind == "insert":
            commands.append(f"x.insert({row}, y[{col}])")
        else:
            commands.append(f"del x[{row}]")
    return commands


def test_lev_dist_gen(rounds: int = 200) -> None:
    generator = random.Random(7)
    for _ in range(rounds):
        source = "".join(
            generator.choice("абв") for _ in range(generator.randint(0, 6))
        )
        target = "".join(
            generator.choice("абв") for _ in range(generator.randint(0, 6))
        )
        commands = lev_dist_gen(source, target)
        space = {"x": list(source), "y": list(target)}
        for command in commands:
            exec(command, space)  # noqa: S102 - команды строит сам алгоритм
        assert space["x"] == space["y"], (source, target, commands)
        assert len(commands) == lev_dist(source, target)


SPELL_DICTIONARY = {
    "я": 9000, "всё": 3000, "это": 8000, "очень": 4000, "привет": 5000,
    "пока": 3000, "спасибо": 2500, "пожалуйста": 2100, "хорошо": 3500,
    "плохо": 1500, "сегодня": 2800, "завтра": 1800, "вчера": 1700,
    "работа": 2600, "учёба": 900, "книга": 1300, "стол": 700, "окно": 800,
    "дом": 2000, "город": 1900, "друг": 2200, "по-моему": 1200,
    "написал": 1500, "правильно": 2000, "сообщение": 1400, "Python": 1600,
    "программа": 1300, "функция": 1100, "список": 1000, "строка": 1200,
    "задача": 1700, "решение": 1500, "тест": 800, "ошибка": 1900,
    "как": 6000, "дела": 2400, "программу": 900, "вопрос": 1600,
}

WORD_PATTERN = re.compile(r"[A-Za-zА-Яа-яЁё-]+")


def _restore_case(original: str, corrected: str) -> str:
    if original[:1].isupper():
        return corrected[:1].upper() + corrected[1:]
    return corrected


def _correct_word(word: str) -> str:
    if word in SPELL_DICTIONARY:
        return word
    lowered = word.lower()
    if lowered in SPELL_DICTIONARY:
        return _restore_case(word, lowered)

    for distance in (1, 2):
        candidates = [
            candidate for candidate in SPELL_DICTIONARY
            if lev_dist(lowered, candidate.lower()) == distance
        ]
        if candidates:
            best = max(candidates, key=SPELL_DICTIONARY.get)
            return _restore_case(word, best)
    return word


def spell(text: str) -> str:
    """Простая проверка орфографии по словарю с частотами."""
    return WORD_PATTERN.sub(lambda match: _correct_word(match.group(0)), text)


LATIN_TO_CYRILLIC = str.maketrans({
    "a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х",
    "y": "у", "k": "к", "m": "м", "t": "т", "h": "н", "b": "в",
})


def damerau_dist(first: str, second: str) -> int:
    """Расстояние Дамерау-Левенштейна (замена, вставка, удаление, перестановка)."""
    rows, cols = len(first), len(second)
    table = [[0] * (cols + 1) for _ in range(rows + 1)]
    for row in range(rows + 1):
        table[row][0] = row
    for col in range(cols + 1):
        table[0][col] = col
    for row in range(1, rows + 1):
        for col in range(1, cols + 1):
            cost = 0 if first[row - 1] == second[col - 1] else 1
            table[row][col] = min(
                table[row - 1][col] + 1,
                table[row][col - 1] + 1,
                table[row - 1][col - 1] + cost,
            )
            if (row > 1 and col > 1
                    and first[row - 1] == second[col - 2]
                    and first[row - 2] == second[col - 1]):
                table[row][col] = min(table[row][col], table[row - 2][col - 2] + 1)
    return table[rows][cols]


def advanced_spell(text: str) -> str:
    """Проверка орфографии с учётом похожих латинских букв и перестановок."""
    def fix(word: str) -> str:
        normalized = word.translate(LATIN_TO_CYRILLIC)
        if normalized in SPELL_DICTIONARY:
            return _restore_case(word, normalized)
        lowered = normalized.lower()
        for distance in (1, 2):
            candidates = [
                candidate for candidate in SPELL_DICTIONARY
                if damerau_dist(lowered, candidate.lower()) == distance
            ]
            if candidates:
                return _restore_case(word, max(candidates, key=SPELL_DICTIONARY.get))
        return word

    return WORD_PATTERN.sub(lambda match: fix(match.group(0)), text)


def task_5() -> None:
    print(f"5.1 {ham_dist(0b10, 0b11)}, {ham_dist(0b1100, 0b0011)}, "
          f"naive={ham_dist_naive(0b1100, 0b0011)}")
    print(f"5.2 encode_val(4, 3, 0b1011) = {bin(encode_val(4, 3, 0b1011))}")
    print(f"5.2 decode_val(4, 3, 0b111_000_111_111) = "
          f"{bin(decode_val(4, 3, 0b111_000_111_111))}")
    print(f"5.2 сообщение: {decode_repetition_message(REPETITION_MESSAGE)}")
    print(f"5.3 lev_dist('столб', 'слон') = {lev_dist('столб', 'слон')}")
    print(f"5.4 {lev_dist_ops('столб', 'слон')}")
    commands = lev_dist_gen("достаток", "остаточный")
    print("5.5\n" + "\n".join(commands))
    test_lev_dist_gen()
    print("5.5 случайные тесты: OK")
    print(f"5.6 {spell('помоему я напесал усё правильна')}")
    print(f"5.7 {advanced_spell('пpивет, кaк дeла?')}")


# =========================================================================
# 6. Генераторы текстов
# =========================================================================

REPORT_TABLE = (
    "Коллеги,\tпарадигма цифровой экономики\tоткрывает новые возможности для\t"
    "дальнейшего углубления\tзнаний и компетенций.\n"
    "В то же время,\tконтекст цифровой трансформации\tвыдвигает новые требования\t"
    "бюджетного финансирования\tнепроверенных гипотез.\n"
    "Однако,\tдиджитализация бизнес-процессов\tнесёт в себе риски\t"
    "синергетического эффекта\tволатильных активов.\n"
    "Тем не менее,\tпрагматичный подход к цифровым платформам\t"
    "расширяет горизонты\tкомпрометации конфиденциальных\tопасных экспериментов.\n"
    "Следовательно,\tсовокупность сквозных технологий\tзаставляет искать варианты\t"
    "универсальной коммодитизации\tгосударственно-частных партнёрств.\n"
    "Соответственно,\tпрограмма прорывных исследований\tне оставляет шанса для\t"
    "несанкционированной кастомизации\tцифровых следов граждан.\n"
    "Вместе с тем,\tускорение блокчейн-транзакций\tповышает вероятность\t"
    "нормативного регулирования\tнежелательных последствий.\n"
    "С другой стороны,\tэкспоненциальный рост Big Data\tобостряет проблему\t"
    "практического применения\tвнезапных открытий."
)


def load_report_columns(table: str = REPORT_TABLE) -> list[list[str]]:
    """Извлекает столбцы таблицы из текста, разделённого табуляцией."""
    rows = [line.split("\t") for line in table.splitlines() if line.strip()]
    columns = list(zip(*rows))
    return [list(column) for column in columns]


def make_report(paragraphs: int = 3, sentences: int = 3,
                seed: int | None = None) -> str:
    """Генерирует доклад по цифровой экономике."""
    generator = random.Random(seed)
    columns = load_report_columns()
    blocks: list[str] = []
    for block_index in range(paragraphs):
        parts: list[str] = []
        for sentence_index in range(sentences):
            opener = (
                columns[0][0] if block_index == 0 and sentence_index == 0
                else generator.choice(columns[0])
            )
            rest = " ".join(generator.choice(column) for column in columns[1:])
            parts.append(f"{opener} {rest}")
        blocks.append(" ".join(parts))
    return "\n\n".join(blocks)


NAMES = [
    "Данил", "Роман", "Лев", "Ильдар", "Николай", "Данила", "Семен",
    "Самир", "Тамерлан", "Святослав", "Герман", "Назар", "Степан",
    "Леонид", "Артём", "Максим", "Кирилл", "Егор", "Тимур", "Пётр",
]
SURNAME_BASES = [
    "Фуц", "Фец", "Шолод", "Тачас", "Мугод", "Таб", "Черев", "Тифом",
    "Гуз", "Наб", "Семид", "Баш", "Кун", "Гид", "Саб", "Ков", "Мор",
]
SURNAME_ENDINGS = ["ий", "як", "ич", "ян", "ко", "ский", "ин"]


def random_fio(generator: random.Random | None = None) -> str:
    """Генерирует правдоподобное ФИО: имя, инициал, фамилия."""
    generator = generator or random
    name = generator.choice(NAMES)
    initial = generator.choice("АБВГДЕЖЗИКЛМНОПРСТ")
    surname = generator.choice(SURNAME_BASES) + generator.choice(SURNAME_ENDINGS)
    return f"{name} {initial}. {surname}"


PUSHKIN = (
    "Мороз и солнце; день чудесный!\n"
    "Ещё ты дремлешь, друг прелестный —\n"
    "Пора, красавица, проснись:\n"
    "Открой сомкнуты негой взоры\n"
    "Навстречу северной Авроры,\n"
    "Звездою севера явись!\n"
    "Вечор, ты помнишь, вьюга злилась,\n"
    "На мутном небе мгла носилась;\n"
    "Луна, как бледное пятно,\n"
    "Сквозь тучи мрачные желтела,\n"
    "И ты печальная сидела —\n"
    "А нынче... погляди в окно:\n"
    "Под голубыми небесами\n"
    "Великолепными коврами,\n"
    "Блестя на солнце, снег лежит;\n"
    "Прозрачный лес один чернеет,\n"
    "И ель сквозь иней зеленеет,\n"
    "И речка подо льдом блестит."
)


def build_markov_model(text: str, order: int) -> dict[str, dict[str, int]]:
    """Марковская цепь порядка ``order`` по символам текста."""
    model: dict[str, Counter] = {}
    for index in range(len(text) - order):
        prefix = text[index:index + order]
        model.setdefault(prefix, Counter())[text[index + order]] += 1
    return {prefix: dict(counter) for prefix, counter in model.items()}


def generate_markov_text(model: dict[str, dict[str, int]], order: int,
                         length: int, seed: int | None = None) -> str:
    generator = random.Random(seed)
    starts = [prefix for prefix in model if prefix[:1].isupper()] or list(model)
    prefix = generator.choice(starts)
    result = [prefix]
    for _ in range(length):
        frequencies = model.get(prefix)
        if not frequencies:
            prefix = generator.choice(starts)
            result.append(" " + prefix)
            continue
        symbols = list(frequencies)
        weights = list(frequencies.values())
        char = generator.choices(symbols, weights=weights)[0]
        result.append(char)
        prefix = prefix[1:] + char
    return "".join(result)


def bpe_learn(text: str, merges_count: int) -> list[tuple[str, str]]:
    """Изучает пары символов BPE (упрощённая версия без служебных символов)."""
    symbols = list(text)
    merges: list[tuple[str, str]] = []
    for _ in range(merges_count):
        pairs = Counter(zip(symbols, symbols[1:]))
        if not pairs:
            break
        (left, right), frequency = pairs.most_common(1)[0]
        if frequency < 2:
            break
        merges.append((left, right))
        merged: list[str] = []
        index = 0
        while index < len(symbols):
            if (index < len(symbols) - 1
                    and symbols[index] == left and symbols[index + 1] == right):
                merged.append(left + right)
                index += 2
            else:
                merged.append(symbols[index])
                index += 1
        symbols = merged
    return merges


def bpe_encode(text: str, merges: list[tuple[str, str]]) -> list[str]:
    symbols = list(text)
    for left, right in merges:
        merged: list[str] = []
        index = 0
        while index < len(symbols):
            if (index < len(symbols) - 1
                    and symbols[index] == left and symbols[index + 1] == right):
                merged.append(left + right)
                index += 2
            else:
                merged.append(symbols[index])
                index += 1
        symbols = merged
    return symbols


def task_6() -> None:
    print("6.1 Доклад:\n")
    print(make_report(seed=42))
    generator = random.Random(3)
    print("\n6.3 ФИО:")
    for _ in range(8):
        print(" ", random_fio(generator))
    model = build_markov_model(PUSHKIN, order=3)
    print("\n6.4 Текст по цепи Маркова (префикс 3):")
    print(generate_markov_text(model, 3, 180, seed=11))
    merges = bpe_learn(PUSHKIN, 30)
    tokens = bpe_encode(PUSHKIN, merges)
    print(f"\n6.5 BPE: {len(PUSHKIN)} символов -> {len(tokens)} токенов, "
          f"слияний: {len(merges)}")


# =========================================================================
# 7. Движок для текстовых игр
# =========================================================================

GAME_SOURCE = """# Начало лабиринта
@start
Вы в начале лабиринта. Сможете ли из него выбраться?

1. Проход на запад -> room2
2. Проход на восток -> room3

# Комната №2
@room2
Вы находитесь в комнате №2. Пахнет сыростью.

1. Проход на запад -> room4
2. Проход на восток -> start

# Комната №3
@room3
Вы находитесь в комнате №3. Здесь темно.

1. Проход на север -> room4
2. Вернуться назад -> start

# Комната №4
@room4
Тупик, но в стене есть дверь.

1. Открыть дверь и выйти -> end
"""

TITLE_RE = re.compile(r"^#\s+(?P<title>.+?)\s*$")
LABEL_RE = re.compile(r"^@(?P<label>[\w-]+)\s*$")
ACTION_RE = re.compile(
    r"^(?P<number>\d+)\.\s+(?P<text>.+?)\s*->\s*(?P<target>[\w-]+)\s*$"
)


@dataclass
class Action:
    text: str
    target: str


@dataclass
class Room:
    title: str
    label: str
    description: list[str]
    actions: list[Action]

    def add_paragraph(self, line: str) -> None:
        if self.description and not line.strip():
            return
        self.description.append(line.strip())


@dataclass
class Game:
    start: str
    rooms: dict[str, Room]

    def play(self, choice_provider=None) -> None:
        """Игровой цикл; choice_provider нужен для автотестов."""
        label = self.start
        while True:
            room = self.rooms.get(label)
            if room is None:
                print("\n[конец игры]")
                return
            print(f"\n{room.title}\n")
            print(" ".join(room.description))
            if not room.actions:
                print("\n[конец игры]")
                return
            for number, action in enumerate(room.actions, start=1):
                print(f"{number}. {action.text}.")
            if choice_provider is not None:
                choice = choice_provider(len(room.actions))
            else:
                raw = input("\n> ").strip()
                if not raw.isdigit():
                    print("Введите номер действия.")
                    continue
                choice = int(raw)
            if not 1 <= choice <= len(room.actions):
                print("Нет такого действия.")
                continue
            label = room.actions[choice - 1].target
            if label == "end":
                print("\nВы выбрались из лабиринта. Победа!")
                return


def parse_game(text: str) -> Game:
    """Построчный разбор игрового мира (регулярные выражения)."""
    start = ""
    rooms: dict[str, Room] = {}
    current: Room | None = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()

        title_match = TITLE_RE.match(line)
        if title_match:
            current = Room(title_match.group("title"), "", [], [])
            continue

        label_match = LABEL_RE.match(line)
        if label_match and current is not None:
            current.label = label_match.group("label")
            rooms[current.label] = current
            if current.label == "start":
                start = "start"
            continue

        action_match = ACTION_RE.match(line)
        if action_match and current is not None:
            current.actions.append(
                Action(action_match.group("text"), action_match.group("target"))
            )
            continue

        if current is not None:
            current.add_paragraph(line)

    return Game(start=start or next(iter(rooms)), rooms=rooms)


def game_to_dot(game: Game) -> str:
    """Представление графа игрового мира на языке Dot."""
    lines = ["digraph game {", '    rankdir="LR";', '    node [shape=box];']
    for label, room in game.rooms.items():
        lines.append(f'    "{label}" [label="{room.title}"];')
    for room in game.rooms.values():
        for action in room.actions:
            lines.append(
                f'    "{room.label}" -> "{action.target}" [label="{action.text}"];'
            )
    lines.append("}")
    return "\n".join(lines)


def find_dead_ends(game: Game) -> list[str]:
    """Комнаты, из которых нельзя дойти до финала."""
    targets = {action.target for room in game.rooms.values() for action in room.actions}
    finals = {
        label for label, room in game.rooms.items()
        if not room.actions or "end" in {action.target for action in room.actions}
    }
    finals |= {label for label in targets if label not in game.rooms}

    reverse: dict[str, set[str]] = {label: set() for label in game.rooms}
    for room in game.rooms.values():
        for action in room.actions:
            if action.target in reverse:
                reverse[action.target].add(room.label)

    good = set(finals)
    stack = list(finals)
    while stack:
        label = stack.pop()
        for previous in reverse.get(label, ()):
            if previous not in good:
                good.add(previous)
                stack.append(previous)
    return sorted(set(game.rooms) - good)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <style>body{{font-family:sans-serif;max-width:40em;margin:2em auto}}</style>
</head>
<body>
  <h1>{title}</h1>
  <p>{description}</p>
  <ol>{links}</ol>
</body>
</html>
"""


def export_html(game: Game, directory: str | os.PathLike[str]) -> None:
    """Генерирует статический HTML-сайт с игрой."""
    target = Path(directory)
    target.mkdir(parents=True, exist_ok=True)
    for label, room in game.rooms.items():
        links = "".join(
            f'<li><a href="{action.target}.html">{action.text}</a></li>'
            for action in room.actions
        )
        page = HTML_TEMPLATE.format(
            title=room.title, description=" ".join(room.description), links=links
        )
        (target / f"{label}.html").write_text(page, encoding="utf-8")
    (target / "index.html").write_text(
        HTML_TEMPLATE.format(
            title=game.rooms[game.start].title,
            description=" ".join(game.rooms[game.start].description),
            links="".join(
                f'<li><a href="{action.target}.html">{action.text}</a></li>'
                for action in game.rooms[game.start].actions
            ),
        ),
        encoding="utf-8",
    )


def task_7() -> None:
    game = parse_game(GAME_SOURCE)
    print(f"7.1 комнат: {len(game.rooms)}")
    game.play(choice_provider=lambda count: min(1, count))
    print("\n7.3 Dot:\n" + game_to_dot(game))
    print(f"\n7.5 Тупики: {find_dead_ends(game) or 'нет'}")


# =========================================================================
# 8. Утилиты командной строки
# =========================================================================


def build_ls_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="myls", description="Аналог ls")
    parser.add_argument("paths", nargs="*", default=["."])
    parser.add_argument("-a", "--all", action="store_true", help="скрытые файлы")
    parser.add_argument("-l", "--long", action="store_true", help="подробный вид")
    parser.add_argument("-r", "--reverse", action="store_true", help="обратный порядок")
    parser.add_argument("-t", "--time", action="store_true",
                        help="сортировка по времени")
    parser.add_argument("-R", "--recursive", action="store_true", help="рекурсивно")
    return parser


def _describe_entry(entry: os.DirEntry[str], long_format: bool) -> str:
    if not long_format:
        return entry.name
    info = entry.stat()
    kind = "d" if entry.is_dir() else "-"
    return f"{kind} {info.st_size:>10} {entry.name}"


def run_ls(args: argparse.Namespace) -> int:
    paths = args.paths or ["."]
    status = 0
    for path in paths:
        directory = Path(path)
        if not directory.is_dir():
            print(f"myls: {path}: не каталог", file=sys.stderr)
            status = 1
            continue
        with os.scandir(directory) as iterator:
            entries = [
                entry for entry in iterator
                if args.all or not entry.name.startswith(".")
            ]
        if args.time:
            entries.sort(key=lambda entry: entry.stat().st_mtime, reverse=True)
        else:
            entries.sort(key=lambda entry: entry.name.lower())
        if args.reverse:
            entries.reverse()
        print(f"\n{path}:")
        for entry in entries:
            print(_describe_entry(entry, args.long))
        if args.recursive:
            for entry in entries:
                if entry.is_dir():
                    nested = argparse.Namespace(**vars(args))
                    nested.paths = [entry.path]
                    run_ls(nested)
    return status


def directory_to_dot(root: str | os.PathLike[str]) -> str:
    """Дерево каталогов в формате Graphviz."""
    base = Path(root)
    lines = ["digraph tree {", '    node [shape=box, fontname="monospace"];']
    lines.append(f'    "{base.name or base}" [shape=folder];')

    def walk(directory: Path) -> None:
        try:
            children = sorted(directory.iterdir(), key=lambda item: item.name)
        except PermissionError:
            return
        for child in children:
            node_id = f"{directory.name}/{child.name}"
            shape = "folder" if child.is_dir() else "note"
            lines.append(f'    "{node_id}" [shape={shape}];')
            lines.append(f'    "{directory.name}" -> "{node_id}";')
            if child.is_dir():
                walk(child)

    walk(base)
    lines.append("}")
    return "\n".join(lines)


def build_quotes_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="smartquotes",
                                     description="Кавычки-ёлочки в Markdown")
    parser.add_argument("file", nargs="?", help="файл; без файла — stdin")
    return parser


def smart_quotes(text: str) -> str:
    """Заменяет парные прямые кавычки на «ёлочки», не трогая код."""
    parts = re.split(r"(```.*?```)", text, flags=re.S)
    for index, part in enumerate(parts):
        if part.startswith("```"):
            continue
        chunks = re.split(r"(`[^`]*`)", part)
        for chunk_index, chunk in enumerate(chunks):
            if chunk.startswith("`") and chunk.endswith("`") and len(chunk) > 1:
                continue
            result: list[str] = []
            opening = True
            for char in chunk:
                if char == '"':
                    result.append("«" if opening else "»")
                    opening = not opening
                else:
                    result.append(char)
            chunks[chunk_index] = "".join(result)
        parts[index] = "".join(chunks)
    return "".join(parts)


def run_quotes(args: argparse.Namespace) -> int:
    if args.file:
        source = Path(args.file).read_text(encoding="utf-8")
    else:
        source = sys.stdin.read()
    sys.stdout.write(smart_quotes(source))
    return 0


# =========================================================================
# Точка входа
# =========================================================================


def demo_2() -> None:
    task_2_1()
    task_2_2()
    task_2_3()
    task_2_4()
    task_2_5()


TASKS = {
    "1": check_pep8,
    "2": demo_2,
    "3": task_3,
    "4": task_4,
    "5": task_5,
    "6": task_6,
    "7": task_7,
    "8": lambda: print("8.x: утилиты запускаются отдельно — см. --help"),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Практическое занятие №2")
    parser.add_argument("--task", choices=sorted(TASKS), help="номер раздела")
    parser.add_argument("--pep8", action="store_true", help="проверка PEP 8")
    parser.add_argument("--game", action="store_true", help="текстовая игра")
    args = parser.parse_args(argv)

    if args.pep8:
        check_pep8()
        return 0
    if args.game:
        parse_game(GAME_SOURCE).play()
        return 0

    if args.task:
        TASKS[args.task]()
        return 0

    for name in sorted(TASKS):
        print("\n" + "=" * 70)
        print(f"Задание {name}")
        print("=" * 70)
        TASKS[name]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
