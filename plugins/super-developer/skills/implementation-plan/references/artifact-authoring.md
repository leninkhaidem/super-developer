# Implementation Artifact Authoring

## Contract

Use this contract while choosing deliverable mechanisms and acceptance checks, including settled designs and
continuations. Before drafting registry/package files, apply the packet-labeled canonical artifact model; it owns
file shapes and templates. Write `.tasks/`, Slice inventory, and declared result paths under the artifact root;
source/plugin/test paths are code-root-relative. Registry is bookkeeping, package Markdown owns assignment, and
`report_path` names the later independent result. Missing contract labels or safe write authority are `BLOCKED`.

## Smallest Complete Deliverable

- Separate required outcomes and approved constraints from suggested mechanisms. A variable, class, flag, or
  architectural sketch does not become a requirement merely by appearing in a discussion or earlier draft.
  Preserve explicit user/Slice commitments; propose changes to those through the existing decision route.
- Start with the existing owning code and a concrete end-to-end path. Prefer reuse or a local change when it meets
  the accepted behavior and risks; do not copy an existing defect or force reuse across an unsuitable boundary.
- For non-obvious added state, markers, abstractions, configuration, dependencies, retry policies, or extension
  points, compare removal or reuse with the proposal: what accepted outcome or evidenced failure would the simpler
  alternative miss? If none, cut the addition. A new requirement/check written to describe that addition is not
  independent justification. Hypothetical future needs, agent convenience, and ease of checking are insufficient.
- Keep policy and mutable state with the appropriate owner. Pass policy details across an interface only when the
  consumer's behavior needs them. Where correctness depends on a check and subsequent action, avoid splitting their
  authority or creating a check-then-act gap; reuse an existing safe operation before adding coordination machinery.
- Retain necessary validation, security, failure handling, compatibility, and verification. Small changes can be
  high risk. If simplification changes approved behavior, scope, or risk acceptance, stop for the owner to decide.
- Apply this reasoning while drafting, not as another review stage. Record only material decisions and rejected
  simpler alternatives in existing Scope/Notes; create no per-element justification ledger or new artifact.

## Rule Ownership and Specification Format

- **One owner per behavioral rule:** Slice H3 if Slice-backed; otherwise `SPEC.md` `## Requirements` (or `WP*.md`
  `## Scope` only for strictly package-internal behavior). Downstream artifacts cite qualified IDs (`REQ-*`,
  `<OWNER-ID>.R<n>`, `<OWNER-ID>.INV-<n>`, or Slice H3 ID) instead of paraphrasing. Short labels/summaries paired
  with an owner ID (e.g. `Assigned Slices` summaries or `AC-*` descriptions) are not drift; re-specifying
  normative branches outside the owner is drift—delete it and cite. Any Slice H3 cited directly or transitively via
  `SPEC.md` by a package must appear in that package's `## Assigned Slices` (`Must satisfy` or `Context only`) so
  cold workers always receive the owning Slice file.
