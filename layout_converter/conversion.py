"""Pure Persian/English keyboard-layout conversion logic.

This module intentionally has no Windows-only dependencies, so the mapping
can be tested on any platform.
"""

from __future__ import annotations

EN_TO_FA: dict[str, str] = {
    "s": "س", "g": "ل", "h": "ا", "l": "م",
    "q": "ض", "w": "ص", "e": "ث", "r": "ق",
    "t": "ف", "y": "غ", "u": "ع", "i": "ه",
    "o": "خ", "p": "ح", "[": "ج", "]": "چ",
    "\\": "پ", "a": "ش", "d": "ی", "f": "ب",
    "j": "ت", "k": "ن", ";": "ک", "'": "گ",
    "z": "ظ", "x": "ط", "c": "ز", "v": "ر",
    "b": "ذ", "n": "د", "m": "ئ", ",": "و",
}

FA_TO_EN: dict[str, str] = {value: key for key, value in EN_TO_FA.items()}
# Accept common Arabic Unicode variants in addition to Persian ی and ک.
FA_TO_EN["ي"] = "d"
FA_TO_EN["ك"] = ";"


def convert_text(text: str) -> str:
    """Convert mapped characters in either direction and preserve other text.

    English uppercase letters are converted using the same mapping as their
    lowercase forms. Persian characters are converted back to lowercase
    English keys, matching the original application behavior.
    """
    result: list[str] = []
    for char in text:
        if char in FA_TO_EN:
            result.append(FA_TO_EN[char])
            continue

        lowered = char.lower()
        if len(lowered) == 1 and lowered in EN_TO_FA:
            result.append(EN_TO_FA[lowered])
        else:
            result.append(char)

    return "".join(result)
