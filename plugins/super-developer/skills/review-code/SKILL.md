---
name: review-code
description: >
  Reviews PRs, local diffs, or integrated planned features and confirms final delivery completeness from frozen
  artifacts and evidence. Use for code review or checking delivery against an accepted plan. Do not perform repairs
  unless the active mode permits them.
---

# Review Code

Review one bound state, report actionable findings, and route allowed actions by mode. The main agent orchestrates;
independent sub-agents perform semantic review. Do not mutate until the active mode authorizes it.

## Always

- Select PR, local, or pipeline mode; PR/local work does not inherit planned-feature artifacts or delivery gates.
- Pipeline mode is the unified final delivery gate on one frozen commit before post-`CLEAN` lab execution, run in
  strict sequence: `sliceproof.py validate-final`, Step 1 `## Completeness & Evidence`, then Step 2 seams-only review
  (cross-WP/existing-system seams, merge/integration edits, cross-cutting invariants). Do not re-review untouched
  WP-local internals unless a widening trigger fires.
- `CLEAN` means no open blocker for the reviewed state (in pipeline mode: `validate-final`, Step 1, and Step 2 clear);
  `CLEAN` never authorizes merge or publication. Generated review outputs are not freeze inputs.
- Revalidate the bound state before posting, fixing, committing, refreshing evidence, or closing the delivery gate.
- Before authorizing review-owned repair or reviewing caller-owned repair, load
  `../../references/runtime/repair-and-amendments.md`.
  Supply its path, stable identity/evidence/history, and any applicable limit state to repair/review/closure workers.
  No default quota/counter is required; preserve existing limits without resetting them or inferring fix permission.
  PR and standalone delivery checks remain review-only; local explicit gates remain unchanged.

## Mode Routing

1. PR URL, `owner/repo#N`, or `#N` in repository context → load `references/pr-workflow.md`; code is review-only.
2. No PR identifier or planned-feature delivery context → load `references/local-workflow.md`.
3. Feature artifacts plus integrated code state, or verifying delivery against an accepted plan → load
   `../../references/runtime/tool-usage.md` and `references/pipeline-report.md` for `validate-final`, Step 1
   completeness/evidence, Step 2 seams coverage, bounded widening, and handback.
4. Capture immutable refs/SHAs, worktree/PR identity, diff checksum or saved diff, changed files/status, roots, and
   mode artifact context before dispatch. Ambiguity that changes authority stops selection.

## Review Engine

- Build a compact manifest of runtime, public contracts, generated/schema/config, proof-critical tests, fixtures,
  and docs/tooling. Batch a large/mixed diff (roughly 2,000+ lines or too broad for one coherent review) by module,
  seam, package, or risk—not arbitrary line chunks. Keep production and its proving tests together where practical.
- Low-risk generated/repetitive content may use provenance checks or sampling with its owning surface.
- Run one Code Reviewer per batch. Add at most one specialist for triggered security/privacy/safety, data/change
  safety, performance/concurrency, or public-contract/integration risk. Add Skeptic for serious candidates,
  risky-clean coverage, serious cross-batch conflicts, or required mode gates. Caps including Skeptic: normal 2,
  risky 3. Resolve models and resume-vs-cold lifecycle rules through `../../references/runtime/model-preferences.md`;
  pass `../../references/quality/clean-code-rules.md`, `../../references/quality/verification-standards.md`, and
  `../../references/intake/routing-and-trust.md` to reviewers without loading them into the orchestrator.
- Preserve state metadata and stable dedupe keys across batches; consolidate findings once. Do one global pass
  for conflicting recommendations, cross-batch risks, and seams; reopen fanout only for a concrete coverage gap.
- Changed test-relevant behavior needs evidence from a check that actually ran. Do not invent receipt grammar or
  routinely rerun/line-review verified package tests; pipeline widening follows its loaded mode contract.

## Coverage Gate

Each reviewer returns internal coverage rows, not a user-facing worksheet:

```markdown
DISCOVERY_COVERAGE:
| Lens | Depth | Result | Evidence | Source |
|---|---|---|---|---|
| <lens> | deep/sniff/not_applicable | <result> | <concrete evidence or precise N/A reason> | required/reviewer-added |
```

Required lenses follow the mode contract, changed surfaces, and discovered risks, and include regression /
existing-behavior preservation whenever a change modifies or interacts with existing code, shared helpers, defaults,
schemas, config, or callers—distinguishing unintended regressions from authorized behavior changes (in pipeline mode,
draw evidence from package reports and SPEC Acceptance regression checks rather than re-reading untouched WP
internals). Before CLEAN, every required lens has concrete coverage; `looks good`, `covered`, or bare `N/A` is
insufficient. Give weak coverage one focused follow-up, escalating to stronger/Skeptic review only for high-risk
unresolved coverage.

## Findings and Skeptic

Severity has two tiers:
- 🔴 **BLOCKING:** demonstrated correctness, security/privacy/safety, data/integrity, stated-contract failure, or
  demonstrated regression of relied-on existing behavior (callers, tests, documented/public contracts) not authorized
  by the change's stated purpose.
- 🟡 **ADVISORY:** style, taste, speculative completeness, or maintainability concerns without such a defect.
  Report only; never block delivery or start a fix loop.

