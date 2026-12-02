"""Проверка примеров через командную строку."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TESTS = ROOT / "tests"


def run(script, *args):
    """Запустить CLI с тестовыми аргументами и вернуть stdout."""
    process = subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / script), *map(str, args)],
        capture_output=True, encoding="utf-8"
    )
    if process.returncode:
        raise SystemExit(process.stderr)
    return process.stdout


def check(directory):
    """Сверить результат запуска с эталоном текущего этапа."""
    output = run(
        "assembler.py", TESTS / "specification.asm",
        directory / "program.bin", "--test"
    )
    print(output, end="")
    if output != (TESTS / "expected.txt").read_text(encoding="utf-8"):
        raise SystemExit("Поля команд отличаются от спецификации.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temporary:
        check(Path(temporary))
    print("Проверка пройдена.")
