from __future__ import annotations

import unicodedata


def pronunciation_guide(pinyin: str) -> str:
    """Return a compact English-speaker bridge; tone-marked pinyin remains authoritative."""
    plain = "".join(
        character
        for character in unicodedata.normalize("NFD", pinyin.lower())
        if unicodedata.category(character) != "Mn"
    ).replace("ü", "yu")
    replacements = (
        ("zh", "j"),
        ("ch", "ch"),
        ("sh", "sh"),
        ("q", "ch"),
        ("x", "sy"),
        ("c", "ts"),
        ("r", "r"),
    )
    for source, target in replacements:
        plain = plain.replace(source, target)
    return plain
