import pytest

from conftest import COMPLIANT, constant, run, scripted
from dit import (
    FAST,
    FULL_STACK,
    GSA_V13_PATTERNS,
    DeterministicIntegrityTower,
    HashChainLedger,
    LoopScope,
    RuleSet,
    StasisSigner,
    Status,
    TowerCollapse,
    build_stack,
    default_rules,
    evaluate,
    state_digest,
)


def tower(generator, **kwargs):
    kwargs.setdefault("config", FAST)
    return DeterministicIntegrityTower(generator, **kwargs)


def test_compliant_payload_passes_on_the_first_attempt():
    result = run(tower(constant(COMPLIANT)).run("status"))
    assert result.status is Status.PASS
    assert result.ok
    assert result.parity == 1.0
    assert result.attempts == 1
    assert result.payload == COMPLIANT


def test_released_payload_carries_a_verifiable_signature():
    signer = StasisSigner(b"0123456789abcdef0123456789abcdef", "test-key")
    result = run(tower(constant(COMPLIANT), signer=signer).run("status"))
    assert signer.verify(result.payload, result.checksum)
    block = result.metadata["signature"]
    assert block["algorithm"] == "hmac-sha256"
    assert block["key_id"] == "test-key"
    assert signer.check_block(result.payload, block) is None


def test_drift_is_recovered_after_the_delta_lands():
    """The retry prompt carries the delta, and a generator that reads it
    clears on attempt 2. The GSA v13.0 engine does this too; see
    test_v13_recovers_from_drift_when_the_generator_reads_the_delta."""
    generator = scripted("I think we can optimize the pipeline.", COMPLIANT)
    result = run(tower(generator).run("status"))
    assert result.status is Status.PASS
    assert result.attempts == 2
    assert "INSTRUCTIONAL_DELTA" in generator.prompts[1]


def test_retry_prompt_names_every_failed_gate():
    generator = scripted("I think this may work.", COMPLIANT)
    run(tower(generator).run("status"))
    delta = generator.prompts[1]
    assert "First-person" in delta
    assert "hedging" in delta


def test_exhaustion_is_a_value_not_an_exception():
    """The audit's 'Brittle Exception-Driven Flow Control'."""
    result = run(tower(constant("I think this may work.")).run("status"))
    assert result.status is Status.EXHAUSTED
    assert not result.ok
    assert result.payload is None
    assert result.attempts == FAST.max_attempts
    assert result.failures


def test_exhausted_parity_reports_how_close_the_render_came():
    result = run(tower(constant("Throughput rose sharply.")).run("status"))
    # identity and hedging pass, causality does not: 2 of 3.
    assert result.parity == pytest.approx(2 / 3, abs=1e-4)


def test_run_strict_preserves_the_historical_contract():
    with pytest.raises(TowerCollapse) as excinfo:
        run(tower(constant("I think this may work.")).run_strict("status"))
    assert "1.0000 Parity unachievable" in str(excinfo.value)
    assert excinfo.value.result.status is Status.EXHAUSTED


def test_run_strict_returns_the_result_on_success():
    result = run(tower(constant(COMPLIANT)).run_strict("status"))
    assert result.ok


def test_history_records_every_attempt():
    generator = scripted("I think this may work.", COMPLIANT)
    result = run(tower(generator).run("status"))
    assert [record.attempt for record in result.history] == [1, 2]
    assert result.history[0].failures
    assert result.history[1].passed


def test_repeated_output_is_classified_as_oscillation():
    result = run(tower(constant("Throughput rose sharply.")).run("status"))
    assert any("loop" in reason.lower() for reason in result.failures)


def test_loop_memory_does_not_leak_between_transactions():
    """The audit's 'State Leakage across Transactions'.

    The same compliant payload in two separate transactions is not a loop.
    """
    engine = tower(constant(COMPLIANT))
    first = run(engine.run("status"))
    second = run(engine.run("status"))
    assert first.status is second.status is Status.PASS


def test_instance_scope_is_available_when_asked_for():
    engine = tower(constant(COMPLIANT), config=FAST.with_(loop_scope=LoopScope.INSTANCE))
    assert run(engine.run("status")).status is Status.PASS
    assert run(engine.run("status")).status is Status.EXHAUSTED


