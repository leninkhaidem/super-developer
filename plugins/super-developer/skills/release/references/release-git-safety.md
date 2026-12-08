# Release Git Safety

Owns release-specific remote freshness, resume validation, merge worktree, post-push canonical
fast-forward, tag/release checks, sidecar state, and cleanup safety.

## Remote Freshness

Before contract approval when pushing, checking remote tags, publishing, or deleting remote branches:

```bash
git fetch --prune --tags origin
git ls-remote --heads --tags origin
```

Stop if remote state cannot be refreshed or verified for a push/delete/publish contract. Re-fetch before remote feature or sidecar deletion.
Use remote-tracking refs only after refresh. Never infer deletion safety from stale `origin/*` refs.

For `publish`, preflight GitHub state:

```bash
gh auth status
gh repo view --json nameWithOwner
gh release view vX.Y.Z --json tagName,targetCommitish,isDraft,isPrerelease,url  # ok to fail when absent
```

Stop if auth, repo identity, existing release state, or target commit is ambiguous.

## Resume Matrix

If any release step already exists, verify exact identity before resuming:

- Prepare integration commit exists: merge contents, `Unreleased` changelog entries, docs, checks, pushed-base state, and cleanup state match the contract.
- Publish release commit exists: version files, changelog/docs, release notes, and checks match intended `vX.Y.Z`.
- Local tag exists: `git rev-parse vX.Y.Z^{}` equals the intended publish commit.
- Remote tag exists: `git ls-remote --tags origin refs/tags/vX.Y.Z` target or peeled target equals the intended publish commit.
- GitHub release exists: tag, target commitish/tag target, draft/prerelease state, and notes match the contract.
- Base branch already pushed: `origin/<base>` contains the intended prepare/publish commit.
- Artifact sidecar cleanup exists: final checkpoint, contracted exact cleanup/default-keep list, and target/base push sync match the contract.

Stop on any mismatch. Do not move tags, overwrite releases, force-push, or force-delete unless a new explicit contract names that destructive action.

## Merge Worktree

Never switch or detach the user-owned root worktree. Refresh `origin`, bind the exact remote-base SHA, and require
any local base ref to equal or be an ancestor of it. Always create a named temporary integration branch/worktree
from the remote-base SHA. Do not use an existing checkout of `<base>`: a second occupant would keep the canonical
root off `<base>` and block the post-push fast-forward. Stop if another worktree already occupies `<base>`:

```bash
set -euo pipefail
BOUND_BASE=$(git rev-parse origin/<base>)
BOUND_LOCAL_BASE=$(git rev-parse refs/heads/<base> 2>/dev/null || :)
test -z "$BOUND_LOCAL_BASE" || git merge-base --is-ancestor "$BOUND_LOCAL_BASE" "$BOUND_BASE"
INTEGRATION_BRANCH=integrate/release-<name>; INTEGRATION_REF=refs/heads/$INTEGRATION_BRANCH
INTEGRATION_WORKTREE=.worktrees/release-<name>/target-merge
test -z "$(git show-ref --verify --hash "$INTEGRATION_REF" 2>/dev/null || :)"
test ! -e "$INTEGRATION_WORKTREE"; test ! -L "$INTEGRATION_WORKTREE"
git worktree add --no-track -b "$INTEGRATION_BRANCH" "$INTEGRATION_WORKTREE" "$BOUND_BASE"
cd "$INTEGRATION_WORKTREE"
git merge --no-ff <feature-sha> -m "<contracted merge message>"
```

Use a prepare-style message for `prepare-only` and `release: vX.Y.Z` only for publish prep unless repository
convention differs. If the feature is already included, verify immutable-SHA ancestry instead. Resolve conflicts
only in the integration worktree and stop when they require uncontracted decisions.

## Base Push and Publish Checks

Before pushing, require the final diff/files, checks, changelog, publish state, and cleanup candidates to match the
contract; `prepare-only` still permits no version/tag/release change. Then bind the clean integration `RESULT_SHA`,
re-read the remote target, prove a fast-forward, and use an exact lease plus explicit result/target refspec:

```bash
set -euo pipefail
RESULT_SHA=<contracted-result-sha>; EXPECTED=<contract-bound-remote-base-sha-from-preflight>
BOUND_LOCAL_BASE=<contract-bound-local-base-sha-or-empty>; TARGET_REF=refs/heads/<base>
remote_sha() { git ls-remote --heads origin | awk -v r="$TARGET_REF" '$2 == r {print $1}'; }
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "$RESULT_SHA"
test "$(git rev-parse refs/heads/<base> 2>/dev/null || :)" = "$BOUND_LOCAL_BASE"
test "$(remote_sha)" = "$EXPECTED"
git merge-base --is-ancestor "$EXPECTED" "$RESULT_SHA"
git push --force-with-lease="$TARGET_REF:$EXPECTED" origin "$RESULT_SHA:$TARGET_REF"
git fetch --prune --tags origin
test "$(git rev-parse origin/<base>)" = "$RESULT_SHA"
test "$(remote_sha)" = "$RESULT_SHA"
```

Ancestry makes this lease push fast-forward only; it does not authorize history rewriting. After that
verification, update the canonical checkout already on `<base>`. Resolve `$PROJECT_ROOT` with this procedure;
`--show-toplevel`, cwd, and a linked or integration worktree must not anchor it:

