"""Задание 7. Атака 51%.

Если один участник контролирует больше половины вычислительной мощности
сети, он может переписать историю транзакций.
"""

THRESHOLD = 0.5


def is_threat(share):
    """True, если доля мощности строго больше порога."""
    return share > THRESHOLD


def verdict(share):
    if is_threat(share):
        return "УГРОЗА (возможна атака 51%)"
    return "безопасно"


def run():
    for share in (0.3, 0.49, 0.5, 0.51, 0.6):
        print("Доля мощности {:>5.0%}: {}".format(share, verdict(share)))
    print("\nПорог безопасности: доля мощности не более {:.0%}".format(
        THRESHOLD))
