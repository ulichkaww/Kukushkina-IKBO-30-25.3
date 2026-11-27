"""Тесты формата выходного XML."""

import unittest
import xml.etree.ElementTree as xml_tree

import helpers
from errors import ConfigError
from translator import translate

ROOT_PACKAGE = helpers.ROOT
HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n'


class DocumentTests(unittest.TestCase):
    """Структура XML-документа."""

    def test_empty_program(self):
        """Пустая конфигурация даёт пустой корневой элемент."""
        self.assertEqual(translate(""), HEAD + "<config />")

    def test_number(self):
        """Число записывается элементом number."""
        expected = HEAD + (
            '<config>\n  <constant name="a">\n'
            "    <number>5</number>\n  </constant>\n</config>")
        self.assertEqual(translate("(define a 5);"), expected)

    def test_string(self):
        """Строка записывается элементом string."""
        self.assertIn("<string>привет</string>",
                      translate("(define a 'привет');"))

    def test_sign_is_normalized(self):
        """Знак + не попадает в вывод, минус сохраняется."""
        text = translate("(define a {+5, -5, +0, -0});")
        self.assertIn("<number>5</number>", text)
        self.assertIn("<number>-5</number>", text)
        self.assertNotIn("+", text)

    def test_empty_array(self):
        """Пустой массив — пустой элемент array."""
        self.assertIn("<array />", translate("(define a {});"))

    def test_nested_array_indentation(self):
        """Вложенный массив записывается с отступами."""
        expected = HEAD + (
            '<config>\n  <constant name="a">\n    <array>\n'
            "      <array>\n        <number>1</number>\n      </array>\n"
            "    </array>\n  </constant>\n</config>")
        self.assertEqual(translate("(define a {{1}});"), expected)

    def test_constants_keep_order(self):
        """Элементы constant идут в порядке объявления."""
        root = xml_tree.fromstring(translate("(define b 1);(define a 2);"))
        self.assertEqual([c.get("name") for c in root], ["b", "a"])

    def test_declaration_line(self):
        """Первая строка вывода — объявление XML."""
        self.assertTrue(translate("").startswith(HEAD))


class EscapingTests(unittest.TestCase):
    """Экранирование и корректность XML."""

    def test_special_characters(self):
        """Символы <, > и & экранируются."""
        text = translate("(define a '<b>&\"x\"');")
        self.assertIn("&lt;b&gt;&amp;", text)
        root = xml_tree.fromstring(text)
        self.assertEqual(root[0][0].text, '<b>&"x"')

    def test_result_is_well_formed(self):
        """Любой результат разбирается стандартным XML-парсером."""
        text = "(define a {1, 'x', {'<'}});(define b ?(a));"
        root = xml_tree.fromstring(translate(text))
        self.assertEqual(len(root), 2)

    def test_control_character_rejected(self):
        """Символы, запрещённые в XML, дают ошибку."""
        with self.assertRaises(ConfigError):
            translate("(define a 'x\x0cy');")

    def test_tab_in_string_is_kept(self):
        """Табуляция в строке допустима."""
        root = xml_tree.fromstring(translate("(define a 'x\ty');"))
        self.assertEqual(root[0][0].text, "x\ty")


class ConstantInOutputTests(unittest.TestCase):
    """Вычисленные константы в готовом XML."""

    def test_value_substituted(self):
        """В XML попадает значение, а не ссылка."""
        text = translate("(define a 7);(define b {?(a)});")
        self.assertNotIn("?(", text)
        root = xml_tree.fromstring(text)
        self.assertEqual(root[1][0][0].text, "7")


if __name__ == "__main__":
    unittest.main()
