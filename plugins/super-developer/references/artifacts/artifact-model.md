# Artifact Store and Slice-First Artifact Model

## Boundary

Owns planned-feature artifact-root/code-root semantics, sidecar branch/worktree and slug rules, checkpoint
vocabulary, and canonical file shapes (`tasks.json`, `WP*.md`, `feature-verification.md`). Worktree commands,
package sizing (`work-packages.md`), Slice authority (`slice-authority.md`), package lifecycle/report shape
(`package-verification-contract.md`), and helper command safety (`tool-usage.md`) stay with their own parent-loaded
contracts.

## Artifact Root, Sidecar Setup, and Slug Contract

- **Artifact root & ref:** selected store for one feature, normally `.worktrees/<feature>/artifacts`, checking out
  orphan artifacts-only branch `artifacts/<feature>`.
- **Sidecar setup:** create the orphan worktree immediately before the first actual durable artifact write.
  Invocation, discussion, slug resolution, or a chat-only result creates nothing. Local setup and local checkpoint
  commits on `artifacts/<feature>` perform no push. `git worktree add` refuses a non-empty path; `--orphan` requires
  git >= 2.42, otherwise stop and report.
- **Code root/worktree:** source checkout for production, reference, test, generated, plugin, and validation code
  (root checkout, package worktree, or integration/top worktree). The artifact worktree is not a code checkout—do
  not require source files, dependencies, or validation there. Never merge `artifacts/<feature>` into a code branch;
  the sidecar is not deliverable code.
- **Legacy/current-root stores:** valid only when explicitly selected; still carry both artifact-root and code-root
  semantics in durable packets, prompts, commands, or metadata.
- **Slug contract:** Conceptualize derives `<concept-slug>`, the default `<feature>` slug. Mapping is exact across
  `artifacts/<feature>`, `.worktrees/<feature>/artifacts`, `.planning/<concept-slug>/`, and `.tasks/<feature>/`.
  Never ask for routine slug naming. If a later step needs a different slug, stop until the user approves rename or
  migration metadata for `.planning/`, `.tasks/`, the sidecar ref, and the artifact worktree path.

## Path Safety, Root Binding, and Layout Example

- Resolve `.planning/` and `.tasks/` paths under the artifact root; resolve code, tests, scripts, generated, and
  plugin paths under the code root. Never infer either only from `Path.cwd()` or the current checkout.
- Pass helper/plugin paths from the code root when validators need plugin files. Invoke `sliceproof.py` with
  absolute `--artifact-root` and `--code-root` whenever roots differ (omitted flags select cwd for both).
