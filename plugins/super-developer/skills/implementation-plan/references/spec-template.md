# SPEC.md Template and Purity Rules

`SPEC.md` is a concise requirements and manifest file. It is not package assignment, result evidence,
architecture debate, implementation transcript, or a replacement for authoritative Slices.

## Template

```markdown
# <Feature Name — Human Readable> Specification

## Overview
1-2 sentences describing the user goal and intended outcome.

## Conceptualize Inputs
Path-only planning handoff link; paths are artifact-root-relative.
- Index: `.planning/<concept-slug>/index.md`
- Use `None.` when no Conceptualize workspace applies.

## Authoritative Slices
Full safe Slice inventory for this plan. Details stay in Slice files.
- `.planning/<concept-slug>/slices/<slice-name>.md`
- Use `None; Index-only/no-Slice plan.` when no Slice is independently useful.

## Trust Context
The feature's operating boundary, stated as fact and approved at the plan gate.
- Actors: <who invokes this, and are they trusted?>
- Trust boundary: <what crosses it, and what sits inside it>
- Data sensitivity: <secrets, PII, or regulated data present, or `None.`>
- Deployment surface: <local-only, internal service, public network, or regulated>
- Lifespan: <throwaway, prototype, or maintained>
- Out-of-boundary dimensions: <user-approved assurance/design dimensions excluded, each with a reason, or an
  explicitly chosen `None.`>

## Requirements
User-facing functional requirements and safe Slice-derived feature requirements. Use stable IDs for traceability.
Simple rules use one EARS-style bullet; multi-condition, stateful, or lifecycle rules owned by SPEC may add an
owned H3 block (`### Rule Table: REQ-N — <Name>`) with a ≤5-col decision/transition table (rows cited as
`REQ-N.R<n>`, never renumbered or reused) plus 1-line `REQ-N.INV-<n>` / `Forbidden:` lines. For Slice-owned
rules, cite the Slice H3 ID without restating.
- REQ-1: When <trigger>, <system> shall <observable outcome>.

## Acceptance
Local/hermetic feature-level checks (fast, plus integrated hermetic regression checks when modifying shared/prior
behavior beyond a single WP, and batched broad/full-suite local checks run once when applicable) proving the
integrated feature works without unintended regression before unified pipeline `review-code` `CLEAN` (recorded in
`.tasks/<feature>/reports/feature-verification.md`).
Select distinct integrated outcomes—batching local broad/full-suite checks once here per `work-packages.md` rather
than placing them in any WP—without mechanically copying package items or individual test cases. Reuse a package
check when it proves the integrated outcome; supporting cases stay in referenced tests/scenarios. Retain every
required feature-level behavior and risk.
**Executable-by-default:** each item is a runnable local check (command, test id, or observable output). An item
that genuinely cannot be automated is allowed only as an explicit human-approved manual-verification exception,
marked `manual (approved)`, and is surfaced for approval at plan review.
- AC-1: <what success looks like> — check: `<command or existing test id>` — expected: <observable pass condition>
- AC-2: <outcome that cannot be automated> — check: manual (approved) — verify: <exact manual step and expected result>

## Live Verification
Optional isolated test/lab verification criteria (never production), used when cross-WP seams or live-app lab runs
are needed beyond hermetic checks; omit or write `n/a` when local/hermetic verification suffices. Executed post-`CLEAN`
if opted in during `implement` and recorded in `.tasks/<feature>/reports/feature-verification.md`.
Keep criteria environment-agnostic: reference logical profile keys per `docs/testing/workflow.md` (never hardcoded
URLs, hosts, ports, or credentials). Include both net-new feature lab checks and affected existing regression test
suites/tags whenever modifying or interacting with prior implementations.
- LV-1: <integrated live/lab behavior> — profile: `<logical-profile-key>` — check: `<env-agnostic test suite/cmd>` — expected: <observable pass condition>
- REG-1: <affected existing area> — profile: `<logical-profile-key>` — suite/tag: `<existing regression suite or tag>` — expected: <no regressions>

