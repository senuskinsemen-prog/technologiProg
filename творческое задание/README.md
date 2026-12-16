# Лабораторная работа: блокчейн-клиент на ООП

Студент: **Сенюшкин Семён**, группа ОКБП-401ИТМП.

Клиент блокчейн-сети на ООП: создаёт блок с фамилией и группой, майнит его
и отправляет преподавательскому серверу.

## Состав

```
творческое задание/
├── student_client_Senyushkin_Semen.py  # решение
├── zadanie_blockchain_oop.docx         # задание
└── README.md
```

## Реализованные методы

* `Block.calc_hash()` — SHA-256 от `self.header()` в UTF-8.
* `Block.mine()` — Proof-of-Work: nonce подбирается до четырёх ведущих нулей.
* `Block.to_dict()` — поля блока в формате сервера.
* `StudentClient.create_block()` — объект `Block` с позиционными аргументами
  (`index`, `surname`, `group`, `prev_hash`) и именованным `message`.
* `StudentClient.submit()` — POST `/add_block` и возврат статуса с JSON.

Остальные методы каркаса не изменялись, формат заголовка блока прежний.

## Запуск

```bash
pip install requests
python student_client_Senyushkin_Semen.py
```

Нужен запущенный `teacher_server.py` (порт 5000); сервер находится
автоматически, адрес можно указать вручную.
