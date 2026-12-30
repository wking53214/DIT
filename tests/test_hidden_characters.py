"""Characters that show nothing on screen do not hide a word from the gates.

The rule matches the one in ZTS 13.1.0 (`src/zts/invisible.py`). A walk over every code point
holds it, so a character that is missed fails here by name.
"""

from __future__ import annotations

import asyncio
import sys
import unicodedata

import pytest

from dit import FAST, DeterministicIntegrityTower, Status, build_stack, default_rules, evaluate
from dit.fold import fold_for_matching, readings
from dit.gates import FULL_STACK

HIDDEN = {
    "control-c0": "\x01",
    "control-carriage-return": "\r",
    "control-delete": "\x7f",
    "control-c1-first": "\x80",
    "control-c1-next-line": "\x85",
    "control-c1-last": "\x9f",
    "format-zero-width-space": "\u200b",
    "format-zero-width-joiner": "\u200d",
    "format-soft-hyphen": "\u00ad",
    "variation-selector-1": "\ufe00",
    "variation-selector-16": "\ufe0f",
    "variation-selector-17": "\U000e0100",
    "variation-selector-256": "\U000e01ef",
    "combining-joiner": "\u034f",
    "mongolian-selector": "\u180b",
    "mongolian-selector-4": "\u180f",
    "khmer-vowel-aq": "\u17b4",
    "khmer-vowel-aa": "\u17b5",
    "private-use": "\ue000",
    "unassigned": "\u0378",
    "noncharacter": "\uffff",
}
BLANKS = {
    "blank-hangul-choseong": "\u115f",
    "blank-hangul-jungseong": "\u1160",
    "blank-hangul-filler": "\u3164",
    "blank-halfwidth-filler": "\uffa0",
    "blank-braille": "\u2800",
}
ALL = {**HIDDEN, **BLANKS}

#: (gate that must fail, text). Each text passes the other gates, or fails them for its own reason.
INSIDE = [
    ("identity", "Load fell 22% after o{c}ur change."),
    ("hedging", "Load mi{c}ght fall 22% on Monday."),
    ("hedging", "Load m{c}i{c}g{c}h{c}t fall 22% on Monday."),
    ("semantic_contamination", "Operators bel{c}ieve load fell 22%."),
]
BESIDE = [
    ("identity", "Load fell 22% after{c}our{c}change."),
    ("hedging", "Load{c}might fall 22% on Monday."),
    ("hedging", "Load might{c}fall 22% on Monday."),
    ("semantic_contamination", "Operators{c}believe load fell 22%."),
]
TOWER_STACK = build_stack(default_rules(), FULL_STACK)


def failed(text: str) -> set[str]:
    return {r.gate for r in evaluate(text, TOWER_STACK).gate_results if not r.passed}


@pytest.mark.parametrize("gate, text", INSIDE)
@pytest.mark.parametrize("char", ALL.values(), ids=ALL.keys())
def test_one_inside_a_word_does_not_hide_it(char, gate, text):
    assert gate in failed(text.format(c=char))


@pytest.mark.parametrize("gate, text", BESIDE)
@pytest.mark.parametrize("char", [c for n, c in ALL.items() if n != "format-soft-hyphen"],
                         ids=[n for n in ALL if n != "format-soft-hyphen"])
def test_one_in_place_of_a_space_does_not_hide_the_word(char, gate, text):
    assert failed(text.format(c=char)) == {gate}


@pytest.mark.parametrize("text", [
    "Load\x7fmi\u200bght fall 22%.", "Load\ue000mi\u00adght fall 22%.", "Load\u2800mi\u200dght\x85fall 22%.",
])
def test_one_beside_and_one_inside_together_are_caught(text):
    assert failed(text) == {"hedging"}


@pytest.mark.parametrize("char", ALL.values(), ids=ALL.keys())
def test_the_tower_does_not_release_a_hidden_hedge(char):
    async def generator(prompt: str) -> str:
        return f"Load mi{char}ght fall 22% on Monday."

    result = asyncio.run(DeterministicIntegrityTower(generator, config=FAST).run("report"))
    assert result.status is not Status.PASS and result.payload is None


