# Cleanup and Delivery Safety

Load before removal, pushes, target merge, or teardown. For planned-feature source publication, use the loaded
source-publication packet. Every block is fresh Bash with `set -euo pipefail`; failed proof stops later SHA capture,
push, removal, or deletion. Root checkout files/index remain untouched except under the exact owning exceptions
listed in worktree's Always rules. This reference grants no root authority: review-code's verified post-PR base
sync is distinct from non-root target integration/push below; it never implies source-branch deletion.

## Cleanup Authority Binding

Normal cleanup binds canonical path, HEAD/complete state, full direct ref/SHA, landing/base state when required, and
remote expected state only for separately authorized remote actions. Recapture immediately. Direct-ref deletion uses
`git update-ref --no-deref -d <full-ref> <old-sha>` CAS after normal worktree removal. Never force.

## Receipt-Bound Probe Boundary

A probe authorized by auto-resolve or exact current-task approval may clean only through its creation receipt and
`probe-cleanup.md`: classify NUL deltas, restore/remove exact owned state, and prove full ref/expected base/index
digest/status/process/data closure before normal removal/direct full-ref CAS. Verify no tracking config and
`remote_action=none`; perform no network/credential check or remote mutation. A coincidental remote ref stays
untouched. Any unowned/uncertain delta preserves the probe and stops. Continuation package worktrees/refs never use
receipt-bound probe cleanup and remain through the package cleanup eligibility gates below.

## Package Cleanup — Whole Feature Only

No active or retired package cleanup occurs before all packages are integrated, sibling `review-code CLEAN` +
`audit PASS` complete, post-`CLEAN` live verification is done or skipped, and either every contracted local delivery
gate passes or the PR is created/updated with remote `feature/<feature>` == integration `HEAD` == PR `headRefOid`
(retaining `merge` and `artifacts/<feature>` until base merge). `local-only` or not-yet-due publication creates no
remote prerequisite. Planned hotfix applies the same tip eligibility at its separate final cleanup gate against final
hotfix integration HEAD.

At final cleanup, bind kind (`initial|continuation`), creation base SHA, tip/ref, path/HEAD/state, and final clean
integration HEAD/state. Remove only when tip is integrated, or a continuation tip equals its creation base:

```bash
set -euo pipefail
PKG="$PROJECT_ROOT/.worktrees/<feature>/wp-<WP-ID>"; LANDING="$PROJECT_ROOT/.worktrees/<feature>/merge"
REF=refs/heads/wp/<feature>/<WP-ID>; TIP=<bound-tip>; BASE=<bound-creation-base>; KIND=<initial|continuation>
test "$(git -C "$PKG" symbolic-ref -q HEAD)" = "$REF"; test "$(git -C "$PKG" rev-parse HEAD)" = "$TIP"
test "$(git -C "$PROJECT_ROOT" rev-parse "$REF")" = "$TIP"
test "$RECAPTURED_WORKTREE_STATE_CHECKSUM" = "<bound-clean-state>"; test -z "$(git -C "$PKG" status --porcelain)"
FINAL="$(git -C "$LANDING" rev-parse HEAD)"; test "$FINAL" = "<bound-final-integration-head>"
test "$RECAPTURED_LANDING_STATE_CHECKSUM" = "<bound-final-clean-state>"
if git -C "$LANDING" merge-base --is-ancestor "$TIP" "$FINAL"; then :
elif test "$KIND" = continuation && test "$TIP" = "$BASE"; then :
else
  printf 'preserve: unique unmerged package commits ref=%s tip=%s base=%s final=%s\n' \
    "$REF" "$TIP" "$BASE" "$FINAL" >&2
  exit 1
fi
cd "$PROJECT_ROOT"; git worktree remove "$PKG"
if git symbolic-ref -q "$REF"; then exit 1; fi
git update-ref --no-deref -d "$REF" "$TIP"
```

If unique unmerged commits remain, retain and report the safety net. Never force, reset, stash, or delete it.

## Feature Source and Sidecar Publication

For delivery context `feature`, use only the source-publication packet. Preserve a local recovery commit/ref for every
package. Non-due/`local-only` source gates run no network; due remote gates stop on any network/credential/push/SHA
verification failure. Planned hotfix has no feature ref and uses only its separately contracted `hotfix/<name>` gate.