Read assurance context first: SPEC `## Trust Context` (pipeline) or the direct-task contract's Deployment
surface/Lifespan/Out-of-boundary list; a pipeline SPEC missing it fails closed, and vague/unapproved or direct-task
omitted context is the strictest surface. Findings in approved Out-of-boundary dimensions (including hardening
declined at plan review), defense-in-depth beyond the declared surface, or wrong-context paranoia
(`../../references/intake/routing-and-trust.md`) are advisory and never start a fix loop; Assurance floor items
(including
observable errors/failures and any race or ordering bug that loses real user data or breaks promised behavior on the
declared surface) stay block-eligible.

Challenge overengineering not traced to accepted requirements, Acceptance, or evidenced risk: unused extension
points, unnecessary layers/configuration, and premature optimization. It stays advisory unless it causes a real
blocking defect. Do not demand rewrites of working right-sized code; missing validation/error handling/tests are
separate evidence-based concerns.

For each serious candidate, Skeptic attempts to disprove it using introduced-change scope, surrounding callers,
reachability, framework handling, documented/authorized behavior-change intent, test-only scope, and planned
artifacts. Return verdict, decisive checks, evidence, and reason. Intent excuses a behavior change when the PR, task,
or plan states it or it is inherent to the stated purpose (e.g., the bug being fixed), and never excuses actual
security/privacy/safety defects; when intent is unclear and no caller or contract is shown to break, downgrade to
advisory. Test-only findings block on new/extended `D4` internal-seam mocking (unconditional), hollow `D3` doubles,
or masked production regressions (`../../references/quality/verification-standards.md`); double density and test-diff
bloat stay
advisory. Requirement claims need artifact evidence.

Only `CONFIRMED` findings may be blocking/fixable. Exclude `DISPUTED`; show `DOWNGRADED` only as advisory.
Retain location, evidence, artifact refs, introduced-by-change, recommendation/tradeoff, dedupe key, Skeptic result,
and fix/actionability state internally; do not surface tracking noise.

Suggestions never start another loop. Bundle at most 1–3 with an approved blocking fix only for the same
file/symbol/root cause, behavior-preserving and optional to closure, with no new surface or API/schema/config/
permission/persistence/error/test/user-visible change. Ask a decision card via
`../../references/intake/routing-and-trust.md`
only when valid fixes materially differ in behavior/blast radius/public surface and need product authority.
Otherwise delegate an unambiguous fix when the mode permits it.

## Fix Verification Gate

For review-owned local/pipeline repair, read `references/fix-implementer-contract.md` before constructing its packet
or validating its return. Pass that contract to an independent Fix Implementer (cold from the reviewer; same-role
follow-ups follow `../../references/runtime/model-preferences.md`); PR mode has no fix path. For caller-owned local
repair,
review-code returns only an untrusted repair proposal—and, in explicit mode, its accepted-fix receipt—to the owner;
the owner validates it and constructs bound-contract authoritative control. Review-code/Main never builds a caller
packet or edits caller-owned repair. Only for review-owned repair may Main apply a trivial behavior-preserving
mechanical edit, with rationale.

Cluster only shared root cause, writable scope, and verification envelope; preserve repair identity/evidence/history
and any applicable limits. Apply the loaded progress policy within and between rounds; planning requires an actual
plan defect. Cross-package repair requires every affected package/path/finding explicitly within one coherent seam
envelope; otherwise split or stop.

Fix Verification checks closure, not second discovery, returning per finding `verdict: closed|not_closed|reopened`,
evidence, and `next_action: none|same_scope_fix|authority_boundary`. Per
`../../references/runtime/model-preferences.md`,
when the harness supports session resume, resume the same reviewer with a fresh authoritative state binding (updated
SHA, fix diff, fresh verification output) to close its findings without moving goalposts; fall back to a cold delta
Fix Verification reviewer if resume is unsupported or context is bloated. Author ↔ judge boundaries stay strictly
cold.

Refresh only affected package evidence/seams plus local Acceptance (`feature-verification.md`); reuse unaffected
evidence. In pipeline mode, Fix Verification re-checks both closed code findings and touched
`## Completeness & Evidence` obligations / refreshed `feature-verification.md` (including post-`CLEAN` lab-bug fixes),
widening to full cold reconciliation on plan amendments or unbounded impact. Keep implementer, package verifier, and
reviewer/Fix Verification separate.

## Stop if

- Requested action/mode is ambiguous, the bound state is stale or broadened, or side-effect authority is missing.
- A blocking candidate lacks Skeptic confirmation, or required coverage remains weak after its bounded follow-up.
- A fix requires scope/product/risk/manual authority, new dependencies/services, credentials/external facts,
  unsafe/destructive commands, or repair reaches non-convergence/an applicable limit. A limit blocking required
  review makes it incomplete, never CLEAN by omission; an exhausted round-start cap alone does not prohibit
  already-authorized current-round verification/review.
- Pipeline mode lacks passing `sliceproof.py validate-final`, PR/local review is asked to satisfy pipeline gates, or a
  read-only check is asked to mutate state, bypass local Acceptance, or accept risk.

## Output

Return one Markdown report with mode/state, verdict, finding counts, and nonempty blocking/advisory sections.
Each finding needs title, path, evidence, and recommendation/tradeoff. If empty: `No issues found. ✅`.
The footer states bounded review/Skeptic verification and mode-allowed next actions. Do not render internal
coverage/tracking fields. Pipeline output includes `## Completeness & Evidence`, `## Live Verification` authoring
status, and `delivered under exclusions: <list or none>`, stating `CLEAN` delivery readiness (never merge/publication
permission).
