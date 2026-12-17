"""核心转换测试和界面冒烟测试（后者需要可用的桌面会话）。"""

import tkinter as tk
import unittest
from itertools import product

from converter import BASES, MAX_DIGITS, convert
from main import BASE_LABELS, ConverterApp


class ConversionTests(unittest.TestCase):
    def test_all_base_pairs_and_boundaries(self):
        formats = {2: "b", 8: "o", 10: "d", 16: "X"}
        for source, target in product(BASES, repeat=2):
            for n in (0, 1, 7, 8, 9, 10, 15, 16, 45, 255, 65535, 2**32 - 1):
                value = format(n, formats[source])
                with self.subTest(value=value, source=source, target=target):
                    actual = convert(value, source, target)
                    self.assertEqual(actual.result, format(n, formats[target]))
                    self.assertTrue(actual.steps)

    def test_decimal_to_binary_shows_all_divisions_and_reverse(self):
        steps = convert("45", 10, 2).steps
        self.assertEqual([s.expression for s in steps[1:-1]], [
            "45 ÷ 2 = 22 余 1", "22 ÷ 2 = 11 余 0", "11 ÷ 2 = 5 余 1",
            "5 ÷ 2 = 2 余 1", "2 ÷ 2 = 1 余 0", "1 ÷ 2 = 0 余 1",
        ])
        self.assertEqual(steps[-1].phase, "倒序读余数")
        self.assertIn("最低位", steps[-1].explanation)

    def test_hex_to_decimal_shows_the_two_place_values(self):
        conversion = convert(" 2d ", 16, 10)
        self.assertEqual(conversion.result, "45")
        self.assertEqual([s.expression for s in conversion.steps], [
            "2 × 16^1 = 32", "D（13） × 16^0 = 13", "十进制数值 = 45",
        ])

    def test_other_base_pair_shows_both_phases(self):
        conversion = convert("101101", 2, 8)
        self.assertEqual(conversion.result, "55")
        phases = [s.phase for s in conversion.steps]
        self.assertLess(phases.index("位权求和"), phases.index("除基取余"))

    def test_hex_remainder_uses_display_symbol(self):
        conversion = convert("45", 10, 16)
        self.assertIn("13（目标进制符号 D）", conversion.steps[1].expression)
        self.assertEqual(conversion.result, "2D")

    def test_valid_normalization(self):
        self.assertEqual(convert("000f", 16, 16).result, "F")
        self.assertEqual(convert("000", 8, 8).result, "0")
        self.assertEqual(convert("00a", 16, 2).result, "1010")

    def test_invalid_input(self):
        for value, base in (("", 10), ("  ", 10), ("102", 2), ("8", 8), ("A", 10), ("G", 16),
                            ("0x12", 16), ("-1", 10), ("+1", 10), ("1.5", 10), ("３", 10),
                            ("1 2", 10), ("0" * (MAX_DIGITS + 1), 10)):
            with self.subTest(value=value, base=base), self.assertRaises(ValueError):
                convert(value, base, 2)
        with self.assertRaisesRegex(ValueError, "第 3 位"):
            convert("102", 2, 10)
        with self.assertRaises(ValueError):
            convert("10", 3, 10)

    def test_full_length_hex_to_binary_exact(self):
        conversion = convert("F" * MAX_DIGITS, 16, 2)
        self.assertEqual(conversion.result, "1" * (4 * MAX_DIGITS))
        self.assertEqual(len(conversion.steps), 5 * MAX_DIGITS + 2)


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"无法打开桌面窗口：{exc}")
        self.addCleanup(self.root.destroy)
        self.root.withdraw()
        self.app = ConverterApp(self.root)
        self.root.update()

    def test_next_previous_copy_and_reset(self):
        app = self.app
        app.load_example("45", 10, 2)
        self.assertEqual(app.progress.get(), "1 / 8")
        self.assertEqual(len(app.tree.get_children()), 1)
        self.assertTrue(app.prev_button.instate(("disabled",)))
        self.assertEqual(app.result.get(), "")
        for _ in range(7):
            app.next_button.invoke()
        self.assertEqual(len(app.tree.get_children()), 8)
        self.assertEqual(app.result.get(), "101101")
        self.assertTrue(app.next_button.instate(("disabled",)))
        app.copy_button.invoke()
        self.assertEqual(self.root.clipboard_get(), "101101")
        app.prev_button.invoke()
        self.assertEqual(app.result.get(), "")
        self.assertEqual(len(app.tree.get_children()), 7)
        app.reset()
        self.assertEqual(app.progress.get(), "未开始")
        self.assertFalse(app.tree.get_children())
        self.assertEqual(app.raw.get(), "")

    def test_invalid_input_and_base_change_clear_stale_steps(self):
        app = self.app
        app.load_example("2D", 16, 10)
        self.assertIsNotNone(app.conversion)
        app.source.set(BASE_LABELS[2])
        self.assertIsNone(app.conversion)
        self.assertFalse(app.tree.get_children())
        app.start()
        self.assertIn("第 1 位", app.notice.get())
        self.assertTrue(app.next_button.instate(("disabled",)))
        app.raw.set("101")
        app.start()
        self.assertEqual(app.progress.get(), "1 / 4")


if __name__ == "__main__":
    unittest.main()
