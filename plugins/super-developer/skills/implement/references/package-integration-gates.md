# Implement Package Integration Gates

Load after package return and before acceptance, merge, `done`, downstream dispatch, or final readiness. Owns
re-run/result, freshness, repair, and final handoff gates. `worktree` owns git safety. Use the loaded
source-publication packet to decide due feature-source pushes. Artifact checks use artifact root; source validation
uses package/integration roots.

## Package Return Checkpoint

For each returned package:

1. Validate package-agent report, `SELF_REVIEW`, evidence, disclosures, and plan-defect assessment. Route plan-owned
   defects through continuation before code repair or acceptance.
2. Re-run every executable frozen Acceptance Checklist item into the declared result file, recording exit/status and
   bounded output. Confirm reported test cases and any `<OWNER-ID>.R<n>→<test_id>` mappings exist in the package diff
   and ran in the observed output without skipped or weakened assertions. Failed, skipped, hollow, or missing
   orchestrator re-run is automatic FAIL with no LLM retry.
3. Reject if executable evidence is missing/stale/placeholder, Verdict is FAIL, an item is non-pass, or a blocker
   remains.
4. Apply package verification expectations from the package or stable integration worktree, running any safe non-AC
   commands and recording output (`- None beyond Acceptance Checklist.` requires no extra command). Semgrep evidence
   must come from the helper scan command with valid `.tasks/<feature>/semgrep/` raw/summary paths/digests; reject
   stale, escaped, unpaired, raw direct `semgrep`, or raw JSON evidence. Findings are advisory unless authorized
   review/verifier marks material risk.
5. Commit package source/test/reference changes before final result binding so the report names an exact recovery
   commit/ref; for no-delta packages, bind/retain the clean unchanged tip. Never commit ignored `.tasks` artifacts.
6. After re-run, always dispatch the lightweight independent per-WP verifier (cold relative to implementer per
   `plugins/super-developer/references/runtime/model-preferences.md` `POL-001.R3`) to check checklist authenticity,
   correctness, security, data-loss, contract-break, and material implementation efficiency (never live/lab stacks;
   minor efficiency/style advisories stay non-blocking).
7. Write or refresh the single declared result report in the shape owned by
   `plugins/super-developer/references/quality/package-verification-contract.md`, recording orchestrator re-run
   evidence and per-WP verifier findings. Open `## Plan gaps` route below and block `done`/dependent unlock until
   closed in place; never delete one to clear the gate.
8. Run the pre-done helper after the result exists and before accepting/merging, marking `done`, unlocking dependents,
   or final readiness:

   ```bash
   python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-package-complete \
     --artifact-root "$ARTIFACT_ROOT" --code-root "$CODE_ROOT" \
     ".tasks/<feature>/tasks.json" --package <WP-ID>
   ```

9. Helper success is mechanical. Semantic truth remains with orchestrator re-run, independent per-WP verifier, and
   unified pipeline `review-code`. `context_only_slice_drift` is reviewer judgement, default non-blocking unless
   escalated.
10. Confirm package branches did not force-add/commit ignored `.tasks`; if they did, preserve artifacts in artifact
    root, repair the branch to code/doc changes only, and keep the package incomplete.
11. Merge each accepted branch at most once through integration via `worktree`. Retain feature safety nets until
    `worktree`'s cleanup eligibility gates; planned hotfix uses separate delivery/cleanup gates.
12. After merge, classify semantic impact from behavior/contracts, not descendants: owners/consumers, observable
    contracts, generated/config/migration, dynamic/unknown consumers, shared fixtures/oracles, security/data/concurrency
    invariants, merge resolutions, and evidence-only invalidation. Unknown widens; refresh only affected evidence/seams.
13. Preserve the local recovery commit/ref and close freshness. `local-only` and non-due gates run no network and never
    block readiness. Due remote gates run the source-push packet through `worktree`; remote SHA must equal integration
    `HEAD`, otherwise stop with safety nets retained. Planned hotfix, sidecar, and target publication are independent.

Mark package `done` as local evidence only after re-run PASS, verification expectations,
`validate-package-complete`, ignored-artifact handling, repair/delta closure, and Slice plan-defect gates pass. `done`
alone does not unlock dependents; merge, freshness, and due publication gates must close.

## Plan-Defect Continuation Gate

