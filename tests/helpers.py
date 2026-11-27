"""Общие вспомогательные средства тестов."""

import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
EXAMPLES = os.path.join(ROOT, "examples")
CLI = os.path.join(SRC, "confxml.py")
UTF8 = "utf-8"

sys.path.insert(0, SRC)


def temp_config(case, text, name="input.conf", encoding=UTF8):
    """Создать временный файл с текстом; удалится после теста."""
    folder = tempfile.TemporaryDirectory()
    case.addCleanup(folder.cleanup)
    path = os.path.join(folder.name, name)
    with open(path, "w", encoding=encoding, newline="") as file:
        file.write(text)
    return path


def run_cli(*args):
    """Запустить командную строку отдельным процессом."""
    env = dict(os.environ, PYTHONIOENCODING=UTF8)
    return subprocess.run(
        [sys.executable, CLI, *args], capture_output=True, text=True,
        encoding=UTF8, env=env, check=False)


def read_text(path):
    """Прочитать текстовый файл в UTF-8."""
    with open(path, encoding=UTF8) as file:
        return file.read()
