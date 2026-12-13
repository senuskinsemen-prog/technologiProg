"""Задание по массивам на данных блокчейн-сетей.

Демонстрируются базовые операции над массивами (списками):
преобразование элементов, поиск максимума, скользящее среднее,
агрегация пар «ключ — значение» и разворот массива на месте.
"""

TPS = [30, 160, 50000, 65, 40]
NAMES = ["Ethereum", "BSC", "Solana", "Polygon", "Arbitrum"]

SECONDS_PER_HOUR = 3600


def hourly_array(tps):
    """Новый массив: транзакций в час для каждого элемента TPS."""
    return [value * SECONDS_PER_HOUR for value in tps]


def max_index(arr):
    """Индекс и значение максимального элемента (без sorted/max)."""
    best_index = 0
    for index in range(1, len(arr)):
        if arr[index] > arr[best_index]:
            best_index = index
    return best_index, arr[best_index]


def moving_average(arr, window=3):
    """Скользящее среднее с окном `window`."""
    if window <= 0 or window > len(arr):
        return []
    return [
        sum(arr[i:i + window]) / window
        for i in range(len(arr) - window + 1)
    ]


def frequencies(pairs):
    """Сумма значений по ключам из массива пар."""
    result = {}
    for key, value in pairs:
        result[key] = result.get(key, 0) + value
    return result


def reverse_in_place(arr):
    """Разворот массива без создания нового (два указателя)."""
    left, right = 0, len(arr) - 1
    while left < right:
        arr[left], arr[right] = arr[right], arr[left]
        left += 1
        right -= 1
    return arr


def run():
    print("1) Транзакций за час:")
    for name, value in zip(NAMES, hourly_array(TPS)):
        print("   {:<8}: {:>12,}".format(name, value))

    index, value = max_index(TPS)
    print("\n2) Максимум в массиве TPS: {} (индекс {}, сеть {})".format(
        value, index, NAMES[index]))

    print("\n3) Скользящее среднее TPS (окно 3):")
    for value in moving_average(TPS):
        print("   {:>10.2f}".format(value))

    log = [("uniswap", 7000), ("aave", 5000), ("uniswap", 5500),
           ("compound", 4500), ("aave", 3500)]
    print("\n4) Сумма запросов по протоколам:")
    for key, value in frequencies(log).items():
        print("   {:<9}: {:>6,}".format(key, value))

    arr = [1, 2, 3, 4, 5]
    print("\n5) Разворот массива на месте: {} -> {}".format(
        [1, 2, 3, 4, 5], reverse_in_place(arr)))


if __name__ == "__main__":
    run()
