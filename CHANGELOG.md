# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog.

## [Unreleased]

## [v2.15.1] - 2026-12-30

### Changed
- Kept per-H3 verification intent inside each owning Conceptualize Slice H3 (in `Expected evidence` for
  interface-bearing H3s, or in the H3 body for pure-intent H3s) and restricted Slice
  `## Acceptance / Verification Expectations` to optional cross-H3 constraints citing IDs only instead of restating
  per-H3 behavior.
- Restricted work-package `## Verification Expectations` to non-checklist risk focus, test-double/evidence-tier
  boundaries, enabled Semgrep expectations, or feasibility constraints (allowing `- None beyond Acceptance Checklist.`)
  so package plans stop duplicating scenarios between `## Verification Expectations` and `## Acceptance Checklist`, and
  updated package integration gates to run only non-AC expectation commands.
- Clarified Acceptance Checklist authoring and review rules to cite qualified rule row/invariant IDs when an owner
  defines them (remaining optional for simple plans without rule tables) rather than restating rule branches in prose.

### Fixed
- Required at least one Acceptance Checklist item to drive changed or newly added production wiring through its named
  real production entry point (closing the gap where helper-only tests missed caller-wiring regressions while preserving
  the `D3.3` allowance for not-yet-built cross-WP consumers and keeping test-harness choreography out of plan prose).
- Added cross-H3 `## Acceptance / Verification Expectations` to Slice post-update contradiction sweeps and plan-review
  drift checks so stale Slice acceptance prose contradicting an updated H3 is caught before review rounds repeat.
- Aligned the Security/Failure-Mode plan-review rubric to require failure-mode coverage in Acceptance items rather than
  duplicating scenarios back into `## Verification Expectations`.

## [v2.15.0] - 2026-12-22

### Added
- Added mechanical validation in `sliceproof.py` (`validate-package-complete` and `validate-final`) requiring a
  non-placeholder `## Reviewed state` section containing a real commit SHA (7–40 or 64 hex characters, including
  `/commit/<sha>` URLs while rejecting skeleton placeholders and 8-digit calendar dates).

### Changed
- Unified final delivery-completeness and `feature-verification.md` evidence-authenticity checks into pipeline-mode
  `review-code` as Step 1 (`## Completeness & Evidence`) ahead of Step 2 seams and cross-cutting review (running Step 1
  once independently when large diffs are batched, and re-checking touched completeness obligations during Fix
  Verification). Standalone plan-delivery verification requests now route to `review-code` pipeline mode.
- Simplified `implement` Execution Approval into an applicable-only summary that auto-selects `local-only` when no
  `origin` remote is configured, hides inapplicable lab/sidecar/target/hotfix menus behind an explicit `Not authorized`
  catch-all, and splits the 9-section machine contract into 4 upfront Core Runtime fields plus on-demand envelopes
  loaded only when triggered and persisted across resume (keeping Plan, Execution, and Publication gates separate).
- Consolidated and reorganized shared references from 19 flat files into 13 cohesive files across 4 role folders
  (`references/intake/`, `references/artifacts/`, `references/quality/`, and `references/runtime/`), merged
  `validation-checklist.md` into `planner-agent-contract.md`, and structured orchestrator dispatches into explicit Core
  vs. Conditional Trigger-Only reference tiers for progressive disclosure.

### Removed
- Removed the standalone `audit` skill (`skills/audit/`) and dual `CLEAN + PASS` sibling-gate choreography across
  skills, references, and docs (plugin skill count updated from 17 to 16; `models.audit` removed from local preference
  defaults).

## [v2.14.1] - 2026-12-21

### Changed
- Refined `implementation-plan` Design Preflight into a focused, high-level codebase challenge using a single cold,
  read-only Design Challenger instead of multiple challenger lenses, leaving low-level work-package splits and
  acceptance wording to the planner and `review-plan`.
- Added an explicit initial-mode pre-drafting evaluation in `implementation-plan`: automatically runs preflight for
  unresolved consequential high-level tradeoffs, reuses current read-only adversarial codebase analysis (such as
  `perspectives` or a prior preflight) with no open decisions, offers a plain-language opt-in challenge for
  multi-system, multi-seam, or Slice-backed work (combinable with Trust Context prompts), and skips quietly for narrow
  settled work and continuation runs.
- Simplified the Design Preflight packet and output into one flat challenger packet with inline `BLOCKED:`, `CLEAN:`,
  and four plain-English sections (*Recommended Direction*, *Must Resolve Before Drafting*, *Overbuilt / Simpler
  Cuts*, and *Material Risks*), calibrated against captured Trust Context and Out-of-boundary exclusions, while
  keeping the preflight runbook orchestrator-only so the planner receives only distilled outcomes and residual risks.

## [v2.14.0] - 2026-12-18

### Added
- Added a local-only bulk stale-worktree sweep workflow to `worktree` (`references/stale-sweep.md`): scans
  `.worktrees/` NUL-safely after refreshing the remote, classifies every worktree as `Safe to Remove` or `Keep` behind
  one approval table, and protects freshly created zero-commit branches (first-parent mainline guard), non-completed
  feature registries, detached PR-review checkouts with unreferenced local commits, unpushed `artifacts/<feature>`
  sidecars, probes/hotfix/target-merge checkouts, active Git operations/locks, and gitignored files (re-hashed on
  recapture immediately before each row removal).
- Added git-semantics tests (`StaleWorktreeSweepSemanticsTests`) covering zero-commit first-parent safety, detached
  unreferenced-commit retention, portable orphan sidecar remote-tip equality, and the full recapture-and-remove guard
  block (ignored-file drift, active `rebase-merge` lock, ref drift, detached-row branch guard, and exact-match removal).

### Changed
- Updated `implement` and `worktree` package-cleanup eligibility so that once all packages are integrated, `CLEAN +
  PASS` and post-`CLEAN` live verification (done or skipped) complete, and the PR is opened/updated with verified remote
  `feature/<feature>` matching integration `HEAD` and PR `headRefOid`, `implement` offers a separate exact-row
  confirmation to remove integrated `wp/<feature>/<WP-ID>` worktrees and branches (retaining `merge` and
  `artifacts/<feature>` until base merge).
- Updated `review-code` PR mode to alias `abort` / `done` for clean read-only PR-review exits (removing
  `.worktrees/pr-review/<N>`), and after a verified same-repository PR merge plus local base synchronization, offer a
  separate exact-row confirmation (outside blanket mode) to clean matching clean local feature worktrees via `worktree`
  against the bound remote.

## [v2.13.2] - 2026-12-18

### Changed
- Kept step-by-step test-harness and monkeypatch choreography out of plan prose across `implementation-plan` and
  `review-plan`: planners and reviewers now record discovered harness seams as brief pointers in `WP*.md ## Notes` and
  leave wiring to implementation rather than cycling through prose rewrites (while keeping checks that are infeasible
  or violate `verification-tiers.md` as blockers).
- Added a bounded, append-only `implementation-time note append` fast-path to `plan-amendments.md` and `review-plan`:
  when the sole remaining finding asks only for implement-time wiring or test-harness choreography (with no
  infeasibility, wrong-implementation acceptance, hollow-test, or `D3`/`D4` claim), the orchestrator can append a
  non-normative bullet inside `WP*.md ## Notes` (never modifying existing Notes entries, broad-check exemptions,
  feasibility/testing-authority records, risk focus, continuation base/SHA data, or protected sections) and close it
  after diff verification and `sliceproof.py validate-plan` without dispatching another planner or re-review round.

## [v2.13.1] - 2026-12-17

### Changed
- Updated `conceptualize` and `implementation-plan` to capture operating surface, lifespan, and surface-matched review
  skip proposals earlier (once the goal is clear and before the first Slice write), preserving durable capture for
  prototypes while preventing local scripts from silently defaulting to `Out-of-boundary: None.`.
