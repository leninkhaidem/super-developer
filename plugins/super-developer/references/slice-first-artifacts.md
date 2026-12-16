# Slice-First Planned-Feature Artifacts

## Boundary

This reference owns artifact roles and file shapes. Use `artifact-store.md` for artifact root/code root,
sidecar branch/worktree, slug mapping, and sidecar checkpoint vocabulary. Slice authority lives in
`conceptualize-slice-authority.md`; package sizing lives in `work-packages.md`; completion and repair
live in `package-lifecycle.md`; command shapes live in `tool-usage.md`. The lightweight package verification
report shape is shared in `plugins/super-developer/references/package-verification-report.md` and should be
passed directly to package verifiers.

## Artifact Set

Planned-feature state is file-based and Slice-first. Paths below are artifact-root-relative unless a
current-root artifact store is explicitly selected; code, plugin, and test paths resolve under the code root.

- `.planning/<concept-slug>/slices/*.md` — authoritative product/design Slices when present.
- `.tasks/<feature>/SPEC.md` — accepted requirements, constraints, non-goals, Trust Context, Slice inventory, executable local `## Acceptance` gate, and optional environment-agnostic `## Live Verification`.
- `.tasks/<feature>/tasks.json` — lightweight registry only.
- `.tasks/<feature>/packages/<WP-ID>.md` — package assignment, including the frozen `## Acceptance Checklist`.
- `.tasks/<feature>/reports/<WP-ID>.package-verification.md` — independent package result; shape owned by `package-verification-report.md`.
- `.tasks/<feature>/reports/feature-verification.md` — shared feature-level local `## Acceptance` and optional post-`CLEAN` `## Live Verification` result (artifact-root-relative, no symlinks).
- `.tasks/<feature>/semgrep/<WP-ID>.semgrep.json` and `.semgrep-summary.json` — optional local Semgrep evidence when enabled or contracted.

## Lightweight Registry

`tasks.json` is bookkeeping only. It contains no package scope prose, Slice assignment details, result evidence,
review findings, lifecycle history, command output, or detailed task bodies.

Legacy registry entries that declare `proof_path` are not new-shape and must not be migrated silently.

Required shape:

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

Rules:

- `feature` is a filesystem-safe slug.
- feature `status` is one of `planned`, `reviewed`, `in_progress`, `completed`, `blocked`, or `on_hold`.
- package `status` is one of `pending`, `in_progress`, `done`, or `blocked`.
- `authoritative_slices` is the full safe existing Slice inventory. It is empty only for chat-only, Index-only, or
  no-Slice plans with no authoritative Slice file.
- all artifact paths are POSIX paths relative to the selected artifact root and must stay inside it;
- package IDs are stable `WP<N>` values; gaps and registry reordering are valid, IDs are never renumbered or
  reused after reorder/split/merge, and dependencies reference declared packages.

## Package Markdown Assignment

Package Markdown owns assignment and must be self-sufficient for a package agent reading files cold, citing owned
`SPEC.md` and Slice rule IDs rather than paraphrasing them.

Assignment template (every package undergoes orchestrator re-run and always-on lightweight per-WP verification):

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
- <command, inspection, or scenario expectation>

## Acceptance Checklist
- AC-1: <package outcome> — check: `<command or existing test id>` — expected: <observable pass condition>

## Package Verification Report
- `.tasks/<feature>/reports/WP1.package-verification.md`

## Dependencies
- None.

## Notes
- None.
```

`Must satisfy` Slice IDs map onto Acceptance Checklist items. `Context only` IDs must be read and respected but do not create result rows unless another package owns them. `## Acceptance Checklist` is the frozen closed definition of the package verdict (see `package-lifecycle.md`, which also requires every plan gap closed before the package is done). Every package needs at least one independently confirmable executable check.

## Package Verification Report

A lightweight result confirming the package was verified against its frozen `## Acceptance Checklist`.
`plugins/super-developer/references/package-verification-report.md` is the single authoritative source for its
section list, verdict values, per-section rules, and first-report skeleton; do not restate that shape here or in
any consuming skill.

PASS requires every checklist item `pass` with authentic observed evidence, no open blocking finding, and no
unapproved gap. Mechanical helper output is structural only; it does not establish semantic completion.

## Feature Verification Report

Path: `.tasks/<feature>/reports/feature-verification.md` (artifact-root-relative, no symlinks; never committed to
`feature/<feature>`).

- **`## Acceptance` (required before `validate-final`):** Markdown table `| Item | Result | Evidence |` (e.g.,
  ``| `AC-1` | PASS | pointer: `<cmd or test id>` — observed: exit 0; <output> |``) or bullets
  `- AC-1: PASS — pointer: <cmd or test id> — observed: exit 0; <output>`. Every local `SPEC ## Acceptance` ID must
  record `PASS` with non-placeholder evidence before `sliceproof.py validate-final`. Append `Evidence tiers:` and
  `Residual risk:` per `${SUPER_DEVELOPER_PLUGIN_ROOT}/references/verification-tiers.md`.
- **`## Live Verification` (optional, post-`CLEAN`, recommended opt-in when `SPEC ## Live Verification` applies):**
  Records `Status: passed (<SHA>) | not run | blocked | failed | n/a`, sanitized logical profile, suites/counts
  (newly authored lab tests + affected existing regressions), sanitized evidence (no secrets, credentials, PII,
  internal URLs, or local paths), and `Residual risk:` when `not run`/`blocked` (post-`CLEAN` only). Never blocks
  `validate-final` or `audit PASS`.
