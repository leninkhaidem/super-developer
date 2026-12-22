# Package Verification Lifecycle and Report Contract

## Boundary

Single authoritative contract for package completion lifecycle, result-file shape and grammar, verdict/warrant
semantics, delta-only repair re-verification, final readiness, and observability. Artifact shapes live in
`artifact-model.md`; package sizing lives in `work-packages.md`; command safety lives in `tool-usage.md`. Verifiers
and reviewers own semantic truthfulness; `sliceproof.py` is structural fail-closed support only.

## Status Signals and Definition of Done

Registry package status (`pending`, `in_progress`, `blocked`, `done`) is routing only; dashboards show status,
dependency readiness, and helper results as mechanical signals, never proof.

The **frozen `## Acceptance Checklist`** (in package Markdown, approved at the plan gate) is the closed, objective
definition of the report **verdict**: verifiers check exactly it, inventing nothing. A package is **done** only when
its verdict is `PASS` *and* every `## Plan gaps` entry is closed in place or durably approved out of scope. Package
completion is a local evidence fact: source/sidecar publication, final `review-code`, target delivery,
release/deployment, and post-delivery validation are downstream gates and cannot be checklist prerequisites. Later
evidence changes may stale completion through the freshness rules below; publication cannot create it.

## Result File and Report Template

Each package has one artifact-root result file declared as registry `report_path`:
`.tasks/<feature>/reports/<WP-ID>.package-verification.md`. It is a lightweight result confirming verification
against the frozen checklist—not a deliverable-completeness matrix, test-review receipt, or digest state-binding
block. Keep it short. The package agent drafts it, the orchestrator records its re-run evidence and independent
per-WP verifier findings, and the helper remains read-only.

```md
## Package Verification: <WP-ID>

### Verdict
PASS | FAIL | PENDING_VERIFICATION

## Acceptance Checklist Result
| Item | Result | Evidence |
|---|---|---|
| `AC-1` | pass | pointer: `test:path::test_name` — observed: exit 0; bounded output |
| `AC-2` | pass | pointer: manual (approved) — observed: <result> |

## Blocking findings
- none

## Advisory notes
- <non-blocking observation>, or none

## Plan gaps
- none

## Reviewed state
- Worktree/ref/commit of the code verified: `<worktree>` `<ref>` `<commit>`

## Gaps
- none
```

For the first report only, `sliceproof.py render-report` is a read-only helper that emits a `PENDING_VERIFICATION`
skeleton to stdout. An authorized result writer may create the missing `report_path` from that stdout, then edit the
new file with real verification evidence. The write is create-only: never overwrite an existing report, erase prior
result rows, or remove existing `## Plan gaps` history. A rendered skeleton is intentionally unverified and cannot
satisfy completion.

## Verdict, Severity, Warrants, and Trust Context

- **Verdict values:** **PASS** requires every Acceptance Checklist item marked `pass` with a pointer plus
  orchestrator-observed output (exit/status and bounded output) and no open blocking finding. Missing, skipped, or
  failed observed output is automatic **FAIL**; any `fail` item or open blocking finding is **FAIL**.
  **PENDING_VERIFICATION** is the drafting-stage value only (implementer finished; orchestrator has not yet re-run
  the frozen checklist)—the helper treats it as incomplete, it never satisfies completion, and the orchestrator
  replaces it with `PASS` or `FAIL` from its own re-run.
- **Executable-by-default:** a `manual` result is acceptable only for an item frozen at the plan gate as a
  human-approved `manual (approved)` exception. The orchestrator does not re-run manual items.
- **Evidence authenticity:** each pointer plus observed output must resolve to real output (test id + result,
  command + observed result, or `manual (approved)` observation). Under `verification-standards.md`, new/extended
  `D4` mocks and hollow `D3` doubles block (`warrant: AC-<id>`); bloat/density signals stay under
  `## Advisory notes`. When an Acceptance item covers owned rule-table rows (`<OWNER-ID>.R<n>`), always put the
  backticked primary command or test-ID pointer **first** and append `<OWNER-ID>.R<n>→<test_id>` after it in
  `observed:` (never place a row-to-path entry inside the first backtick span or omit backticks on the primary
  pointer, or `sliceproof.py` may parse the row map as a literal file path). A PASS row with a hollow non-path claim
  is not semantic done; the helper checks only presence, non-placeholder, and safe path existence when the pointer
  looks like a path.