Sidecar publication is independently authorized and runs only from its artifact worktree:

```bash
set -euo pipefail
cd "$PROJECT_ROOT/.worktrees/<feature>/artifacts"
git push -u origin artifacts/<feature>
```

Neither source nor sidecar publication approves the other, target delivery, or cleanup. Never merge artifact refs into
code history.

## Immutable Target Merge and Push

Merge approval binds source/pre-target SHAs, snapshot, strategy, integration ref/worktree. Compare immutable SHAs:

```bash
set -euo pipefail
if git merge-base --is-ancestor <source-sha> <pre-merge-target-sha>; then exit 0
else S=$?; test "$S" -eq 1; fi
cd "$PROJECT_ROOT"
git worktree add -b integrate/<delivery>-target .worktrees/<delivery>/target-merge <pre-merge-target-sha>
cd .worktrees/<delivery>/target-merge
test "$(git rev-parse HEAD)" = "<pre-merge-target-sha>"
git merge --no-ff <source-sha> -m "merge: <delivery> -- <summary>"
RESULT_SHA="$(git rev-parse HEAD)"
printf 'RESULT_SHA=%s\n' "$RESULT_SHA"
```

Status 1 alone means merge needed. A clean approved non-root target checkout may substitute. Locked local target stays
unchanged; report only the integration result, then request target-push approval.

Target push binds remote/ref, result, and expected remote SHA. Recapture, prove FF ancestry, and exact server CAS:

```bash
set -euo pipefail
RESULT_SHA=<result-sha>; EXPECTED=<expected-remote-target-sha>; TARGET_REF=refs/heads/<target-ref>
cd "$PROJECT_ROOT/.worktrees/<delivery>/target-merge"
test "$(git rev-parse HEAD)" = "$RESULT_SHA"
REMOTE_LINE="$(git ls-remote --heads <remote> "$TARGET_REF")"; test -n "$REMOTE_LINE"
REMOTE_SHA="${REMOTE_LINE%%$'\t'*}"; test "$REMOTE_SHA" = "$EXPECTED"
git merge-base --is-ancestor "$EXPECTED" "$RESULT_SHA"
git push --force-with-lease="$TARGET_REF:$EXPECTED" <remote> "$RESULT_SHA:$TARGET_REF"
```

Bare force, unqualified lease, or missing ancestry proof is forbidden. Push failure preserves safety nets.

## Feature Cleanup

Use only for delivery context `feature`. Require clean listed worktrees, package branches proven ancestors of
`feature/<feature>`, and inclusion proof by **either**:

1. **Git ancestry proof** (direct `--no-ff`, FF, or merge-commit PR): recapture clean feature and landing state (or
   freshly fetched `<remote>/<base>`) and prove `git merge-base --is-ancestor <feature-sha> <landing-or-remote/base>`.
2. **Verified merged-PR proof** (squash/rebase/merge PR on GitHub/GHE): fresh `git fetch --prune <remote>`, then
   fresh `gh pr view <PR_NUMBER> --repo "<HOST>/<OWNER>/<REPO>"` requesting
   `state,baseRefName,headRefOid,mergeCommit,isCrossRepository,headRepositoryOwner` proving same-repo
   `isCrossRepository == false`, `headRepositoryOwner.login == "<OWNER>"`, `state == "MERGED"`,
   `baseRefName == <base>`, `headRefOid == <exact local feature/<feature> HEAD SHA>`, and non-empty
   `mergeCommit.oid` is an ancestor of `<remote>/<base>` (where `<remote>` defaults to `origin`, or uses the bound
   resolved `$REMOTE`).

