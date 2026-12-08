"""Тесты калькулятора. Запуск: python test_calculator.py"""

import math
import unittest

from calculator import CalcError, evaluate, format_result


class TestEvaluate(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(evaluate("2 + 2"), 4)
        self.assertEqual(evaluate("10 - 3 * 2"), 4)
        self.assertEqual(evaluate("(10 - 3) * 2"), 14)
        self.assertEqual(evaluate("7 / 2"), 3.5)
        self.assertEqual(evaluate("7 // 2"), 3)
        self.assertEqual(evaluate("7 % 2"), 1)
        self.assertEqual(evaluate("2 ** 10"), 1024)

    def test_unary_minus(self):
        self.assertEqual(evaluate("-5 + -3"), -8)

    def test_functions_and_constants(self):
        self.assertEqual(evaluate("sqrt(16)"), 4)
        self.assertEqual(evaluate("abs(-7)"), 7)
        self.assertAlmostEqual(evaluate("sin(pi/2)"), 1.0)
        self.assertAlmostEqual(evaluate("ln(e)"), 1.0)
        self.assertEqual(evaluate("round(2.6)"), 3)

    def test_human_syntax(self):
        self.assertEqual(evaluate("2^8"), 256)
        self.assertEqual(evaluate("3 × 4"), 12)
        self.assertEqual(evaluate("8 ÷ 2"), 4)
        self.assertEqual(evaluate("1,5 + 1,5"), 3)

    def test_division_by_zero(self):
        with self.assertRaises(CalcError):
            evaluate("1 / 0")

    def test_unknown_name(self):
        with self.assertRaises(CalcError):
            evaluate("foo + 1")

    def test_code_injection_is_rejected(self):
        with self.assertRaises(CalcError):
            evaluate("__import__('os').system('whoami')")

    def test_big_exponent_is_rejected(self):
        with self.assertRaises(CalcError):
            evaluate("9 ** 9999999")

    def test_empty(self):
        with self.assertRaises(CalcError):
            evaluate("   ")


class TestFormat(unittest.TestCase):
    def test_integers(self):
        self.assertEqual(format_result(4.0), "4")
        self.assertEqual(format_result(1024), "1024")

    def test_fraction(self):
        self.assertEqual(format_result(3.5), "3.5")

    def test_rounding(self):
        self.assertEqual(format_result(1 / 3), "0.3333333333")


if __name__ == "__main__":
    unittest.main(verbosity=2)