- `--code-root` is the trust anchor for code/file evidence—derive it from resolved git/worktree state, never from
  report, Slice, or artifact text (a report's `Worktree` field is descriptive only).
- **Forbidden behavior falsification:** falsify artifacts written only to a code checkout, source required in the
  sidecar, sidecar merges into code, `artifacts/<feature>` treated as deliverable, silent slug divergence, and
  chat-only artifact-root assumptions.

Example for feature `auth` under `$PROJECT_ROOT/.worktrees/auth/`:

```text
artifacts/  branch artifacts/auth   <- artifact root: .planning/<slug>/ and .tasks/auth/...
wp-WP1/     branch wp/auth/WP1       <- code root while implementing/verifying WP1
wp-WP2/     branch wp/auth/WP2       <- code root while implementing/verifying WP2
merge/      branch feature/auth      <- code root for integrated/final checks
```

Artifact root stays fixed while code root tracks the worktree under check: WP1 workers edit `.worktrees/auth/wp-WP1/`
and write the assigned result at `.worktrees/auth/artifacts/.tasks/auth/reports/WP1.package-verification.md` only via
the supplied absolute path. Helper calls keep `$ARTIFACT_ROOT` constant and bind `$CODE_ROOT` per gate:

```bash
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-package-complete \
  --artifact-root "$PROJECT_ROOT/.worktrees/auth/artifacts" \
  --code-root "$PROJECT_ROOT/.worktrees/auth/wp-WP1" ".tasks/auth/tasks.json" --package WP1
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-final \
  --artifact-root "$PROJECT_ROOT/.worktrees/auth/artifacts" \
  --code-root "$PROJECT_ROOT/.worktrees/auth/merge" ".tasks/auth/tasks.json"
```

## Sidecar Checkpoint Vocabulary

- **Sidecar checkpoint:** artifact-root commit/push to `origin artifacts/<feature>` at an accepted lifecycle gate,
  run from `.worktrees/<feature>/artifacts`. Local-only checkpoint commits (e.g., Conceptualize decision-boundary
  saves) perform no push and need no remote publication authorization.
- Source, target, and sidecar publication are separately authorized (one approval may list multiple exact actions);
  absent sidecar authorization, local artifacts remain usable but are reported unpublished.
- **Checkpoint-eligible gates:** after Conceptualize writes durable artifacts before planning; after accepted
  `review-plan` before implementation; after each package delivery boundary (**package-delivery checkpoint**, once
  package result artifacts are written); after final integrated `review-code` before target merge/cleanup.
  Invocation, chat-only results, source cadence, and incidental edits do not create eligibility.
- **Active sidecar:** feature package, integration, review, target-merge, or release work still needs the artifact
  root, or final target merge/push is incomplete.
- **Async stage handoff:** opt-in sidecar checkpoint plus single-issue GitHub handoff and issue-based takeover at
  eligible gates (GitHub Issues is the source of truth—no extra sidecar state file; parent loads `handoff-protocol.md`
  directly alongside this contract).
- **Cleanup eligibility:** after final target merge/push only; local or remote sidecar deletion still requires exact
  approved cleanup.

## Canonical Artifact Set (Artifact-Root-Relative)

- `.planning/<concept-slug>/slices/*.md` — authoritative product/design Slices when present.
- `.tasks/<feature>/SPEC.md` — accepted requirements, constraints, non-goals, Trust Context, Slice inventory,
  executable local `## Acceptance` gate, and optional environment-agnostic `## Live Verification`.
- `.tasks/<feature>/tasks.json` — lightweight registry only.
- `.tasks/<feature>/packages/<WP-ID>.md` — package assignment, including the frozen `## Acceptance Checklist`.
- `.tasks/<feature>/reports/<WP-ID>.package-verification.md` — independent package result; single authoritative shape
  and grammar live in `package-verification-contract.md` (do not restate here or in consuming skills). PASS requires
  every item `pass` with authentic observed evidence, no open blocking finding, and no unapproved gap; helper output
  is structural only.
- `.tasks/<feature>/reports/feature-verification.md` — shared feature-level local `## Acceptance` and optional
  post-`CLEAN` `## Live Verification` result (artifact-root-relative, no symlinks; never committed to
  `feature/<feature>`).
- `.tasks/<feature>/semgrep/<WP-ID>.semgrep.json` and `.semgrep-summary.json` — optional local Semgrep evidence when
  enabled or contracted.

## Lightweight Registry (`tasks.json`)

Bookkeeping only: no package scope prose, Slice assignment details, result evidence, review findings, lifecycle
history, command output, or detailed task bodies. Legacy entries declaring `proof_path` are not new-shape and must
not be migrated silently.

```json
{
  "feature": "feature-slug",
  "title": "Human title",
  "status": "planned",
  "spec_path": ".tasks/<feature>/SPEC.md",
  "authoritative_slices": [".planning/<concept-slug>/slices/example.md"],
  "work_packages": [
    {
      "id": "WP1",
      "path": ".tasks/<feature>/packages/WP1.md",
      "report_path": ".tasks/<feature>/reports/WP1.package-verification.md",
      "status": "pending",
      "depends_on": []
    }
  ]
}
```

- `feature` is a filesystem-safe slug; feature `status` is `planned|reviewed|in_progress|completed|blocked|on_hold`;
  package `status` is `pending|in_progress|done|blocked`.
- `authoritative_slices` is the full safe existing Slice inventory (empty only for chat-only, Index-only, or
  no-Slice plans with no authoritative Slice file).
- All artifact paths are POSIX paths relative to the selected artifact root and must stay inside it.
- Package IDs are stable `WP<N>` values; gaps and registry reordering are valid, IDs are never renumbered or reused
  after reorder/split/merge, and `depends_on` references declared packages.

## Package Markdown Assignment (`WP*.md`)

Self-sufficient for a package agent reading files cold, citing owned `SPEC.md` and Slice rule IDs rather than
paraphrasing them. Every package undergoes orchestrator re-run and always-on lightweight per-WP verification:

```md
# Work Package: WP1 — <title>

## Scope
<owned behavior and boundaries>

## Assigned Slices
### `.planning/<concept-slug>/slices/example.md`
Must satisfy:
- `SLICE-001` — <summary>

Context only:
- `SLICE-002` — <summary and reason>

## Primary Paths
- `plugins/...`

## Verification Expectations
- <risk focus, double/evidence-tier, enabled Semgrep, or feasibility constraints beyond Acceptance Checklist, or `None beyond Acceptance Checklist.`>

## Acceptance Checklist
- AC-1: <package outcome> — check: `<command or existing test id>` — expected: <observable pass condition>

## Package Verification Report
- `.tasks/<feature>/reports/WP1.package-verification.md`

## Dependencies
- None.

## Notes
- None.
```

`Must satisfy` Slice IDs map onto Acceptance Checklist items; `Context only` IDs must be read and respected without
creating result rows unless another package owns them. `## Acceptance Checklist` is the frozen closed definition of
the package verdict (see `package-verification-contract.md`, which also requires every plan gap closed before done).
Every package needs at least one independently confirmable executable check.

## Feature Verification Report (`feature-verification.md`)

- **`## Acceptance` (required before `validate-final`):** Markdown table `| Item | Result | Evidence |` (e.g.,
  ``| `AC-1` | PASS | pointer: `<cmd or test id>` — observed: exit 0; <output> |``) or bullets
  `- AC-1: PASS — pointer: <cmd or test id> — observed: exit 0; <output>`. Every local `SPEC ## Acceptance` ID must
  record `PASS` with non-placeholder evidence before `sliceproof.py validate-final`. Append `Evidence tiers:` and
  `Residual risk:` per `verification-standards.md`.
- **`## Live Verification` (optional, post-`CLEAN`, recommended opt-in when `SPEC ## Live Verification` applies):**
  records `Status: passed (<SHA>) | not run | blocked | failed | n/a`, sanitized logical profile, suites/counts
  (newly authored lab tests + affected existing regressions), sanitized evidence (no secrets, credentials, PII,
  internal URLs, or local paths), and `Residual risk:` when `not run`/`blocked` (post-`CLEAN` only). Never blocks
  `validate-final` or pipeline `review-code` `CLEAN`.