- **Match format to rule complexity** (avoid ceremony on simple work):
  - Simple/single behavior (UI, CRUD, docs): one EARS-style bullet (`When/If <condition>, <system> shall <outcome>`).
  - Multi-condition, stateful, precedence, cache, retry, or fail-closed logic (where prose would need *unless / except
    / only when / but not*): compact Markdown decision/outcome table (≤5 columns, stable row IDs cited as
    `<OWNER-ID>.R<n>` and never renumbered or reused, `—`/`otherwise` for don't-care) plus 1-line qualified
    `<OWNER-ID>.INV-<n>` invariants for lifetime/universal properties.
  - Lifecycles with ≥3 states (restart/reaper/state machines): transition table with qualified row IDs (skip Mermaid).
  - Cross-package seams/public APIs: concise boundary interface/error contract only (never internal pseudo-code).
  - Tool-consumed schemas (OpenAPI/JSON Schema): cite existing file path (or planned path + key fields if new);
    never inline fenced schema copies.
  - Skip Gherkin in WPs. Put tables under `## Requirements` (`### Rule Table: REQ-N — <Name>`) or `## Scope`—never
    alone in `## Acceptance`/`## Verification Expectations`, and never nest sub-bullets under `AC-*`.

## Acceptance Design

Apply to feature Acceptance and package checklists:

- Derive checks from required outcomes, approved constraints, and evidenced risks—not from every sentence or step
  in the proposed implementation. Keep implementation instructions in Scope/Notes and test details in tests.
- One item owns one coherent behavioral claim at an observable boundary. Success, failure, and boundary cases for
  that claim may share an item and a parameterized test or scenario suite. Split independently meaningful outcomes,
  not every assertion, input, phrase, or case. Preserve coverage of every material obligation.
- Use a clean, stable **module, file, suite, or CLI command** for `check:` (e.g., `pytest tests/unit/test_foo.py`),
  paired with observable `expected:` cases (when an owner defines rule rows/invariants, cite `<OWNER-ID>.R<n>` /
  `<OWNER-ID>.INV-<n>` rather than re-narrating branches in prose); verification reports put the backticked primary
  pointer first and map rows to concrete test IDs in `observed:`. When the package adds or changes production wiring
  needed for an obligation (a dispatch, registration, factory, callback, route, or caller entry), at least one item
  must drive that behavior through the **named real production entry point** (helper-only checks do not cover it;
  substituting a not-yet-built far-end consumer owned by another WP stays valid under `D3.3`). Still do **not**
  pre-author speculative future test function names, fragile `-k` substring filters, inline AST/`git diff`/grep
  test-policing scripts (unless checking a literal static/file property is itself the requirement), or step-by-step
  test-harness/monkeypatch choreography in `WP*.md` (keep discovered harness seams as brief pointers in `## Notes` and
  resolve test-setup mechanics in code during `implement`). Concrete test coverage, row mapping, and non-weakening are
  checked against the package diff and re-run output during `implement` via always-on lightweight per-WP verification
  covering WP-local correctness, security, data-loss, contract-break, hollow-test checks, and material implementation
  efficiency).
- Keep per-WP `## Acceptance Checklist` targeted and keep `## Verification Expectations` to non-AC risk focus,
  evidence-tier/double constraints, enabled Semgrep evidence, or feasibility/environment bounds (or
  `- None beyond Acceptance Checklist.`) per `work-packages.md`, never duplicating checklist scenarios.
- Confirm each check strategy rejects a plausible wrong implementation via its expected-result description (no extra
  field). Apply `${SUPER_DEVELOPER_PLUGIN_ROOT}/references/quality/verification-standards.md` (`D1`/`D2` preferred,
  `D3` with provenance + `rejects:`, never plan `D4`). Reject hollow strategies (e.g., grepping prose for runtime
  behavior).
- A grep or structure check proves only the literal artifact property it inspects. It is appropriate when that
  property is itself required, or as supporting evidence; it cannot prove runtime behavior, agent decisions, or
  enforcement merely because their descriptions appear in a file. Use a representative behavior/scenario check
  for those claims, or surface a precise `manual (approved)` verification for user approval. Do not invent a weak
  executable substitute to avoid acknowledging an automation gap. If no legitimate check meets the existing
  executable package floor, return a feasibility blocker rather than inventing an obligation to satisfy it.
- Review the set for duplicates, test cases promoted into obligations, and unrequested constraints. Consolidate each
  behavior's normal, overlooked-error, and boundary cases without losing distinct failure coverage; keep checklists
  concise and proportional to scope and `## Trust Context`.

## Registry

Follow the canonical lightweight registry shape, safe-path rules, `authoritative_slices` inventory rule, and stable
`WP<N>` ID rules owned by `artifact-model.md` (`sliceproof.py validate-plan` checks registry keys, paths,
`WP<N>` shape, duplicates, and dependency cycles; preserving prior `WP<N>` IDs across revisions is enforced
semantically). Keep a Conceptualize slug unchanged without approved migration metadata, and keep dependency
rationale in package `Notes`.

## Package Assignment

Use the supplied canonical package template and Slice-assignment shape. Write `- None.` when no Slice or dependency
applies. The helper requires `Scope`, `Assigned Slices`, `Primary Paths`, `Verification Expectations`,
`Package Verification Report`, and `Dependencies`; Notes is optional. Acceptance is the frozen closed package
done-definition. Keep deferrals, verification focus notes, repair constraints, and sequencing rationale in Notes.
When `SPEC.md ## Live Verification` applies, author environment-agnostic lab/E2E tests (logical profile keys per
`docs/testing/workflow.md`, no hardcoded URLs/hosts/ports/credentials, plus affected regression suites/tags when
touching prior code) validated offline locally (lint/typecheck/collection/hermetic check): use a **regular numbered
test WP** (e.g., `WP4` — never `WP-last`) for multi-WP features or reusable test infrastructure, or keep them inside
its single package for a single coherent script/package.

