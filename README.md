# DIT, Deterministic Integrity Tower

Deterministic **mediation proxy** for probabilistic generator text. Version `13.2.2` (`src/dit`). Text that cannot satisfy the gate stack does not leave the tower when it is sent through `DeterministicIntegrityTower.run()`, and only for the gates that tower was built with (a custom gate list can be weaker). `evaluate()` blocks nothing, and a caller can still use the generator directly or ignore a verdict. Text that can leaves normalized, paced, signed, and optionally sealed on a hash chain. "Deterministic" holds only for the same text, key and clock: each ledger hash includes a `time.time()` timestamp (unless a clock is passed in), `latency_ms` varies between runs, and a tower built without a signer signs with a random key made for that process.

## Role Within ≡TACK

- **What it is.** An output integrity gate for generator text: gates, normalizer, pacing, HMAC signing and an optional hash chain.
- **Authority matrix.** Evaluation (heuristic gates), evidence generation (HMAC signature, optional hash chain). It does not define policy, authorize, or authenticate a caller. The HMAC key is one symmetric key, so a signature shows integrity under that key, not who signed.
- **Does not own.** Policy, authorization, truth of the generator's claims, or transformation conservation (Conservation Kernel).
- **Depends on.** See `pyproject.toml` (not re-listed here). The README states a CNS connection is optional (section 8).
- **Depended on by.** sentinel_os `epistemic/dit_gate.py` (checked 2026-12-10 at sentinel_os `f7e81e9`). Its `sentinel_os/requirements.txt` pins this repository at commit `68f88a0` (on main; checked 2026-12-30 at sentinel_os `ea5edad`). It calls `evaluate()` with two gates (hedging and semantic contamination) and does not use the tower, the signer or the ledger. Its default mode is `record`: the verdict is written beside the governance decision and never changes it, and if DIT cannot be imported it records "unavailable" and carries on. Two other consumers, checked 2026-12-10: CNS's `chains/full_chain.py` and `chains/ecology_answer.py` wrap DIT gates in `dit.cns_connector.CnsGate`, and CNS's `.github/workflows/chains.yml` checks out DIT main with no pin; observe-perceive's CNS demo (`examples/cns_demo/fixture_dit.py`) imports `dit` and `dit.cns_connector`, pinned in its `requirements-demo.txt` at `c801374` (31 commits behind DIT main at `dbf86ba`). None of the three uses the signer or the ledger.
- **Fail behavior.** Closed: failing gates do not emit unsealed text, and refusal is a value (`TowerResult.status`). Gates are regex and heuristic, so false positives and negatives exist. One default is open (EXECUTED 2026-11-18). A tower built with no `signer` signs with a random key made for that one process (key id `ephemeral-...`, and `metadata["ephemeral_signature"]` is true), so its signatures cannot be checked once the process ends. A tower given an empty gate list is refused with a `ValueError` (changed 2026-11-21; before, it released any text). A lasting key is used only when the caller passes `StasisSigner.from_env()`, which reads it from an environment variable with no HSM and raises `MissingSigningKey` when it is absent.

EXECUTED 2026-11-18 at `5e2e290`, Python 3.13, fresh environments. `pip install -e ".[dev]"` then `pytest`: 161 passed, 2 skipped (the two skipped modules need CNS). Re-run 2026-11-19 at `59e9b25`: 161 passed, 2 skipped. Re-run 2026-11-21 after the empty-gate-list change (no CNS installed): 166 passed, 2 skipped; the with-CNS run was not repeated. With the `cns` extra and `DIT_REQUIRE_CNS=1`, as CI's second job runs it: 196 passed, none skipped, at CNS `v4.0.0` (the pin then) and at `v4.1.0`. Re-run 2026-12-09 at `dbf10f5` with CNS `v4.4.0` (the pin then) and `DIT_REQUIRE_CNS=1`: 201 passed, none skipped. `python -m dit` and both `legacy/` scripts exit 0. The earlier line here ("196 passed", 2026-11-15) is the with-CNS count. CI (`.github/workflows/tests.yml`) runs `pytest` on Python 3.11, 3.12 and 3.13 and the CNS job on 3.11 and 3.12; run `48412128655` on `dbf86ba` (2026-12-09) passed all five jobs, with 166 passed, 2 skipped in the 3.11 test job and 201 passed in the 3.12 CNS job.

## Quick start

Checked 2026-12-09 in a throwaway copy of this branch (Python 3.13). Install from a clone with `pip install -e .` (no runtime dependencies). `evaluate()` judges text you already have and blocks nothing:

```python
from dit import evaluate

verdict = evaluate("I think this might help.")
print(verdict.passed, verdict.failures)   # False, three failure messages (identity, hedging, causality)
print(evaluate("Throughput held because queue depth fell 22%.").passed)   # True
```

`run()` is the call that withholds failing text. It needs an async generator you supply:

