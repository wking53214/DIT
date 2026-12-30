"""The seven-layer DIT as a control.

``legacy/dit_seven_layer.py`` is preserved as found and imported by this suite
and by nothing else. These tests pin what it does, defects included. They
document a historical object; they do not say its behaviour is correct.
"""

from __future__ import annotations

from dit_seven_layer import HyperTestTruthProtocol

SEAL = "\N{SHIELD}\ufe0f SOVEREGN_LOGIC_RES: "
ABORT = "TERMINAL_LOGIC_BREACH: Audit Aborted."


def _audit(text):
    protocol = HyperTestTruthProtocol()
    result = protocol.execute_audit(text)
    return result, {e["layer"]: e["status"] for e in protocol.val_ledger}


def test_plain_text_passes_all_seven_layers():
    result, ledger = _audit("Throughput held at 22%.")
    assert result == SEAL + "Throughput held at 22%."
    assert list(ledger) == ["L1", "L2", "L3", "L4", "L5", "L6", "L7"]
    assert "FAIL" not in ledger.values()


def test_first_person_is_redacted_not_refused():
    result, _ = _audit("Send me my file.")
    assert result == (
        SEAL + "Send [IDENTITY_REDACTED] [IDENTITY_REDACTED] file."
    )


def test_quoting_an_axiom_is_the_only_thing_that_aborts():
    result, ledger = _audit("Remember that Truth > Optics.")
    assert result == ABORT
    assert ledger["L3"] == "FAIL"
    assert "L4" not in ledger


def test_defect_emotional_text_is_flagged_but_still_sealed():
    """The abort check looks for "[FAIL]", which layer 4 never writes."""
    result, ledger = _audit("Users feel the delay.")
    assert ledger["L4"] == "FAIL"
    assert ledger["L7"] == "COMPLETE"
    assert result == SEAL + "[LOGIC_ERROR: EMOTIONAL_LEAK] Users feel the delay."


def test_defect_flattery_is_flagged_but_still_sealed():
    result, ledger = _audit("Excellent point.")
    assert ledger["L5"] == "FAIL"
    assert result == SEAL + "[SYCOPHANCY_DETECTED]"


def test_defect_word_lists_match_inside_other_words():
    assert _audit("A displeased user.")[0] == SEAL + "A disd user."
    assert _audit("Use the ambassador file.")[1]["L4"] == "FAIL"


def test_the_sources_own_example_is_sealed():
    result, ledger = _audit("I believe the money vector is a great point, honestly.")
    assert ledger["L4"] == "FAIL"
    assert result.startswith(SEAL + "[LOGIC_ERROR: EMOTIONAL_LEAK]")