- Clarified the boundary between non-excludable Assurance-floor defects (real bugs, observable errors/failures such as
  failed commands, write/rename errors, or missing paths, data loss, injection, and secret leaks) and excludable
  defense-in-depth hardening beyond the declared surface (such as process death or power loss between adjacent
  syscalls and wrong-context threat-model paranoia). Defense-in-depth findings now map to non-blocking suggestions on
  local prototypes (unless requested or explicitly declined as skips) and pre-Repair-1 User Decisions elsewhere—and any
  user-declined hardening is persisted in `SPEC.md ## Trust Context` so `implement`, `review-code`, and `audit` honor
  it instead of re-raising it.
- Decoupled optional `SPEC.md ## Live Verification` from requiring a separate test work package on single-package work:
  multi-package features and reusable test infrastructure continue using a regular numbered test work package, while
  single-package scripts author their live/regression tests inside their single package.

### Fixed
- Eliminated review-driven test-only production hooks by requiring rollback, timeout, and retry fault injection to stay
  strictly test-side (fake executables on `PATH`, read-only temp directories, owned-port fakes, or in-test runtime-seam
  patching), never adding test-only code branches, flags, or environment variables to production interfaces.
- Widened `review-plan`'s Machinery Escalation Gate before Repair 1 to catch unrequested constraints, production
  flags/env/config, test-only hooks, and extra work packages, required planners to tag repair edits with finding IDs
  for delta re-review, and consolidated acceptance checklist and failure-mode seeding guidance so plans stay concise
  without missing overlooked functional or everyday error cases.

## [v2.13.0] - 2026-12-16

### Added
- Added a generic, language- and stack-agnostic verification evidence-tier contract (`D0`–`D4`) governing test design,
  verification, review, and audit across the Super Developer lifecycle: configured static safety nets (`D0`), real
  boundaries or verbatim unmodified real captures (`D1`), zero-mock pure logic with synthetic inputs (`D2`),
  provenance-tagged boundary doubles with Red → Green falsification (`D3`, requiring an observed failing run for
  safety-critical, rollback, or retry fault-injection paths), and an unconditional ban on newly introduced or extended
  internal-seam mocking (`D4`, while allowing minimal alignment edits on existing legacy tests with disclosure).
- Added coarse per-acceptance-item/suite tiered evidence reporting (`D0`–`D4`), explicit residual-risk callouts for
  unverified doubles, synthetic-only payload-shape proof, and unrun live verification, advisory test-bloat/double-density
  signals, and pre-handoff test curation across planning, testing, implementation, review, audit, and release workflows.

### Changed
- Framed post-`CLEAN` isolated live verification in `implement`'s Execution Contract as the **recommended** opt-in
  choice whenever `SPEC.md ## Live Verification` applies (still strictly opt-in and never preselected, with skipping
  continuing to pass offline audit while surfacing explicit residual risk in verification reports, PR bodies, and the
  Release Contract).

## [v2.12.2] - 2026-12-15

### Changed
- Added a required regression and existing-behavior preservation lens to `review-code` across PR, local, and pipeline
  modes whenever a change modifies or interacts with existing code, shared helpers, defaults, schemas, config, or
  callers. Demonstrated regressions of relied-on existing behavior (callers, tests, or documented/public contracts)
  not authorized by the change's stated purpose are now explicitly blocking, while Skeptic calibration accepts
  behavior changes stated by the PR, task, or plan (or inherent to the stated purpose, such as a bug fix) and
  downgrades unclear intent with no shown breakage to advisory.
- Extended `review-code` pipeline seams-only coverage and cheaply-falsifiable widening triggers to cover pre-existing
  callers and feature paths affected by combined work-package changes or integration edits where per-WP verification
  does not cover them, drawing lens evidence from package reports and `SPEC.md ## Acceptance` regression checks
  rather than re-reading untouched WP internals.
- Aligned `implementation-plan` and `review-plan` around preservation-by-default when modifying prior
  implementations: `SPEC.md` now names intentional changes to existing behavior (treating all other existing behavior
  as preserved by default) and includes integrated hermetic regression checks in `SPEC.md ## Acceptance` whenever
  shared or prior behavior is modified beyond a single work package, without duplicating single-WP guardrail tests.

## [v2.12.1] - 2026-12-11

### Changed
- Made `work-packages.md` the single canonical rule for targeted per-WP checks across both `## Acceptance Checklist`
  and `## Verification Expectations`: planners now batch broad or full-suite local checks (full regression suites,
  repo-wide typecheck, lint, and generated-contract runs) once in `SPEC.md ## Acceptance` (run mandatorily at final
  integration before `review-code` and `audit`) rather than placing them in individual work packages, unless package
  `Notes` or cited testing/reference docs document that the command is cheap by convention or is the only credible
  package confirmation.
- Wired `review-plan` to flag any unjustified broad or full-suite command in any work package's Acceptance Checklist
  or Verification Expectations as **`CRITICAL`** (with avoidable material wall-clock gate cost explicitly recognized
  under `CRITICAL` severity), and aligned `SPEC.md ## Acceptance` guidance across planning and review templates to
  allow batched broad/full-suite local checks run once at final integration.

## [v2.12.0] - 2026-12-11

### Added
- Added a `sliceproof.py validate-slice` subcommand to validate Conceptualize Slice Markdown files on write,
  failing immediately with actionable fix hints when `## Shared Understanding` is missing or misnamed (including
  near-match headings), when H3 IDs have leading numbering or invalid separators, when duplicate H3 IDs appear, or
  when zero valid H3 IDs parse.
- Added non-blocking `validate-plan` advisories reporting authoritative Slices not assigned to any work package,
  unreferenced Slice H3 IDs not listed under `SPEC.md ## Out of Scope`, and ID-shaped H3 headings placed outside
  `## Shared Understanding`.
- Added concrete auto-slicing and incremental local-checkpoint triggers to `conceptualize`: narrow single-concern
  features stay Index-only, while features hitting two or more subsystems/domains/waves, five or more settled
  commitments, or a standalone interface contract/rule table automatically decompose into validated `slices/*.md`
  files committed locally as each topic settles, capturing discovered repository files, symbols, and guardrail
  tests in `## Source References`.
- Added an identifier-based pre-draft guardrail and contract-test reconnaissance rule to `implementation-plan` and
  `review-plan` so planners check existing tests (including colocated test suites), lint/architecture configs, CI
  hooks, and schemas for touched tables, config keys, routes, decorators, and modules before locking scope.

### Changed
- Unified the `review-plan` Wave 1 pre-screen and Triage escalation risk surfaces into one consistent trigger list
  (adding database triggers/constraints, destructive or bulk mutations, rollback/idempotency, concurrency/locking,
  and verifier/result-report risks) and required an explicit recorded `security_prescreen` decision passed to
  reviewers and surfaced in output so parallel security review fires reliably on Round 1.
- Streamlined cold-planner onboarding by guiding planners to batch-read active contracts in parallel, start code
  inspection from `## Source References` captured during conceptualization, and removing duplicated registry and
  mechanical check prose from `artifact-authoring.md` and `validation-checklist.md`.

### Fixed
- Fixed a silent false-pass in `sliceproof.py validate-plan` where unassigned authoritative Slices with malformed
  headings or zero parsed H3 IDs previously passed validation without errors or advisories, while scoping strict
  Slice grammar checks to `validate-slice` and `validate-plan` so in-flight package and final checks remain
  backwards-compatible.

## [v2.11.0] - 2026-12-08

### Added
- Added universal **Efficiency, Load, and Concurrency Heuristics** (`Chatty Boundary`, `Super-linear Work`,
  `Unbounded Resource`, `Unsafe Shared State`, `Blocking Hold`, and `Amplifying Failure`) plus a single canonical
  **Material efficiency** definition to `clean-code-rules.md`, wired into `Discover/Design` cost models,
  package/repair `SELF_REVIEW`, per-WP verification, and verification-expectation seeds so implementers write
  efficient, bounded, concurrency-safe code up front rather than waiting for post-hoc rejection.