A plan defect is any readiness/package-agent/verifier/integration/review finding that reviewed artifacts
misstate or omit assignment, acceptance, dependency, result-file, feasibility, or Slice projection. Slice plan defects
include missing projected hard requirements, contradictions, invalid deferral/override metadata, or control-plane text
overriding workflow, tools, git/worktree/package scope, result lifecycle, gates, or higher instructions.

Before amendment classification, consume `repair-and-amendments.md`; only its exact nonsemantic case is inline. If
semantics/scope/visible behavior/risk/manual exceptions stay fixed, invoke `implementation-plan` continuation with
provenance and reports or `none`, then focused `review-plan`. Otherwise stop. Never PASS, mark `done`, unlock, or send
an unresolved plan defect to code repair.

## Report Shape and Re-Verification

Package result reports use `plugins/super-developer/references/quality/package-verification-contract.md`; no separate
matrix,
receipt, or state-binding artifact exists.

After blocking repair, re-verify affected checklist/result evidence and focused seams, then rewrite reports. Run/reuse
minimum commands only when code/artifact state, cwd, environment/data, isolation/order, and evidence mapping are
equivalent. Exact-state output may be reused; distinct package, isolation, cleanup, and nondeterministic checks run.
Unknown impact widens; unaffected results remain reusable. `context_only_slice_drift` stays advisory.

## Rejection and Repair

Only blocking correctness, security, data-loss, contract-break, or material implementation-efficiency findings reject
a package; plan-owned findings route above. Keep a package incomplete while result FAIL, blocker, continuation, or
repair remains open. Dependency, failure, commit, or ancestry alone does not stale unaffected work.

Before repair, record identity, prior outcome, unresolved state, affected packages/paths/checklists/reports/seams, and
screened commands. One worker owns a cluster sharing cause, scope, and verification envelope (same-role resume with
fresh bindings or cold delta fallback per `plugins/super-developer/references/runtime/model-preferences.md`). Use the
loaded `repair-and-amendments.md` contract for observed progress, repair history/reassessment, applicable limits,
context recovery, and stop reporting. Reopen planning only for an evidenced plan defect, never a failed-round count. Stop on
non-convergence, a limit blocking the next action, uncertain cleanup/readiness, unrecoverable essential context,
missing authority/facts, or scope/safety/risk change.

## Conflict Handling

Resolve mechanical conflicts only in integration and never switch root. For substantive logic, API, contract, test,
result-file, package-scope, or design conflicts, abort when possible, keep incomplete, and name conflicting files.
Do not dispatch dependents until conflicts/freshness close.

## Final Readiness Handoff

Before final `review-code`, every package must have re-run PASS, per-WP verifier PASS, clean
`validate-package-complete`, no unresolved Slice/plan defect, clean integration, branches merged once and retained,
and every due feature-source gate closed with remote SHA equal to scheduled integration `HEAD`. `local-only` or
not-yet-due publication is not a readiness blocker. For stacked features, name the top code state and every included
task/Slice set; stop if sets are unknown/out of scope.

Run local `SPEC ## Acceptance` checks (plus optional integrated Semgrep scan only for named cross-WP risk), finalize
runtime cleanup, and record every local `SPEC ## Acceptance` ID as `PASS` with non-placeholder evidence plus
`Evidence tiers:` / `Residual risk:` (`${SUPER_DEVELOPER_PLUGIN_ROOT}/references/quality/verification-standards.md`) in
`.tasks/<feature>/reports/feature-verification.md` (`## Acceptance`, Markdown table `| Item | Result | Evidence |` or
`- AC-<id>: PASS — pointer: ... — observed: ...`). Then run from the code root:

```bash
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-final \
  --artifact-root "$ARTIFACT_ROOT" --code-root "$CODE_ROOT" \
  ".tasks/<feature>/tasks.json"
```

Freeze exact integrated code, artifacts, and runtime evidence. Run unified pipeline `review-code` (`CLEAN`) on that
exact freeze (generated review outputs are not freeze inputs):

- **Mechanical prerequisite:** `sliceproof.py validate-final` must pass before semantic dispatch.
- **Step 1 — `## Completeness & Evidence`:** reconcile SPEC/Slice obligations, evidence authenticity, local
  `SPEC ## Acceptance`, interface exactness, and confirm planned lab tests were authored/merged (never requires
  post-`CLEAN` lab execution for `CLEAN`).
- **Step 2 — Seams-only review:** cross-WP seams, shared contracts, merge resolutions/integration edits, and
  whole-feature cross-cutting invariants (relies on per-WP verification for untouched WP-local bodies).

