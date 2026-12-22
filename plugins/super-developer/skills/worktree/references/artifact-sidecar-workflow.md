# Artifact Sidecar Workflow

Use for planned-feature artifact sidecar setup, local resume, remote handoff attach, pinned-SHA inspection, and
sidecar checkpoints. The caller supplies `$PROJECT_ROOT`, `<feature>`, and artifact-root/code-root semantics.

## Setup (First Durable Write)

Create the orphan sidecar immediately before the first actual durable artifact write because `git worktree add` refuses
a non-empty path. Invocation, discussion, or slug resolution is not a trigger. `--orphan` requires git >= 2.42; stop
rather than improvise on older git.

```bash
set -euo pipefail
FEATURE="<feature>"
git check-ref-format "refs/heads/artifacts/$FEATURE"
cd "$PROJECT_ROOT"
mkdir -p ".worktrees/$FEATURE"
git worktree add --orphan -b "artifacts/$FEATURE" ".worktrees/$FEATURE/artifacts"
```

Create `.planning/<concept-slug>/` and `.tasks/<feature>/` inside `.worktrees/<feature>/artifacts`; do not expect
source files, dependencies, or source validation there.

## Resume Local Sidecar

When `artifacts/<feature>` already exists locally and `.worktrees/<feature>/artifacts` is absent (no remote fetch
needed):

```bash
set -euo pipefail
FEATURE="<feature>"
cd "$PROJECT_ROOT"
mkdir -p ".worktrees/$FEATURE"
git worktree add ".worktrees/$FEATURE/artifacts" "artifacts/$FEATURE"
```

## Remote Sidecar Fetch & Attach (Handoff Takeover)

Fetch `origin artifacts/<feature>` fail-closed without mutating existing local worktrees or branches. When `PINNED_SHA`
is set (from a handoff issue), verify commit existence and ancestry; if remote moved ahead, stop and show the delta
until the user explicitly approves `ALLOW_REMOTE_SHA` equal to the confirmed `REMOTE_SHA`:

```bash
set -euo pipefail
FEATURE="<feature>"
REF="artifacts/$FEATURE"
WT="$PROJECT_ROOT/.worktrees/$FEATURE/artifacts"
git check-ref-format "refs/heads/$REF"
cd "$PROJECT_ROOT"
git fetch origin "+refs/heads/$REF:refs/remotes/origin/$REF"
REMOTE_SHA="$(git rev-parse --verify "refs/remotes/origin/$REF^{commit}")"
if test -n "${PINNED_SHA:-}"; then
  if ! git cat-file -e "${PINNED_SHA}^{commit}" 2>/dev/null; then
    echo "STOP: pinned-sha-missing" >&2
    exit 1
  fi
  if ! git merge-base --is-ancestor "$PINNED_SHA" "$REMOTE_SHA"; then
    echo "STOP: pinned-sha-not-ancestor-or-rewritten" >&2
    exit 1
  fi
  if test "$REMOTE_SHA" != "$PINNED_SHA"; then
    if test "${ALLOW_REMOTE_SHA:-}" != "$REMOTE_SHA"; then
      git log --oneline "$PINNED_SHA..$REMOTE_SHA"
      echo "STOP: remote-moved-ahead" >&2
      exit 1
    fi
  fi
fi
TARGET_SHA="$REMOTE_SHA"
if test -e "$WT" || test -L "$WT"; then
  CURRENT_REF="$(git -C "$WT" symbolic-ref --short HEAD 2>/dev/null || true)"
  if test ! -e "$WT/.git" || test "$CURRENT_REF" != "$REF"; then
    echo "STOP: local-worktree-detached-or-wrong-branch" >&2
    exit 1
  fi
  if test -n "$(git -C "$WT" status --porcelain)"; then
    echo "STOP: local-worktree-dirty" >&2
    exit 1
  fi
  if test "$(git -C "$WT" rev-parse HEAD)" != "$TARGET_SHA"; then
    echo "STOP: local-worktree-diverged-or-behind" >&2
    exit 1
  fi
elif git show-ref --verify --quiet "refs/heads/$REF"; then
  if test "$(git rev-parse "refs/heads/$REF")" != "$TARGET_SHA"; then
    echo "STOP: local-branch-diverged-or-behind" >&2
    exit 1
  fi
  mkdir -p "$PROJECT_ROOT/.worktrees/$FEATURE"
  git worktree add "$WT" "$REF"
else
  mkdir -p "$PROJECT_ROOT/.worktrees/$FEATURE"
  git worktree add -b "$REF" "$WT" "$TARGET_SHA"
fi
```

### Read-Only Pinned-SHA Inspection

When remote moved ahead and the user chooses to inspect `PINNED_SHA` before approving remote tip attachment, check out
a read-only detached worktree and remove it once inspection completes:

```bash
set -euo pipefail
FEATURE="<feature>"
cd "$PROJECT_ROOT"
mkdir -p ".worktrees/$FEATURE"
git worktree add --detach "$PROJECT_ROOT/.worktrees/$FEATURE/artifacts-inspect" "$PINNED_SHA"
```

Remove after inspection:

```bash
set -euo pipefail
FEATURE="<feature>"
cd "$PROJECT_ROOT"
git worktree remove "$PROJECT_ROOT/.worktrees/$FEATURE/artifacts-inspect"
```

## Sidecar Checkpoints

A sidecar is checkpoint-eligible only at accepted lifecycle gates (Conceptualize durable write, accepted review-plan,
package delivery, and final `review-code`). Run only when that exact sidecar push is authorized, from the artifact
worktree only:

```bash
set -euo pipefail
FEATURE="<feature>"
REF="artifacts/$FEATURE"
cd "$PROJECT_ROOT/.worktrees/$FEATURE/artifacts"
test "$(git symbolic-ref --short HEAD)" = "$REF"
git status --short
git add -A
if ! git diff --cached --quiet; then
  git commit -m "artifacts: $FEATURE <gate>"
fi
ARTIFACT_SHA="$(git rev-parse HEAD)"
git push -u origin "refs/heads/$REF"
REMOTE_PUSHED="$(git ls-remote --exit-code origin "refs/heads/$REF" | awk '{print $1}')"
test "$REMOTE_PUSHED" = "$ARTIFACT_SHA"
printf 'ARTIFACT_SHA=%s\n' "$ARTIFACT_SHA"
```

This push targets only `origin artifacts/<feature>` and must never push `main`, `feature/<feature>`, or package refs.

## Stop if

- `git` is older than 2.42 when creating an orphan sidecar, or `git check-ref-format` rejects `artifacts/<feature>`.
- Sidecar setup or attach would reuse a non-orphan/deliverable branch or require source files in the artifact worktree.
- `origin` is unreachable or `refs/heads/artifacts/<feature>` is missing on remote fetch.
- `PINNED_SHA` is missing, non-ancestor, or rewritten, or remote moved ahead without explicit `ALLOW_REMOTE_SHA`.
- Local `.worktrees/<feature>/artifacts` is detached, on the wrong branch, dirty, or diverged/behind, or local
  `artifacts/<feature>` is diverged/behind (never overwrite, discard, or force-reset).
- A checkpoint would push anything except `origin artifacts/<feature>`, or post-push remote SHA verification fails.