def test_normalization_runs_after_the_gates():
    """The audit's 'Destructive Normalization Ordering'.

    The gates judge the payload as generated; the abstract-verb rewrite
    happens on release. test_audit_findings.py pins the failure mode this
    ordering removes.
    """
    payload = "Teams optimize throughput because load rose 12%."
    result = run(tower(constant(payload)).run("status"))
    assert result.status is Status.PASS
    assert result.payload == "Teams use throughput because load rose 12%."
    assert result.metadata["normalized"] is True


def test_result_exposes_the_digest_of_the_gated_raw_text():
    payload = "Teams optimize throughput because load rose 12%."
    ledger = HashChainLedger()
    result = run(tower(constant(payload), ledger=ledger).run("status"))
    assert result.metadata["raw_digest"] == state_digest(payload)
    assert ledger.entries()[0]["raw_digest"] == state_digest(payload)
    assert ledger.entries()[0]["payload_digest"] == state_digest(result.payload)


def test_released_payload_passes_the_gates_it_was_judged_by():
    """A rule set whose normalizer touches gate vocabulary must not release
    text the gate stack rejects. The normalized payload is re-gated."""
    hazardous = dict(GSA_V13_PATTERNS)
    hazardous["prohibited_abstract_verbs"] = r"\b(optimize|driven by)\b"
    engine = tower(
        constant("Throughput shifted driven by cache pressure."),
        rules=RuleSet.from_mapping(hazardous, name="hazardous"),
    )
    result = run(engine.run("status"))
    assert result.status is not Status.PASS or evaluate(result.payload, engine.gates).passed


def test_terminal_breach_refuses_without_spending_retries():
    engine = tower(
        constant("The team believes 4 nodes failed."),
        gates=build_stack(default_rules(), FULL_STACK),
    )
    result = run(engine.run("status"))
    assert result.status is Status.TERMINAL_BREACH
    assert result.attempts == 1
    assert result.metadata["terminal_gate"] == "semantic_contamination"
    assert result.payload is None


def test_ledger_seals_every_transaction():
    ledger = HashChainLedger()
    engine = tower(constant(COMPLIANT), ledger=ledger)
    result = run(engine.run("status"))
    assert result.ledger_hash == ledger.head
    assert len(ledger) == 1
    assert ledger.verify()


def test_ledger_records_refusals_too():
    ledger = HashChainLedger()
    engine = tower(constant("I think this may work."), ledger=ledger)
    result = run(engine.run("status"))
    assert ledger.entries()[0]["status"] == Status.EXHAUSTED.value
    assert result.ledger_hash is not None


def test_ledger_stores_digests_not_payloads():
    """A tower that governs sensitive text must not leak it into the audit
    trail. The chain proves what was released without restating it."""
    ledger = HashChainLedger()
    run(tower(constant(COMPLIANT), ledger=ledger).run("secret prompt"))
    entry = ledger.entries()[0]
    assert entry["payload_digest"] == state_digest(COMPLIANT)
    assert COMPLIANT not in str(entry)
    assert "secret prompt" not in str(entry)


def test_telemetry_reports_the_transaction_arc():
    engine = tower(scripted("I think this may work.", COMPLIANT))
    run(engine.run("status"))
    events = [event["event"] for event in engine.telemetry.events]
    assert events == [
        "transaction.start",
        "transaction.retry",
        "transaction.pass",
    ]


def test_retry_budget_is_honoured_exactly():
    generator = constant("I think this may work.")
    engine = tower(generator, config=FAST.with_(max_attempts=2))
    result = run(engine.run("status"))
    assert result.attempts == 2
    assert len(generator.prompts) == 2


def test_citadel_processor_alias_is_the_tower():
    from dit import CitadelProcessor

    assert CitadelProcessor is DeterministicIntegrityTower


def test_generator_receives_the_original_prompt_first():
    generator = constant(COMPLIANT)
    run(tower(generator).run("the original prompt"))
    assert generator.prompts[0] == "the original prompt"


def test_an_empty_gate_list_is_refused_rather_than_releasing_any_text():
    with pytest.raises(ValueError, match="empty gate list"):
        DeterministicIntegrityTower(scripted("anything at all"), gates=[])
    with pytest.raises(ValueError, match="empty gate list"):
        DeterministicIntegrityTower(scripted("anything at all"), gates=())


def test_leaving_gates_unset_still_builds_the_default_stack():
    tower = DeterministicIntegrityTower(scripted("hello"))
    assert len(tower.gates) > 0
