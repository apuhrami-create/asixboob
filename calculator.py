#!/usr/bin/env python3
"""Консольный калькулятор.

Умеет: + - * / // % **, скобки, унарный минус, числа с плавающей точкой,
константы pi/e/tau и функции sqrt, abs, round, sin, cos, tan, log, ln, exp.

Примеры:
    python calculator.py "2 + 2 * 3"
    python calculator.py "sqrt(16) + 2**10"
    python calculator.py            # интерактивный режим
"""

from __future__ import annotations

import ast
import math
import sys

# Разрешённые имена: константы и функции.
_CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}

_FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log10,
    "ln": math.log,
    "exp": math.exp,
    "floor": math.floor,
    "ceil": math.ceil,
}

_ALLOWED_NODES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Constant,
    ast.Call,
    ast.Load,
    ast.Name,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
    ast.UAdd,
    ast.USub,
)

_MAX_EXPONENT = 1000


class CalcError(ValueError):
    """Ошибка вычисления, которую показываем пользователю."""


def _normalize(expression: str) -> str:
    """Приводим «человеческую» запись к синтаксису Python."""
    replacements = {
        "×": "*",
        "÷": "/",
        "−": "-",
        "–": "-",
        "—": "-",
        "π": "pi",
        ",": ".",
        "^": "**",
        " ": "",
    }
    for old, new in replacements.items():
        expression = expression.replace(old, new)
    return expression.strip()


def _check_tree(node: ast.AST) -> None:
    """Разрешаем только безопасные узлы, без доступа к объектам и импортов."""
    for child in ast.walk(node):
        if not isinstance(child, _ALLOWED_NODES):
            raise CalcError(f"Недопустимая конструкция: {type(child).__name__}")
        if isinstance(child, ast.Call):
            if not isinstance(child.func, ast.Name) or child.func.id not in _FUNCTIONS:
                raise CalcError("Неизвестная функция")
            if not 1 <= len(child.args) <= 2:
                raise CalcError("Функция принимает 1 или 2 аргумента")
        if isinstance(child, ast.Name):
            if child.id not in _FUNCTIONS and child.id not in _CONSTANTS:
                raise CalcError(f"Неизвестное имя: {child.id}")
        if isinstance(child, ast.BinOp) and isinstance(child.op, ast.Pow):
            # Защита от гигантских чисел вроде 9**9**9
            if isinstance(child.right, ast.Constant) and isinstance(child.right.value, (int, float)):
                if abs(child.right.value) > _MAX_EXPONENT:
                    raise CalcError("Слишком большая степень")


def evaluate(expression: str) -> float | int:
    """Вычисляет математическое выражение и возвращает результат."""
    expression = _normalize(expression)
    if not expression:
        raise CalcError("Пустое выражение")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise CalcError("Синтаксическая ошибка в выражении") from exc

    _check_tree(tree)

    try:
        result = eval(  # noqa: S307 — дерево проверено выше, доступ закрыт
            compile(tree, "<calculator>", "eval"),
            {"__builtins__": {}},
            {**_CONSTANTS, **_FUNCTIONS},
        )
    except ZeroDivisionError as exc:
        raise CalcError("Деление на ноль") from exc
    except OverflowError as exc:
        raise CalcError("Слишком большое число") from exc
    except CalcError:
        raise
    except Exception as exc:  # noqa: BLE001 — любая ошибка maths понятна пользователю
        raise CalcError(f"Ошибка вычисления: {exc}") from exc

    if isinstance(result, complex):
        raise CalcError("Результат — комплексное число")
    if isinstance(result, float) and not math.isfinite(result):
        raise CalcError("Результат не является конечным числом")
    return result


def format_result(value: float | int) -> str:
    """Красиво печатаем число: без .0 у целых, без длинных хвостов."""
    if isinstance(value, int):
        return str(value)
    if value.is_integer() and abs(value) < 1e16:
        return str(int(value))
    text = f"{value:.10f}".rstrip("0").rstrip(".")
    return text or "0"


HELP_TEXT = """\
Введите выражение, например: 2 + 2 * 3, sqrt(16), sin(pi/2), 2^10.

Операции:  +  -  *  /  //  %  **  ( )
Функции:   sqrt  abs  round  sin  cos  tan  log  ln  exp  floor  ceil
Константы: pi  e  tau

Команды:   help  clear  quit / exit
"""


def interactive() -> None:
    print("Калькулятор. Введите 'help' для справки, 'quit' для выхода.")
    while True:
        try:
            line = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        command = line.strip().lower()
        if command in {"quit", "exit", "q"}:
            break
        if command in {"help", "?", "h"}:
            print(HELP_TEXT)
            continue
        if command in {"clear", "cls"}:
            print("\033[2J\033[H", end="")
            continue
        if not command:
            continue

        try:
            print(format_result(evaluate(line)))
        except CalcError as exc:
            print(f"Ошибка: {exc}")


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        expression = " ".join(argv[1:])
        try:
            print(format_result(evaluate(expression)))
        except CalcError as exc:
            print(f"Ошибка: {exc}", file=sys.stderr)
            return 1
        return 0

    interactive()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
