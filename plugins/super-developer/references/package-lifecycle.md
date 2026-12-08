# Package Lifecycle and Result File

## Boundary
This reference owns package completion, the result file, and re-verification after repair. Artifact shapes live
in `slice-first-artifacts.md`; package sizing lives in `work-packages.md`; command shapes live in `tool-usage.md`.
The report shape is in `package-verification-report.md`.

## Status Signals
Registry package status is routing only: `pending`, `in_progress`, `blocked`, or `done`. Status does not prove
correctness. Dashboards may show status, dependency readiness, and helper results as mechanical signals only.

## Definition of done
The **frozen `## Acceptance Checklist`** (in the package Markdown, approved at the plan gate) decides the report
**verdict**: PASS needs every item to show a real passing check with authentic evidence, and no open blocking
finding. That checklist is the closed, objective verdict-definition — the verifier checks exactly it, inventing
nothing. A package is **done** when that verdict is PASS *and* every `## Plan gaps` entry is closed in place or
durably approved as out of scope. A plan gap never changes the verdict, and it never starts a repair loop, but it
is a plan defect: while one stays open the package is not done. The full gate is under `## Completion gate`.
Package completion is a local evidence fact: source/sidecar publication, final review/audit, target delivery,
release/deployment, and post-delivery validation are downstream gates and cannot be checklist prerequisites.
Later evidence changes may stale completion through the existing freshness rules; publication cannot create it.

## Result file
Each package has one artifact-root result file declared as registry `report_path`:
`.tasks/<feature>/reports/<WP-ID>.package-verification.md`. The package agent drafts it, the orchestrator records
its re-run evidence and independent per-WP verifier findings, and the helper remains read-only.

## Verification
When a package agent returns, the implement orchestrator re-runs every executable frozen Acceptance Checklist
item into that same result file. A failed re-run is automatic FAIL with no LLM. Every package then runs an
always-on lightweight independent per-WP verifier (cold relative to the implementer) checking checklist
authenticity, correctness, security, data-loss, contract-break, and material implementation efficiency; per-WP
verifiers never run live/lab stacks. Mechanical helpers are structural support, never the semantic gate.

## Completion gate
A package becomes `done` only when:
1. the orchestrator re-run recorded PASS for every executable frozen AC item;
2. the result file records every item pass with observed output, no open blocking finding, and Gaps `none` or
   approved metadata;
3. `validate-package-complete` succeeds as a read-only structural check;
4. the independent per-WP verifier closed with PASS;
5. any blocking-finding repairs are closed;
6. every `## Plan gaps` entry is closed on one of two routes — routed through planning continuation and
   re-verified (record `closed:` naming it in plain words), or durably approved as out of scope (record approval,
   provenance, and scope). Close every entry in place; never delete one to clear the gate, because the record of
   the omitted obligation is the point. `package-verification-report.md` owns the section's required shape, and
   the helper fails while any entry stays open.

```bash
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-package-complete \
  --artifact-root "$ARTIFACT_ROOT" --code-root "$CODE_ROOT" \
  ".tasks/<feature>/tasks.json" --package <WP-ID>
```
Dependent packages stay blocked until their source packages are `done`. A registry `done` status or helper
success alone never proves completion.

## Severity bar
Only **blocking** findings — correctness, security, data-loss, contract-break, or material implementation
efficiency (algorithmic/I/O blowup or concrete performance regression) — fail a package and trigger repair.
Everything else is **advisory** (including minor efficiency/style cleanups): recorded in the report, never
looped, never a reason to withhold done. Do not manufacture blockers from style, taste, or speculative completeness.