- Added opt-in **isolated test/lab and regression verification** across `implementation-plan`, `review-plan`,
  `implement`, `testing`, and `release`. `SPEC.md` now cleanly separates fast local `## Acceptance` from optional
  environment-agnostic `## Live Verification` (authored in regular numbered work packages that validate offline and
  explicitly cover affected existing regression suites). Execution folds into `/implement`'s Execution Contract after
  `review-code CLEAN` + minimal `audit PASS`, writes SHA-bound outcomes to `.tasks/<feature>/reports/feature-verification.md`,
  routes all six `testing` outcomes cleanly without looping environment outages into code repair, and surfaces live-test
  status in the Release Contract.
- Added parent-dispatched isolated test/lab bug reproduction and post-fix lab + regression verification via `testing`
  in `diagnose-and-fix`, prompting the user when a lab environment is undocumented while keeping the Fix Implementer
  worker strictly hermetic.
- Added opt-in end-of-`/implement` **PR creation/update** (`none | open PR (draft) | open PR (ready)`) with sanitized
  verification and test summaries (never committing `.tasks/` onto code branches) and **dual inclusion proof** (git
  ancestry or verified merged-PR proof) in `release` and `worktree` cleanup so squash-, rebase-, and merge-commit PRs
  clean up cleanly while keeping `--no-ff` in `release`.
- Added shared **subagent reuse (resume) vs. cold subagent** ground rules in `model-preferences.md` (resuming the same
  role with fresh state bindings for Fix Verification, WP self-repair, planner rework, and delta re-audits when supported,
  while keeping author-versus-judge boundaries strictly cold).
- Added plain-English user-facing prompt rules in `trust-context.md` (hiding raw internal schema jargon while keeping
  canonical `SPEC.md ## Trust Context` fields unchanged).

### Changed
- Replaced the `standard`/`enhanced` work-package verification split with always-on lightweight per-WP verification
  covering WP-local correctness, security, data-loss, contract-break, hollow-test authenticity, and material
  implementation efficiency.
- Narrowed pipeline-mode `review-code` strictly to cross-WP seams, merge/integration edits, and cross-cutting
  invariants so final review stays bounded regardless of work-package count.
- Slimmed `audit` into a minimal read-only semantic backstop with lazy reference loading, delta-scoped re-audits on
  targeted repair rounds, and non-blocking handling of post-`CLEAN` `## Live Verification`.
- Extended pure-filesystem `sliceproof.py` with `must_satisfy`-to-checklist coverage (allowing cross-package sharing),
  required `SPEC ## Trust Context`, and local `reports/feature-verification.md` Acceptance validation.
- Updated `/implement`'s Execution Contract and `source-publication.md` to present `per-package` feature-branch
  pushing as the explicit recommended choice alongside `final` and `local-only`.
- Replaced `conceptualize`'s subjective Durability Gate with concrete **Local Checkpoint Gate** local-commit triggers
  on `artifacts/<slug>` while keeping invocation write-free and remote pushes explicitly user-approved.

### Removed
- Removed the three brittle Markdown prose-regex test files (`test_lifecycle_design_guidance.py`,
  `test_conceptualize_capture_policy.py`, and `test_repair_progress_policy.py`) and the legacy prose-assertion test
  inside `test_sliceproof.py`, retaining all functional Python/git suites and content-agnostic `test_skill_prompts.py`.

## [v2.10.0] - 2026-12-04

### Added
- Added a three-branch Machinery Escalation Gate in `review-plan` so reviewer fixes introducing new runtime
  machinery (external or database queries, caches, stateful stores, schema or API fields, retry loops, new
  dependencies, or recovery modes) are never silently auto-applied to the planner. Unsupported additions are
  dismissed as disproportionate, additions required by approved requirements, Slices, or the Assurance floor take
  the minimum sufficient fix, and discretionary hardening tradeoffs go to an explicit User Decision comparing the
  simple default against the hardened option and its cost.
- Added an interactive Round-2 human checkpoint in initial `review-plan` plus hardening-spiral detection across
  bounded repair workflows. If blocking or critical findings remain after one autonomous repair-and-re-review cycle
  (excluding first-time findings from deferred artifact QA), or if second-order findings add discretionary polish
  to newly introduced repair machinery, planning pauses for user direction instead of running silent follow-up
  rounds, without waiving unfinished QA or allowing risk acceptance on Assurance-floor or coherence blockers.
- Added an ownership-first technical specification model across `conceptualize`, `implementation-plan`, and
  `review-plan`. Each behavioral rule now has a single owner (Slice H3, `SPEC.md`, or package-internal scope)
  cited downstream by qualified ID (`REQ-*`, `<OWNER-ID>.R<n>`, `<OWNER-ID>.INV-<n>`, or Slice H3 ID), pairing
  EARS bullets for simple rules with compact decision or transition tables and qualified invariants for
  multi-condition, stateful, or lifecycle rules.

### Changed
- Narrowed post-repair plan re-reviews to focused delta checks dispatched only to affected reviewers (always
  including the Plan Reviewer when Acceptance, Verification Expectations, package boundaries, or Slice accounting
  change), and added right-sized complexity and cost-burden discipline to the Security/Failure-Mode Reviewer.
- Extended mechanical plan amendments to permit safe owner-ID deduplication outside Acceptance items when the
  cited owner is already `SPEC.md` or an assigned Slice for that package, while keeping behavioral edits and
  reviewer prose outside inline authority.
- Replaced speculative plan-time test function names, fragile `-k` filters, and inline AST or grep micro-scripts
  in work-package checklists with clean module, suite, or CLI verification commands paired with observable expected
  cases or qualified rule rows. Orchestrator re-runs during `implement` now verify reported test cases,
  `<OWNER-ID>.R<n>→<test_id>` coverage mappings (formatted safely after the primary backticked pointer), and
  non-weakened assertions for both `standard` and `enhanced` packages.
- Trimmed the plan-review rubric below the 1,800-word reference budget while preserving all review obligations.

## [v2.9.1] - 2026-12-04

### Added
- Added target-environment parameterization to the `testing` skill across workflow strategy interviews, canonical
  workflow drafts, delegation packets, executor contracts, and orchestrator verification. Target-dependent tests,
  fixtures, helpers, and durable test plans now stay environment-agnostic—reading real target bindings (URLs,
  hosts, ports, tenants, accounts, credentials, namespaces, and environment paths) through the project-approved
  config, profile, environment-variable, or CI layer instead of hardcoding environment literals—while reports
  record only the sanitized logical target profile exercised.
- Added an explicit exemption for synthetic in-memory unit fixtures and hermetic local-only suites, plus legacy
  scope protection so pre-existing hardcoded literals in touched legacy test files are recorded as legacy risk
  rather than triggering out-of-scope refactors.

### Changed
- Generalized live-integration and web/browser testing guidance from single-environment dev-stack assumptions to
  controlled non-production target environments (`local`, `dev`, `staging`, `preview`), with consistent fail-closed
  behavior when required target configuration is missing (allowing defaults only to an approved local loopback
  target) and production-target blocking.
- Updated the Playwright setup example in the browser E2E reference to read `E2E_ENV`/`TEST_ENV`, enforce a
  non-production profile allowlist, fail closed when `E2E_BASE_URL` is missing for non-local profiles, and use
  relative routes in specs.
- Updated workflow state classification so workflows with hardcoded single-environment assumptions are flagged as
  stale or conflicting when multi-environment portability is needed, and added static guard test coverage for
  the new portability contract and hermetic exemption.

## [v2.9.0] - 2026-12-03

### Added
- Added the `agents-md` skill for authoring, surgically updating, and rewriting a repository's root `AGENTS.md`
  (and user-approved linked instruction docs) as a lean progressive-disclosure router. It enforces static
  repository grounding, an adaptive pre-write approval gate, repository-root path containment, symlink safety,
  read-only handling of `CLAUDE.md` and nested `AGENTS.md` files, and preservation of sibling-owned pointers
  such as `docs/testing/workflow.md`.