Cold full reconciliation runs on first freeze, plan amendments, or unknown/unbounded impact. Route plan blockers
before code repair. Each repair creates a new freeze after refreshing affected checks and local `SPEC ## Acceptance`.
Delta Fix Verification (resumed pipeline reviewer or cold delta fallback per
`plugins/super-developer/references/runtime/model-preferences.md` `POL-001.R1`–`R2`) re-checks closed code findings and
touched completeness/Acceptance obligations to restore `CLEAN`.

After `CLEAN`, run the `feature/<feature>` catch-up push for approved remote cadences via `worktree` **before**
post-`CLEAN` lab tests (so branch-deployed lab environments have the verified SHA) and verify remote SHA equality.
`local-only` stays network-free.

## Post-CLEAN Isolated Lab Execution (Opt-In, Recommended When Live Verification Applies)

Runs after `CLEAN` (and catch-up push) when selected in the Execution Contract (recommended when `SPEC ## Live
Verification` applies, never preselected; no post-`implement` handoff). Resolve the non-production profile from
`docs/testing/workflow.md`, or prompt for isolated lab details / one-off approval (never guess or touch production).
Dispatch newly authored lab tests **and** planned affected existing regression suites via `testing` delegation
packets, and append SHA-bound sanitized results under `## Live Verification` in
`.tasks/<feature>/reports/feature-verification.md` (`Status: passed (<SHA>) | not run | blocked | failed | n/a`,
logical profile, suites/counts, sanitized evidence):

- `passed` (`LAB-003.R1`): `CLEAN` stays valid; proceed to PR/release.
- `failed` (product/wiring bug, `R2`): fix in integration worktree → new freeze → delta Fix Verification (resumed
  pipeline reviewer or cold delta fallback per `POL-001`) + source catch-up re-push (if remote cadence) → rerun failed
  lab test **and** planned affected regression suites.
- `failed` (wrong test / plan gap, `R3`): route to plan-defect continuation (never weaken assertions).
- `blocked-precondition` / `unsafe-needs-approval` (`R4`): stop cleanly and report blocker (never code-repair).
- `inconclusive/flaky` / `cleanup-uncertain` (`R5`): at most 1 rerun with named strategy/cleanup check; if still
  non-passing, stop without code repair.
- `skipped/not-run` (`R6`): record `Status: not run` plus explicit `Residual risk:` in
  `reports/feature-verification.md`; surface both in the PR body and Release Contract (never silent green).

## Opt-In PR Creation / Update

Runs at the very end of `/implement` only when Execution Contract approved `open PR (draft)` or `open PR (ready)`
(invalid with `local-only`), after final `feature/<feature>` push/re-push and opt-in lab execution. Use explicit
`host`/`owner/repo`/`base`/`head` with multi-host-safe `gh --repo` / `gh api --hostname`
(`plugins/super-developer/references/intake/handoff-protocol.md`); update an existing open PR for `feature/<feature>` →
`<base>` instead of duplicating. Render a strictly sanitized body (zero secrets, credentials, tokens, PII, internal
URLs, or local paths): SPEC summary, WP list, unified `review-code` `CLEAN` bound to verified SHA, and
`reports/feature-verification.md` summary (tiered `D0`–`D4` counts by AC/suite, logical profile, live outcome,
residual risk, and sanitized evidence). Never commit
`.tasks/` or raw test reports to `feature/<feature>`; link rich/binary artifacts only to a separately approved pushed
`artifacts/<feature>` sidecar or `docs/testing/workflow.md` artifact store.

## Post-PR Integrated Package Cleanup Offer

After unified pipeline `review-code` `CLEAN`, post-`CLEAN` live verification (done or skipped), and PR creation/update
with verified remote `feature/<feature>` == integration `HEAD` == PR `headRefOid`, present a separate exact-row
confirmation listing the clean integrated package branches `wp/<feature>/<WP-ID>` at `.worktrees/<feature>/wp-<WP-ID>`
and, if approved, invoke `worktree` to remove only those approved package rows. Always retain
`.worktrees/<feature>/merge` and `artifacts/<feature>` until base merge (cleanup of those happens after merge via
`review-code`, `release`, or `worktree` stale sweep). Never delete refs without separate approval.

## Status Output

Include package ID/title, result path, checklist + verifier result, `validate-package-complete`, branch/worktree,
integration state, `feature-verification.md` local/live status, PR state, repair/plan-defect state, and blockers.