```python
import asyncio
from dit import DeterministicIntegrityTower, HashChainLedger

async def generator(prompt: str) -> str:
    return "Throughput held because queue depth fell 22%."

tower = DeterministicIntegrityTower(generator, ledger=HashChainLedger())
result = asyncio.run(tower.run("status"))
print(result.status, result.parity, result.payload)   # Status.PASS 1.0 Throughput held ...
```

**Configuration.** `TowerConfig` (`src/dit/config.py`) is a frozen object passed as `config=`; the default is `HISTORICAL` and `FAST` turns pacing off. Fields: `max_attempts` (5), `generator_timeout_seconds` (120, or `None` for no limit), `pacing_enabled`, `target_latency_ms`, `pacing_coefficient`, `pacing_seconds_per_word`, `max_pause_seconds`, `loop_scope` (`RUN` or `INSTANCE`), `loop_cache_entries`, `loop_cache_ttl_seconds`, `max_delta_chars` and `max_prompt_chars`. Bad values raise `ValueError`. The signing key comes from `DIT_STASIS_KEY` and its label from `DIT_STASIS_KEY_ID`, read only by `StasisSigner.from_env()`. The `cns` extra is pinned to CNS tag `v5.0.0` in `pyproject.toml`.

## 1. Pipeline Position & Role

