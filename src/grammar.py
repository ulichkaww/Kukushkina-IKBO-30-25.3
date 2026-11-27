"""Грамматика учебного конфигурационного языка (вариант 16).

Грамматика записана на языке инструмента синтаксического разбора lark.
Элементы языка:

* однострочный комментарий: двойная кавычка до конца строки;
* число: [+-]?([1-9][0-9]*|0);
* строка: 'Это строка';
* массив: { значение, значение, ... };
* имя: [a-zA-Z][a-zA-Z0-9]*;
* объявление константы: (define имя значение);
* вычисление константы: ?(имя).
"""

GRAMMAR = r"""
start: definition*

definition: _DEFINE NAME value ")" ";"

?value: NUMBER -> number
      | STRING -> string
      | array
      | _CONST_OPEN NAME ")" -> const_ref

array: "{" (value ("," value)*)? "}"

_DEFINE: /\(define(?![a-zA-Z0-9])/
_CONST_OPEN: "?("
NAME: /[a-zA-Z][a-zA-Z0-9]*/
NUMBER: /[+-]?([1-9][0-9]*|0)/
STRING: /'[^'\n\r]*'/
COMMENT: /"[^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT
"""

TOKEN_NAMES = {
    "NAME": "имя",
    "NUMBER": "число",
    "STRING": "строка в апострофах",
    "LBRACE": "'{'",
    "RBRACE": "'}'",
    "COMMA": "','",
    "RPAR": "')'",
    "SEMICOLON": "';'",
    "_DEFINE": "'(define'",
    "_CONST_OPEN": "'?('",
    "$END": "конец файла",
}
