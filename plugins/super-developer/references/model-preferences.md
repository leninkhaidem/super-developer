# Local Preferences

## Boundary

This reference governs developer-local preference resolution before a skill delegates or spawns
agents. Model resolution never authorizes inline execution; callers must still dispatch the
resolved role/skill as a delegated sub-agent (resumed or cold per the lifecycle rules below) or
Skill-tool invocation.

## Local File

Path: `$PROJECT_ROOT/.superdeveloper/preferences.yml`

Before reading or creating that file, resolve `$PROJECT_ROOT` with this NUL-safe primary-root
procedure (`git-common-dir` + first porcelain `worktree` record). `--show-toplevel`, cwd, and a
linked, package, or target worktree must not anchor the preferences path.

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
printf 'PROJECT_ROOT=%s\n' "$PROJECT_ROOT"
```

Stop on any failure. Create the parent directory and file when missing with the full first-run defaults:

```yaml
models:
  default-model: inherit
  implementation-plan: inherit
  design-preflight: adaptive
  implement: adaptive
  package-verifier: adaptive
  review-plan: adaptive
  review-code: inherit
  audit: adaptive
  skeptic-agent: adaptive

semgrep:
  enabled: false
  privacy-mode: true
  rules-provider: plugin-community-cache
  project-policy-gate: skeptic
```

Keep `.superdeveloper/preferences.yml` gitignored; it is developer-local preference, not
repository state. It is the only supported preferences file. Create only that exact path; do not
create a preferences file under the current or linked worktree.

## Model Keys

Model preferences live under `models:`:

- `default-model` — fallback for every role.
- `implementation-plan` — delegated planning artifact writer.
- `design-preflight` — single cold Design Preflight challenger sub-agent.
- `implement` — package implementation and repair agents.
- `package-verifier` — the independent per-WP verifier.
- `review-plan` — plan-review standard reviewers, including the Security/Failure-Mode reviewer.
- `review-code` — code and specialist reviewers.
- `audit` — the cold read-only auditor.
- `skeptic-agent` — adversarial reviewers across skills.

## Values

- `inherit` — omit model so the sub-agent inherits the orchestrator model.
- `adaptive` — use role-aware selection.
- `<model-name>` — pass the exact model name.

Adaptive defaults:

- `implementation-plan`: inherit unless local policy overrides.
- `design-preflight`: planning/challenge-aware selection; stronger model for high-risk or multi-seam designs.
- `implement`: stronger model for complex/ambiguous packages; standard model for simple, patterned packages.
- `package-verifier`: stronger model, because this role exists only for defects an executable check cannot show.
- `review-plan`: standard model.
- `review-code`: standard model.
- `audit`: stronger model.
- `skeptic-agent`: strongest available model.

## Resolution

1. Establish the canonical primary root, then read or create that exact file
   `$PROJECT_ROOT/.superdeveloper/preferences.yml` with the full defaults above when missing.
2. Resolve role value from `models.<role>` (including `models.design-preflight`) → `models.default-model` → hardcoded `inherit`.
3. Interpret value: `inherit` omits model, `adaptive` applies role behavior, any other value is
   passed directly.

For Semgrep key meanings, local policy files, and cache/network boundaries, load `semgrep.md` only
at the Semgrep action point.

## Subagent Reuse (Resume) vs. Cold Subagent

Apply these lifecycle ground rules across all orchestrator skills (`implement`, `review-code`,
`audit`, `implementation-plan`, `diagnose-and-fix`). Resume is an optimization when supported by
the harness; cold dispatch with a compact delta packet is always a valid lossless fallback.

| ID | Situation | Rule | Examples |
|---|---|---|---|
| `POL-001.R1` | Same role following up on same scope/findings and harness supports resume | **Resume** existing subagent with a **fresh authoritative state binding/packet** (new SHA, fix diff, fresh verification output) | Reviewer running Fix Verification on its own findings; WP agent fixing its own failed check/review feedback; planner addressing `review-plan` comments; delta re-audit after a narrow fix |
| `POL-001.R2` | Same role follow-up, but harness cannot resume or prior context is bloated/polluted | Spawn **cold** subagent with a compact delta packet | Harness without session resume; long or degraded thread |
| `POL-001.R3` | Crossing an author ↔ judge independence boundary | **Always cold** | Implementer → Verifier/Reviewer; Planner → Plan Reviewer; Implementer/Reviewer → Auditor; Reviewer → Skeptic |
| `POL-001.R4` | New unit of work or major scope/architecture shift | **Always cold** | Next WP; post-amendment or large rewrite outside original review scope |

Invariants:
- `POL-001.INV-1`: A resumed subagent **never** relies on stale memory for repo state; the parent
  always supplies fresh bound SHAs, fix diffs, and verification output in the resume prompt.
- `POL-001.INV-2`: An author never reviews, verifies, or audits its own work.
- Never hard-require harness resume without a cold delta-packet fallback.
