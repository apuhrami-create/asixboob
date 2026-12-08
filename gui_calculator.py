#!/usr/bin/env python3
"""Калькулятор с графическим интерфейсом на Tkinter.

Запуск:
    python gui_calculator.py

Вычисления выполняет движок из calculator.py, поэтому поддерживаются те же
операции, функции и константы: + - * / // % **, скобки, sqrt, sin, log, pi...
"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont

from calculator import CalcError, evaluate, format_result

# Какие символы на кнопках соответствуют каким токенам движка.
TOKEN_MAP = {
    "×": "*",
    "÷": "/",
    "−": "-",
    "√": "sqrt(",
    "C": "C",
    "⌫": "⌫",
    "±": "±",
    "=": "=",
}


class CalculatorModel:
    """Логика калькулятора без привязки к Tkinter — её можно тестировать."""

    def __init__(self) -> None:
        self.expression = ""
        self.error = ""
        self.just_evaluated = False

    @property
    def display(self) -> str:
        if self.error:
            return self.error
        return self.expression or "0"

    def press(self, label: str) -> None:
        if label == "C":
            self.clear()
        elif label == "⌫":
            self.backspace()
        elif label == "±":
            self.negate()
        elif label == "=":
            self.evaluate()
        else:
            self.append(TOKEN_MAP.get(label, label))

    def clear(self) -> None:
        self.expression = ""
        self.error = ""
        self.just_evaluated = False

    def backspace(self) -> None:
        if self.error:
            self.clear()
            return
        # Удаляем функцию целиком: sqrt( — одним нажатием.
        for func in ("sqrt(", "log(", "sin(", "cos(", "tan(", "exp(", "ln("):
            if self.expression.endswith(func):
                self.expression = self.expression[: -len(func)]
                return
        self.expression = self.expression[:-1]

    def append(self, token: str) -> None:
        if not token:
            return

        if self.error:
            self.clear()
        elif self.just_evaluated:
            # После результата: цифра/точка/функция начинают новое выражение,
            # а оператор продолжает считать от результата.
            if token[0].isdigit() or token[0] in ".(" or token.endswith("("):
                self.expression = ""
            self.just_evaluated = False

        self.expression += token

    def negate(self) -> None:
        if self.error:
            self.clear()
            return
        if not self.expression:
            return
        if self.expression.startswith("-(") and self.expression.endswith(")"):
            self.expression = self.expression[2:-1]
        else:
            self.expression = f"-({self.expression})"

    def evaluate(self) -> None:
        if self.error or not self.expression:
            return
        # Незакрытые скобки закрываем сами: sqrt(16 → sqrt(16).
        expression = self.expression
        missing = expression.count("(") - expression.count(")")
        if missing > 0:
            expression += ")" * missing
        try:
            value = evaluate(expression)
        except CalcError as exc:
            self.error = str(exc)
            self.expression = ""
            self.just_evaluated = True
            return

        self.expression = format_result(value)
        self.just_evaluated = True
        self.error = ""


class CalculatorApp(tk.Tk):
    BG = "#181825"
    DISPLAY_BG = "#1e1e2e"
    DISPLAY_FG = "#ffffff"
    NUM_BG = "#2a2a3c"
    NUM_FG = "#ffffff"
    OP_BG = "#35354a"
    OP_FG = "#ffb86b"
    TOP_BG = "#2f2f44"
    TOP_FG = "#9ad1ff"
    EQ_BG = "#7c5cff"
    CLEAR_BG = "#ff5c7a"

    def __init__(self) -> None:
        super().__init__()
        self.title("Калькулятор")
        self.configure(bg=self.BG)
        self.geometry("400x540")
        self.minsize(340, 480)
        self.resizable(True, True)

        self.model = CalculatorModel()
        self._build_display()
        self._build_buttons()
        self._bind_keys()
        self._refresh()

    # ---------- интерфейс ----------

    def _build_display(self) -> None:
        frame = tk.Frame(self, bg=self.DISPLAY_BG)
        frame.pack(fill="x", padx=12, pady=(12, 6))

        self.history_var = tk.StringVar(value="")
        history = tk.Label(
            frame,
            textvariable=self.history_var,
            anchor="e",
            bg=self.DISPLAY_BG,
            fg="#8a8aa3",
            font=("Segoe UI", 11),
            padx=14,
        )
        history.pack(fill="x", pady=(8, 0))

        self.display_var = tk.StringVar(value="0")
        display_font = tkfont.Font(family="Segoe UI", size=28, weight="bold")
        self.display = tk.Entry(
            frame,
            textvariable=self.display_var,
            font=display_font,
            justify="right",
            state="readonly",
            readonlybackground=self.DISPLAY_BG,
            fg=self.DISPLAY_FG,
            bd=0,
            highlightthickness=0,
        )
        self.display.pack(fill="x", padx=10, pady=(2, 12), ipady=6)

    def _build_buttons(self) -> None:
        grid = tk.Frame(self, bg=self.BG)
        grid.pack(fill="both", expand=True, padx=12, pady=(6, 12))
        for col in range(5):
            grid.columnconfigure(col, weight=1)
        for row in range(5):
            grid.rowconfigure(row, weight=1)

        rows = [
            ["C", "⌫", "(", ")", "÷"],
            ["7", "8", "9", "×", "√"],
            ["4", "5", "6", "−", "^"],
            ["1", "2", "3", "+", "%"],
            ["±", "0", ".", "="],
        ]

        for row_index, row in enumerate(rows):
            for col_index, label in enumerate(row):
                span = 2 if label == "=" else 1
                self._make_button(grid, label, row_index, col_index, span)

    def _make_button(self, parent: tk.Widget, label: str, row: int, col: int, span: int) -> None:
        if label == "=":
            bg, fg = self.EQ_BG, "#ffffff"
        elif label == "C":
            bg, fg = self.CLEAR_BG, "#ffffff"
        elif label in {"⌫", "(", ")", "√", "^", "%"}:
            bg, fg = self.TOP_BG, self.TOP_FG
        elif label in {"÷", "×", "−", "+"}:
            bg, fg = self.OP_BG, self.OP_FG
        else:
            bg, fg = self.NUM_BG, self.NUM_FG

        button = tk.Button(
            parent,
            text=label,
            command=lambda value=label: self.on_press(value),
            bg=bg,
            fg=fg,
            activebackground="#44445c",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            font=("Segoe UI", 17, "bold" if label == "=" else "normal"),
            cursor="hand2",
            takefocus=0,
        )
        button.grid(row=row, column=col, columnspan=span, sticky="nsew", padx=3, pady=3)

    # ---------- события ----------

    def _bind_keys(self) -> None:
        self.bind("<Key>", self._on_key)
        self.bind("<Return>", lambda _event: self.on_press("="))
        self.bind("<KP_Enter>", lambda _event: self.on_press("="))
        self.bind("<Escape>", lambda _event: self.on_press("C"))
        self.bind("<BackSpace>", lambda _event: self.on_press("⌫"))

    def _on_key(self, event: tk.Event) -> None:
        char = event.char
        if char in "0123456789.,+-*/()%^":
            self.on_press(char)

    def on_press(self, label: str) -> None:
        history = ""
        if label == "=":
            history = f"{self.model.expression} ="

        self.model.press(label)

        if label == "=" and not self.model.error:
            self.history_var.set(f"{history} {self.model.display}".strip())
        elif self.model.error:
            self.history_var.set("")
        self._refresh()

    def _refresh(self) -> None:
        self.display_var.set(self.model.display)
        # Всегда показываем конец выражения.
        self.display.icursor("end")
        self.display.xview_moveto(1.0)


def main() -> None:
    app = CalculatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
