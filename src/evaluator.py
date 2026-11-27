"""Вычисление констант на этапе трансляции."""

from ast_nodes import Array, ConstRef, Definition
from errors import ConfigError


def lookup(ref, constants):
    """Значение константы по ссылке ?(имя); ошибка, если её нет."""
    if ref.name not in constants:
        raise ConfigError(
            f"строка {ref.line}, столбец {ref.column}: "
            f"константа '{ref.name}' не объявлена")
    return constants[ref.name]


def resolve_value(node, constants):
    """Заменить все ?(имя) в значении (в том числе вложенные) значениями."""
    if isinstance(node, ConstRef):
        return lookup(node, constants)
    if isinstance(node, Array):
        return Array([resolve_value(item, constants) for item in node.items])
    return node


def resolve(definitions):
    """Вычислить константы по порядку объявления.

    Возвращает объявления, в которых нет ссылок ?(имя). Использовать
    константу можно только после её объявления; повторное объявление
    имени считается ошибкой.
    """
    constants = {}
    result = []
    for definition in definitions:
        if definition.name in constants:
            raise ConfigError(
                f"строка {definition.line}, столбец {definition.column}: "
                f"константа '{definition.name}' уже объявлена")
        value = resolve_value(definition.value, constants)
        constants[definition.name] = value
        result.append(Definition(definition.name, value, definition.line,
                                 definition.column))
    return result
