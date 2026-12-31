import contextlib
import io
import os
import tempfile
import unittest

from palabras import palabras


class WordTests(unittest.TestCase):
    def test_apostrophe_word_counts_once(self):
        self.assertEqual(palabras.count_words("don't"), 1)

    def test_hyphenated_word_counts_once(self):
        self.assertEqual(palabras.count_words("mesa-redonda"), 1)

    def test_accented_case_is_merged_in_top_words(self):
        self.assertEqual(palabras.top_words("ÁRBOL árbol"), [("árbol", 2)])

    def test_digits_and_dashes_are_not_words(self):
        self.assertEqual(palabras.count_words("123 — -"), 0)


class LineTests(unittest.TestCase):
    def test_trailing_newline(self):
        self.assertEqual(palabras.count_lines("a\nb\n"), 2)

    def test_no_trailing_newline(self):
        self.assertEqual(palabras.count_lines("a\nb"), 2)

    def test_empty_text_has_no_lines(self):
        self.assertEqual(palabras.count_lines(""), 0)


class CharTests(unittest.TestCase):
    def test_bom_is_not_counted(self):
        text = "hola mundo\n"
        with tempfile.TemporaryDirectory() as folder:
            with_bom = os.path.join(folder, "bom.txt")
            without_bom = os.path.join(folder, "plain.txt")
            with open(with_bom, "w", encoding="utf-8-sig", newline="") as handle:
                handle.write(text)
            with open(without_bom, "w", encoding="utf-8", newline="") as handle:
                handle.write(text)
            self.assertEqual(
                palabras.count_chars(palabras.read_text(with_bom)),
                palabras.count_chars(palabras.read_text(without_bom)),
            )


class TopWordsTests(unittest.TestCase):
    def test_fewer_than_five_distinct_words(self):
        self.assertEqual(
            palabras.top_words("uno dos uno"),
            [("uno", 2), ("dos", 1)],
        )

    def test_tie_keeps_first_occurrence_order(self):
        self.assertEqual(
            palabras.top_words("gato perro perro gato raton"),
            [("gato", 2), ("perro", 2), ("raton", 1)],
        )

    def test_at_most_five_words(self):
        text = "a b c d e f g"
        self.assertEqual(len(palabras.top_words(text)), 5)


class EmptyFileTests(unittest.TestCase):
    def test_empty_text_gives_zero_counts_and_no_top_words(self):
        self.assertEqual(palabras.count_lines(""), 0)
        self.assertEqual(palabras.count_words(""), 0)
        self.assertEqual(palabras.count_chars(""), 0)
        self.assertEqual(palabras.top_words(""), [])


class MainTests(unittest.TestCase):
    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = palabras.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_missing_file_exits_2(self):
        with tempfile.TemporaryDirectory() as folder:
            code, _, err = self._run([os.path.join(folder, "no-existe.txt")])
        self.assertEqual(code, 2)
        self.assertIn("no existe", err)

    def test_invalid_utf8_exits_1(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "malo.txt")
            with open(path, "wb") as handle:
                handle.write(b"\xff\xfe\x00invalido\x80")
            code, _, err = self._run([path])
        self.assertEqual(code, 1)
        self.assertIn("UTF-8", err)

    def test_report_for_valid_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "ok.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write("hola hola\nadios\n")
            code, out, _ = self._run([path])
        self.assertEqual(code, 0)
        self.assertIn("Lineas: 2", out)
        self.assertIn("Palabras: 3", out)
        self.assertIn("  2 hola", out)


if __name__ == "__main__":
    unittest.main()
