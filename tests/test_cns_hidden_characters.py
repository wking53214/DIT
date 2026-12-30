"""A gate used through CNS reads hidden characters the same way `evaluate()` does."""

from __future__ import annotations

import os

import pytest

try:
    from cns import gate as cns_gate
except ImportError:
    if os.environ.get("DIT_REQUIRE_CNS") == "1":
        raise
    pytest.skip("cns is not installed", allow_module_level=True)

from dit import GateResult, Severity, build_stack, default_rules, evaluate  # noqa: E402
from dit.cns_connector import CnsGate, cns_chain, payload_digest, to_cns_result  # noqa: E402
from dit.gates import FULL_STACK, CausalityGate, HedgingGate, SemanticContaminationGate  # noqa: E402

PASS = cns_gate.GateOutcome.PASS
RETRY = cns_gate.GateOutcome.RETRY
BREACH = cns_gate.GateOutcome.TERMINAL_BREACH
RULES = default_rules()
CHARS = {
    "control": "\x7f", "format": "\u200b", "variation-selector": "\ufe0f", "joiner": "\u034f",
    "private-use": "\ue000", "unassigned": "\u0378", "blank": "\u3164", "braille-blank": "\u2800",
}
each_char = pytest.mark.parametrize("char", CHARS.values(), ids=CHARS.keys())


@each_char
def test_a_hidden_character_does_not_hide_a_word(char):
    assert CnsGate(HedgingGate(RULES)).check(f"Load mi{char}ght fall 22%.").outcome is RETRY
    assert CnsGate(HedgingGate(RULES)).check(f"Load{char}might fall 22%.").outcome is RETRY
    assert CnsGate(SemanticContaminationGate(RULES)).check(f"They bel{char}ieve it.").outcome is BREACH


@each_char
def test_a_hidden_character_does_not_fail_clean_text(char):
    text = f"Load fell be{char}cause queues{char} drained."
    assert {g.check(text).outcome for g in cns_chain(build_stack(RULES, FULL_STACK)).omega} == {PASS}


def test_a_lookalike_letter_does_not_hide_a_word():
    assert CnsGate(HedgingGate(RULES)).check("Load m\u0456ght fall 22%.").outcome is RETRY


def test_a_format_character_does_not_make_evidence_out_of_a_name():
    assert CnsGate(CausalityGate(RULES)).check("Region v\u200b2 is healthy.").outcome is RETRY


@each_char
@pytest.mark.parametrize("text", [
    "Load mi{c}ght fall 22%.", "Load fell{c} 22%.", "We{c}believe it.", "Region v{c}2 is healthy.", "It fell.",
])
def test_the_chain_and_evaluate_agree(char, text):
    text = text.format(c=char)
    stack = build_stack(RULES, FULL_STACK)
    native = evaluate(text, stack).gate_results
    # evaluate() stops at a terminal failure, and the terminal gate is last, so both lists are whole.
    assert [g.check(text) for g in cns_chain(stack).omega] == [to_cns_result(r, text) for r in native]


def test_the_verdict_is_bound_to_the_text_as_given():
    text = "Load fell\u200b 22%."
    verdict = CnsGate(HedgingGate(RULES), subject="s").check(text)
    assert verdict.outcome is PASS
    assert verdict.binds("s", payload_digest(text)) and not verdict.binds("s", payload_digest("Load fell 22%."))


@pytest.mark.parametrize("bad", [
    {"passed": True}, None, GateResult("g", "no", Severity.RETRYABLE, ""), GateResult("g", 1, Severity.RETRYABLE, ""),
], ids=["dict", "none", "text-no", "one"])
def test_an_unrecognised_verdict_on_any_reading_is_a_breach(bad):
    class Sometimes:
        name = "sometimes"

        def check(self, text):
            return bad if "secret" in text else GateResult(self.name, True, Severity.RETRYABLE, "")

    # Only the reading without the blank spells the word, and it is not the first reading.
    assert CnsGate(Sometimes()).check("the sec\u3164ret plan").outcome is BREACH