Every blocking finding carries a warrant naming the authority it acts under: `warrant: AC-<id>` for a violated
frozen item, `warrant: regression:<ref>` for broken existing behavior, or `warrant: override:<class>` for a severe
correctness/security/data-loss defect the checklist cannot see. An unwarranted finding is not blocking. It becomes
an advisory note, or — when it names a real obligation the frozen checklist omits — a `## Plan gaps` entry
(`warrant: plan-gap`). A plan gap is a plan defect, not code-repair work: it does not fail the package verdict and
never starts a repair loop, but while it stays open the package does not become `done` and does not unlock
dependents. The consuming orchestrator routes it through planning continuation and re-verifies against the
repaired checklist, so a missing requirement is neither forced in by a verifier nor silently lost.

Scope assurance to the SPEC `## Trust Context` (authority: `trust-context.md`). An excluded dimension is advisory,
never a plan gap or blocker, unless a frozen item, requirement, or Slice obligation names it. `override:security` is
judged against the Deployment surface and never cites an excluded dimension; Assurance floor items stay
blocking-eligible. Trust Context never scopes the control plane or downgrades a defect in promised behavior.

## Repair impact and re-verification (delta-only, bounded)
Dependency edges express readiness/sequencing only: descendants are not staleness fan-out. Classify semantic
impact from the diff and changed behavior/evidence. Include direct owners and consumers; observable/public
contracts; generated artifacts, configuration, and migrations; dynamic or unknown consumers; shared fixtures,
harnesses, and oracles; security, data, concurrency, and global invariants; merge resolutions; and evidence-only
invalidation. Unknown or unbounded impact widens conservatively, while unaffected results remain reusable.

Refresh only each affected package's checklist/result-file evidence plus focused seam closure. Stabilize the
repaired state, then run or reuse the deduplicated minimum union of commands only when code/artifact state, cwd,
environment/data, isolation/order assumptions, and evidence mapping are equivalent. Authentic exact-state
output may be reused; distinct package, isolation, cleanup, and nondeterministic checks still run.

Classify each confirmed finding before repairing it: implementation defect, missing regression evidence, plan
defect, newly proposed requirement, or advisory. When repeated findings show the acceptance evidence itself cannot
decide the obligation — rather than the code being wrong — that is a plan defect: route it through planning
continuation to repair the checklist instead of patching one defect at a time. Failed-round count alone is not
proof of a plan defect and never triggers a planning handoff.

Before repair dispatch, the orchestrator loads `bounded-attempts.md`, the sole owner of repair identity,
evidence-based progress/reassessment, and applicable limits. Preserve repair evidence/history and any binding limit
state through planning continuation and focused re-review; worker, cluster, or stage changes reset neither. Widen only
for semantically affected surfaces, never merely because a package dependency, commit, or merge exists. Proven
mechanical artifact corrections may use `plan-amendments.md` after the owner loads it; Acceptance/evidence/Plan-gap
changes never use that exception.

## Final readiness
Before final `review-code` and `audit`, every package is `done`, integrated code is assembled, and local
`SPEC ## Acceptance` checks pass against the integrated state and are recorded in
`.tasks/<feature>/reports/feature-verification.md` (`## Acceptance`). Run `sliceproof.py validate-final` per
artifact root, then freeze that state. Sibling gates run on the same freeze: seams-only `review-code` (`CLEAN` on
cross-WP seams, merge resolutions, and cross-cutting invariants) and minimal delta-scoped `audit` (`PASS`
reconciling local `SPEC ## Acceptance` and confirming planned lab tests were authored/merged, without requiring
post-`CLEAN` lab execution). Their generated outputs are not freeze inputs. After same-freeze `CLEAN` + `PASS`
(and catch-up push when remote cadence is active), opt-in isolated lab execution appends SHA-bound sanitized
results under `## Live Verification` in `.tasks/<feature>/reports/feature-verification.md`.

## Observability
Non-gating traces may surface version, stage/package timing, command identity/outcome, readiness, and repair
progress. During actual runs, summarize available handoff counts, user interruptions, repeated checks, repair
cycles, and unique confirmed findings per gate in the existing final report. Reuse host timing/usage data when
available; otherwise say not measured. Do not add mandatory telemetry, a new ledger, or a benchmark prerequisite.
These observations never mutate state, act as proof, or present timing as completion.