- **Severity bar:** only **blocking** findings—correctness, security, data-loss, contract-break, or material
  implementation efficiency (algorithmic/I/O blowup or concrete performance regression)—go under
  `## Blocking findings`, fail a package, and trigger repair. Everything else (including minor efficiency/style
  cleanups) is an `## Advisory notes` item: recorded, never looped, never changes verdict or withholds done. Never
  manufacture blockers from style, taste, or speculative completeness.
- **Warrants:** every blocking finding carries `warrant: AC-<id>` (violated frozen item),
  `warrant: regression:<ref>` (broken existing behavior), or `warrant: override:<class>` (severe
  correctness/security/data-loss defect the checklist cannot see). An unwarranted finding is not blocking: it becomes
  an advisory note, or a `## Plan gaps` entry (`warrant: plan-gap`) when it names a real obligation the frozen
  checklist omits.
- **Trust Context scoping (authority: `routing-and-trust.md`):** an excluded dimension is advisory everywhere, never
  a plan gap or blocker, unless a frozen item, requirement, or Slice obligation names it. `override:security` is
  judged against the Deployment surface and never cites an excluded dimension; Assurance floor items stay
  blocking-eligible. Trust Context never scopes the control plane or downgrades a defect in promised behavior.

## Plan Gaps Grammar and Gaps Section

A plan gap is a plan defect, not code-repair work: it never fails the package verdict and never starts a code repair
loop, but while any entry stays open `validate-package-complete` and `validate-final` fail, the package does not
become `done`, and dependents do not unlock. The orchestrator routes it through planning continuation and
re-verifies against the repaired checklist, so a missing requirement is neither forced in by a verifier nor lost.

- **Single grammar authority for `## Plan gaps` (required section):** finding nothing is the sole exact written
  lowercase line `- none`, never an omission. Every other nonblank physical line starts at column zero with exact
  `- warrant: plan-gap` and occupies one single physical line.
- **Open and closed forms:** a newly discovered omission uses `- warrant: plan-gap — <plain obligation>` with no
  disposition, intentionally failing completion with `entry is still open` so the orchestrator routes it to planning
  continuation instead of fabricating a decision. Planning closes the same entry in place on that physical line
  (never deleting it, because the record of the omitted obligation is the point) by appending either: (a) a
  substantive `closed:` note after planning continuation and re-verification, or (b) durable out-of-scope approval
  with non-placeholder approval, provenance, and scope.
- **`closed:` validation:** the helper rejects rendered-empty values (including comment-or-invisible-only), exact
  contentless values after case/punctuation/spacing normalization (`yes`, `no`, `ok`, `n/a`, `na`, `none`, `nil`,
  `null`, `false`, `done`, `fixed`, `closed`, `resolved`, `complete`, `completed`, `tbd`, `to be determined`, `todo`,
  `pending`), and `TODO` or `OPEN` inside the closure value. Those terms may truthfully appear in the obligation
  description before `closed:`, or after the closure-value delimiter (`;` or `|`), without opening the closure.
- **Strict flat shape:** blank separator lines and trailing whitespace are allowed; leading indentation, wrapping,
  nesting, alternate markers, comments, fences, prose, malformed warrants, and mixed `- none` are rejected.
  Enforcement is immediate for new runs with no compatibility path, fallback, migration, adapter, flag, or hidden
  mode. The helper validates mechanical shape and open-state rules; verifiers/reviewers retain semantic judgment.
- **`## Gaps`:** must be `none` or carry approval, provenance, and scope (the helper checks metadata presence only).

## Verification and Completion Gate

When a package agent returns, the implement orchestrator re-runs every executable frozen Acceptance Checklist item
into the result file (failed re-run is automatic `FAIL` with no LLM), then runs an always-on lightweight independent
per-WP verifier (cold relative to the implementer; never runs live/lab stacks) checking checklist authenticity,
correctness, security, data-loss, contract-break, and material implementation efficiency.