class TestCleanTextStillPasses:
    @pytest.mark.parametrize("char", ALL.values(), ids=ALL.keys())
    @pytest.mark.parametrize("text", [
        "Load fell{c} 22% on Monday.", "{c}Load fell 22%.{c}", "Load fell because{c} queues drained.",
        "Load fell be{c}cause queues drained.", "Load fell 2{c}2% on Monday.",
    ])
    def test_a_hidden_character_does_not_fail_it(self, char, text):
        assert failed(text.format(c=char)) == set()

    @pytest.mark.parametrize("char", [c for n, c in ALL.items() if not n.startswith("format")],
                             ids=[n for n in ALL if not n.startswith("format")])
    @pytest.mark.parametrize("text", ["Load fell due{c}to retries.", "Load fell to{c}22% on Monday."])
    def test_one_in_place_of_a_space_does_not_hide_the_evidence(self, char, text):
        assert failed(text.format(c=char)) == set()

    @pytest.mark.parametrize("word", ["econo\u00admy", "vir\u00adus", "dis\u00admay"])
    def test_a_soft_hyphen_does_not_split_a_word(self, word):
        assert failed(f"The {word} report lists 22 items.") == set()

    def test_the_released_text_is_not_changed(self):
        text = "Load fell 22%\u200b on\ufe0f Monday."

        async def generator(prompt: str) -> str:
            return text

        result = asyncio.run(DeterministicIntegrityTower(generator, config=FAST).run("report"))
        assert result.status is Status.PASS and result.payload == text

    def test_plain_text_is_read_once(self):
        assert readings("Load fell 22%.\nNode 3 is up.\tDone.") == ("Load fell 22%.\nNode 3 is up.\tDone.",)


@pytest.mark.parametrize("char", ["\u200b", "\u200d", "\u2060", "\ufeff", "\u00ad"])
@pytest.mark.parametrize("text", ["Region v{c}2 is healthy.", "The Q{c}3 report is final."])
def test_a_format_character_does_not_make_evidence_out_of_a_name(char, text):
    assert failed(text.format(c="")) == failed(text.format(c=char)) == {"causality"}


class TestEveryCodePoint:
    def test_each_control_format_private_and_unassigned_character_is_removed(self):
        must_go = [chr(cp) for cp in range(sys.maxunicode + 1)
                   if unicodedata.category(chr(cp)) in ("Cc", "Cf", "Co", "Cn") and chr(cp) not in "\n\t"]
        assert len(must_go) > 800_000
        assert {f"U+{ord(c):04X}" for c in fold_for_matching("".join(must_go))} == set()

    def test_every_mark_on_a_digit_is_removed(self):
        marks = [chr(cp) for cp in range(sys.maxunicode + 1) if unicodedata.category(chr(cp)) in ("Mn", "Me")]
        assert fold_for_matching("".join("1" + m for m in marks)) == "1" * len(marks)

    def test_a_mark_on_a_blank_is_removed(self):
        assert fold_for_matching("a\u3164\u0301b") == "a b"

    @pytest.mark.parametrize("text", [
        "\u0939\u094b\u0902 \u0928\u0939\u0940\u0902", "\u05e9\u05b8\u05dc\u05d5\u05b9\u05dd",
        "\u0e17\u0e35\u0e48\u0e19\u0e35\u0e48", "a\n\nb\nc\td",
    ], ids=["hindi", "hebrew", "thai", "line-breaks"])
    def test_marks_that_spell_a_word_and_line_breaks_stay(self, text):
        assert fold_for_matching(text) == text


class TestCustomGates:
    """A gate without the marker must pass every reading, so an unknown gate fails closed."""

    class NoSecret:
        name = "no_secret"

        def check(self, text):
            from dit import GateResult, Severity
            return GateResult(self.name, "secret" not in text, Severity.RETRYABLE, "found")

    def test_a_custom_gate_sees_every_reading(self):
        assert not evaluate("the sec\u3164ret plan", (self.NoSecret(),)).passed
        assert evaluate("the pl\u3164an", (self.NoSecret(),)).passed
