import unittest

from layout_converter import convert_text
from layout_converter.conversion import EN_TO_FA


class ConvertTextTests(unittest.TestCase):
    def test_english_to_persian(self):
        self.assertEqual(convert_text("sghl"), "سلام")

    def test_persian_to_english(self):
        self.assertEqual(convert_text("سلام"), "sghl")

    def test_uppercase_english_uses_same_mapping(self):
        self.assertEqual(convert_text("SGHL"), "سلام")

    def test_unmapped_characters_are_preserved(self):
        sample = "123 !? -_=+\n🙂"
        self.assertEqual(convert_text(sample), sample)

    def test_mixed_text(self):
        self.assertEqual(convert_text("sghl 123!"), "سلام 123!")

    def test_arabic_yeh_and_kaf_variants(self):
        self.assertEqual(convert_text("ي ك"), "d ;")

    def test_every_mapping_has_a_reverse_mapping(self):
        for english, persian in EN_TO_FA.items():
            with self.subTest(english=english, persian=persian):
                self.assertEqual(convert_text(english), persian)
                self.assertEqual(convert_text(persian), english)


if __name__ == "__main__":
    unittest.main()
