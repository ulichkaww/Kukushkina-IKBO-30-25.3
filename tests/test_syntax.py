"""Тесты синтаксического разбора: числа, строки, массивы, имена и т. д."""

import unittest

import helpers
from ast_nodes import Array, ConstRef, Definition, Number, String
from errors import ConfigError
from syntax import parse_text

VALID_NUMBERS = {"0": 0, "+0": 0, "-0": 0, "7": 7, "+15": 15, "-120": -120,
                 "9007199254740993": 9007199254740993}
INVALID_NUMBERS = ["007", "01", "+", "-", "1.5", "--1", "+-1", "1e5", "0x1"]
VALID_NAMES = ["a", "Z", "A1", "abc123", "camelCase", "x9y"]
INVALID_NAMES = ["1a", "_a", "a_b", "a-b", "имя", "a.b"]
ROOT_PACKAGE = helpers.ROOT


def value_of(text):
    """Значение, разобранное из объявления (define x <text>);."""
    return parse_text(f"(define x {text});")[0].value


def fails(text):
    """Вызывает ли разбор текста ConfigError."""
    try:
        parse_text(text)
    except ConfigError:
        return True
    return False


class NumberTests(unittest.TestCase):
    """Числа [+-]?([1-9][0-9]*|0)."""

    def test_valid_numbers(self):
        """Допустимые записи чисел."""
        for text, expected in VALID_NUMBERS.items():
            with self.subTest(text=text):
                self.assertEqual(value_of(text), Number(expected))

    def test_invalid_numbers(self):
        """Недопустимые записи чисел отвергаются."""
        for text in INVALID_NUMBERS:
            with self.subTest(text=text):
                self.assertTrue(fails(f"(define x {text});"))


class StringTests(unittest.TestCase):
    """Строки в апострофах."""

    def test_simple_string(self):
        """Обычная строка без апострофов."""
        self.assertEqual(value_of("'abc'"), String("abc"))

    def test_empty_string(self):
        """Пустая строка допустима."""
        self.assertEqual(value_of("''"), String(""))

    def test_cyrillic_and_spaces(self):
        """Русский текст и пробелы сохраняются."""
        self.assertEqual(value_of("'Это  строка'"), String("Это  строка"))

    def test_double_quote_inside(self):
        """Двойная кавычка внутри строки — не комментарий."""
        self.assertEqual(value_of("'say \"hi\"'"), String('say "hi"'))

    def test_special_symbols(self):
        """Символы разметки сохраняются как текст."""
        self.assertEqual(value_of("'{1, 2} ?(x);'"), String("{1, 2} ?(x);"))

    def test_unclosed_string(self):
        """Строка без закрывающего апострофа — ошибка."""
        self.assertTrue(fails("(define x 'abc);"))

    def test_multiline_string(self):
        """Строка не может занимать несколько строк."""
        self.assertTrue(fails("(define x 'ab\ncd');"))

    def test_control_character(self):
        """Недопустимый для XML символ в строке — ошибка."""
        self.assertTrue(fails("(define x 'a\x01b');"))


class ArrayTests(unittest.TestCase):
    """Массивы { значение, значение, ... }."""

    def test_empty_array(self):
        """Пустой массив допустим."""
        self.assertEqual(value_of("{}"), Array([]))

    def test_one_element(self):
        """Массив из одного элемента."""
        self.assertEqual(value_of("{5}"), Array([Number(5)]))

    def test_mixed_values(self):
        """В массиве могут быть числа и строки."""
        self.assertEqual(value_of("{1, 'a', -2}"),
                         Array([Number(1), String("a"), Number(-2)]))

    def test_nested_arrays(self):
        """Массивы могут быть вложены друг в друга."""
        expected = Array([Number(1), Array([Number(2), Array([Number(3)])])])
        self.assertEqual(value_of("{1, {2, {3}}}"), expected)

    def test_whitespace_and_newlines(self):
        """Пробелы и переводы строк между элементами допустимы."""
        text = "{\n  1,\n\t'a' ,\n  {2}\n}"
        self.assertEqual(value_of(text),
                         Array([Number(1), String("a"), Array([Number(2)])]))

    def test_no_spaces(self):
        """Пробелы не обязательны."""
        self.assertEqual(value_of("{1,2}"), Array([Number(1), Number(2)]))

    def test_broken_arrays(self):
        """Лишняя запятая, пропущенная запятая и скобки — ошибки."""
        for text in ["{1,}", "{,1}", "{1 2}", "{1, 2", "1, 2}", "{{}",
                     "{1,,2}", "[1, 2]", "(1, 2)"]:
            with self.subTest(text=text):
                self.assertTrue(fails(f"(define x {text});"))


