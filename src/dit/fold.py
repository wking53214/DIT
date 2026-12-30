"""Matching-only folding: invisible characters and lookalike letters must not hide a word from a gate.

The rule for invisible characters is the one in ZTS 13.1.1 (`src/zts/invisible.py`), copied because DIT
has no dependencies. Change both together.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable

# Letters from other scripts that look like Latin ones. Folded only inside a word that
# already mixes in Latin letters, so genuine Cyrillic or Greek text is left alone.
_LOOKALIKES = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0445": "x",
    "\u0443": "y", "\u0456": "i", "\u0458": "j", "\u0455": "s", "\u04bb": "h",
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K", "\u041c": "M", "\u041d": "H",
    "\u041e": "O", "\u0420": "P", "\u0421": "C", "\u0422": "T", "\u0425": "X",
    "\u03b1": "a", "\u03bf": "o", "\u03bd": "v", "\u03c1": "p",
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0397": "H", "\u0399": "I", "\u039a": "K",
    "\u039c": "M", "\u039d": "N", "\u039f": "O", "\u03a1": "P", "\u03a4": "T", "\u03a7": "X",
    "\u03a5": "Y", "\u0396": "Z",
}
_WORD = re.compile(r"\w+", re.UNICODE)

#: Drawn as a gap on some screens and as nothing on others: the Hangul fillers, the empty braille cell, the
#: object placeholder, the null notehead, two blank hieroglyphs, and the line and paragraph separators.
BLANKS = frozenset("\u115f\u1160\u3164\uffa0\u2800\ufffc\U0001d159\U00013441\U00013442\u2028\u2029")
#: Zero-width characters that Python files under "mark": the combining joiner, Khmer inherent vowels,
#: Mongolian selectors, variation selectors.
_ZERO_WIDTH_MARKS = frozenset(
    chr(code)
    for first, last in (
        (0x034F, 0x034F), (0x17B4, 0x17B5), (0x180B, 0x180F), (0xFE00, 0xFE0F), (0xE0100, 0xE01EF),
    )
    for code in range(first, last + 1)
)
_SOFT_HYPHEN = "\u00ad"
#: Printable ASCII, line breaks and tabs: nothing here is hidden, so one reading is enough.
_PLAIN = re.compile(r"[\n\t -~]*")


def is_invisible(char: str) -> bool:
    """True for a character that takes no room on screen wherever it stands.

    Categories starting with C are control, format, private-use, unassigned and surrogate.
    """
    if char in "\n\t":
        return False
    return unicodedata.category(char).startswith("C") or char in _ZERO_WIDTH_MARKS


def visible(text: str) -> list[bool]:
    """For each character of ``text``: does it stay?

    False for an invisible character and for an accent-style mark whose base is not a letter.
    """
    keep: list[bool] = []
    on_letter = False
    for char in text:
        if is_invisible(char):
            keep.append(False)
            continue
        category = unicodedata.category(char)
        if category in ("Mn", "Me"):
            keep.append(on_letter)
            continue
        if category != "Mc":  # a spacing vowel sign belongs to the letter before it
            on_letter = category.startswith("L") and char not in BLANKS
        keep.append(True)
    return keep


def _clean(text: str, *, blank: str = " ", gap_for: Callable[[str], bool] = lambda char: False) -> str:
    """``text`` without its hidden characters. Each one that ``gap_for`` accepts leaves a space instead."""
    return "".join(
        (blank if char in BLANKS else char) if keep else " " if gap_for(char) else ""
        for char, keep in zip(text, visible(text), strict=True)
    )


def fold_for_matching(text: str) -> str:
    """Drop invisible characters and fold lookalike letters inside mixed-script words.

    The gates match fixed English words letter for letter, so a zero-width character
    or one Cyrillic lookalike inside a word hid it from them. Characters that show
    nothing on screen are removed, and a blank becomes a space. A lookalike is replaced only when its word also
    holds a Latin letter, so ordinary Cyrillic or Greek words are untouched. A word
    made only of lookalikes (a lone Greek capital iota, say) is not folded.
    """
    return _fold_lookalikes(_clean(text))


def readings(text: str, *, format_gaps: bool = True) -> tuple[str, ...]:
    """Every way ``text`` can be read, the ordinary folded copy first. One copy when nothing is hidden.

    Removing a character can glue two words together ("might" and the word after it), and a blank may
    show as nothing inside a word, so one copy is not enough. The others are: blanks removed; a space for
    every hidden character except the soft hyphen, which belongs inside a word; and a space for every
    hidden character that is not a format character, for text that holds both kinds.

    ``format_gaps=False`` leaves out the copy that puts a space at format characters. A gate that needs
    evidence reads without it: a zero-width space in "v2" must not make a number out of a name.
    """
    if _PLAIN.fullmatch(text):
        return (text,)
    copies = [
        _clean(text),
        _clean(text, blank=""),
        _clean(text, gap_for=lambda char: unicodedata.category(char) != "Cf"),
    ]
    if format_gaps:
        copies.append(_clean(text, gap_for=lambda char: char != _SOFT_HYPHEN))
    return tuple(dict.fromkeys(_fold_lookalikes(copy) for copy in copies))


def _fold_lookalikes(text: str) -> str:
    def fix(match: "re.Match[str]") -> str:
        word = match.group(0)
        if not any("a" <= ch.lower() <= "z" for ch in word):
            return word
        return "".join(_LOOKALIKES.get(ch, ch) for ch in word)

    return _WORD.sub(fix, text)
