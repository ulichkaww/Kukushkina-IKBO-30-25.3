"""Узлы дерева программы на учебном конфигурационном языке."""

from dataclasses import dataclass


@dataclass
class Number:
    """Целое число."""

    value: int


@dataclass
class String:
    """Строка (без обрамляющих апострофов)."""

    value: str


@dataclass
class Array:
    """Массив значений; элементы могут быть вложенными массивами."""

    items: list


@dataclass
class ConstRef:
    """Вычисление константы ?(имя); хранит место в тексте для ошибок."""

    name: str
    line: int
    column: int


@dataclass
class Definition:
    """Объявление константы (define имя значение);."""

    name: str
    value: object
    line: int
    column: int
