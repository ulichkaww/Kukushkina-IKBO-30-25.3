"""Тесты командной строки и готовых примеров."""

import contextlib
import io
import os
import unittest

import helpers
from confxml import EXIT_ERROR, EXIT_OK, main
from translator import translate

EXAMPLE_NAMES = ["web_server", "game_levels"]
ARGPARSE_EXIT = 2


def example_path(name, extension):
    """Путь к файлу примера."""
    return os.path.join(helpers.EXAMPLES, f"{name}.{extension}")


class ProcessTests(unittest.TestCase):
    """Запуск как отдельной программы."""

    def test_success(self):
        """Успешная трансляция: код 0, XML в stdout, пустой stderr."""
        path = helpers.temp_config(self, "(define a 1);")
        result = helpers.run_cli("--input", path)
        self.assertEqual(result.returncode, EXIT_OK)
        self.assertEqual(result.stdout.strip(), translate("(define a 1);"))
        self.assertEqual(result.stderr, "")

    def test_short_key(self):
        """Ключ -i равнозначен --input."""
        path = helpers.temp_config(self, "(define a 1);")
        result = helpers.run_cli("-i", path)
        self.assertEqual(result.returncode, EXIT_OK)

    def test_missing_file(self):
        """Нет файла: сообщение и код ошибки."""
        result = helpers.run_cli("-i", "no_such_file.conf")
        self.assertEqual(result.returncode, EXIT_ERROR)
        self.assertIn("файл не найден", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_directory_instead_of_file(self):
        """Вместо файла указана папка."""
        result = helpers.run_cli("-i", helpers.EXAMPLES)
        self.assertEqual(result.returncode, EXIT_ERROR)
        self.assertIn("папка", result.stderr)

    def test_syntax_error(self):
        """Синтаксическая ошибка: сообщение с позицией, stdout пуст."""
        path = helpers.temp_config(self, "(define a {1 2});")
        result = helpers.run_cli("-i", path)
        self.assertEqual(result.returncode, EXIT_ERROR)
        self.assertIn("ошибка: строка 1", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_undefined_constant(self):
        """Смысловая ошибка выводится так же."""
        path = helpers.temp_config(self, "(define a ?(b));")
        result = helpers.run_cli("-i", path)
        self.assertEqual(result.returncode, EXIT_ERROR)
        self.assertIn("'b' не объявлена", result.stderr)

    def test_no_arguments(self):
        """Без ключа --input программа сообщает о неверном вызове."""
        result = helpers.run_cli()
        self.assertEqual(result.returncode, ARGPARSE_EXIT)
        self.assertIn("--input", result.stderr)

    def test_bom_is_accepted(self):
        """Файл UTF-8 с BOM читается."""
        path = helpers.temp_config(self, "﻿(define a 1);")
        self.assertEqual(helpers.run_cli("-i", path).returncode, EXIT_OK)

    def test_windows_line_endings(self):
        """Файл с переводами строк CRLF читается."""
        text = "\" c\r\n(define a 1);\r\n(define b {?(a)});\r\n"
        path = helpers.temp_config(self, text)
        self.assertEqual(helpers.run_cli("-i", path).returncode, EXIT_OK)

    def test_wrong_encoding(self):
        """Файл не в UTF-8 даёт понятное сообщение."""
        path = helpers.temp_config(
            self, "(define a 'привет');", encoding="cp1251")
        result = helpers.run_cli("-i", path)
        self.assertEqual(result.returncode, EXIT_ERROR)
        self.assertIn("UTF-8", result.stderr)

    def test_cyrillic_output(self):
        """Русский текст выводится без искажений."""
        path = helpers.temp_config(self, "(define a 'Привет, мир');")
        self.assertIn("Привет, мир", helpers.run_cli("-i", path).stdout)


class InProcessTests(unittest.TestCase):
    """Вызов main() внутри процесса."""

    def test_main_prints_xml(self):
        """main печатает XML и возвращает 0."""
        path = helpers.temp_config(self, "(define a {1, 2});")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(["--input", path])
        self.assertEqual(code, EXIT_OK)
        self.assertIn('<constant name="a">', buffer.getvalue())

    def test_main_reports_error(self):
        """main печатает ошибку в stderr и возвращает код ошибки."""
        path = helpers.temp_config(self, "(define a);")
        buffer = io.StringIO()
        with contextlib.redirect_stderr(buffer):
            code = main(["--input", path])
        self.assertEqual(code, EXIT_ERROR)
        self.assertTrue(buffer.getvalue().startswith("ошибка:"))


class ExampleTests(unittest.TestCase):
    """Примеры конфигураций из разных предметных областей."""

    def test_translation_matches_expected_xml(self):
        """Результат трансляции совпадает с эталонным XML."""
        for name in EXAMPLE_NAMES:
            with self.subTest(example=name):
                source = helpers.read_text(example_path(name, "conf"))
                expected = helpers.read_text(example_path(name, "xml"))
                self.assertEqual(translate(source) + "\n", expected)

    def test_cli_on_examples(self):
        """Командная строка выдаёт тот же результат на примерах."""
        for name in EXAMPLE_NAMES:
            with self.subTest(example=name):
                result = helpers.run_cli("-i", example_path(name, "conf"))
                expected = helpers.read_text(example_path(name, "xml"))
                self.assertEqual(result.returncode, EXIT_OK)
                self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main()
