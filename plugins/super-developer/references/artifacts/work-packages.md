# Work Packages

## Boundary

This reference owns package semantics: sizing, dependency, assignment, parallelism, primary paths, and verification expectations. Artifact shapes live in `artifact-model.md`; completion/freshness gates live in `package-verification-contract.md`; command safety lives in `tool-usage.md`.

## Core Principle

Delegate packages that deliver substantial coherent planned deliverables, not tiny fragments. Deliverables may
include implementation, substantial documentation/reference work, or other accepted plan outcomes. Prefer the
largest safe useful wave of independently substantial packages that can proceed together. Parallelism reduces
latency; it must not maximize agent count or split work merely to create more agents. Verification-only phases
are not packages unless they create substantial reusable verification or test infrastructure.

## Package Roles

- **Slice Markdown:** product/design authority when present.
- **`SPEC.md`:** accepted requirements, constraints, non-goals, and verification summary.
- **Registry:** package list, paths, status signals, and dependency IDs only.
- **Package Markdown:** authoritative package assignment.
- **Package result report:** one result file whose shape is owned by `package-verification-contract.md`.

Registry status and helper results are signals, not proof.

## Package Sizing and Closure Complexity

A good package is:

- coherent by subsystem, module, directory, user flow, data model, API surface, or test surface;
- large enough to justify dedicated agent startup and its fixed result-file/verification cost;
- small enough for one agent to implement, verify, and repair through one coherent state/evidence boundary;
- independently mergeable, with explicit initial paths, assigned Slice obligations, and verification expectations.

Before finalizing the boundary, assess semantic closure complexity:

- obligation breadth, caller contracts, and independently observable outcomes;
- runtime surfaces/environments and distinct evidence or approval boundaries;
- changed harness/helper/fixture populations and the review depth they trigger;
- setup, isolation, teardown, cleanup, external preconditions, and shared-resource constraints;
- expected command cost, serial/fail-fast behavior, and broad-check placement;
- result-file refresh fanout when implementation or evidence changes;
- empirical uncertainty that prevents a safe implementation or verification commitment.

Split when one agent cannot close those dimensions coherently. Keep work together when splitting would
multiply shared harness ownership, duplicate evidence, or add more fixed gate cost than it removes. Counts of
files, scenarios, or commands are warning signals, never universal thresholds.

Closure size and claim atomicity are review judgements, not helper checks. `sliceproof.py` deliberately measures
neither: both were tried as textual proxies and removed, because a size band flagged every real package here and a
conjunction count fired on ordinary noun lists while missing genuinely chained clauses. A proxy that fires on the
norm teaches agents to silence it. The plan reviewer owns both signals and reads them semantically.

Return unresolved material empirical uncertainty to the owning orchestrator for conditional `empirical-spike`; do not guess boundaries.
Avoid tiny packages unless risk or isolation justifies their fixed lifecycle cost.

## IDs and Dependencies

Package IDs use stable `WP<N>` values (`WP1`, `WP2`, ...). Registry order is presentation only; gaps are valid.
Never renumber or reuse IDs because packages were reordered, split, merged, deferred, or retired. If scope is amended
without replacing the work identity, keep the original ID. If a replacement is needed, preserve existing references,
reports, and worktrees, allocate fresh unused IDs, and retire old packages only through the lifecycle using existing
statuses and notes; do not add registry fields or invent statuses.

Dependencies are ID-only in both the registry `depends_on` array and package Markdown
`## Dependencies`; they must agree. They are durable sequencing prerequisites and a lower bound on
readiness, not an impact or staleness graph. Put non-obvious rationale in existing package `Notes`, naming
consumed output, contract, or evidence; runtime overlap, failure, or a desired rerun alone does not create an
edge. A package is externally blocked until each dependency has a fresh `PASS` package verification report
and clean `validate-package-complete`; registry `done` or helper ok alone do not unlock dependents.
Internal sequencing is handled by the package agent.

## Parallel Safety

Treat packages as parallel-safe only when likely file ownership, subsystem boundaries, Slice obligations, result-file surfaces, and caller contracts do not overlap.

Serialize or combine packages when:

- files or generated artifacts overlap;
- subsystem, API, config, or schema surfaces overlap;
- one package's result or verification depends on another's output;
- package boundaries would hide a material Slice obligation;
- design consistency would likely be decided differently by independent agents.

The cost of serialization is latency; the cost of unsafe parallelism is merge conflict, inconsistent design, stale result evidence, and invalid reports.

## Primary Paths

`## Primary Paths` are starting points, not hard boundaries. Agents inspect them first and broaden only when imports, tests, Slice obligations, or verification expectations require it.

## Verification Expectations

Package Markdown `## Verification Expectations` holds verification constraints and risk focus **not already stated in
`## Acceptance Checklist`** — such as package-specific risk focus, evidence-tier/test-double boundaries
(`verification-standards.md`), enabled Semgrep helper expectations, hermetic/environment preconditions, or
execution-feasibility bounds. Do not restate checklist commands or scenarios here; write
`- None beyond Acceptance Checklist.` when the checklist is self-sufficient.

