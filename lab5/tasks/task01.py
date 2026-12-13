"""Задание 1. Пропускная способность сети.

Задача: перевести TPS (транзакций в секунду) каждой сети в число транзакций
за час и определить самую быструю сеть.
"""

NETWORKS = {
    "Ethereum": 30,
    "Binance Smart Chain": 160,
    "Solana": 50000,
    "Polygon": 65,
    "Arbitrum": 40,
}

SECONDS_PER_HOUR = 3600


def throughput(networks, seconds=SECONDS_PER_HOUR):
    """Словарь: имя сети -> транзакций за `seconds` секунд."""
    return {name: tps * seconds for name, tps in networks.items()}


def leader(networks):
    """Имя сети с максимальной пропускной способностью."""
    return max(networks, key=networks.get)


def run():
    hourly = throughput(NETWORKS)
    print("Транзакций за час:")
    for name, total in sorted(hourly.items(), key=lambda item: item[1],
                              reverse=True):
        print("  {:<20}: {:>12,}".format(name, total))

    best = leader(hourly)
    print("\nСамая быстрая сеть: {} ({} транзакций/час)".format(
        best, hourly[best]))