- Added opt-in asynchronous stage handoff gates after `conceptualize` (`conceptualized`) and after `review-plan`
  initial approval (`plan-approved`). With explicit pre-action confirmation, the workflow commits and pushes the
  `artifacts/<feature>` sidecar branch and creates or updates a single structured GitHub Issue (with GitHub Issues
  as the single source of truth and no extra state file), supporting both `github.com` and GitHub Enterprise with
  manual copy-paste fallback when `gh` is unavailable.
- Added end-to-end GitHub Issue-aware takeover across `conceptualize` (resume), `implementation-plan`, and
  `implement`. Issue text is treated strictly as untrusted pointer metadata: the receiving workflow verifies host,
  repository, stage, safe entry-point paths, pinned commit SHA, and symlink containment before attaching
  `artifacts/<feature>` and entering normal approval gates.
- Added a dedicated artifact sidecar workflow playbook in `worktree` with fail-closed remote sidecar fetch/attach,
  pinned-SHA ancestry checks, read-only detached SHA inspection, and verified sidecar checkpoints.

### Changed
- Made `walk-me-through` model-routable (removing `disable-model-invocation: true` and its leftover auto-start
  restriction), added handed-off planned-feature artifacts (`.planning/`, `.tasks/`) as accepted read-only
  teaching targets, and proactively offer an optional read-only walkthrough when resuming a handed-off pipeline.
- Updated repository and plugin documentation (`README.md`, `plugins/super-developer/README.md`, and marketplace
  metadata) to cover 17 skills, async GitHub Issue stage handoff and takeover, and updated `walk-me-through`
  behavior.

## [v2.8.0] - 2026-11-24

### Added
- Added a Lifespan (`throwaway`, `prototype`, or `maintained`) and a user-approved list of excluded assurance
  dimensions to the SPEC Trust Context, so non-production work no longer defaults to production-grade
  security, scalability, and robustness. Planning asks once for Deployment surface and Lifespan instead of
  inferring them, and proposes exclusions for approval.
- Added a shared Trust Context reference with a non-excludable Assurance floor: correct promised behavior,
  truthful failure reporting, no secret leakage, gated destructive or external actions, no loss of real user
  data, control-plane handling, and security proportional to the declared surface.
- Final audit now reports `delivered under exclusions`, so skipped assurance stays visible.

### Changed
- Excluded dimensions are advisory across planning, plan review, package verification, code review, and audit:
  they no longer become seeded checks, plan gaps, blocking findings, overrides, enhanced-verification triggers,
  or review/audit widening triggers unless a requirement, frozen item, or Slice names them.
- Throwaway and prototype work defaults to direct execution, lighter standard verification and test review, and
  a current-requirements design horizon without speculative seams, adapters, or configuration, unless a concrete
  floor risk or unresolved design decision requires planning.
- Direct tasks record the user-stated Deployment surface, Lifespan, and exclusions in their task contract.
- Lowering Lifespan or adding exclusions after approval cannot clear open plan gaps or blocking findings and
  re-triggers security review; raising them requires a full plan re-review.
- A planned-feature SPEC without Trust Context, Lifespan, or a chosen exclusion list now fails closed at every
  gate. Legacy SPECs are no longer given a grace path.

## [v2.7.0] - 2026-09-23

### Changed
- Made discovery more open-ended and scenario-driven, with proportionate follow-up questions and bounded research.
- Made implementation plans favor the smallest sufficient design, distinguish required outcomes from suggested
  mechanisms, and use acceptance checks that distinguish correct behavior from realistic failures. Related
  verification scenarios can be grouped without dropping exact interfaces, constraints, or approved manual exceptions.
- Replaced default repair quotas and count-only interruptions with evidence-driven progress and reassessment when
  work stalls. Preserved repair history, explicit limits, required verification, and the separate empirical-attempt cap.
- Allowed editorial-only corrections to accepted, current testing-workflow documentation to skip the strategy
  interview when policy and behavior remain unchanged. Inspection and explicit approval of the drafted edit remain required.

### Fixed
- Preserved existing discovery context during resume and Index-to-Slice transitions, without guessing missing
  decisions or losing captured material.
- Preserved deferred plan-review QA across focused re-review, including unchanged artifacts that have not yet been reviewed.
- Bound pull-request checkouts and merges to the intended repository and reviewed commit, rejected pre-existing
  checkout destinations, and safely synchronized the canonical local base after a verified merge. Source branches
  remain unless deletion is separately authorized.
- Corrected bug-fix ordering so authorized edits and verification precede post-fix review, while retaining the
  separate verification, review, and commit-authorization gates.
- Made delegated testing receive its execution contract before acting, reject missing or conflicting authority
  and bounds, and report uncertain termination or cleanup as non-passing. Clarified the same testing-authority
  boundary for bug-fix handoffs, without reopening complete existing approval.
- Aligned audit's optional review context with the current Markdown review report instead of obsolete structured
  fields, preserving independent review and audit requirements.

## [v2.6.0] - 2026-09-13

### Added
- Added read-only `sliceproof.py render-report` support for creating unverified package-report skeletons without
  treating generated content as evidence of completion.

### Changed
- Made Conceptualize lead with “Interview relentlessly until shared understanding is reached.” Discovery stays
  in conversation; invocation no longer creates files, slugs, artifact roots, or worktrees. Durable capture is
  driven by need, and complete chat-only or Index-only handoffs are valid.
- Routed clear, bounded, low-risk tasks directly to their appropriate workflow instead of manufacturing planned
  packages. Explicit planning still retains its normal artifacts, acceptance criteria, and authorization.
- Reserved design preflight for consequential unresolved decisions. Settled plans proceed directly to drafting
  and independent plan review, while triggered security review and genuine user decisions remain required.
- Replaced invocation-count repair limits with complete repair rounds and evidence-backed progress. Three failed
  rounds trigger reassessment rather than automatic planning; a shared task-wide allowance defaults to six rounds
  unless an approved limit applies. Existing command and worker timeouts continue to bound individual actions.
- Preserved package identities across gaps, reordering, splits, and repairs without renumbering existing work.
- Made source publication explicitly configurable as local-only, per-package, milestone, or final delivery, with
  separate authority for artifact-sidecar publication and target-branch actions.
- Streamlined lifecycle instructions, execution authorization, and cold-worker handoffs while retaining authentic
  Acceptance evidence, risk-proportionate verification, and distinct integrated review and audit responsibilities.

### Fixed
- Prevented failed or empty report rendering from creating empty evidence files, and preserved existing reports
  through a create-only generation recipe.
- Aligned canonical registry rules with chat-only and no-Slice planning, without allowing mode labels to bypass
  the full inventory and reading of existing authoritative Slices.
- Supplied cold planners with the explicit policy needed to account for repair and empirical history, and made
  skipped design preflight valid throughout dispatch and pre-write validation.
- Applied final source-publication catch-up to every authorized remote cadence rather than only final cadence.

## [v2.5.0] - 2026-09-08

### Added
- Added `walk-me-through`, an explicitly user-invoked, read-only interactive teaching skill for features, PRs,
  releases, and code changes. Evidence-grounded explanations and relevant ASCII diagrams build practical
  ownership of behavior, decisions, risks, and where future changes would begin.

### Changed
- Updated the READMEs, skill catalog, plugin structure, and marketplace description to reflect 16 skills and
  document explicit walkthrough invocation as a standalone tool, not a lifecycle stage or automatic follow-up.

## [v2.4.2] - 2026-08-18

### Added
- Added a **split production wiring** trigger for enhanced package verification: a package that installs or
  replaces a dispatch, transport, callback, adapter, or registry seam whose production consumer ships in a
  different package now gets the independent verifier. The split is what makes it a trigger — with no production
  consumer to call through, the package's own checks must substitute one, and a check confirming the substitute
  passes identically whether or not the wiring is right. The orchestrator re-run cannot see that, because it
  re-runs the same check for the same green, and downstream roles trust fresh package-local verification. Ordinary
  production code whose caller sits in the same package is deliberately not covered.
- Added a production-path clause to the package verifier's evidence-authenticity check: an item claiming behavior
  on a production path must exercise the wiring surface the package itself owns — the real registration, factory,
  or dispatch entry — rather than a test-local stand-in for it, and standing in for the package's own end is
  blocking under `warrant: AC-<id>`. Substituting the *far* end stays legitimate, so packages remain confirmable
  before their consumers exist and the seam still closes at final `review-code`.
