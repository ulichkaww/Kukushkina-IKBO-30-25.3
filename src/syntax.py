"""Синтаксический разбор текста с помощью lark и сообщения об ошибках."""

from lark import Lark
from lark.exceptions import (UnexpectedCharacters, UnexpectedInput,
                             UnexpectedToken, VisitError)

from ast_builder import AstBuilder
from errors import ConfigError
from grammar import GRAMMAR, TOKEN_NAMES

PARSER = Lark(GRAMMAR, parser="lalr")
END_TOKEN = "$END"
QUOTE = "'"


def expected_text(names):
    """Список ожидаемых элементов по-русски."""
    words = sorted({TOKEN_NAMES.get(name, name) for name in names or ()})
    return ", ".join(words)


def describe_token_error(err):
    """Сообщение о неожиданном токене или конце файла."""
    if err.token.type == END_TOKEN:
        return (f"неожиданный конец файла после строки {err.line}; "
                f"ожидалось: {expected_text(err.expected)}")
    return (f"строка {err.line}, столбец {err.column}: неожиданный "
            f"элемент '{err.token}'; ожидалось: "
            f"{expected_text(err.expected)}")


def describe_char_error(err):
    """Сообщение о символе, который нельзя прочитать."""
    place = f"строка {err.line}, столбец {err.column}"
    if err.char == QUOTE:
        return f"{place}: не закрыта строка (нет завершающего апострофа)"
    return (f"{place}: недопустимый символ {err.char!r}; "
            f"ожидалось: {expected_text(err.allowed)}")


def describe_error(err):
    """Сообщение о синтаксической ошибке по исключению lark."""
    if isinstance(err, UnexpectedCharacters):
        return describe_char_error(err)
    if isinstance(err, UnexpectedToken):
        return describe_token_error(err)
    return "синтаксическая ошибка"


def parse_text(text):
    """Разобрать текст конфигурации; вернуть список объявлений констант."""
    try:
        return AstBuilder().transform(PARSER.parse(text))
    except UnexpectedInput as err:
        raise ConfigError(describe_error(err)) from err
    except VisitError as err:
        raise err.orig_exc from err
