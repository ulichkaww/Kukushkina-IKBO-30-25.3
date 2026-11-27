"""Полная трансляция: текст конфигурации -> XML."""

from evaluator import resolve
from syntax import parse_text
from xml_writer import to_xml


def translate(text):
    """Преобразовать текст на учебном конфигурационном языке в XML."""
    return to_xml(resolve(parse_text(text)))