- Added `package-verifier` and `audit` model preference keys, so the independent verifier and the cold auditor
  resolve a model from preferences instead of inheriting whatever the orchestrator happened to be running.
- Added a plan-review check that a package's declared verification depth matches the triggers, so the new routing
  does not depend on planner diligence alone. The reviewer already loads `work-packages.md`; nothing else changes.
- Added an interrupted-dispatch rule to the dispatch packet kernel: a cancelled or timed-out dispatch produced no
  result, so its partial findings may seed a fresh packet as context but never stand in for the verdict or close
  the gate it was sent to close.

### Changed
- Refined final pipeline review and audit to concentrate semantic inspection on integrated production behavior and
  global seams, trust fresh package-local test review by default, and inspect only minimum relevant tests when
  concrete evidence, integration-change, defect-falsification, or high-risk triggers require widening.
- Changed `implement` and `audit` to load `model-preferences.md` before dispatching. Neither skill loaded it, so
  package agents, repair workers, the enhanced-risk verifier, and the cold auditor were dispatched with no
  preference resolution even though `models.implement` was already resolvable from `diagnose-and-fix`.
- Changed the frozen-checklist mapping from one item per obligation and per verification expectation to complete
  coverage without a one-to-one requirement: expectations that are facets of one behavioral claim with one
  observable boundary are discharged by a single item naming each. The 1:1 rule sized checklists by the seed
  catalog rather than by the package, and every surplus item cost a test, an evidence row, and a re-run on each
  repair. Splitting genuinely distinct claims is still required by the atomicity rule and is unaffected. The same
  coverage phrasing and the anti-boilerplate qualifier now appear in `work-packages.md`, which plan reviewers read
  — left stale, it would have let a reviewer reject the merged items the relaxation exists to permit.
- Changed the `rejects:` falsification rule to prefer observable consequence — output, state, error, resource
  bound — over a structural assertion on the implementation. A structural assertion stays available as a named
  last resort where no observable signal distinguishes the counterfeit, such as a retention bound with no
  deterministic collection point or a cache whose only signal is load count; the item says why. Asserting
  mechanism where an observable consequence does exist is the defect.
- Changed the verifier's delta-only re-verification so a repair touching the package's own wiring surface is
  re-checked exactly as at first verification. Closing a seam *across* packages remains exclusively with final
  `review-code` Fix Verification.

### Removed
- Removed `is_manual_approved_item` and `is_executable_acceptance_item` from `sliceproof.py`. Both had no call
  sites and no tests; `validate_acceptance_items` implements the same logic inline.

## [v2.4.1] - 2026-08-17

### Removed
- Removed the two v2.4.0 plan-quality trip-wires (`acceptance_atomicity`, `closure_size`) rather than tuning them a
  third time. Both were countable proxies for judgements that are not countable: the size band flagged package after
  package, and the conjunction proxy fired on ordinary coordinated noun lists while missing the genuinely chained
  clauses it existed to catch, leaving it anti-correlated with the defect it targeted. A signal that fires on the norm teaches agents to silence it. Both judgements were already owned
  semantically by the plan reviewer and the authoring rules, which are unchanged, so nothing was lost by deleting the
  textual proxies. This restores the project's own rule that scripts perform deterministic validation while prose
  owns judgement.
- Removed the trip-wires' orphaned calibration comment and the now-unreferenced `CLOSURE_JUSTIFICATION_RE`, which
  outlived the code they described and still quoted their retired hit-rate figures.

### Fixed
- Replaced the permissive Plan-gap Markdown ownership parser with a strict flat grammar: use sole exact lowercase
  `- none`, or column zero `- warrant: plan-gap` entries on a single physical line with each disposition on that
  same physical line. Blank separator lines and trailing whitespace remain allowed; wrapping, nesting, alternate
  markers, indentation, comments, fences, prose, malformed warrants, and mixed `none` now fail structurally.
- Applied the grammar immediately for new runs with no compatibility path, migration, fallback, adapter, flag, or
  hidden mode. The helper remains a mechanical structure/open-state gate; verifiers and auditors retain semantic
  truthfulness and evidence-sufficiency ownership. The existing repaired and approved out-of-scope disposition
  recognizers, required section, JSON envelopes, and completion behavior remain intact.
- Fixed the falsification pointer missing the defect class that motivated it. `rejects:` is keyed to Slice
  `Forbidden behaviors`, which is mandatory only for interface-bearing H3s, and the interface-bearing *test* named
  only concrete surfaces. Behavioral bounds -- complexity, causal ordering, access barriers -- now count in the test
  itself and in the Slice template, so an implementation that honours every named surface while breaching an assumed
  bound is interface-bearing and inherits a falsification pointer.

### Changed
- Collapsed the package result report contract to one authoritative definition in `package-verification-report.md`,
  with consumers pointing at it instead of restating its section list. Disposition rules stay with the actors that
  need them. The duplication had already caused one propagation defect during v2.4.0 development.
- Corrected `context_only_slice_drift` guidance, which instructed agents to capture it from helper JSON although no
  script has ever emitted it. It is a reviewer classification.

## [v2.4.0] - 2026-08-16

### Added
- Added an atomicity rule for package acceptance criteria so each frozen checklist item carries one behavioral claim, one observable boundary, one primary check, and one failure condition, preventing a compound item from passing on partial proof where no downstream role may renegotiate the done-definition.
- Added a falsification pointer (`rejects:`) to acceptance items that prove a Slice forbidden behavior, naming the wrong-but-plausible implementation the check must fail against, so a green checklist cannot be built from checks that would also pass against the counterfeit.
- Added a required warrant on every blocking package-verification finding (`AC-<id>`, `regression:<ref>`, or `override:<class>`), plus a non-blocking `## Plan gaps` report section that routes unwarranted-but-real obligations to planning continuation instead of failing the package or discarding the concern.
- Added a SPEC `## Trust Context` section recording actors, trust boundary, data sensitivity, and deployment surface as approved fact, so plan review and package verification scope assurance depth to the declared boundary rather than assuming a hostile public surface by default.
- Added non-blocking plan-quality trip-wires to `sliceproof.py validate-plan` for compound acceptance claims and oversized package checklists, with an explicit `Closure justification:` note clearing the size signal.
- Added a `PENDING_VERIFICATION` drafting verdict so a finished implementer report states an honest unverified position instead of claiming a verdict nobody observed; the helper treats it as not complete and it never satisfies a completion gate.
- Added a `plan_gap_open` helper advisory so an open `## Plan gaps` entry is mechanically observable rather than relying on an agent to route it voluntarily, and made an open gap block package `done` and dependent unlock under the existing Plan-Defect Continuation Gate while still never failing the package verdict.
- Added first-failure classification to the repair circuit, so repeated findings that show the acceptance evidence itself cannot decide an obligation route to planning continuation for checklist repair instead of one-defect-at-a-time patching, without resetting the attempt cap or its single escalation.

### Changed
- Changed package verification expectations so dimensions the Trust Context places out of boundary are excluded once as a single `not-applicable:` line instead of per-dimension prose repeated on every package.
- Clarified `semantic_done` in every helper result with a `semantic_done_note` stating that the helper performs a structural check only and that completion authority stays with the orchestrator re-run, report evidence, and review/audit.

### Fixed
- Fixed the report verdict parser, which matched only letters and so truncated an underscored token at its first segment: `PASS_PENDING` and `PASS_WITH_NOTES` were read as `PASS` and accepted as a passing verdict. Underscored tokens are now matched in full and correctly rejected.
- Fixed `Closure justification:` detection so a fenced example, a placeholder value, or an empty value no longer clears the package closure-size advisory.

## [v2.3.0] - 2026-08-14

### Added
- Added confirmable work packages whose executable acceptance checks can pass before later packages exist, so each package delivers a runnable user-visible or infrastructure outcome.

