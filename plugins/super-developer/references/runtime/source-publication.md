# Feature Source Publication

## Boundary

This shared reference owns planned-feature source publication cadence. It does not authorize package commits,
artifact-sidecar publication, target publication, planned-hotfix publication, release, deployment, or cleanup. Load it
at policy selection and at each scheduled feature-source push; callers carry the selected packet instead of restating
cadence rules elsewhere.

## Cadence Contract

Record exactly one policy for `feature/<feature>` in the Execution Contract. Check configured git remotes first:
when no `origin` remote is configured, auto-select `local-only`
(`feature source: local-only (no origin remote configured); no fetch, ls-remote, or push`) and do not present a
push-cadence or PR menu. If only non-`origin` remotes (e.g., `upstream`) exist, still treat as `local-only` unless
the user explicitly names that remote and approves exact remote, ref, and command. When `origin` exists, present an
explicit push choice with `per-package` marked as recommended (`per-package (recommended) | final | local-only`,
plus optional `milestone` with named triggers); never push remotely without explicit user selection. A generic
publish request without a cadence needs a focused choice before execution approval.

- `per-package` *(recommended)* — publish after each accepted package is merged into the `merge/` integration
  worktree and post-merge freshness closes, plus automatic catch-up pushes below.
- `milestone` — optional; before execution, list precise named triggers (such as integration of specified stable
  package IDs). Triggers need not cover every package. Each checkpoint pushes the whole approved integration state
  once its trigger and prior gates close, including same-requirement focused-reviewed continuation packages.
- `final` — publish only from the exact final freeze with unified pipeline `review-code` `CLEAN` (plus
  re-push after any post-`CLEAN` lab-bug repair).
- `local-only` — automatic when no `origin` remote is configured (including repos with only non-`origin` remotes
  unless explicitly user-named and approved), and fallback when remote publication is declined or offline. Perform
  no fetch, `ls-remote`, or push. Local commits, retained refs/worktrees, verification, and downstream readiness
  continue. Opt-in PR creation is invalid with `local-only`.

A remote policy is valid only when the user's approval names the remote (`origin`, or an explicitly user-named
remote when `origin` is absent), destination `refs/heads/feature/<feature>`, the exact command below (with that
approved remote), the selected cadence, milestone triggers when applicable, and the catch-up pushes below. Plan
approval does not approve execution or publication. Execution approval includes publication only when this complete
remote scope is visible in the approval request. Never infer publication from a feature ref, package merge, prior
checkpoint, target delivery, or sidecar policy.

For every remote cadence, visibly include catch-up push authorization:
1. After unified pipeline `review-code` `CLEAN` (and **before** post-`CLEAN` opt-in lab tests so branch-deployed lab
   environments have the verified SHA), push the accepted state if its SHA differs from the last successful source
   checkpoint (`final` performs its normal final push here).
2. If a post-`CLEAN` lab-bug fix advances integration `HEAD`, automatically re-push after the new freeze's delta
   Fix Verification (`CLEAN`), before lab re-run and before opening/updating any PR.

`local-only` never gains a network action. Preserve the last successful checkpoint in existing status, not a new
ledger; recover uncertain history before any scheduled action. Do not infer new permission at final time.

A non-due gate performs no network action and never blocks locally verified integration or downstream readiness. At a
due remote gate, push, credential, network, non-fast-forward, missing remote result, or SHA mismatch failure stops that
gate and later progression; preserve all local commits, package refs/worktrees, integration, and artifact safety nets.
Never force.

## Scheduled Feature Push

Run only from the clean integration worktree after the selected gate is due (replace `origin` only with an
explicitly user-named and approved remote when no `origin` exists):

```bash
set -euo pipefail
REMOTE="origin" # set to the explicitly user-named/approved remote only when origin is absent
cd "$PROJECT_ROOT/.worktrees/<feature>/merge"
test "$(git symbolic-ref --short HEAD)" = "feature/<feature>"
test -z "$(git status --porcelain)"
LOCAL_SHA="$(git rev-parse HEAD)"
git push "$REMOTE" "HEAD:refs/heads/feature/<feature>"
REMOTE_LINE="$(git ls-remote --heads "$REMOTE" refs/heads/feature/<feature>)"
test -n "$REMOTE_LINE"
REMOTE_SHA="${REMOTE_LINE%%$'\t'*}"
test "$REMOTE_SHA" = "$LOCAL_SHA"
```

The gate succeeds only after remote SHA equals the exact local SHA. Record local and verified remote SHA in existing
execution status/report output; do not create another ledger or receipt.

## Independent Boundaries

- Package branches remain local safety nets; publication pushes only `feature/<feature>`.
- Opt-in PR creation/update requires an approved remote push cadence plus separate explicit host/repo/base/head
  approval in the Execution Contract; it never commits `.tasks/` or raw test reports to `feature/<feature>`.
- Target merge/push requires separate exact approval and is never implied by feature-source publication.
- `artifacts/<feature>` is a separate sidecar action/ref with separate approval.
- Planned production hotfixes create no feature ref and use only the separately approved non-force `hotfix/<name>`
  source gate from their Execution Contract.

## Stop if

- More than one cadence is selected, remote publication was requested without a user-selected cadence, a remote
  cadence lacks explicit authorization, a non-`origin` remote lacks explicit user remote/ref/command approval, or a
  milestone trigger/checkpoint is incomplete or ambiguous.
- The integration checkout/ref/state does not match the due gate, or `final` lacks unified `review-code` `CLEAN`.
- Any scheduled remote operation fails or cannot verify remote SHA; retain all safety nets and never silently
  downgrade to `local-only`.
