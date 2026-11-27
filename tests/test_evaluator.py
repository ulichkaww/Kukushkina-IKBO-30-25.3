"""Тесты вычисления констант на этапе трансляции."""

import unittest

import helpers
from ast_nodes import Array, Number, String
from errors import ConfigError
from evaluator import resolve
from syntax import parse_text

ROOT_PACKAGE = helpers.ROOT


def values(text):
    """Словарь имя -> вычисленное значение для текста конфигурации."""
    return {d.name: d.value for d in resolve(parse_text(text))}


def error_text(text):
    """Текст ошибки вычисления констант."""
    try:
        resolve(parse_text(text))
    except ConfigError as err:
        return str(err)
    return ""


class ReferenceTests(unittest.TestCase):
    """Подстановка значений вместо ?(имя)."""

    def test_number_reference(self):
        """Ссылка на число."""
        result = values("(define a 5);(define b ?(a));")
        self.assertEqual(result["b"], Number(5))

    def test_string_reference(self):
        """Ссылка на строку."""
        result = values("(define a 'hi');(define b ?(a));")
        self.assertEqual(result["b"], String("hi"))

    def test_reference_in_array(self):
        """Ссылка внутри массива."""
        result = values("(define a 1);(define b {?(a), 2});")
        self.assertEqual(result["b"], Array([Number(1), Number(2)]))

    def test_reference_in_nested_array(self):
        """Ссылка во вложенном массиве."""
        result = values("(define a 1);(define b {{?(a)}, {{?(a)}}});")
        self.assertEqual(result["b"], Array([
            Array([Number(1)]), Array([Array([Number(1)])])]))

    def test_array_constant_reference(self):
        """Константа-массив подставляется целиком."""
        result = values("(define a {1, 2});(define b {?(a), ?(a)});")
        inner = Array([Number(1), Number(2)])
        self.assertEqual(result["b"], Array([inner, inner]))

    def test_chain_of_references(self):
        """Цепочка констант: c -> b -> a."""
        text = "(define a 1);(define b ?(a));(define c ?(b));"
        self.assertEqual(values(text)["c"], Number(1))

    def test_constant_value_is_fixed_at_declaration(self):
        """Значение вычисляется в момент объявления."""
        text = "(define a 1);(define b {?(a)});(define c ?(b));"
        self.assertEqual(values(text)["c"], Array([Number(1)]))

    def test_order_is_preserved(self):
        """Порядок объявлений сохраняется."""
        names = [d.name for d in resolve(parse_text(
            "(define z 1);(define a 2);(define m 3);"))]
        self.assertEqual(names, ["z", "a", "m"])

    def test_no_references_left(self):
        """После вычисления ссылок на константы не остаётся."""
        result = values("(define a 1);(define b {?(a), {?(a)}});")
        self.assertNotIn("ConstRef", repr(result))


class ErrorTests(unittest.TestCase):
    """Смысловые ошибки."""

    def test_undefined_constant(self):
        """Константа не объявлена."""
        text = error_text("(define a ?(nope));")
        self.assertIn("'nope' не объявлена", text)
        self.assertIn("строка 1, столбец 13", text)

    def test_use_before_declaration(self):
        """Использовать константу до объявления нельзя."""
        text = "(define b ?(a));(define a 1);"
        self.assertIn("'a' не объявлена", error_text(text))

    def test_self_reference(self):
        """Константа не может ссылаться сама на себя."""
        self.assertIn("'a' не объявлена", error_text("(define a ?(a));"))

    def test_redeclaration(self):
        """Повторное объявление имени — ошибка."""
        text = error_text("(define a 1);\n(define a 2);")
        self.assertIn("'a' уже объявлена", text)
        self.assertIn("строка 2", text)

    def test_names_are_case_sensitive(self):
        """Имена различаются по регистру."""
        result = values("(define a 1);(define A 2);")
        self.assertEqual(result["A"], Number(2))
        self.assertIn("'A' не объявлена", error_text(
            "(define a 1);(define b ?(A));"))

    def test_undefined_in_nested_array(self):
        """Ошибка для неизвестной константы в глубине массива."""
        text = error_text("(define a {1, {2, ?(zzz)}});")
        self.assertIn("'zzz' не объявлена", text)


if __name__ == "__main__":
    unittest.main()