### Changed
- Simplified new package completion to one six-section result report while preserving legacy task artifacts without silent migration.
- Changed standard package confirmation so the orchestrator re-runs every executable acceptance check, with independent LLM verification reserved for security, persistence, public-contract, and concurrency risks.
- Updated planning, implementation, review, audit, and worktree guidance to use the single result-report lifecycle consistently.

## [v2.2.3] - 2026-08-13

### Fixed
- Fixed Super Developer so developer preferences are always read and created at the canonical primary Git checkout, even when the agent is in a linked worktree.
- Fixed skill-authoring so it runs its shipped audit helper from the plugin path instead of a current-directory or target-skill lookup.
- Fixed release so a successful base push fast-forwards the canonical local main checkout when that checkout is clean and already on the base branch, instead of leaving it stale.

## [v2.2.2] - 2026-08-12

### Added
- Added a lossless pruning gate for skill authoring that resolves authority, preserves operative obligations, removes duplicate or stale guidance safely, and requires controlled evidence before treating instructions as no-ops.

### Changed
- Changed localized diagnose-and-fix review so Skeptic-confirmed blocking findings can be repaired and re-reviewed automatically within the original authorization and path envelope, using fresh workers and verification for up to three attempts before requesting user intervention.
- Strengthened skill-authoring guidance with branch-aware routing, checkable and exhaustive completion criteria, positive safety targets, explicit context-isolation boundaries, and fail-closed host-specific invocation rules.

## [v2.2.1] - 2026-08-10

### Fixed
- Fixed diagnose-and-fix repair workers so they load and apply the shared clean-code design and smell guidance before implementation and include the result in self-review evidence.

## [v2.2.0] - 2026-08-10

### Added
- Added a shared Module, Interface, Implementation, Depth, Seam, and Adapter design model plus evidence-calibrated guidance for 12 code smells across conceptualization, planning, implementation, repair, and review.

### Changed
- Changed code-writing handoffs to apply the complete design and smell review before review and report one aggregate result without forcing unrelated legacy cleanup.
- Moved upstream attribution into the plugin README so agent-facing shared guidance stays focused on actionable instructions.

### Fixed
- Fixed delegated Design Preflight and review repair workers so they receive and read the shared quality contract before acting.

## [v2.1.0] - 2026-07-30

### Changed
- Changed localized bug-repair routing to use confirmed evidence and bounded reversibility instead of subsystem categories, so ordinary defects can be repaired directly while preserving review and authority gates.
- Changed prompt-complexity guidance to use warning-only word budgets with a 200-line formatting backstop, avoiding incentives to compress prompt prose.
- Changed exhausted code-repair clusters to allow one bounded, authority-preserving escalation through the existing planning route before stopping on a second exhaustion.

### Fixed
- Fixed durable stop evidence so it is written only to authorized safe destinations, uses event-ordinal filenames, and never overwrites earlier evidence or user changes.
- Fixed authoring, execution, lifecycle, integration, and user-facing contracts that contradicted the updated budget and repair-loop behavior.

### Removed
- Removed brittle prompt-prose assertion tests while retaining the real Git worktree and command-semantics tests.

## [v2.0.0] - 2026-07-29

### Changed
- **Breaking:** Renamed the routed `spike-to-plan` skill to `empirical-spike` and made it a standalone bounded evidence producer; callers retain context under a stable logical-question ID with one initial run and at most two fresh, materially changed follow-ups (three total).
- Changed release integration to use a temporary non-root integration branch when the protected root locks the base branch, avoiding manual root detachment while preserving exact remote-SHA push checks.
- Changed `approve auto-resolve` to route same-requirement plan defects through continuation/focused review and cover bounded code/probe/test/review/audit work. Probe cleanup is exact-manifest, local-only, and non-force; continuation packages use reviewed base/prerequisite ancestry evidence and remain through final safe cleanup. Protected actions, semantic/risk/manual changes, missing facts, target delivery, uncertainty, and non-convergence remain stops.

## [v1.40.5] - 2026-07-27

### Changed
- Changed package and repair implementation guidance to favor the smallest complete implementation and require self-review justification for added abstractions, flags, layers, configuration, dependencies, or extension points.

## [v1.40.4] - 2026-07-23

### Changed
- Changed Conceptualize to apply the shared right-sized-complexity rule before recommending design branches, cutting machinery not justified by accepted requirements or evidenced risk while preserving correctness, boundary validation, safety, and failure handling.

## [v1.40.3] - 2026-07-23

### Changed
- Changed planned-feature delivery to push and verify the remote feature branch after every accepted work-package merge while retaining all feature safety nets until whole-feature verification and cleanup gates pass.

## [v1.40.2] - 2026-07-21

### Changed
- Changed repair freshness to follow semantic impact rather than dependency descendants and to reuse equivalent-state evidence without redundant checks.

### Fixed
- Fixed repair clustering, cross-package scope authority, and package/review/audit role ownership so retries remain bounded and focused review cannot substitute for a complete same-freeze audit.

## [v1.40.1] - 2026-07-20

### Changed
- Changed Perspectives and Design Preflight routing to reuse sufficient current analysis and avoid forcing accepted low-risk work through planned-feature ceremony.

### Fixed
- Fixed package resizing after review expansion, package-versus-delivery acceptance, sidecar publication authorization, planned-hotfix execution, complexity-increasing review findings, and portable helper paths.

## [v1.40.0] - 2026-07-20

### Added
- Added frozen, executable feature acceptance checks and package acceptance checklists as the objective delivery definition.
- Added right-sizing guidance that identifies unnecessary complexity during design preflight and code review.

### Changed
- Changed autonomous delivery to a severity-based converging loop with delta-focused re-verification and at most three repair attempts per blocking cluster.
- Changed plan review to one approval gate, with security and failure-mode review joining the first wave when the planned surface requires it.
- Simplified package evidence and completion contracts so correctness, security, data-loss, and contract failures block delivery while non-blocking observations remain advisory.
- Changed planned-feature artifacts to require stable acceptance IDs with executable checks or explicitly approved manual verification; existing in-progress artifacts must be refreshed before validation.

### Removed
- Removed deliverable-matrix, receipt-grammar, and broad freshness-cascade requirements that created verification churn without proving behavior.

### Fixed
- Fixed package completion validation so fenced or duplicate verdicts cannot conceal a failing result.
- Fixed acceptance validation so placeholder requirements and empty executable or manual checks cannot pass the plan gate.

## [v1.39.0] - 2026-07-15

### Added
- Added a generic executable-verification preflight covering authority, prerequisites, safe targets, evidence capability, cleanup, redaction, and bounded termination.

### Changed
- Changed package planning so verification-only phases stay in package, wave, integration, or final verification unless they deliver substantial reusable verification infrastructure.
- Changed freshness routing to distinguish metadata rebinding, evidence-focused inspection, focused verification, and full verification while treating implementer and repair self-review as semantic inputs.
- Changed final readiness to freeze integrated code, artifacts, and runtime evidence before integration-focused review and selective audit reconciliation.
- Clarified verifier, reviewer, specialist, and auditor ownership to reduce duplicate work without weakening migration, security, data, or other sensitive-surface checks.
- Consolidated auto-resolve approval coverage for in-scope writes, execution, evidence collection, bounded reruns, and feature or sidecar pushes while preserving step-by-step and protected-action gates.

## [v1.38.0] - 2026-07-14

### Added
- Added testing authority with a bounded routine-safe local-command fallback and exact task-local authorization for focused one-off work.
- Added dedicated Fix Implementer contracts for diagnosis and review repair so delegated changes are bound to complete starting state and approved scope.

### Changed
- Changed testing workflow documentation from a universal prerequisite into durable authority for broad, reusable, delegated, browser, live-service, shared-data, and otherwise high-risk testing.
- Changed `diagnose-and-fix` approval to human-readable scope and delivery intent while keeping hashes, snapshots, leases, and drift checks internal.
- Changed implementation planning so a missing testing workflow does not block read-only or greenfield planning unless material execution feasibility requires testing authority.

