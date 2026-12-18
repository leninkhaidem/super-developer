# Bulk Stale Worktree Sweep

Load only for user-requested stale or bulk worktree cleanup. The parent (`worktree/SKILL.md`) loads this reference
alongside `cleanup-safety.md`; never discover another reference from here. Operates **strictly** inside
`$PROJECT_ROOT/.worktrees/` and performs **local-only** cleanup: never deletes remote branches, never touches
`$PROJECT_ROOT` or checkouts outside `.worktrees/`, and never force-removes, stashes, or resets.

## Discovery and Freshness

1. Resolve `$PROJECT_ROOT` and `$COMMON_GIT_DIR` with the parent's primary-root resolver.
2. Resolve remote `$REMOTE` (default `origin`; stop if ambiguous) and `<HOST>/<OWNER>/<REPO>` from
   `git -C "$PROJECT_ROOT" remote get-url "$REMOTE"`. Resolve `<base>` from explicit user input, else
   `git -C "$PROJECT_ROOT" symbolic-ref --quiet "refs/remotes/$REMOTE/HEAD"`; stop and ask if ambiguous.
3. Refresh remote refs: `git -C "$PROJECT_ROOT" fetch --prune "$REMOTE"`. Stop if fetch fails or `$REMOTE/<base>` is
   absent.
4. Inventory worktrees NUL-safely via `git --git-dir="$COMMON_GIT_DIR" worktree list --porcelain -z`. Keep only
   canonical paths strictly under `$PROJECT_ROOT/.worktrees/` with no symlink traversal.

## Per-Worktree Classification (Fail-Closed)

Inspect every candidate worktree `$WT` (with `WT_GIT="$(git -C "$WT" rev-parse --git-dir)"`):
- tracked/untracked dirt AND gitignored files via `git -C "$WT" status --porcelain --ignored=matching` (non-force
  `git worktree remove` silently deletes gitignored files such as `.env` or local reports; capture `BOUND_IGNORED_HASH`
  with `git -C "$WT" status --porcelain --ignored=matching | awk '/^!! /' | git hash-object --stdin`);
- locks and active operations: `$WT_GIT/locked`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`, `rebase-merge`,
  `rebase-apply`, `sequencer`, `BISECT_LOG`, or `prunable`/unreadable status.

Default disposition is **Keep**.

**Always Keep (hard-blocked — never eligible for sweep):**
- Any tracked, staged, or untracked dirt; any lock, active operation, `locked`, `prunable`, or unreadable path.
- Disposable probes (path `.worktrees/<feature>/probe-*` or ref `refs/heads/probe/*` — must use `probe-cleanup.md`),
  `integrate/*` target-merge, or `hotfix/*` checkouts.
- Any worktree for a feature whose `.tasks/<feature>/tasks.json` (checked in `.worktrees/<feature>/artifacts/.tasks/`,
  `$PROJECT_ROOT/.tasks/`, or `git show artifacts/<feature>:.tasks/<feature>/tasks.json` when present) has any status
  other than `completed` (`planned`, `reviewed`, `in_progress`, `blocked`, `on_hold`, or unreadable/unparseable).
- Any local branch with zero unique commits (its `HEAD` lies on `git rev-list --first-parent "$REMOTE/<base>"` with no
  verified `MERGED` PR matching `headRefOid`—prevents deleting newly created active branches at current or old base).

**Safe to Remove (eligible candidate — requires clean tracked/untracked state and exact proof):**
1. **Leftover detached `.worktrees/pr-review/<N>`:** detached `HEAD`, clean, no locks/ops, and `HEAD` either equals
   `gh pr view "$N" --repo "$HOST/$OWNER/$REPO" --json headRefOid` or is reachable from a remote-tracking ref
   (`git branch -r --contains "$HEAD"` non-empty)—never orphans unreferenced local commits.
2. **Merged feature or package worktree (`feature/<slug>`, `wp/<slug>/<WP-ID>`, or other local branch):** clean and
   proven delivered by **either**:
   - *Non-first-parent git ancestry proof:* `git merge-base --is-ancestor "$TIP" "$REMOTE/<base>"` succeeds **and**
     `$TIP` is **not** on `git rev-list --first-parent "$REMOTE/<base>"`; or
   - *Verified merged-PR proof:* fresh
     `gh pr list --repo "$HOST/$OWNER/$REPO" --head "$BRANCH" --base "$BASE" --state merged` requesting
     `number,baseRefName,headRefOid,mergeCommit,isCrossRepository,headRepositoryOwner` proves same-repo
     `isCrossRepository == false`, `headRepositoryOwner.login == "$OWNER"`, `baseRefName == "$BASE"`,
     `headRefOid == "$TIP"`, and non-empty `mergeCommit.oid` is an ancestor of `$REMOTE/$BASE`.
   *(For `wp/<slug>/<WP-ID>`, also eligible once its owning `feature/<slug>` is proven merged above and `$TIP` is an
   ancestor of that merged `feature/<slug>` tip.)*
3. **Synced `artifacts/<feature>` sidecar:** orphan ref `refs/heads/artifacts/<feature>`, clean, matching feature has
   no active unmerged worktree and no non-`completed` registry, and local
   `git rev-parse refs/heads/artifacts/<feature>` equals `git rev-parse "$REMOTE/artifacts/<feature>"` (unpushed
   sidecars stay **Keep**).

## Single Approval Gate

Present one table covering every `.worktrees/` checkout before any removal:

```md
| Path | Ref / HEAD | Proof or Keep Reason | Ignored Files | Disposition |
|---|---|---|---|---|
```

Require one explicit user approval naming the exact rows to remove (default selects `Safe to Remove` rows; user may
deselect any row; `Keep` rows are never removed). Highlight any row with `Ignored Files > 0` so the user knows
gitignored files will be removed with that worktree.

## Recapture-Before-Act Execution

Order removals per feature: `wp-*` before `merge`, and `merge` before `artifacts`. For each approved row:

```bash
set -euo pipefail
test -d "$WT"; test ! -L "$WT"
WT_GIT="$(git -C "$WT" rev-parse --git-dir)"
for guard in locked MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply sequencer BISECT_LOG; do
  test ! -e "$WT_GIT/$guard"
done
test -z "$(git -C "$WT" status --porcelain)"
CUR_IGNORED_HASH="$(git -C "$WT" status --porcelain --ignored=matching | awk '/^!! /' | git hash-object --stdin)"
test "$CUR_IGNORED_HASH" = "$BOUND_IGNORED_HASH"
test "$(git -C "$WT" rev-parse HEAD)" = "$BOUND_TIP"
if [ -n "${BOUND_REF:-}" ]; then
  test "$(git -C "$WT" symbolic-ref -q HEAD)" = "$BOUND_REF"
  test "$(git -C "$PROJECT_ROOT" rev-parse "$BOUND_REF")" = "$BOUND_TIP"
else
  if git -C "$WT" symbolic-ref -q HEAD >/dev/null; then exit 1; fi
fi
git -C "$PROJECT_ROOT" -c core.hooksPath=/dev/null -c submodule.recurse=false worktree remove "$WT"
if [ -n "${BOUND_REF:-}" ]; then
  git -C "$PROJECT_ROOT" update-ref --no-deref -d "$BOUND_REF" "$BOUND_TIP"
fi
```

Recapture each row immediately before acting. If any check fails (drift, new ignored file, lock, or removal error),
**skip and report that row** without forcing and continue safely with remaining independent rows. Never delete remote
refs here.

## Output

Report: exact removed worktrees and deleted local refs, skipped/drifted rows with reasons, and all `Keep` rows with
their exact blockers.
