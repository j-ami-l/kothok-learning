"""Lesson 17: Bangla text in a computer."""

import unicodedata


def same_text(a: str, b: str) -> bool:
    """Compare after NFC, because one Bangla letter can be saved in two ways."""
    return unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)


def bangla_number(text: str) -> int:
    """Turn "১,২৫০" or "1,250" into 1250."""
    return int(text.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")).replace(",", ""))


def looks_like_bijoy(text: str, fonts: list[str]) -> bool:
    """Is this old Bijoy text, which looks Bangla on paper but is English letters inside?

    False if the text has any real Bangla letter (U+0980 to U+09FF): then it is Unicode,
    whatever the font is called. Otherwise True if a font name ends with "MJ" (any case).
    """
    if any("\u0980" <= letter <= "\u09ff" for letter in text):
        return False
    return any(font.lower().endswith("mj") for font in fonts)
