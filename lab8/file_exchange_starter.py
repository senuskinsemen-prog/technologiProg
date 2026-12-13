"""Практическая работа №8. Файловая почта: поиск, сортировка и обмен файлами.

Вариант 1. Каркас заполнен полностью: все TODO 1-5 реализованы.

Команды:
    python file_exchange_starter.py prepare
    python file_exchange_starter.py scan --pattern "*.txt"
    python file_exchange_starter.py pack --file notes.txt --sender team_A --recipient team_B
    python file_exchange_starter.py receive --package путь.zip --recipient team_B
    python file_exchange_starter.py report
"""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "workspace"
DATA = WORK / "data"
OUTBOX = WORK / "outbox"
INBOX = WORK / "inbox"

CHUNK_SIZE = 4096


def prepare() -> None:
    """Создать учебные файлы. Эта функция уже готова."""
    for folder in (DATA, OUTBOX, INBOX, DATA / "nested"):
        folder.mkdir(parents=True, exist_ok=True)
    samples = {
        DATA / "notes.txt": "Заметка: основы файловой системы\nUTF-8: привет!\n",
        DATA / "log.txt": "2026-01-10;start\n2026-01-10;finish\n",
        DATA / "nested" / "task.txt": "Задание для соседней команды\n",
    }
    for path, content in samples.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")
    bin_path = DATA / "sample.bin"
    if not bin_path.exists():
        bin_path.write_bytes(bytes([0, 1, 2, 254, 255]))
    print("Создана учебная структура:", WORK)


def scan_files(folder: Path, pattern: str = "*", min_size: int = 0) -> list[dict]:
    """Рекурсивный поиск с фильтрацией по шаблону и размеру."""
    result = []
    for file in folder.rglob("*"):
        if not file.is_file():
            continue
        info = file.stat()
        if not fnmatch.fnmatch(file.name, pattern):
            continue
        if info.st_size < min_size:
            continue
        result.append({
            "name": file.name,
            "relative_path": str(file.relative_to(folder)),
            "size_bytes": info.st_size,
            "modified": datetime.fromtimestamp(info.st_mtime).isoformat(timespec="seconds"),
        })
    result.sort(key=lambda item: (item["name"], item["relative_path"]))
    return result


def sha256_file(path: Path) -> str:
    """SHA-256 файла, чтение блоками по 4096 байт."""
    hasher = hashlib.sha256()
    with path.open("rb") as file:
        while True:
            chunk = file.read(CHUNK_SIZE)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def create_package(source: Path, sender: str, recipient: str,
                   outbox: Path = OUTBOX) -> Path:
    """Собрать ZIP с manifest.json и files/<имя_файла>."""
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError(source)
    if not sender.isidentifier() or not recipient.isidentifier():
        raise ValueError("Используйте имя из букв, цифр и _; первый символ — не цифра")

    outbox.mkdir(parents=True, exist_ok=True)
    manifest = {
        "version": 1,
        "sender": sender,
        "recipient": recipient,
        "filename": source.name,
        "size_bytes": source.stat().st_size,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": sha256_file(source),
    }

    package = outbox / f"{sender}__{recipient}__{source.stem}.zip"
    if package.exists():
        raise FileExistsError("Пакет с таким именем существует: " + str(package))

    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2)
    with ZipFile(package, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", manifest_text)
        archive.write(source, arcname="files/" + source.name)
    return package


def _check_name(name: str) -> None:
    """Имя внутри архива должно быть простым именем файла, без путей."""
    if not name or name != Path(name).name or name in {".", ".."}:
        raise ValueError("Недопустимое имя файла в манифесте: " + repr(name))
    if "/" in name or "\\" in name:
        raise ValueError("Имя файла не должно содержать разделителей пути")


def receive_package(package: Path, inbox: Path = INBOX,
                    recipient: Optional[str] = None) -> Path:
    """Проверить пакет и сохранить файл, не перезаписывая существующий."""
    inbox.mkdir(parents=True, exist_ok=True)
    with ZipFile(package, "r") as archive:
        manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        name = str(manifest["filename"])
        _check_name(name)

        if recipient is not None and manifest.get("recipient") != recipient:
            raise ValueError(
                "Пакет адресован команде {!r}, а не {!r}".format(
                    manifest.get("recipient"), recipient)
            )

        try:
            content = archive.read("files/" + name)
        except KeyError as error:
            raise ValueError("В архиве отсутствует файл: " + name) from error

        expected_size = int(manifest["size_bytes"])
        if len(content) != expected_size:
            raise ValueError(
                "Размер не совпадает: ожидался {}, получен {}".format(
                    expected_size, len(content))
            )

        actual_hash = hashlib.sha256(content).hexdigest()
        if actual_hash != manifest["sha256"]:
            raise ValueError(
                "Контрольная сумма не совпадает: файл повреждён или подменён"
            )

    destination = inbox / name
    try:
        with destination.open("xb") as output:
            output.write(content)
    except FileExistsError:
        raise FileExistsError("Файл уже существует: " + str(destination)) from None
    return destination


def save_report(items: list[dict], path: Path) -> None:
    """Сохранить отчёт CSV (дополнительное задание)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["name", "relative_path", "size_bytes", "modified"]
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(items)


def main() -> None:
    parser = argparse.ArgumentParser(description="Файловая почта (учебная практика)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prepare", help="Создать учебные файлы")
    scan = sub.add_parser("scan", help="Поиск файлов в workspace/data")
    scan.add_argument("--pattern", default="*", help="Например, *.txt")
    scan.add_argument("--min-size", type=int, default=0)
    pack = sub.add_parser("pack", help="Подготовить пакет для соседней команды")
    pack.add_argument("--file", default="notes.txt", help="Имя файла в workspace/data")
    pack.add_argument("--sender", required=True)
    pack.add_argument("--recipient", required=True)
    get = sub.add_parser("receive", help="Принять ZIP-пакет")
    get.add_argument("--package", required=True)
    get.add_argument("--recipient", required=True)
    sub.add_parser("report", help="Сохранить CSV-отчёт (дополнительное)")
    args = parser.parse_args()

    if args.command == "prepare":
        prepare()
    elif args.command == "scan":
        print(json.dumps(scan_files(DATA, args.pattern, args.min_size),
                         ensure_ascii=False, indent=2))
    elif args.command == "pack":
        file = DATA / args.file
        print("Создан пакет:", create_package(file, args.sender, args.recipient))
    elif args.command == "receive":
        print("Принято:", receive_package(Path(args.package), INBOX, args.recipient))
    else:
        save_report(scan_files(DATA), WORK / "report.csv")
        print("Отчёт:", WORK / "report.csv")


if __name__ == "__main__":
    main()