## Constraints
Non-negotiable user-stated constraints, approved scope limits, compatibility/security/performance policy, intentional
changes to existing behavior when modifying prior implementations (all other existing behavior is preserved by
default), or Slice-derived constraints that apply feature-wide.

## Work Packages
Manifest only. Package scope, Slice H3 assignments, verification expectations, dependencies, and report paths live in package Markdown.
- `packages/WP1.md` — <short title>

## Code References
Verified existing files/modules to inspect. Reference paths are code-root-relative only; no code excerpts or change instructions. Use `None identified.` when no safe references are known.
- `path/to/file` — why it is relevant.

## Out of Scope
User-approved exclusions, deferred items, or boundaries. Include approval provenance when an otherwise material Slice commitment is deferred, narrowed, rejected, or excluded.
```

## Source Rules

- Include normative product content only when stated, explicitly approved, or safely projected from authoritative Slice product/design commitments.
- Keep one owner per behavioral rule: cite Slice H3 IDs rather than paraphrasing them, never renumber or reuse owned
  table row IDs (`<OWNER-ID>.R<n>`), and reference existing OpenAPI/JSON Schema files by path (for a new schema not
  yet created, name its planned path and key contract fields instead of inlining a full fenced schema block).
- Do not invent product behavior, architecture, performance targets, security rules, compatibility constraints, or success criteria to make the spec feel complete.
- Every `## Acceptance` item is a local/hermetic executable check (fast, plus integrated hermetic regression checks
  when modifying shared/prior behavior beyond a single WP, and batched broad/full-suite local checks run once when
  applicable) unless it carries an explicit human-approved `manual (approved)` exception; never leave a feature-level
  outcome unverifiable and silent.
- `## Live Verification` is optional (omit or write `n/a` when local/hermetic checks suffice). When applicable, reference logical profile keys per `docs/testing/workflow.md` (never hardcoded URLs, hosts, ports, or credentials) and include affected existing regression suites/tags whenever touching prior implementations.
- `## Trust Context` is required and follows `${SUPER_DEVELOPER_PLUGIN_ROOT}/references/intake/routing-and-trust.md` for
  exclusion effect, the Assurance floor, capture (ask once, never infer), the strictest default, and
  lowering/raising.
- Ask before writing if a requirement, constraint, success condition, Slice deferral, or exclusion is needed but ambiguous.
- Preserve all user-stated and safely projected requirements while keeping the file concise.
- Redact secrets, credentials, tokens, PII, and proprietary sensitive values.

## Manifest Rules

- `Conceptualize Inputs` is path-only and non-normative.
- `Authoritative Slices` lists the same full safe Slice inventory as `tasks.json.authoritative_slices`; for Index-only/no-Slice plans both surfaces explicitly say there are no Slice files.
- `Work Packages` lists package Markdown paths and short titles only.
- Code References are non-normative path references from lightweight repo inspection.

## Fail Closed When

- Raw Slice text, source excerpts, transcripts, debate, implementation sequencing, result rows, review findings, line numbers, code snippets, or diffs are copied into `SPEC.md`.
- Feature-level requirements omit user-stated or safely projected commitments.
- `## Acceptance` is missing, empty, conflates post-`CLEAN` live/lab runs into local checks, or contains an item that is neither an executable check nor a human-approved `manual (approved)` exception.
- `## Live Verification` (when applicable) hardcodes URLs, hosts, ports, or credentials, or omits affected existing regression suites/tags when modifying or interacting with prior implementations.
- `## Trust Context` is missing or lacks Lifespan or a user-chosen Out-of-boundary list; or it excludes an Assurance
  floor item or a dimension a requirement, constraint, or Slice commitment relies on.
- An approved deferral/exclusion lacks provenance and scope.
- The Slice manifest and registry Slice inventory disagree.
