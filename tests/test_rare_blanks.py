"""Six rarer characters that draw nothing are read like the five common blanks: as a space and as nothing."""

from __future__ import annotations

import asyncio
import unicodedata

import pytest

from dit import FAST, DeterministicIntegrityTower, Status, build_stack, default_rules, evaluate
from dit.fold import fold_for_matching
from dit.gates import FULL_STACK
from test_hidden_characters import BESIDE, INSIDE

RARE = {
    "line-separator": "\u2028",
    "paragraph-separator": "\u2029",
    "object-replacement": "\ufffc",
    "null-notehead": "\U0001d159",
    "hieroglyph-full-blank": "\U00013441",
    "hieroglyph-half-blank": "\U00013442",
}
STACK = build_stack(default_rules(), FULL_STACK)
each_rare = pytest.mark.parametrize("char", RARE.values(), ids=RARE.keys())


def failed(text: str) -> set[str]:
    return {r.gate for r in evaluate(text, STACK).gate_results if not r.passed}


@each_rare
@pytest.mark.parametrize("gate, text", [*INSIDE, *BESIDE])
def test_one_does_not_hide_a_word(char, gate, text):
    assert gate in failed(text.format(c=char))


@each_rare
@pytest.mark.parametrize("text", [
    "Load fell{c} 22% on Monday.", "Load fell 22%.{c}Node 3 is up.", "Load fell be{c}cause queues drained.",
    "Load fell due{c}to retries.", "Load fell to{c}22% on Monday.",
])
def test_clean_text_still_passes(char, text):
    assert failed(text.format(c=char)) == set()


@each_rare
def test_the_tower_holds_a_hidden_hedge_and_leaves_clean_text_as_it_is(char):
    def run(text: str):
        async def generator(prompt: str) -> str:
            return text

        return asyncio.run(DeterministicIntegrityTower(generator, config=FAST).run("report"))

    assert run(f"Load mi{char}ght fall 22%.").payload is None
    clean = run(f"Load fell 22%.{char}Node 3 is up.")
    assert clean.status is Status.PASS and clean.payload == f"Load fell 22%.{char}Node 3 is up."


@each_rare
def test_one_takes_no_accent(char):
    if unicodedata.category(char) == "Cn":  # newer than this Python version: removed, so the accent is on "a"
        return
    assert "\u0301" not in fold_for_matching(f"a{char}\u0301b")
