# Verification Evidence Tiers and Test-Double Policy

Single authoritative contract for evidence classes, test-double provenance, tiered reporting, and pre-handoff
curation across planning, testing, implementation, review, and audit. Stack- and language-agnostic; RFC 2119
meanings apply. Governs tests introduced or extended by a change; `docs/testing/workflow.md` owns repo-specific
suites, profiles, capture paths, and legacy suites.

## Evidence Classes (D0–D4)

Classify verification by what it exercises, never by raw test count:

- **`D0` — Static safety net (Required where configured):** repo-configured lint, typecheck, compile/syntax, and
  schema/contract checks. Catches wiring/shape bugs in thin I/O glue at zero test LOC. Never install unapproved
  tools; record `D0: not-available` when unconfigured.
- **`D1` — Real boundary or verbatim capture (Preferred go-live proof):** execution against a real boundary (live
  stack, E2E, real DB/store/protocol/process/CLI) or zero-mock pure logic fed by **verbatim, unmodified real
  captures** (sanitized source class + capture date/version). Agent-authored or edited "captures" downgrade to `D2`.
- **`D2` — Zero-mock pure logic, synthetic inputs (Allowed, labeled `synthetic`):** deterministic tests of real
  algorithms/invariants with no collaborator doubles (injected clock, randomness, env/locale, or temp filesystem
  allowed). When `D2` is sole proof of an external payload-shape/parsing claim, record unverified payload-shape
  fidelity as explicit residual risk. Promote `D2` → `D1` when real captures exist.
- **`D3` — Boundary double with provenance (Allowed, strictly scoped):** replaces **only**:
  1. an external process, network, or third-party boundary (recorded response replay, vendor emulator,
     contract-checked fake behind an owned port, or targeted fault injector for error/timeout/retry/rollback paths);
  2. a deterministic runtime boundary (clock, randomness, env/locale, filesystem/OS seam) when not injected; or
  3. a **not-yet-built far-end consumer owned by a different WP** absent at the package base (closed at final
     `review-code`).
  - **Provenance tag (required):** `recorded`, `vendor-emulator`, `contract-tested` (against `D1`), `runtime-seam`
    (for `D3.2` — valid as sole proof, no residual risk), or `spec-derived (unverified)` (including `D3.3` far-end
    stubs against the frozen interface).
  - **Red → Green falsification:** name the plausible broken implementation or failure mode rejected; static
    inspection may suffice for routine checks, while safety-critical, rollback, or retry fault-injection paths MUST
    show an observed red run (fails without the guard, passes with it). Keep fault injection **test-side only**
    (fake executable on `PATH`, read-only temp dir, owned-port fake, or in-test runtime-seam patching under
    `D3.1`/`D3.2`)—never add a production code branch, flag, or env var exercised only by tests (caller-used
    dependency injection per `clean-code-rules.md` stays allowed).
  - **Sole-proof & contract rule:** `spec-derived (unverified)` doubles ALWAYS carry explicit residual risk and may
    stand as sole proof ONLY when no real boundary or capture is reachable via local fixtures or configured
    `docs/testing/workflow.md` profiles. Doubles MUST NOT hide an unverified external, library, runtime, or API
    contract.
- **`D4` — Internal-seam mocking (Banned for new/extended tests — blocking, no opt-in):** defined strictly by target
  and assertion behavior (never by count): any double targeting an in-repo collaborator/module/helper—excluding
  owned-port fakes wrapping external/runtime boundaries (`D3.1`/`D3.2`) and different-WP far-end stubs (`D3.3`)—or
  assertions verifying only internal call order/counts. "Extended" means adding new internal doubles or internal
  call-order/count assertions; minimal alignment edits to keep an existing legacy test passing are allowed with
  disclosure (never delete legacy tests out of scope). Remediate via `D1`/`D2` pure extraction or one `D3` edge
  double behind an owned port.

## Tiered Reporting and Residual Risk

- **Coarse unit (per AC or test suite/file):** Never report a flat `"N passed"` total across mixed tiers or inflate
  counts with parameterized cases. Format:
  `Evidence tiers (by AC/suite): D0 pass|not-available | D1 <n> | D2 <n> (synthetic) | D3 <n> (<k> spec-derived unverified) | D4 0`
- **No silent green:** Record a sanitized `Residual risk:` line whenever (a) any `D3` double is
  `spec-derived (unverified)`, (b) `D2` synthetic input is sole proof of an external payload-shape claim, or
  (c) post-`CLEAN` live verification is `not run`/`skipped` (written post-`CLEAN` at `R6`, PR body, and Release
  Contract—never expected before live execution).

## Advisory Bloat Signals and Pre-Handoff Curation

- **Advisory only (never hard caps or widening triggers):** double/patch density per test file and test-to-production
  diff ratio.
- **Pre-handoff curation:** prune or parameterize tests duplicating stronger `D1` claims without distinct failure
  coverage, pinning internal shape, or adding redundant scaffolding.
- **Legacy code:** when pure-logic extraction is out of scope, prefer `D1` live/capture proof + `D0` static checks +
  focused review over new `D4` mocks, and record residual risk.
