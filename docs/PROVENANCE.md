# Provenance

What DIT was, where the evidence for it lives, and which parts of this
repository are recovery versus reconstruction.

## The name

**DIT: Deterministic Integrity Tower.** The expansion is not inferred. It
appears in the class docstring of the recovered engine:

> `Deterministic Integrity Tower (DIT) Core Engine.`
> (`CitadelProcessor`, GSA v13.0)

and in the engine's own banner and terminal error:

> `--- INITIALIZING DETERMINISTIC INTEGRITY TOWER (GSA v13.0) ---`
> `GSA_CRITICAL_ERROR: Deterministic Integrity Tower collapsed. 1.0000 Parity unachievable.`

The owner chose the name on 2026-04-14, in a Gemini chat, to replace
"Citadel". The same day's naming list already calls the design v13.0. No
earlier use of the name was found. The highest version label found is v13.3, on
a Citadel scoring module (source 13).

## Primary sources

Sources 1 to 9 are in the owner's Google Drive archive, and their dates are the
dates of the files. Sources 10 to 14 are chat records, dated by message, and
show that the code is older than those files.

| # | Source | Date | What it carries |
|---|---|---|---|
| 1 | `System Audit: Deterministic Integrity Tower - Google Gemini.pdf` (`1P1WUCoXt76wWVdTZlnictEHK16S0dYfO`), chat `1bbb2a96eeb60dd7` | 2026-07-07 | The complete GSA v13.0 engine source, plus the Tier 1 architectural baseline audit of it. The authoritative source for both `legacy/` and `docs/AUDIT_REMEDIATION.md`. |
| 2 | `CLIP (Citadel Linguistic Integrity Pipeline)` (Google Doc, `1H68BI_4SDLMJEqBUzLV7Bu1Ow07BS6yv-z7IOgLq4MY`) | 2026-08-13 | A second copy of `CitadelProcessor` and the gate classes with the same code, confirming source 1 is not a one-off transcription. Also carries the later `LinguisticComplianceGate` consolidation. |
| 3 | `Iceberg Architecture Dependencies and Missing Modules` (Google Doc, `1_1rmV8OH969BsCBieEJtuLKTTQAvoS-F-jUJ9tAYATg`) | 2026-08-13 | DIT as a layer of the unified Sentinel OS kernel: `sentinel_os/epistemic/dit_gate.py`, `HyperTestTruthProtocol`, the bedrock axioms, and `HashChainLedger` with its 64-zero genesis anchor. |
| 4 | `Citadel: Linguistic Governance Engine - Google Gemini.pdf` (`1LznwGoI27fnN66k1xm_5Ypza-vR3ELW7`) | 2026-07-08 | The Citadel-era antecedent the tower grew out of. It does not use the name DIT. |
| 5 | Gemini Apps Activity export, record `1178`, artifact `core/dpr_runtime.py` | 2026-06-19 | The Deterministic Policy Runtime: intake validation and attestation. The v13.0 engine is older (source 12). Preserved in `legacy/dpr_runtime.py`. |
| 6 | `What is this_ import re ... - Google Gemini.pdf` (`1FZBLFfvE7GVXU0RV0Bnrwvt-vRb64ZDV`) | 2026-07-07 | A third copy of the v13.0 engine, printed ten minutes after source 1. |
| 7 | `Analyzing A Text Sanitization Protocol - Google Gemini.pdf` (`12d2i1N7V-v8XS6qKzamSfIkfB8EAPmq_`) | 2026-07-07 | The full seven-layer `HyperTestTruthProtocol`, whose docstring reads "Deterministic Integrity Tower (DIT) Implementation". Source 3 carries a shortened form of it. |
| 8 | `file_00000000faa0722f9e83f3364e024bc5.dat` (`1T7ax6y2jFgY3WKEUsBxXV-ow3NB4I099`) | not dated | A plain-text copy of the v13.0 engine, not a print, so its indentation and comments are intact. |
| 9 | `RLCF Code Evolution Audit - Google Gemini.pdf` (`1HBi3RAvemtB9p96zCBEeqeZtyonvEXoW`), chat `ed2b0938047b4843` | 2026-07-07 | A different class, named `DeterministicIntegrityTower` and also labelled GSA v13.0. |
| 10 | Gemini Apps Activity export, record `2000` | 2026-04-23 | The earliest dated copy of the seven-layer `HyperTestTruthProtocol`. Its code matches source 7. |
| 11 | Gemini Apps Activity export, record `1773` | 2026-05-29 | `GSA_DIT`, a different class with the DIT name. It takes its signing key as an argument. |
| 12 | ChatGPT export, a "code library" chat | 2026-06-04 | The earliest dated copy of the complete v13.0 engine. It already has the hard-coded key. Gemini record `1557` carries it later the same day. |
| 13 | Copilot export, a code review chat | 2026-04-17 | A small `DeterministicIntegrityTower` labelled v13.2, which scores text and hashes it. A reply in the same chat offers a v13.3 of the scoring module, with backoff and a circuit breaker and without that class. |
| 14 | Claude export, published with the owner's approval | 2026-06-11 | The complete v13.1 engine, the latest version found of the main engine. |