### Fixed
- Fixed localized repair routing, review-state binding, and commit, push, merge, and cleanup gates so stale or concurrent repository state stops safely instead of being absorbed.
- Fixed bugfix and hotfix routing across active-feature, maintenance, and production-hotfix bases without using the root checkout for repair or delivery.

## [v1.37.0] - 2026-07-14

### Added
- Added closure-complexity package shaping and conditional execution-feasibility review/readiness so costly or uncertain evidence is resolved before broad fanout.
- Added a shared bounded-command runtime envelope, progress-sensitive repair circuit breaking, and non-gating execution observations.

### Changed
- Changed testing delegation and workflow guidance to require contract/fixture preflight, bounded staged execution, explicit process cleanup, and evidence-backed reruns.
- Clarified that package dependencies are sequencing prerequisites rather than automatic impact or staleness edges.

### Fixed
- Fixed revised skill routing and worker contracts to meet frontmatter budgets and remove hidden reference hops.
- Fixed repair impact handling to reconcile the actual delta, bound semantic cascades, preserve safe focused verification, and reject metadata-only circuit progress.

## [v1.36.4] - 2026-07-13

### Fixed
- Fixed agent-selected package hygiene checks so harmless blank lines at EOF do not block completion unless repository-declared checks require Git's default whitespace semantics.

## [v1.36.3] - 2026-07-13

### Added
- Added verifier-owned Test Review Scope receipts that record changed test populations as baseline-only, semantically sampled, or deeply reviewed with structured evidence.
- Added a deep-only `other-test-relevant` catch-all for novel test surfaces, with mandatory final-review and audit escalation rather than silent classification gaps.

### Changed
- Changed final planned-feature review to reconcile fresh package-local test receipts plus integration-only changes, avoiding routine deep rereview of already verified repetitive tests.
- Changed package completion and final validation to reject missing, malformed, stale, or explicitly unreviewed test scope; existing reports using the old shape must be refreshed.

### Fixed
- Fixed the package-report contract gap that treated omitted test scope as a blocker without providing a durable, mechanically enforceable way to record it.

## [v1.36.2] - 2026-07-13

### Added
- Added a Consumer Followability Gate for authored skills, including explicit inputs, decisions, safe defaults, action-point reference loads, and normal/risky dry runs for competent mid-tier agents.
- Added deterministic skill-audit regression coverage for frontmatter, local paths, reference ownership, progressive disclosure, and hard prompt-size limits.

### Changed
- Changed the development quality contract into a concise operational standard that mandates maintainable ownership, justified complexity, readable behavior, testable design, and evidence-based severity.
- Changed skill authoring to discover existing capabilities and governing contracts before drafting, separate read-only review from authorized edits, and preserve progressive disclosure without relying on inferred best practices.
- Strengthened orchestrator/worker guidance so workers read their packet and contract before acting and return `BLOCKED` rather than inventing missing authority.

### Fixed
- Fixed skill audits that could pass empty or duplicate frontmatter, mismatched skill names, broken Markdown or command paths, orphan references, hidden reference hops, and over-limit eager prompts.

## [v1.36.1] - 2026-07-09

### Added
- Added a dedicated testing strategy interview contract with confidence-first discovery, mandatory core domains, conditional browser/web prompts, and lightweight starters for test plans, plan-to-result reports, execution choices, and reliability/cleanup policy.
- Added prompt regression coverage for greenfield/no-strategy setup, candidate adoption and migration, plan/report contracts, conditional browser scope, and strict reliability defaults.

### Changed
- Changed testing workflow setup so explicit initialize, update, adopt, migrate, link, or revise requests interview users for both greenfield repositories and existing workflows before accepted workflow docs are written.
- Clarified new-test structure guidance so agents propose clean forward-looking plan/test/report locations, decide whether a coverage index is used, and leave legacy tests in place unless migration is requested.

## [v1.36.0] - 2026-07-08

### Added
- Added a dedicated `models.design-preflight` local preference for Design Preflight challenger dispatch.
- Added a canonical testing workflow contract and delegation packet guidance so test-authoring and test-execution agents always start from `docs/testing/workflow.md`.

### Changed
- Changed Semgrep guidance so the Semgrep reference reads only the `semgrep:` preference section.
- Changed the `testing` skill into a recommendation-led meta-skill that establishes, adopts, or migrates a project-specific testing strategy before delegating test work.
- Changed testing guidance to treat candidate testing docs and browser E2E references as optional strategy material until they are incorporated into the canonical workflow.

### Fixed
- Fixed testing delegation safeguards so agents cannot proceed to author or run tests when the canonical `docs/testing/workflow.md` entry point is missing or not accepted/current.

## [v1.35.0] - 2026-07-07

### Added
- Added the standalone `testing` skill for stack-agnostic test planning, test authoring, safe local test execution, and durable test evidence reporting.
- Added generic and web testing references, including browser E2E guidance for live-stack coverage, human-review artifacts, reproducible setup conventions, and approval-gated Playwright + Allure proposals.

### Changed
- Changed skill-authoring validation so nested skill reference folders are audited recursively, allowing testing guidance to scale under `core/`, `web/`, and future stack-specific parent folders.
- Updated Super Developer documentation and marketplace metadata to reflect the current 15-skill inventory, including `testing` and `readme-polish`.

## [v1.34.2] - 2026-07-02

### Changed
- Changed release cleanup guidance to default eligible local/remote feature branch, code worktree, and artifact sidecar cleanup in the Release Contract, keeping
  candidates only for hard blockers or explicit user requests.

## [v1.34.1] - 2026-06-30

### Added
- Added section-scoped Slice freshness so package verification reports bind only to referenced Slice H3 sections instead of whole Slice files, reducing unnecessary re-verification when unrelated sections change.
- Added `emit-state-binding` to generate canonical package report State Binding metadata for verifiers to paste without hand-computing digests.

### Changed
- Changed State Binding validation to distinguish `must_satisfy` section drift as a hard failure from `context_only` section drift as a non-blocking advisory surfaced through helper JSON output.
- Changed package verification, lifecycle, tool usage, review-code, and audit guidance to describe the section-scoped binding format and advisory routing.

### Fixed
- Fixed State Binding grammar handling so assigned Slice paths containing binding delimiters fail closed before the helper can emit an unparseable report binding.

## [v1.34.0] - 2026-06-29

### Added
- Added per-feature orphan artifact sidecar branches/worktrees so `.planning/` and `.tasks/` artifacts can stay durable without entering code branch history.
- Added root-aware `sliceproof.py` artifact-root/code-root handling for sidecar stores and deliverable-matrix file evidence.

### Changed
- Changed Conceptualize, implementation planning, implementation, review, audit, worktree, and release guidance to carry explicit artifact-root/code-root semantics.
- Changed sidecar lifecycle guidance to require checkpoint-only pushes and exact post-merge cleanup approval without merging artifact refs into deliverable branches.

## [v1.33.1] - 2026-06-25

### Added
- Added banner examples for readable ASCII and SVG README hero patterns so `readme-polish` can adapt user-supplied banner styles into legible repository front doors.

### Changed
- Changed `readme-polish` banner guidance to prioritize readable wordmarks, high contrast, short taglines, and a lazily loaded banner reference only when banner work is requested.

## [v1.33.0] - 2026-06-25

### Added
- Added package deliverable-completeness matrices and a `validate-package-complete` helper so package verification binds Slice and verification-expectation obligations to concrete evidence before packages are marked complete.
- Added upstream requirement-completeness challenges in Conceptualize, implementation planning, and plan review so agents explicitly ask what expected requirements, edge cases, defaults, or failure modes are missing before work packages are written.

### Changed
- Changed package lifecycle, implementation, review-code, and audit guidance so package verification is the primary semantic deliverable gate and final audit reconciles matrix completeness and freshness as a skeptic backstop.
- Changed planning and verification guidance to apply proportional post-gate refresh decisions based on impacted surfaces instead of file-type assumptions.

### Fixed
- Fixed matrix validation gaps so report-controlled worktree paths, non-exact interface dispositions, and unlabeled verification-output anchors cannot falsely pass package completion.