**OUTPUT INTEGRITY** (post-generation, pre-downstream-trust). Complements Conservation Kernel (transformation conservation) and ANVIL (execution lineage). Consumed by [`sentinel_os`](https://github.com/wking53214/sentinel_os) `epistemic/dit_gate.py` (pinned to commit `80fe8a7`; evaluate() API). **Not** a stage in the observe-perceive orchestrator chain.

```text
generator → oscillation guard → gate stack → normalizer → kinetic governor → HMAC-SHA256 signer (key ID recorded) → optional HashChainLedger → TowerResult
```

## 2. Full System Scope & Architectural Depth

Assembly of recovered GSA v13 Citadel processor + Deterministic Policy Runtime, with Tier 1 audit findings closed.

| Piece | Status |
|---|---|
| `src/dit/` | Live tower |
| `legacy/gsa_v13_citadel_processor.py` | Recovered engine, defects included; test control only |
| `legacy/gsa_v13_1_citadel_processor.py` | Recovered v13.1 engine; one v13.0 defect repaired; test control only |
| `legacy/dpr_runtime.py` | Recovered; two documented defects; not imported by tower |
| `legacy/dit_seven_layer.py` | Recovered; defects pinned by tests; not imported by tower |

Gates (`FULL_STACK` / `GSA_V13_STACK`): Identity, Hedging, Causality, Semantic contamination, independent predicates over **raw generated text**. The default stack is GSA_V13_STACK (identity, hedging, causality); pass gates=build_stack(rules, FULL_STACK) to add the terminal semantic contamination gate. Retry with instructional delta up to a budget. `run()` returns refusal values; `run_strict()` raises (`TowerCollapse`) for the historical GSA v13 contract. A generator call that takes longer than `generator_timeout_seconds` raises `GeneratorTimeout` from either one. The limit cannot interrupt a generator that blocks the event loop instead of awaiting.

`StasisSigner.from_env()` HMAC-SHA256, key from `DIT_STASIS_KEY`, key ID from `DIT_STASIS_KEY_ID`. Missing key → `MissingSigningKey`. `HashChainLedger.verify()` recomputes every digest and returns `False` on tamper; `require_intact()` raises `LedgerTampered`. The chain is a Python list in memory, lost when the process ends, and its digests are unkeyed SHA-256, so anyone who can edit the list can recompute a consistent chain: it shows tampering only against a head kept somewhere trusted. The HMAC signature covers the released payload string only, not the gate list, rules, status or time, and anyone holding the key can sign any text. `KineticGovernor` paces release. `OscillationGuard` SHA-256 digests bounded loops.

Lineage: CITADEL regex enforcer → this tower. CITADEL remains an archive.

## 3. What It Does NOT Do / Non-Goals

- Does not decide policy or authorize execution.
- Does not prove the generator's claim is true.
- Regex/heuristic gates ≠ semantic understanding. Hedging/identity/causality patterns can false-positive and false-negative.
- Does not replace Conservation Kernel propositions.

## 4. Brutally Honest Current Status & Gaps

| Gap | Detail |
|---|---|
| Pattern uncalibrated | `GSA_V13_PATTERNS` / default rules, linguistic, not empirically calibrated on a labeled corpus shipped here. |
| Sentinel pin | sentinel_os pins commit `68f88a0` (2026-12-29, on main), which has the hidden-character rule described in the next row. It calls `evaluate()` only, so the 13.2.0 change to the CNS connector does not affect it. Checked 2026-12-30 at sentinel_os `ea5edad`. `68f88a0` and earlier commits all say version 13.1.0, so pip does not replace one with another in an environment that already has DIT: uninstall `dit` first. |
| Hidden characters | Before the gates read the text, characters that show nothing on screen (control characters except line feed and tab, format, private-use and unassigned characters, variation selectors and similar marks, and accent marks on anything but a letter) are taken out of the copy the gates read. Nine blank characters (U+115F, U+1160, U+3164, U+FFA0, U+2800, U+FFFC, U+1D159, U+13441, U+13442) and the line and paragraph separators (U+2028, U+2029) are read both as a space and as nothing. The rule is the one in ZTS 13.1.1. The gates also read copies where a hidden character counts as a gap: a gate that looks for a forbidden word must pass every copy, and the causality gate needs its evidence in one (it skips the copy with gaps at format characters, which could split a number out of a name). This step does not change the released text, so hidden characters stay in it. Not caught: some phrases with more than one hidden character (including the same one used twice), the Ogham space mark (U+1680), which most fonts draw as a short line, a soft hyphen in place of a space, and visible tricks such as a zero typed for the letter o. A hidden character inside a longer word can fail clean text when the pieces look like a flagged word (an invisible times sign before the letter i in math, for example). This applies to `evaluate()`, `run()` and, since 13.2.0, everything in the CNS connector (`evaluate_to_cns()`, `cns_chain()`, `CnsGate`). Calling a gate's own `check()` reads the text as given, with no cleanup. |
| HMAC key in env | `KEY_ENV_VAR`; no HSM. Used only when `StasisSigner.from_env()` is passed in; the default signer is a throwaway key (see "Fail behavior" above). |
| Dual ledgers | DIT's HashChainLedger is not sentinel_os Postgres and not observe-perceive ExecutionLedger. |
| Async generator required | Caller supplies `async def generator(prompt) -> str`. |

`python -m dit` demo. `pytest` under `tests/`.

## 5. Core Invariants & Guarantees

Fail-closed: failing gates do not emit unsealed text. Recomputation of ledger hashes. Every released payload is signed; without a configured signer, with a random per-process key. Refusal is a value (`TowerResult.status`), not a log line.

## 6. Inputs, Outputs & Type Contracts

```python
from dit import DeterministicIntegrityTower, HashChainLedger, StasisSigner, TowerResult
# TowerResult: status, parity, payload, ledger_hash, attempts...
```

## 7. Stack Integration Topology

```text
CITADEL (archive regex)  →  DIT tower
                              ├─ sentinel_os epistemic/dit_gate.py  (LIVE: pinned at 68f88a0; evaluate() only, record mode by default)
                              ├─ CNS chains/                        (CnsGate; CI checks out DIT main)
                              └─ observe-perceive                   (CNS demo only, pinned at c801374; not the orchestrator chain)
```

Apache-2.0. Provenance: `docs/PROVENANCE.md`, `docs/AUDIT_REMEDIATION.md`. Design and limits: `docs/ARCHITECTURE.md`. Security: `SECURITY.md`.

## 8. Connecting to CNS (optional)

DIT stands alone: no runtime dependency, and the whole suite passes without
CNS installed. If CNS is present, `dit.cns_connector` expresses DIT's
verdicts as CNS gate results so they can be resolved alongside gates from
other repositories.

```
pip install -e ".[cns]"        # from a clone of this repository
pip install "dit[cns] @ git+https://github.com/wking53214/DIT.git"
```

Do not use the bare form `pip install 'dit[cns]'`, which this section used to show. This package is
not published under that name. An unrelated public package called `dit` (an information-theory
library, version 2.4 on 2026-11-18) would be installed in its place, with no CNS (EXECUTED as a dry
run; the second line above was installed and the example below ran).

```python
from dit.cns_connector import evaluate_to_cns
from cns.gate import resolve

verdicts = evaluate_to_cns(text, subject="reply-1")
resolve(verdicts)        # PASS, RETRY or TERMINAL_BREACH, fail-closed
```

For an actual successful TowerResult, use tower_result_to_cns(tower,
result, subject=...) instead of binding a separate input string. That helper
re-runs the tower's configured gates on the exact released payload and binds
the CNS verdicts to that payload, DIT's native payload digest, signature block,
checksum and optional ledger hash. The helper checks the native signature
with the tower's signer and verifies an attached ledger at the recorded head.
The CNS digest does not establish signer identity or replace that native
evidence; callers needing truncation detection must retain a trusted ledger
head outside the ledger.

| DIT | CNS |
|---|---|
| where it judges | `OMEGA`: the payload as generated. DIT has no precondition end and the connector does not invent one, so `cns_chain(...).complete()` is `False` by design. |
| passed | `PASS` |
| failed, retryable | `RETRY` |
| failed, terminal | `TERMINAL_BREACH` |
| anything else: not a DIT `GateResult`, `passed` not a `bool` (`"no"`), `severity` not a `Severity` member (`"terminal"` as a plain string) | `TERMINAL_BREACH`, never a pass and never downgraded to `RETRY` |
| judged text | `subject` label plus a digest, so a verdict cannot be moved onto other text |

Without CNS installed, the connector's functions raise `CnsNotInstalled` with
the install command. Nothing else in DIT changes. The command that message prints is
the git URL form, `pip install 'dit[cns] @ git+https://github.com/wking53214/dit.git@main'` (`INSTALL_HINT` in
`src/dit/cns_connector.py`), not the bare form warned about above.