class NameTests(unittest.TestCase):
    """Имена [a-zA-Z][a-zA-Z0-9]*."""

    def test_valid_names(self):
        """Допустимые имена констант."""
        for name in VALID_NAMES:
            with self.subTest(name=name):
                result = parse_text(f"(define {name} 1);")
                self.assertEqual(result[0].name, name)

    def test_invalid_names(self):
        """Недопустимые имена отвергаются."""
        for name in INVALID_NAMES:
            with self.subTest(name=name):
                self.assertTrue(fails(f"(define {name} 1);"))

    def test_define_as_name(self):
        """Слово define можно использовать как имя."""
        self.assertEqual(parse_text("(define define 1);")[0].name, "define")


class CommentTests(unittest.TestCase):
    """Однострочные комментарии, начинающиеся с двойной кавычки."""

    def test_comment_line(self):
        """Комментарий на отдельной строке игнорируется."""
        text = '" Это однострочный комментарий\n(define x 1);'
        self.assertEqual(parse_text(text),
                         [Definition("x", Number(1), 2, 9)])

    def test_comment_after_statement(self):
        """Комментарий после объявления."""
        self.assertEqual(len(parse_text("(define x 1); \" заметка")), 1)

    def test_comment_inside_array(self):
        """Комментарий между элементами массива."""
        text = "{1, \" первый\n 2}"
        self.assertEqual(value_of(text), Array([Number(1), Number(2)]))

    def test_comment_with_apostrophe(self):
        """Апостроф внутри комментария не начинает строку."""
        self.assertEqual(len(parse_text("\" it's a note\n(define x 1);")), 1)

    def test_comment_at_end_without_newline(self):
        """Комментарий в последней строке без перевода строки."""
        self.assertEqual(parse_text("\" только комментарий"), [])

    def test_comment_with_symbols(self):
        """В комментарии допустимы любые символы."""
        self.assertEqual(parse_text("\" (define x ?(y)) {1,;"), [])

    def test_crlf_line_endings(self):
        """Файл с переводами строк Windows разбирается."""
        text = "\" c\r\n(define x 1);\r\n\" d\r\n(define y 2);\r\n"
        self.assertEqual([d.name for d in parse_text(text)], ["x", "y"])


class ConstantSyntaxTests(unittest.TestCase):
    """Объявление (define имя значение); и вычисление ?(имя)."""

    def test_empty_program(self):
        """Пустой текст — пустая программа."""
        self.assertEqual(parse_text(""), [])
        self.assertEqual(parse_text("  \n\n"), [])

    def test_several_definitions(self):
        """Несколько объявлений идут в порядке записи."""
        names = [d.name for d in parse_text("(define a 1);(define b 2);")]
        self.assertEqual(names, ["a", "b"])

    def test_definition_position(self):
        """Объявление помнит строку и столбец имени."""
        result = parse_text("\n(define abc 1);")
        self.assertEqual((result[0].line, result[0].column), (2, 9))

    def test_const_reference(self):
        """Вычисление константы разбирается в ConstRef."""
        self.assertEqual(value_of("?(y)"), ConstRef("y", 1, 13))

    def test_spaces_inside_reference(self):
        """Пробелы внутри ?( имя ) допустимы."""
        self.assertEqual(value_of("?( y )").name, "y")

    def test_reference_in_array(self):
        """Вычисление константы внутри массива."""
        items = value_of("{?(a), {?(b)}}").items
        self.assertEqual(items[0].name, "a")
        self.assertEqual(items[1].items[0].name, "b")

    def test_broken_definitions(self):
        """Нарушения формата объявления — ошибки."""
        for text in ["(define x 1)", "(define x 1;", "(define x);",
                     "(define 1);", "define x 1;", "(define x 1) ;;",
                     "(definex 1);", "(define x 1)(define y 2);",
                     "(Define x 1);", "(define x 1); 5"]:
            with self.subTest(text=text):
                self.assertTrue(fails(text))

    def test_broken_references(self):
        """Нарушения формата вычисления константы — ошибки."""
        for text in ["?x", "?(1)", "?()", "?(x", "? (x)", "?(x y)", "?(_x)"]:
            with self.subTest(text=text):
                self.assertTrue(fails(f"(define z {text});"))

    def test_bare_value_not_allowed(self):
        """Значение вне объявления не допускается."""
        self.assertTrue(fails("42"))


class ErrorMessageTests(unittest.TestCase):
    """Сообщения о синтаксических ошибках."""

    def message(self, text):
        """Текст ошибки разбора."""
        with self.assertRaises(ConfigError) as context:
            parse_text(text)
        return str(context.exception)

    def test_line_and_column(self):
        """В сообщении указаны строка и столбец."""
        text = self.message("(define a 1);\n(define b {1 2});")
        self.assertIn("строка 2, столбец 14", text)

    def test_unclosed_string_message(self):
        """Сообщение о незакрытой строке."""
        self.assertIn("не закрыта строка", self.message("(define a 'x);"))

    def test_end_of_file_message(self):
        """Сообщение о неожиданном конце файла."""
        self.assertIn("конец файла", self.message("(define a 1)"))


if __name__ == "__main__":
    unittest.main()