```bash
set -euo pipefail
COMMON_GIT_DIR="$(git rev-parse --path-format=absolute --git-common-dir)"
COMMON_GIT_DIR="$(cd "$COMMON_GIT_DIR" && pwd -P)"
PROJECT_ROOT=""
while IFS= read -r -d '' FIELD; do
  case "$FIELD" in
    "worktree "*) PROJECT_ROOT="${FIELD#worktree }"; break ;;
  esac
done < <(git --git-dir="$COMMON_GIT_DIR" worktree list --porcelain -z)
test -n "$PROJECT_ROOT"
PROJECT_ROOT="$(cd "$PROJECT_ROOT" && pwd -P)"
PRIMARY_GIT_DIR="$(git -C "$PROJECT_ROOT" rev-parse --path-format=absolute --git-dir)"
PRIMARY_GIT_DIR="$(cd "$PRIMARY_GIT_DIR" && pwd -P)"
test "$PRIMARY_GIT_DIR" = "$COMMON_GIT_DIR"
export PROJECT_ROOT
```

Stop on any failure. Then:

```bash
set -euo pipefail
TARGET_REF=refs/heads/<base>
remote_sha() { git ls-remote --heads origin | awk -v r="$TARGET_REF" '$2 == r {print $1}'; }
git -C "$PROJECT_ROOT" fetch --prune --tags origin
ROOT_BRANCH=$(git -C "$PROJECT_ROOT" symbolic-ref --quiet --short HEAD || :)
test -z "$(git -C "$PROJECT_ROOT" status --porcelain)"
test "$ROOT_BRANCH" = "<base>"
git -C "$PROJECT_ROOT" merge-base --is-ancestor HEAD "$RESULT_SHA"
git -C "$PROJECT_ROOT" merge --ff-only "$RESULT_SHA"
test "$(git -C "$PROJECT_ROOT" rev-parse HEAD)" = "$RESULT_SHA"
test "$(git -C "$PROJECT_ROOT" rev-parse refs/heads/<base>)" = "$RESULT_SHA"
test "$(git -C "$PROJECT_ROOT" rev-parse origin/<base>)" = "$RESULT_SHA"
test "$(remote_sha)" = "$RESULT_SHA"
```

If the root is dirty, detached, not on `<base>`, or the update is not a fast-forward: do not switch, reset,
stash, clean, or force. Stop before tag, GitHub release, and cleanup. Report the published base result and
the exact manual follow-up. Temporary lag is not a successful end state. Never force-reset or silently repair
the local base.

For `prepare-only`, run contracted cleanup only after this fast-forward succeeds; never create/update tags or
GitHub releases. For `publish`, create/push the annotated tag and create the GitHub release only after this
fast-forward succeeds, then clean up. Retain a temporary integration ref/worktree on any failure and remove it
normally only after every contracted action and other cleanup succeeds.

## Cleanup Safety

Cleanup runs only for exact candidates named in the approved Release Contract after target/base push sync
(default delete/remove; keep only for a named blocker or explicit user request). Require clean candidate
worktrees, package branches proven ancestors of `feature/<feature>`, and feature inclusion via **either**:

1. **Git ancestry proof** (`release --no-ff`, FF, or merge-commit PR): fresh `git fetch --prune origin`, then
   `git merge-base --is-ancestor <feature-sha> origin/<base>` (delete local branch with `git branch -d`).
2. **Verified merged-PR proof** (squash/rebase/merge PR on GitHub/GHE): fresh `git fetch --prune origin`, then
   fresh `gh pr view <PR_NUMBER> --repo "<HOST>/<OWNER>/<REPO>" --json state,baseRefName,headRefOid,mergeCommit`
   proves `state == "MERGED"`, `baseRefName == <base>`, `headRefOid == <exact local feature/<feature> HEAD SHA>`,
   and non-empty `mergeCommit.oid` satisfies `git merge-base --is-ancestor <mergeCommit.oid> origin/<base>`.

STOP if local `feature/<feature>` HEAD differs from `headRefOid` (unpushed commits), `origin/<base>` fetch
was skipped, a worktree is dirty, a checked-out branch lacks a removable worktree, or a ref is unnamed.
Use `git branch -D <feature-branch>` ONLY after the exact merged-PR proof above succeeds (since `-d` refuses
squash-merged branches). Keep a target/base worktree available until local branch deletion finishes.

```bash
# After inclusion proof (1 or 2) and clean `git status --short` in each listed worktree:
git worktree remove <exact-worktree-path>
git branch -d <feature-branch>  # git ancestry proof (use `git branch -D` ONLY after merged-PR proof)
git worktree remove <exact-temporary-target-worktree>  # when applicable
git update-ref --no-deref -d refs/heads/integrate/release-<name> <verified-result-sha>
```

Remote feature deletion (only when exact `origin/<feature-branch>` is named in the contract): after fresh
fetch, skip if already deleted on merge; otherwise prove (1) `git merge-base --is-ancestor origin/<feature-branch> origin/<base>`
or (2) verified merged-PR proof with `origin/<feature-branch> == headRefOid`, then run
`git push origin --delete <feature-branch>`. If verification fails, keep it and report manual follow-up.

Contracted artifact sidecar cleanup (eligible after either inclusion proof + final base sync, exact contract
listing, clean worktree, and no active work needing the sidecar; never merge `artifacts/<feature>` into `<base>`):

```bash
git status --short  # in .worktrees/<feature>/artifacts before local removal
git worktree remove .worktrees/<feature>/artifacts
git branch -D artifacts/<feature>
git push origin --delete artifacts/<feature>  # only if exact remote ref listed and present
```

If approved sidecar deletion fails, keep remaining sidecar refs/worktrees and report the blocker.
Never force-remove dirty worktrees, delete unrelated refs, or sweep by namespace.