```bash
set -euo pipefail
REMOTE="${REMOTE:-origin}"
FEATURE_WT="$PROJECT_ROOT/.worktrees/<feature>/merge"; FEATURE_SHA="$(git -C "$FEATURE_WT" rev-parse HEAD)"
test "$FEATURE_SHA" = "<approved-local-ref-sha>"; test -z "$(git -C "$FEATURE_WT" status --porcelain)"
test "$RECAPTURED_WORKTREE_STATE_CHECKSUM" = "<approved-worktree-state-checksum>"
git -C "$PROJECT_ROOT" fetch --prune "$REMOTE"
# Proof 1 (git ancestry) OR Proof 2 (verified merged-PR):
if git -C "$PROJECT_ROOT" merge-base --is-ancestor "$FEATURE_SHA" "$REMOTE/<base>"; then
  DEL_FLAG="-d"
else
  PR_FIELDS="state,baseRefName,headRefOid,mergeCommit,isCrossRepository,headRepositoryOwner"
  PR_JSON="$(gh pr view <PR_NUMBER> --repo "<HOST>/<OWNER>/<REPO>" --json "$PR_FIELDS")"
  MERGE_OID="$(printf '%s' "$PR_JSON" | jq -er --arg o "<OWNER>" --arg b "<base>" --arg h "$FEATURE_SHA" \
    'select(.isCrossRepository==false and .headRepositoryOwner.login==$o and .state=="MERGED"
            and .baseRefName==$b and .headRefOid==$h) | .mergeCommit.oid | select(length>0)')"
  git -C "$PROJECT_ROOT" merge-base --is-ancestor "$MERGE_OID" "$REMOTE/<base>"
  DEL_FLAG="-D"  # ONLY after exact merged-PR proof succeeds (-d refuses squash-merged branches)
fi
cd "$PROJECT_ROOT"; git worktree remove "$FEATURE_WT"
git branch "$DEL_FLAG" "feature/<feature>"  # or CAS: git update-ref --no-deref -d refs/heads/feature/<feature> "$FEATURE_SHA"
```

STOP if local `feature/<feature>` HEAD differs from `headRefOid` (unpushed commits), `<remote>/<base>` was not
freshly fetched, any worktree is dirty, or a ref/worktree is unnamed. Remove temporary integration worktrees/refs
with their own direct-ref SHA/state binding. Under the same approved exact contract listing, remote feature deletion
skips if already deleted on merge (otherwise proves ancestry or `<remote>/feature/<feature> == headRefOid`), and
`artifacts/<feature>` sidecar worktree/ref is eligible for safe removal below.

## Sidecar and Bugfix/Hotfix Cleanup

Sidecars require exact approved path/HEAD/state and direct-ref CAS:

```bash
set -euo pipefail
WT=<approved-sidecar-worktree>; REF=refs/heads/artifacts/<feature>
test "$(git -C "$WT" rev-parse HEAD)" = "<approved-worktree-head>"
test "$RECAPTURED_WORKTREE_STATE_CHECKSUM" = "<approved-worktree-state-checksum>"
test -z "$(git -C "$WT" status --porcelain)"
cd "$PROJECT_ROOT"; git worktree remove "$WT"
if git symbolic-ref -q "$REF"; then exit 1; fi
git update-ref --no-deref -d "$REF" <approved-local-ref-sha>
```

Bugfix/hotfix additionally recapture landing HEAD/state and prove repair SHA ancestry before removal:

```bash
set -euo pipefail
REPAIR_WT=<approved-bugfix-or-hotfix-worktree>; LANDING=<approved-landing-worktree>
test "$(git -C "$REPAIR_WT" rev-parse HEAD)" = "<approved-worktree-head>"
test "$RECAPTURED_WORKTREE_STATE_CHECKSUM" = "<approved-worktree-state-checksum>"
LANDING_HEAD="$(git -C "$LANDING" rev-parse HEAD)"
test "$LANDING_HEAD" = "<approved-landing-head>"
test "$RECAPTURED_LANDING_STATE_CHECKSUM" = "<approved-landing-state-checksum>"
git -C "$LANDING" merge-base --is-ancestor <approved-local-ref-sha> "$LANDING_HEAD"
cd "$PROJECT_ROOT"; git worktree remove "$REPAIR_WT"
REF=<approved-full-direct-ref>
if git symbolic-ref -q "$REF"; then exit 1; fi
git update-ref --no-deref -d "$REF" <approved-local-ref-sha>
```

Remote deletion, when approved, runs its exact remote-SHA lease only after successful local CAS. Probe cleanup is
local-only under its receipt; package cleanup occurs only at the final whole-feature gate above.
