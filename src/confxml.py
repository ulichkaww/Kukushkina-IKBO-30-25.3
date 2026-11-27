"""Командная строка: перевод учебного конфигурационного языка в XML.

Пример запуска::

    python src/confxml.py --input examples/web_server.conf
"""

import argparse
import sys

from errors import ConfigError
from translator import translate

EXIT_OK = 0
EXIT_ERROR = 1
FILE_ENCODING = "utf-8-sig"
OUTPUT_ENCODING = "utf-8"


def build_argument_parser():
    """Описание параметров командной строки."""
    parser = argparse.ArgumentParser(
        prog="confxml",
        description="Переводит текст на учебном конфигурационном языке "
                    "в XML и выводит результат в стандартный вывод.")
    parser.add_argument(
        "-i", "--input", required=True, metavar="ФАЙЛ",
        help="путь к файлу с описанием конфигурации")
    return parser


def read_source(path):
    """Прочитать входной файл; ошибки чтения — ConfigError."""
    try:
        with open(path, encoding=FILE_ENCODING) as file:
            return file.read()
    except FileNotFoundError as err:
        raise ConfigError(f"файл не найден: {path}") from err
    except IsADirectoryError as err:
        raise ConfigError(f"{path} — папка, нужен файл") from err
    except UnicodeDecodeError as err:
        raise ConfigError(f"файл {path} не в кодировке UTF-8") from err
    except OSError as err:
        raise ConfigError(f"не удалось прочитать {path}: {err}") from err


def configure_streams():
    """Включить UTF-8 для вывода, чтобы русский текст не искажался."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding=OUTPUT_ENCODING)


def main(argv=None):
    """Точка входа: вернуть код завершения (0 — успех)."""
    configure_streams()
    arguments = build_argument_parser().parse_args(argv)
    try:
        print(translate(read_source(arguments.input)))
    except ConfigError as err:
        print(f"ошибка: {err}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
