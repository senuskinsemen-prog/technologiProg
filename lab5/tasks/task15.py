"""Задание 15. Прогноз роста числа кубитов.

По известным поколениям процессоров считаются коэффициенты роста,
средний темп и прогноз следующего поколения.
"""

GENERATIONS = [127, 433, 1121]


def growth_rates(values):
    """Отношения соседних элементов: b / a."""
    return [later / earlier for earlier, later in zip(values, values[1:])]


def average_rate(values):
    rates = growth_rates(values)
    return sum(rates) / len(rates) if rates else 0.0


def forecast_next(values):
    """Прогноз следующего значения по среднему темпу роста."""
    return round(values[-1] * average_rate(values))


def run():
    rates = growth_rates(GENERATIONS)
    average = average_rate(GENERATIONS)
    print("Поколения кубитов: {}".format(GENERATIONS))
    print("Коэффициенты роста: {}".format(
        ", ".join("{:.2f}".format(rate) for rate in rates)))
    print("Средний темп роста: x{:.2f}".format(average))
    print("Прогноз следующего поколения: ~{} кубитов".format(
        forecast_next(GENERATIONS)))
