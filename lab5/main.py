"""Точка входа: запускает все 15 заданий лабораторной работы по порядку."""

import importlib

TASKS_COUNT = 15


def main():
    for number in range(1, TASKS_COUNT + 1):
        module = importlib.import_module("tasks.task{:02d}".format(number))
        print("\n" + "=" * 64)
        print("Задание {}".format(number))
        print("=" * 64)
        module.run()


if __name__ == "__main__":
    main()