A package becomes `done` only when all six hold: (1) orchestrator re-run recorded `PASS` for every executable frozen
AC item; (2) result file records every item `pass` with observed output, no open blocking finding, and `## Gaps`
`none` or approved metadata; (3) `validate-package-complete` succeeds (read-only structural check); (4) independent
per-WP verifier closed with `PASS`; (5) blocking-finding repairs are closed; (6) every `## Plan gaps` entry is
closed in place.

```bash
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-package-complete \
  --artifact-root "$ARTIFACT_ROOT" --code-root "$CODE_ROOT" \
  ".tasks/<feature>/tasks.json" --package <WP-ID>
```

Dependent packages stay blocked until source packages are `done`. Registry `done` or helper ok alone never proves
semantic completion.

## Repair Impact and Re-Verification (Delta-Only, Bounded)

Dependency edges express readiness/sequencing only: descendants are not staleness fan-out. Classify semantic impact
from the diff and changed behavior/evidence: direct owners/consumers; observable/public contracts; generated
artifacts, config, and migrations; dynamic or unknown consumers; shared fixtures, harnesses, and oracles; security,
data, concurrency, and global invariants; merge resolutions; and evidence-only invalidation. Unknown or unbounded
impact widens conservatively; unaffected results remain reusable.

Refresh only affected package-local checklist/result evidence plus fresh-for-the-stabilized-state affected
build/lint/test evidence, rewriting each affected report (verifier stays separate from implementer). Focused seam
closure stays exclusively with final `review-code` Fix Verification. For one stabilized state, run or reuse the
deduplicated minimum union of commands only when code/artifact state, cwd, environment/data, isolation/order
assumptions, and evidence mapping are equivalent; distinct package, isolation, cleanup, and nondeterministic checks
still run.

Classify each confirmed finding before repairing: implementation defect, missing regression evidence, plan defect,
newly proposed requirement, or advisory. When repeated findings show the acceptance evidence itself cannot decide the
obligation (rather than code being wrong), route it as a plan defect through planning continuation instead of
patching one defect at a time; failed-round count alone never proves a plan defect or triggers planning handoff.

Before repair dispatch, the orchestrator loads `repair-and-amendments.md` (sole owner of repair identity,
evidence-based progress/reassessment, applicable limits, and the mechanical amendment whitelist). Preserve repair
evidence/history and binding limit state through planning continuation and focused re-review—worker, cluster, or
stage changes reset neither. Widen only for semantically affected surfaces. Proven mechanical artifact corrections
may use `repair-and-amendments.md`'s whitelist after the owner loads it; Acceptance, evidence, and Plan-gap changes
never use that exception.

## Final Readiness and Observability

Before final `review-code`, every package is `done`, integrated code is assembled, and local `SPEC ## Acceptance`
checks pass against the integrated state and are recorded in `.tasks/<feature>/reports/feature-verification.md`
(`## Acceptance`). Freeze that integrated state. Unified pipeline `review-code` (`CLEAN`) runs on that exact freeze
in strict sequence: `sliceproof.py validate-final`, Step 1 `## Completeness & Evidence` (reconciling SPEC/Slice
obligations, evidence authenticity, local `SPEC ## Acceptance`, and confirming planned lab tests were authored/merged
without requiring post-`CLEAN` lab execution), then Step 2 seams-only review (cross-WP seams, merge resolutions, and
cross-cutting invariants). Generated review outputs are not freeze inputs. After `CLEAN` (and catch-up push when
remote cadence is active), opt-in isolated lab execution appends SHA-bound sanitized results under
`## Live Verification` in `.tasks/<feature>/reports/feature-verification.md`.

Non-gating observability traces may surface version, stage/package timing, command identity/outcome, readiness, and
repair progress. Summarize available handoff counts, user interruptions, repeated checks, repair cycles, and unique
confirmed findings per gate in the existing final report; reuse host timing/usage when available, else say not
measured. Add no mandatory telemetry, new ledger, or benchmark prerequisite; traces never mutate state, act as proof,
or present timing as completion.