Retain these specialized Acceptance forms where applicable:

```md
- AC-2: <non-automatable outcome> — check: manual (approved) — verify: <step and expected result>
- AC-3: <forbidden behavior outcome> — check: `<test id>` — expected: <pass condition>
  — rejects: <wrong-but-plausible implementation this check fails against>
```

## Authoring Rules

- Scope states package-owned behavior and boundaries. Name every changed externally observable surface: UI, CLI,
  API/errors, generated or operator docs, examples, reports/exports, operator logs, SDK material, prompts, or
  templates. Delivered surfaces use audience/domain language and are actionable/redacted where needed. `WP`,
  `Slice`, `contract`, `seam`, `stub`, `placeholder`, and `fixture` are leakage indicators only when they carry
  internal planning/staging meaning; legitimate domain/API/operator/developer-diagnostic or escaped raw input is
  allowed when audience-appropriate.
- `Must satisfy` IDs are closure obligations represented by Acceptance items. `Context only` requires a concrete
  reason and cannot hide work. Every material H3 in the full inventory is assigned, justified as context, or
  durably approved as deferred/out of scope/rejected/narrowed.
- Every `Must satisfy` obligation and any required behavioral check surfaced by risk/interface expectations is covered
  by an Acceptance item satisfying Acceptance Design above: a meaningful executable check or an explicit user-approved
  `manual (approved)` exception. Coverage may be many-to-one for facets/cases of one behavioral claim, never to hide
  unrelated outcomes. Do not duplicate Acceptance items back into `## Verification Expectations`.
- An item proving a Slice `Forbidden behaviors` clause names `rejects:` with a counterfeit implementation its check
  would fail. Prefer observable consequences over structural assertions. Use implementation structure only when no
  observable signal exists, and state why.
- Primary paths are code-root-relative starting points, not hard boundaries. Declare the result path now; produce
  evidence later.
- Apply packet-labeled closure/dependency rules. Seed only dimensions triggered by accepted requirements, real
  overlooked observable errors, and declared `## Trust Context` (never pad with unrequested defense-in-depth or
  test-only production hooks—keep fault injection test-side per `verification-standards.md`). Excluded dimensions need
  no `not-applicable:` line; Assurance floor items stay seedable.
- Name the triggering surface when seeding exact-interface, forbidden-behavior, UI, retry/fail-closed, precedence,
  lifecycle, cache, default, or state-pollution checks—never copy a worksheet or invent defensive constraints.
  Planner seeds never limit verifier discovery within scope and Trust Context.
- Unresolved material behavior blocks all writes: return `BLOCKED: empirical_evidence_needed` to the orchestrator.
  For non-blocking feasibility, record repository-backed sources/bounds and testing-authority provenance in Notes
  or expectations.
- Dependencies match the registry and represent consumed durable prerequisites, not convenience serialization.
  Put non-obvious output/contract/evidence rationale in Notes.
- Every WP runs always-on lightweight per-WP verification (WP-local correctness, security, data-loss,
  contract-break, hollow-test authenticity, and material implementation efficiency; never live/lab stacks). Record
  package-specific risk focus in expectations or Notes—never tiered verification-depth labels or registry fields.

## Semgrep Expectations

Disabled Semgrep imposes no setup, scan, or internet requirement. When enabled, keep evidence package-scoped:

- refresh the stack profile through helper `index`/`retrieve`; never inspect `index.json` or hard-code mappings;
- invoke only `python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/semgrep_rules.py" scan ...` with local configs,
  writing `<WP-ID>.semgrep.json` and `.semgrep-summary.json` under `.tasks/<feature>/semgrep/`; never require direct
  raw `semgrep` scans;
- cite raw/summary paths, digest, scan scope, and a bounded finding/no-finding summary in result evidence;
- consume via `summarize`, filtered/limited `list-findings`, then selected `show-finding`; excerpts require
  `--target` and the expected summary digest. Never dump raw JSON;
- use an integrated one-shot scan only for a concrete cross-package/shared-surface risk.

## Fail Closed

Do not write when proposed machinery lacks a required outcome/evidenced-risk justification; a required section or
result path is absent; assignment is hidden in the registry; checklist coverage, atomicity, meaningful verification,
or forbidden-behavior falsification fails; a Slice obligation is hidden; visible surfaces or audience checks are
missing; expectations are boilerplate; dependencies are inconsistent; or the package cannot be independently
verified through its declared report. Return approval conflicts rather than silently cutting required behavior.
