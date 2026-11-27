"""Запись результата трансляции в формате XML."""

import xml.etree.ElementTree as xml_tree

from ast_nodes import Array, Number

XML_DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>'
INDENT = "  "


def value_element(value):
    """XML-элемент для значения: number, string или array."""
    if isinstance(value, Array):
        element = xml_tree.Element("array")
        element.extend(value_element(item) for item in value.items)
        return element
    tag = "number" if isinstance(value, Number) else "string"
    element = xml_tree.Element(tag)
    element.text = str(value.value)
    return element


def to_xml(definitions):
    """Собрать XML-документ: корень config, по элементу constant на имя."""
    root = xml_tree.Element("config")
    for definition in definitions:
        constant = xml_tree.SubElement(root, "constant")
        constant.set("name", definition.name)
        constant.append(value_element(definition.value))
    xml_tree.indent(root, space=INDENT)
    body = xml_tree.tostring(root, encoding="unicode")
    return f"{XML_DECLARATION}\n{body}"
