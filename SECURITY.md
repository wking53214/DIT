# Security

## Reporting

Open a private security advisory on this repository. Do not open a public
issue for a vulnerability.

## What DIT protects

The integrity of text released by a probabilistic generator. Neither the
signature nor the ledger record names the gate configuration the text
passed under.

- **Stasis signatures** (HMAC-SHA256, key ID recorded) show a payload is
  unchanged since a holder of the key signed it. The tag covers the payload
  string only, every verifier holds the same key and can sign any text, so it
  does not prove which gates the payload passed or who signed it.
- **The hash chain** (SHA-256, canonical JSON) makes edits to the
  transaction record detectable. Detecting tail truncation or wholesale
  replacement requires comparing against a recorded head
  (`verify(expected_head=...)`); a bare walk cannot see either.
- **Delta hardening** stops caller text and generator output impersonating
  the tower's own control frame on retry. It matches the marker as written
  (any letter case in the caller's prompt). A look-alike spelling or hidden
  characters inside it are not caught, and the first attempt sends the
  caller's prompt unchanged.

## What DIT does not protect

- **Confidentiality.** Payloads pass through in the clear. The ledger
  stores digests, but the caller holds the text.
- **The generator.** DIT governs what a generator emits. It cannot
  constrain what the generator does, sees, or sends elsewhere.
- **Semantic truth.** Gates are lexical. Text that satisfies every gate can
  still be wrong.
- **A caller who goes around the tower.** Only `run()` withholds failing
  text. `evaluate()` blocks nothing, a caller can use the generator
  directly or ignore a verdict, and a tower built with a custom `gates=`
  list checks only those gates, so that list can be weaker than the default.

## Operating requirements

**Set `DIT_STASIS_KEY` and pass `StasisSigner.from_env()` as the tower's
`signer`.** The tower does not read the variable itself. A tower constructed
without a signer generates a process-local key and marks results `ephemeral_signature: true`. Those
signatures cannot be verified after a restart or by another process.

**Never use the GSA v13.0 key.** `b"GSA_ADAMANTIUM_CORE_STASIS_SIGNATURE_815"`
is published in the archive and in this repository's `legacy/` directory.
`StasisSigner` refuses it.

**Do not import `legacy/`.** It is preserved as a historical control with
its defects intact: hardcoded key, MD5 state hashing, unbounded
cross-transaction loop memory, and an unhardened retry frame. The test
suite imports it deliberately; nothing else should.

**Treat generator output as untrusted.** It reaches the retry prompt, and
the tower assumes it may be hostile. Neutralisation covers the tower's own
control syntax; it is not a general prompt-injection defence for whatever
sits downstream of you.