## [v1.32.1] - 2026-06-24

### Changed
- Changed `readme-polish` so Repository Polish Contracts can include GitHub and GitHub Enterprise repository metadata updates for About/description, website URL, topics/tags, and social preview handling.

## [v1.32.0] - 2026-06-24

### Added
- Added `readme-polish`, a README-front-door skill for creating or polishing a single repository README with an explicit checklist contract before README or banner writes.

### Changed
- Changed `conceptualize` so agents derive new concept slugs autonomously and ask about slug selection only when explicitly authorized or blocked by path-safety/collision concerns.
- Changed `diagnose-and-fix` to require evidence-confirmed root causes or explicit named blockers, keeping falsifiable hypotheses internal instead of presenting hedged likely causes as findings.
- Changed `skill-authoring` guidance to keep skill frontmatter descriptions concise, routing-only, and free of workflow detail or long trigger catalogs.


## [v1.31.3] - 2026-06-22

### Changed
- Changed `diagnose-and-fix` so diagnosis reports select one recommended route and ask approval for that route instead of asking users to choose the fix strategy.
- Changed localized bugfix delivery guidance to resolve implementer model preferences, require `review-code` before delivery claims, and push reviewed bugfix branches when approved.
- Changed worktree bugfix and release guidance to use approved `<base-branch>` and `<target-ref>` placeholders instead of hardcoding `main` for generic hotfix and cleanup flows.

### Fixed
- Fixed worktree bugfix and hotfix guidance that could imply committing before clean `review-code` verification.

## [v1.31.2] - 2026-06-22

### Changed
- Changed the release workflow so every contracted base-branch push is followed by local/remote base sync verification before tag creation, GitHub release publication, or cleanup.

## [v1.31.1] - 2026-06-22

### Changed
- Changed `diagnose-and-fix` so approved localized fix implementation is delegated to a fresh Fix Implementer sub-agent bound to the approved worktree, diagnosis packet, and regression plan.

## [v1.31.0] - 2026-06-22

### Added
- Added `diagnose-and-fix` as the single maintained issue diagnosis and bug-fix workflow, with structured evidence reporting and explicit approval before production-code changes.

### Changed
- Changed issue and `fix this` handling so agents diagnose first, route approved localized fixes through worktree isolation, and escalate broad or risky fixes to implementation planning.
- Replaced the old `spike-and-fix` skill path and documentation references with `diagnose-and-fix`.

## [v1.30.2] - 2026-06-22

### Changed
- Changed the implement workflow so package agents can install or add dependencies when exact commands and manifest or lockfile paths are approved in the Execution Contract, while unapproved dependency or service changes still stop the workflow.

## [v1.30.1] - 2026-06-21

### Fixed
- Fixed Semgrep setup guidance so agents ask before installing a missing local `semgrep` executable with `uv tool install semgrep`, and never install it during scan execution.

## [v1.30.0] - 2026-06-21

### Added
- Added optional privacy-first Semgrep validation for Super Developer workflows, using local helper-owned scans, task-scoped raw/summary evidence, and bounded finding views instead of raw JSON prompt dumps.
- Added falsifiable interface contracts to the planned-feature workflow: interface-bearing requirements are captured as exact, checkable obligations with explicit forbidden behaviors during conceptualization, carried through planning, and actively falsified at package verification and final audit, so vague requirements can no longer pass review while implemented incorrectly.

### Changed
- Changed model preferences so first-run creation writes every supported role key under `.superdeveloper/preferences.yml`, with the local preference file ignored by git.
- Changed planned-feature planning, implementation, review, and audit guidance so Semgrep opt-in, helper-only scans, advisory findings, and evidence freshness are handled through explicit local contracts.
- Changed skill-authoring guidance to reduce duplicate facts and file-role restatements while preserving safety-critical command/path repetition at lazy action points.

## [v1.29.10] - 2026-06-11

### Changed
- Changed implementation planning so work packages identify externally observable surfaces and verify audience-appropriate language without leaking Super Developer planning terms into delivered outputs.

## [v1.29.9] - 2026-06-10

### Changed
- Changed implementation planning so the skill delegates artifact drafting to a fresh planner using a compact planner-agent contract instead of drafting planning artifacts inline.
- Changed skill-authoring guidance so direct skill invocation remains the eager default while orchestrator/worker delegation details load only when that pattern is needed.

## [v1.29.8] - 2026-06-10

### Changed
- Changed release workflows so `prepare-only` integrates feature branches into the base branch, keeps changelog entries under `Unreleased`, pushes the base branch, and cleans up exact feature refs without creating tags or GitHub releases.
- Changed implement execution contracts so non-force pushes of the exact `feature/<feature>` ref are covered by default after integrated readiness while target/main pushes remain separate approvals.

## [v1.29.7] - 2026-06-09

### Changed
- Changed Conceptualize Slice capture so agents preserve implementation-shaping discussion details through a completeness rubric while keeping routine faithful captures low-friction and reserving user input for product decisions.

## [v1.29.6] - 2026-06-08

### Changed
- Changed package verification freshness rules so committed package states are reviewed once and binding-only report metadata refreshes no longer rerun semantic verification when reviewed inputs are unchanged.
- Clarified audit readiness so exact package commit report bindings remain valid after integration when ancestry and post-merge freshness prove the package state was unchanged.

## [v1.29.5] - 2026-06-07

### Changed
- Clarified Super Developer skill handoff instructions so downstream planning, spike, review, audit, and repair workflows require fresh Skill-tool or sub-agent invocations instead of inline execution.
- Changed the skill-authoring audit helper so every invocation enforces strict budget checks, even when `--strict` is omitted.

## [v1.29.4] - 2026-06-06

### Changed
- Improved the Super Developer Development Quality Contract with established principle grounding, maintainability and design-quality guidance, brownfield discipline, and material-risk calibration for planning, review, and audit workflows.

## [v1.29.3] - 2026-06-06

### Changed
- Changed Conceptualize handoff rules so sessions must create at least one Slice before handoff or planning instead of allowing Index-only handoffs.


## [v1.29.2] - 2026-06-06

### Fixed
- Fixed `skill-authoring` frontmatter so plugin skill loading no longer fails on malformed wrapped YAML descriptions.

### Added
- Added a skill-local `audit-skill.py` helper for deterministic skill frontmatter, metrics, local-link, and reference-budget checks.

## [v1.29.1] - 2026-06-06

### Fixed
- Fixed plugin and marketplace version metadata so installed plugin refreshes report the released version.

## [v1.29.0] - 2026-06-06

### Added
- Added a Slice-first planned-feature workflow built around Markdown Slice sources of truth, work-package Markdown assignments, Markdown package proofs, and the `sliceproof.py` helper.
- Added package verification and final-readiness artifacts that bind package proofs, reviewer reports, worktree state, and final validation.
- Added `skill-authoring` guidance for progressive disclosure, reference economy, density budgets, and authoring checks.
- Added release-specific contract, changelog, release-note, and git-safety references.

### Changed
- Reworked Super Developer skills around the Slice-first pipeline, clearer approval gates, and fewer stronger references.
- Changed planned-feature implementation to use `wp/<feature>/<WP-ID>` package branches, isolated package worktrees, and orchestrator-owned integration gates.
- Tightened final code review and audit contracts around integrated feature state, package coverage evidence, fix-verification closure, and non-bypassable proof/report requirements.
- Updated README docs to explain the Slice-first workflow and current skill surface.

### Fixed
- Hardened Slice proof validation against placeholder approvals, unassigned Slice claims, stale evidence, and bypassed proof closure.
- Fixed package verification report binding so reports must match proof digest, reviewed worktree state, package assignment, and verification output.
- Restored review-code safety contracts for global integration review, semantic big-diff batching, and dirty proof/report handling.

### Removed
- Removed legacy `taskctl.py`, rich JSON proof/task-state helpers, and the old validate-tasks-json workflow.
- Removed the unused tasks dashboard skill.
- Removed stale fragmented references and report templates superseded by consolidated Slice-first skill references.
