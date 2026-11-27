"""Построение дерева программы из дерева разбора lark."""

import re

from lark import Transformer, v_args

from ast_nodes import Array, ConstRef, Definition, Number, String
from errors import ConfigError

INVALID_XML_CHARS = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")


@v_args(inline=True)
class AstBuilder(Transformer):
    """Преобразует дерево lark в список объявлений констант."""

    def start(self, *definitions):
        """Вся программа: список объявлений."""
        return list(definitions)

    def definition(self, name, value):
        """Объявление константы."""
        return Definition(str(name), value, name.line, name.column)

    def number(self, token):
        """Число; знак + и ведущий нуль 0 допустимы по грамматике."""
        return Number(int(token))

    def string(self, token):
        """Строка без апострофов; недопустимые для XML символы — ошибка."""
        if INVALID_XML_CHARS.search(token):
            raise ConfigError(
                f"строка {token.line}, столбец {token.column}: "
                "в строке есть символ, недопустимый в XML")
        return String(str(token)[1:-1])

    def array(self, *items):
        """Массив значений."""
        return Array(list(items))

    def const_ref(self, name):
        """Вычисление константы ?(имя)."""
        return ConstRef(str(name), name.line, name.column)