Five copies agree on the v13.0 engine (sources 1, 2, 6, 8 and 12). Sources 3, 7
and 9 attest the name; sources 3 and 7 also show the epistemic layer. Sources
4 and 6 to 9 were first opened on 2026-12-30; source 4 was searched, not read
line by line. Sources 10 to 14 were found on 2026-12-31.

## Recovered

- `legacy/gsa_v13_citadel_processor.py`: the complete v13.0 engine from
  source 1, including its simulation runner. The behaviour is as
  found. Compared with source 8, some comments and docstrings are shorter, an
  unused import is gone, and two lines are reworded with the same effect. It
  executes and reproduces the historical behaviour. The Vector 01 collapse
  comes from the bundled mock generator, which ignores the retry delta.
- `legacy/gsa_v13_1_citadel_processor.py`: the complete v13.1 engine from
  source 14, unchanged. It repairs one v13.0 defect: loop memory is kept per
  run, so an answer seen in an earlier run is no longer rejected. The
  hard-coded key stays. The remediated tower also keeps loop memory per
  transaction, so v13.1 adds nothing it lacks (`tests/test_gsa_v13_1.py`).
- `legacy/dit_seven_layer.py`: the complete seven-layer DIT from source 7.
  The code is as found; the PDF print lost its indentation, which was
  restored. Its layer 4 and layer 5 failures do not stop the audit, so flagged
  text is still sealed (`tests/test_dit_seven_layer.py`).
- `legacy/dpr_runtime.py`: the complete Deterministic Policy Runtime from
  source 5. It executes as found. The only change from the archived text is
  the substitution of ordinary spaces for the non-breaking spaces the Takeout
  exporter rendered indentation as; without it the file is not valid Python.
  No logic was touched.
- `GSA_V13_PATTERNS` in `src/dit/rules.py`: the five regex patterns,
  character for character, with the original G-stratum comments.
- The 0.815 kinetic coefficient, the 15 ms latency floor, the 200 ms pause
  ceiling, the 5-attempt budget, and the `1.0000` parity scalar.
- `GENESIS = "0" * 64` and canonical-JSON record hashing, from source 3.
- The `semantic_contamination` vocabulary (`feel`, `hope`, `believe`) and
  its terminal-breach semantics, from source 3. The archive matched these as
  substrings; the word boundaries and the "-s" forms are new here.

## Reconstructed

These are engineering decisions made here. The archive establishes the
requirement; the implementation is new.

| Component | Basis |
|---|---|
| `RuleSet`, gate injection | The audit's "Decouple Rule Definition Frameworks". |
| `OscillationGuard` | The audit's two memory findings. The bounded-LRU-plus-TTL shape is one of several the audit's "Implement Memory Eviction Guardrails" would accept. |
| `TowerResult` / `Status` | The audit's "Brittle Exception-Driven Flow Control" and "Structure Domain Metrics Objects". The historical dict shape is recoverable via `result.as_dict()`. |
| `StasisSigner` | The audit's "Externalize Cryptographic Secrets". The env var name `DIT_STASIS_KEY` is new. |
| `injection.py` | The audit's prompt-injection and prompt-bloat findings. The control-token neutralisation strategy is new. |
| `Telemetry` | The audit's "Standardize Internal System Telemetry". |
| `TowerConfig` profiles | New. The archive has constants, not profiles. |

## In the archive, not in this package

Found on 2026-12-30 and 2026-12-31, and recorded so the reconstruction is not
read as complete. None of it is implemented here.

- From source 7, kept as history in `legacy/dit_seven_layer.py`: a check that
  rejects text quoting the bedrock axioms, a flattery filter ("excellent point", "great work"), a filler-word filter
  ("honestly", "certainly"), and three more emotional markers (`sad`,
  `happy`, `worry`).
- From source 9: a `DeterministicIntegrityTower` with six gates. Two do work
  (redact the first person, swap a few words); the other four return the text
  unchanged.
