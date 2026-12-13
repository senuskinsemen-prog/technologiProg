# Практическая работа №8. Файловая почта

Поиск, сортировка и безопасный обмен файлами: учебная «почта» между двумя
командами. Отправитель собирает ZIP с `manifest.json`, получатель проверяет
имя, адресата, размер и SHA-256 и сохраняет файл без перезаписи.

## Состав

```
lab8/
├── file_exchange_starter.py   # заполненный каркас (TODO 1–5)
├── tamper_demo.py             # создание повреждённой копии пакета
├── test_selfcheck.py          # 5 автоматических проверок
├── zadanie_prakticheskaya_08.docx
└── README.md
```

## Запуск

Нужен Python 3.9+, интернет не требуется.

```bash
python file_exchange_starter.py prepare
python file_exchange_starter.py scan --pattern "*.txt"
python file_exchange_starter.py scan --pattern "*.txt" --min-size 100
python file_exchange_starter.py pack --file notes.txt --sender team_A --recipient team_B
python file_exchange_starter.py receive --package workspace/outbox/team_A__team_B__notes.zip --recipient team_B
python file_exchange_starter.py report
```

Проверка:

```bash
python -m unittest test_selfcheck.py -v
```

## Что сделано

**TODO 1 — поиск и сортировка.** `scan_files` обходит каталог через
`Path.rglob`, отбрасывает не-файлы, проверяет имя через `fnmatch.fnmatch`
и размер через `st_size`, затем сортирует по `(name, relative_path)`.
Команда `scan --pattern "*.txt"` показывает `log.txt`, `notes.txt`
и `nested/task.txt`, но не `sample.bin`.

**TODO 2 — SHA-256.** Файл читается блоками по 4096 байт в режиме `rb`;
цикл завершается на пустом `chunk`, хеш обновляется через `update`.

**TODO 3 — упаковка.** В манифест добавлено поле `sha256`; манифест
записывается в архив как `manifest.json` (`json.dumps` с `ensure_ascii=False`),
файл — под именем `files/<имя>`. Если пакет с таким именем уже есть,
выбрасывается `FileExistsError`.

**TODO 4 — приём.** До записи проверяются:
* имя — только простое имя файла, без `/`, `\`, `..`;
* адресат из манифеста совпадает с `--recipient`;
* длина содержимого равна `size_bytes`;
* SHA-256 содержимого совпадает с манифестом.

Любая ошибка — `ValueError`, файл не сохраняется. Запись идёт в режиме `xb`,
поэтому существующие данные не перезаписываются.

**TODO 5 — отчёт.** `report` сохраняет `report.csv` через `csv.DictWriter`
в кодировке `utf-8-sig`.

## Сценарий обмена

1. Команда A: `pack` → ZIP в `workspace/outbox`.
2. Команда B: `receive` со своим именем, файл появляется в `workspace/inbox`.
3. Сверка SHA-256 и команд `scan`/`report`.
4. `python tamper_demo.py путь_к_пакету.zip` создаёт `corrupted_*.zip`
   с изменённым байтом; приём такого пакета завершается `ValueError`,
   а исходный архив и `inbox` остаются нетронутыми.

## Результат самопроверки

```
test_01_scan_pattern ... ok
test_02_sha256 ... ok
test_03_exchange ... ok
test_04_corrupted_file_is_rejected ... ok
test_05_csv_report ... ok
Ran 5 tests — OK
```
