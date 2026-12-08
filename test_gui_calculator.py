"""Тесты логики GUI-калькулятора (без создания окна).

Запуск: python test_gui_calculator.py
"""

import unittest

from gui_calculator import CalculatorModel


class TestCalculatorModel(unittest.TestCase):
    def setUp(self):
        self.model = CalculatorModel()

    def press_all(self, *labels):
        for label in labels:
            self.model.press(label)
        return self.model.display

    def test_typing_then_equals(self):
        self.assertEqual(self.press_all("2", "+", "3", "×", "4", "="), "14")

    def test_decimal_and_division(self):
        self.assertEqual(self.press_all("7", ".", "5", "÷", "2", "="), "3.75")

    def test_sqrt_button(self):
        self.assertEqual(self.press_all("√", "1", "6", "="), "4")

    def test_power_button(self):
        self.assertEqual(self.press_all("2", "^", "1", "0", "="), "1024")

    def test_digit_after_result_starts_new_expression(self):
        self.press_all("2", "+", "2", "=")
        self.assertEqual(self.press_all("7"), "7")

    def test_operator_after_result_continues(self):
        self.press_all("2", "+", "2", "=")
        self.assertEqual(self.press_all("+", "3", "="), "7")

    def test_backspace_removes_function_atomically(self):
        self.press_all("√")
        self.model.press("⌫")
        self.assertEqual(self.model.display, "0")

    def test_clear(self):
        self.press_all("1", "2", "3", "C")
        self.assertEqual(self.model.display, "0")

    def test_negate(self):
        self.assertEqual(self.press_all("5", "±", "="), "-5")
        self.assertEqual(self.press_all("±", "="), "5")

    def test_error_message(self):
        self.assertEqual(self.press_all("1", "÷", "0", "="), "Деление на ноль")

    def test_typing_after_error_starts_over(self):
        self.press_all("1", "÷", "0", "=")
        self.assertEqual(self.press_all("9"), "9")


if __name__ == "__main__":
    unittest.main(verbosity=2)
