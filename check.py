"""Проверка примеров через командную строку."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TESTS = ROOT / "tests"


def check_layout():
    """Проверить комплект файлов этапа перед запуском тестов."""
    required = (
        ".gitignore",
        "src/assembler.py",
        "src/machine.py",
        "tests/specification.asm",
        "tests/expected.txt",
        "run.sh",
        "tests/expected_bytes.txt",
        "src/paths.py",
        "interpreter.py",
        "src/interpreter.py",
        "tests/copy.asm",
        "tests/roots.asm",
    )
    for name in required:
        if not (ROOT / name).is_file():
            raise SystemExit(f"Отсутствует файл {name}.")


def run(script, *args):
    """Запустить CLI с тестовыми аргументами и вернуть stdout."""
    process = subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / script), *map(str, args)],
        capture_output=True, encoding="utf-8"
    )
    if process.returncode:
        raise SystemExit(process.stderr)
    return process.stdout


def check_memory(directory, name, start, end, expected):
    """Сравнить строки CSV с ожидаемыми адресами и значениями."""
    binary = directory / (name + ".bin")
    dump = directory / (name + ".csv")
    run("assembler.py", TESTS / (name + ".asm"), binary)
    run("interpreter.py", binary, dump, start, end)
    with dump.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    wanted = [["address", "value"]] + [[str(i), str(expected.get(i, 0))]
                                      for i in range(start, end + 1)]
    if rows != wanted:
        raise SystemExit(f"Содержимое {name}.csv отличается от ожидаемого.")
    print(f"{name}.csv")
    print(dump.read_text(encoding="utf-8"), end="")


def check(directory):
    """Сверить результат запуска с эталоном текущего этапа."""
    binary = directory / "program.bin"
    output = run("assembler.py", TESTS / "specification.asm", binary, "--test")
    print(output, end="")
    expected = (TESTS / "expected_bytes.txt").read_text(encoding="utf-8")
    if output != "Размер двоичного файла: 33 байт\n" + expected:
        raise SystemExit("Тестовый вывод отличается от спецификации.")
    values = expected.replace(",", " ").split()
    if binary.read_bytes() != bytes(int(value, 16) for value in values):
        raise SystemExit("Байты в файле отличаются от спецификации.")

    copied = {200: 7, 201: 18, 202: 31, 210: 7, 211: 18, 212: 31}
    check_memory(directory, "copy", 200, 212, copied)
    roots = {210: 0, 211: 9, 212: 1.4142135623730951}
    check_memory(directory, "roots", 210, 212, roots)


if __name__ == "__main__":
    check_layout()
    with tempfile.TemporaryDirectory() as temporary:
        check(Path(temporary))
    print("Проверка пройдена.")