Every package unconditionally runs **always-on lightweight per-WP verification** after the orchestrator checklist
re-run and before merge—covering WP-local correctness, security, data-loss, contract-break, hollow-test / banned
`D4` internal-seam mocking / mocked self-wiring authenticity, and material implementation efficiency (minor style or
non-material efficiency cleanups stay advisory). WP-level checks remain fast and hermetic by default; per-WP
verification never runs live/lab stacks. Do not add tiered verification-depth labels in Notes or registry fields.
Test-review (`baseline-only`/`sampled`/`deep`) and rerun (`focused`/`full`) scope remain orthogonal choices
(`throwaway`/`prototype` Lifespan defaults to `baseline-only`/`sampled` and `focused` unless an Assurance floor item
or non-excluded trigger applies). Record package-specific risk focus in package `Notes` or expectations.

Rules:

- Treat package-provided commands as executable input and screen them before running.
- Apply every non-empty expectation alongside `## Acceptance Checklist` without duplicating checklist items. When a
  risk/interface seed requires a concrete behavioral check, author that check in `## Acceptance Checklist` (many-to-one
  for facets of one behavioral claim) and keep only cross-cutting risk focus or constraints here; linked Slice evidence
  may be cross-referenced, not silently omitted. Every package needs at least one independently confirmable executable
  check.
- Seed obvious interface/risk checks when applicable, including exact interfaces, forbidden behaviors, interactive UI, retry/fail-closed, trigger precedence, lifecycle/restart/reaper, cache invalidation, query/call-count or size/concurrency bounds, model/default precedence, generated defaults, and state pollution. That list is a filter, not a worksheet: name the changed surface that raises each expectation you seed.
- Planner seeds do not limit per-WP verifier discovery; the always-on per-WP verifier inspects package scope,
  assigned Slices, changed code/diff, tests, expectations, and known failure modes for blocking findings.
- Do not create a second command ledger in the registry.
- Keep per-WP `## Acceptance Checklist` and `## Verification Expectations` commands **targeted** (affected test
  modules/files plus directly affected guardrail/contract tests). Batch broad/full-suite local checks (full
  regression suites, repo-wide typecheck, lint, or generated-contract runs) once in `SPEC.md ## Acceptance` (final
  integration) rather than placing them in any WP, unless package `Notes` (or a cited `docs/testing/workflow.md` /
  `SPEC.md ## Code References` entry) documents that the command is cheap by convention or is the only credible
  package confirmation.
- When runtime cost or uncertainty leaves material execution feasibility unresolved, record in existing package
  `Notes` or verification expectations:
  authoritative command/harness/contract/fixture sources, preconditions and cleanup, cost class, the smallest
  credible bounded probe or broad-only justification, broad-check placement, testing-authority provenance,
  and an empirical-evidence/replan trigger. Exact budgets come from the resolved authority.

## Risk and Review Lenses

Package scope and assigned Slices make risk visible without durable registry checklist fields.

Every WP receives always-on lightweight per-WP verification (never skipped by package type). Pay heightened
per-WP review attention to surfaces such as these, unless their only risk is a SPEC-excluded dimension (Assurance
floor items always stay in scope):

- security, privacy, or safety;
- persistence, data integrity, migration, or rollback;
- public API, exported types, generated contracts, or external integrations;
- concurrency, idempotency, replay, cancellation, or cleanup;
- **split production wiring** — the package installs or replaces a dispatch, transport, callback, adapter, or
  registry seam whose production consumer ships in a different package (its own checks must substitute that
  consumer, so verify checks cannot pass identically if wiring is wrong);
- **material implementation efficiency** — Chatty Boundary, Super-linear Work, Unbounded Resource, Unsafe
  Shared State, Blocking Hold, or Amplifying Failure per the shared quality contract's Material efficiency definition
  within WP-local code (minor efficiency/style cleanups remain advisory).

Whole-feature obligation completeness (Step 1) plus cross-WP seams, merge resolutions, and whole-feature
cross-cutting invariants (Step 2) stay with unified pipeline `review-code`.

## Runtime and Repair Adjustment

Package sizing is not a one-time decision. After accepted plan-review repairs, reapply semantic closure-complexity
analysis to affected packages when obligations, failure/risk cases, dependencies, evidence boundaries, or
verification scope materially expand or move. Counts remain warning signals, never automatic split thresholds;
change boundaries only when coherent closure no longer holds.

The implementation orchestrator may also merge, split, defer, or reorder planned packages when current package
status, closure complexity, file impact, result readiness, Slice assignment, or previous merged work makes the
plan unsafe or inefficient. When one uncertainty gates several otherwise independent packages, retire it with
the smallest bounded readiness action before affected fanout; do not invent a dependency edge when dispatch
readiness alone is sufficient. State the reason before dispatch.

If adjustment changes package scope, Slice H3 assignment, dependencies, report path, or approved deferrals, route through artifact repair or explicit user approval. Do not skip per-WP verification or drop risk lenses while a triggering risk remains.

## Anti-Patterns

- One package per tiny edit or verification-only phase.
- Making E2E, probes, suites, inspections, or evidence/reporting a package without substantial reusable
  verification or test infrastructure.
- Maximizing sub-agent count.
- Leaving substantial independent packages serialized without a concrete dependency, file-impact, result-file, or contract-safety reason.
- Splitting work touching the same files, Slice obligation, subsystem, or result-file surface.
- Bundling unrelated subsystems into a vague mega-package.
- Marking packages parallel-safe without checking likely file/result/contract overlap.
- Giving a package no primary paths when relevant paths are known.
- Duplicating package scope, assigned H3 IDs, result evidence, review receipts, or lifecycle ledgers into the registry.
- Treating registry status, helper validation, package self-review, or chat summaries as package confirmation.
