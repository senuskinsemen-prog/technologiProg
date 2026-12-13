"""Задание 11. Агрегация логов DeFi-протоколов.

Из списка пар (протокол, число запросов) строится сводка:
сумма по каждому протоколу, самый нагруженный протокол и общий итог.
"""

LOG = [
    ("uniswap", 7000),
    ("aave", 5000),
    ("uniswap", 5500),
    ("compound", 4500),
    ("aave", 3500),
]


def aggregate(log):
    """Словарь: протокол -> суммарное число запросов."""
    totals = {}
    for protocol, count in log:
        totals[protocol] = totals.get(protocol, 0) + count
    return totals


def run():
    totals = aggregate(LOG)
    print("Запросы по протоколам:")
    for protocol, count in sorted(totals.items(), key=lambda item: item[1],
                                  reverse=True):
        print("  {:<9}: {:>7,} запросов".format(protocol, count))

    busiest = max(totals, key=totals.get)
    print("\nСамый нагруженный протокол: {} ({:,})".format(
        busiest, totals[busiest]))
    print("Всего запросов: {:,}".format(sum(totals.values())))