- Two other components that carry the DIT name: `DITPipeline`, a filler
  stripper and packet signer (`Mass_code_file.txt`,
  `1hxokt2-IPGr3d4Xc0g7LIprdFgaBs9Ku`), and a FastAPI "DIT Ingress Node"
  (`GSA (Governance Systems Architecture) Master Kernel`,
  `1k9cMmCz67q_e9FOcmIAk03KbrjYwnKsDvXpXnILje0g`).
- From source 11: `GSA_DIT`, which refuses first-person or filler input, then
  signs what passes. It does not check generated text.
- From source 13: a scorer that takes points off for hedging, first person,
  passive voice and length, then marks the text pass, review or fail.
- A second engine labelled v13.0, from a Gemini chat late on 2026-06-04. It
  checks the prompt as well as the output and adds flattery and filler checks,
  but has no retry loop, no causality check and no signing.

On 2026-12-31 the owner's exported ChatGPT, Claude, Copilot and Gemini chats
were searched in full for these names. The search cannot cover what the
exports leave out, such as Gemini replies that were never saved, and other
Drive files that mention DIT were not all opened. The Claude export is private;
only source 14 is taken from it.

## Where the audit was wrong

The 2026-07-07 audit's **Destructive Normalization Ordering** finding
illustrates itself with:

> If an LLM response includes a phrase such as "The framework was optimized
> due to high load", the normalizer forcefully converts the abstract verb,
> yielding "The framework was use due to high load".

It does not. The recovered pattern is `\b(improve|optimize|…)\b`; the
trailing `d` in "optimized" defeats the word boundary, so nothing is
rewritten. The illustration is wrong.

The finding is still worth acting on. Against the v13.0 rule set the
ordering is harmless: none of the eight prohibited verbs is a pronoun, a
hedge, a causal connective, or a digit, so the rewrite cannot change a gate
outcome. But that is a property of one rule set, not of the design, and the
whole point of making rules injectable is that deployments will write their
own. `dit` gates the payload as generated, normalizes on release, and
re-gates the normalized payload, refusing the transaction if the rewrite is
non-compliant.

`tests/test_audit_findings.py::test_should_fix_normalization_phase_order`
pins both halves: the audit's illustration failing to reproduce, and the
hazard reproducing under a rule set where it is live.

## The DPR runtime, and the repository that was going to hold it

`legacy/dpr_runtime.py` reached this repository by an indirect route worth
recording.

A separate repository, `GSA-2`, existed to archive a Gemini transcript that
included this artifact among roughly fifteen others. An August 2026
inclusion-floor assessment ran them: two executed cleanly, two more ran
meaningful retry and convergence logic before hitting deliberately designed
exceptions, and the rest failed on syntax or name errors.

`GSA-2` no longer exists. Its GitHub repository is empty and its artifacts are
gone. When the archive was re-examined in September 2026 the DPR runtime was
the one piece of it that could be identified with confidence, and the
activity record carrying it is tagged to the **DIT** notebook, not to any
notebook of its own.

So it was placed here, where its provenance points, rather than used to
reconstitute a repository whose boundary could not be established. Rebuilding
`GSA-2` around DIT-provenance material would have manufactured exactly the
cross-repository duplication this lineage already has too much of. `GSA-2` is
treated as lost.

### What the artifact shows

Two findings, both pinned by `tests/test_dpr_runtime.py`:

**The risk gate is unreachable.** `evaluate_policy` accumulates three weights
(identity 0.15, courtesy 0.10, long payload 0.20) against a
`MAX_RISK_THRESHOLD` of 0.80. The weights sum to 0.45. No input can reach the
threshold, so `RISK_THRESHOLD_EXCEEDED` is dead code and the runtime's only
live rejection path is its empty-input check. Read casually, the function
appears to refuse high-risk input. It cannot.

**Key handling was better here than in the v13.0 engine.** This artifact takes
its signing key as a constructor argument, and its own entrypoint generates one
with `secrets.token_bytes(32)`. The v13.0 engine carries
`GSA_ADAMANTIUM_CORE_STASIS_SIGNATURE_815` hardcoded, the defect `dit.signing`
now refuses by value. An earlier version of this page said the v13.0 engine
came three weeks later and that key handling had regressed. That order was
wrong: it came from the date of a PDF. By message date, `GSA_DIT` took its key
as an argument on 2026-05-29, the v13.0 engine hardcoded one by 2026-06-04, and
this artifact took one as an argument again by 2026-06-19.

## Version

`13.2.2`. The major version is the recovered engine's (`GSA v13.0`); minor 1
marks the remediation pass, and minor 2 the hidden-character rule and its use
in the CNS connector. This is not a claim of continuous version
history (there is none); it is a statement about what the code descends
from.
