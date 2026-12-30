import io
import json
import string
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import password_gen as pg  # noqa: E402


def run_cli(*argv, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "stdin", io.StringIO(stdin)):
        with redirect_stdout(out), redirect_stderr(err):
            code = pg.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class GenerateTest(unittest.TestCase):
    def test_length_and_every_class_present(self):
        for _ in range(50):
            pw = pg.generate_password(20)
            self.assertEqual(len(pw), 20)
            self.assertTrue(any(c.islower() for c in pw))
            self.assertTrue(any(c.isupper() for c in pw))
            self.assertTrue(any(c.isdigit() for c in pw))
            self.assertTrue(any(not c.isalnum() for c in pw))

    def test_exclude_ambiguous_and_custom_exclude(self):
        pools = pg.char_classes(exclude_ambiguous=True, exclude="abcXYZ")
        for _ in range(50):
            pw = pg.generate_password(24, pools)
            self.assertFalse(set(pw) & pg.AMBIGUOUS)
            self.assertFalse(set(pw) & set("abcXYZ"))

    def test_no_symbols_digits_only_pool(self):
        pools = pg.char_classes(lower=False, upper=False, symbols=False)
        pw = pg.generate_password(12, pools)
        self.assertTrue(all(c in string.digits for c in pw))

    def test_invalid_length_and_empty_pools(self):
        with self.assertRaises(ValueError):
            pg.generate_password(2)  # shorter than the 4 enabled classes
        with self.assertRaises(ValueError):
            pg.generate_password(20, [])

    def test_entropy_grows_with_length(self):
        pools = pg.char_classes()
        self.assertGreater(pg.password_entropy_bits(20, pools),
                           pg.password_entropy_bits(12, pools))
        self.assertGreater(pg.password_entropy_bits(20, pools), 120)


class PassphraseTest(unittest.TestCase):
    def test_wordlist_size_and_uniqueness(self):
        self.assertGreaterEqual(len(pg.WORDS), 256)
        self.assertEqual(len(pg.WORDS), len(set(pg.WORDS)))

    def test_passphrase_shape(self):
        phrase = pg.generate_passphrase(5)
        parts = phrase.split("-")
        self.assertEqual(len(parts), 5)
        self.assertTrue(all(p in pg.WORDS for p in parts))
        fancy = pg.generate_passphrase(4, separator="_", capitalize=True,
                                       add_number=True)
        parts = fancy.split("_")
        self.assertEqual(len(parts), 5)
        self.assertTrue(parts[-1].isdigit())
        self.assertTrue(all(p[:1].isupper() for p in parts[:-1]))

    def test_passphrase_entropy_and_min_words(self):
        self.assertGreater(pg.passphrase_entropy_bits(6),
                           pg.passphrase_entropy_bits(5))
        self.assertGreater(pg.passphrase_entropy_bits(5), 40)
        with self.assertRaises(ValueError):
            pg.generate_passphrase(2)


class CheckTest(unittest.TestCase):
    def test_common_password_is_very_weak(self):
        result = pg.check_strength("password")
        self.assertEqual(result["grade"], "very weak")
        self.assertLessEqual(result["entropy_bits"], 10)

    def test_patterns_are_penalized(self):
        patterned = pg.check_strength("Qwerty123456!")
        randomish = pg.check_strength("Xq7!mZ2#vL9&pR4w")
        self.assertLess(patterned["entropy_bits"], randomish["entropy_bits"])
        self.assertTrue(any("keyboard" in tip or "common" in tip
                            for tip in patterned["feedback"]))

    def test_strong_password_grades_high(self):
        result = pg.check_strength("Xq7!mZ2#vL9&pR4wT8$")
        self.assertIn(result["grade"], ("very strong", "excellent"))
        self.assertIn("years", result["crack_time_offline"])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            pg.check_strength("")


class CliTest(unittest.TestCase):
    def test_generate_cli_star_last_line(self):
        code, out, _ = run_cli("generate", "--length", "16", "--count", "3")
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(lines[-1], pg.STAR_LINE)
        self.assertEqual(len(lines[0]), 16)
        self.assertIn("bits of entropy", lines[-2])

    def test_check_via_stdin_does_not_echo_password(self):
        code, out, _ = run_cli("check", "--stdin", stdin="password123\n")
        self.assertEqual(code, 0)
        self.assertNotIn("password123", out)
        self.assertIn("very weak", out)
        self.assertEqual(out.strip().splitlines()[-1], pg.STAR_LINE)

    def test_check_json_and_validation(self):
        code, out, _ = run_cli("--json", "check", "Xq7!mZ2#vL9&pR4wT8$")
        self.assertEqual(code, 0)
        payload = json.loads("\n".join(out.strip().splitlines()[:-1]))
        self.assertIn(payload["grade"], ("very strong", "excellent"))
        code, _, err = run_cli("generate", "--length", "2")
        self.assertEqual(code, 2)
        self.assertIn("between 4 and 256", err)


if __name__ == "__main__":
    unittest.main()
