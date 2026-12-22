# Execution Contract

## Boundary

Owns planned-feature execution authorization. Separates the 4-field Core Runtime Contract from the applicable-only
user summary and on-demand mid-run envelopes. Grants no authority by itself.

## Authorization Rules

- Derive fields from reviewed artifacts, safe Slice projections, testing authority, git/remote/worktree state,
  parent-loaded policies (`source-publication.md`, `repair-and-amendments.md`), and user input.
  Approval covers only actions and envelopes visible in the user summary; hidden detail never widens authority, and
  omitted items are strictly unauthorized.
- Plan Approval, Execution Approval, and Publication Approval are separate gates. One presentation may request
  multiple scopes only when each is ready, explicit, complete, and independently labeled and selectable.
- `approve auto-resolve` runs only listed in-contract actions until a stop; `step-by-step` asks before each package
  wave, repair loop, external effect, and final handoff; `abort` cancels. Neither active mode expands the contract.
- Check configured git remotes before rendering `Publication`:
  - **No `origin` remote:** auto-display
    `feature source: local-only (no origin remote configured); no fetch, ls-remote, or push` and omit push-cadence
    and PR menus. Treat repos with only non-`origin` remotes (e.g., `upstream`) as `local-only` unless the user
    explicitly names that remote and approves exact remote, ref, and command.
  - **`origin` exists:** present explicit push choice (`per-package (recommended) | final | local-only`, optional
    named `milestone`) and opt-in PR (`none | open PR (draft) | open PR (ready)`, invalid with `local-only`, bound
    `host`, `owner/repo`, `base`, `head` = `feature/<feature>`, sanitized body — no secrets/creds/PII/internal URLs/
    local paths, never commit `.tasks/` or raw reports; runs at end of `/implement` after final push + lab). Never
    push silently. Remote cadences visibly include catch-up push after unified `review-code` `CLEAN` (before lab) and
    re-push after post-`CLEAN` lab fixes before PR. If declined or offline, record
    `feature source: local-only; no fetch, ls-remote, or push` and `pull request: none`.
- Render conditional external-effect lines ONLY when applicable (omitted = strictly unauthorized):
  - **Isolated lab tests (post-`CLEAN`):** render ONLY when `SPEC.md ## Live Verification` applies. Mark
    **recommended** (never preselected; strictly opt-in): choose a `docs/testing/workflow.md` non-production profile,
    a user-authorized one-off isolated non-production target (or recommend `testing` init if undocumented), or `skip`
    (`Status: not run` + residual risk); never guess or target production. Dispatches new lab + affected regression
    suites via `testing` into `.tasks/<feature>/reports/feature-verification.md`.
  - **Sidecar, Target / Hotfix / Other, Explicit limits:** render ONLY when explicitly requested, in-scope, or
    user-capped. Source, PR, sidecar, target, and planned-hotfix approvals are independent; planned hotfixes use one
    exact `hotfix/<name>` gate and no feature ref.
- Same-requirement continuation/new WP IDs stay covered only inside the visible envelope. Plan amendments cover only
  the shared nonsemantic rule; semantic/authority changes need `implementation-plan` continuation + focused
  `review-plan`. Progress or unused capacity never authorizes scope widening, unchanged retries, or skipped checks.

## Core Runtime Contract

Retain these 4 upfront fields in orchestration context (or existing handoff/resume packets). Never create a new
ledger or dump unsolicited; disclose requested sections on demand before or after approval.

1. **Identity & workspace state:** feature, plan/review provenance, delivery context, artifact/code/project roots,
   base/integration/artifact/package refs (and target ref if in-scope), current SHAs, and fixed worktree paths.
2. **Packages:** WP/report/Notes paths, Slices, obligations, primary writes, dependencies, frozen Acceptance
   Checklists, and blockers/deferrals (every WP runs orchestrator re-run + lightweight per-WP verifier; never
   live/lab).
3. **Commands & write scope:** bound commands and permitted follow-up families (trusted source, cwd, budgets, pass
   signal, termination/cleanup), checks, allowed write roots/patterns, evidence destinations, and testing authority.
4. **Policy & stops:** mode, approved publication/lab/PR policy (sanitization + any approved artifact link target),
   explicit limits if any, root-worktree prohibition, and stop boundaries.

## On-Demand Envelopes

Load and bind an envelope ONLY when triggered mid-run; persist active bindings in handoff/resume state so resume
never drops, widens, or resets them. Invoke sibling skills by exact name; never deep-link private references.

- **Empirical probes:** invoke `worktree` and load `repair-and-amendments.md` via `SKILL.md`. Bind direct ref, base SHA
  before/after creation, clean HEAD/index/status, non-writing index digest, NUL owned tracked/untracked/ignored/
  symlink/process/data manifests, `remote_action=none`, and cleanup proof (local-only: no stage/commit/merge/push/
  reset/stash/clean/force/network). Carry logical IDs, repair/probe history, progress/next strategy, accepted reports
  or `none`, and applicable limits across resume.
- **Continuation packages:** invoke `worktree` and `implementation-plan` continuation (plus focused `review-plan`).
  Bind `BASE_KIND`, `BASE_REF`, `REVIEWED_BASE_SHA`, and prerequisite refs/SHAs; create only from reviewed state.
- **Sidecar / Target / Planned hotfix / Semgrep:** invoke `worktree` and load the owning policy
  (`source-publication.md` or `semgrep.md`) only when triggered.

## Short User-Facing Summary

Present this applicable-only summary with concrete roots, refs, outcomes, and boundaries; consolidate commands by
cadence, describe future in-scope work as bounded patterns, and list external commands verbatim.

```text
Execution approval — <feature> (plan approved separately: <plan/review pointer>)
Changes:
- <WP IDs: concrete behavior and exact primary write paths>
Actions:
- local writes/worktrees: <known paths/refs, bounded patterns, cleanup limits, or none>
- commands & checks: <bound commands/cwds/cadence, follow-up families, pass signals>
Publication:
- feature source: <no origin: local-only (no origin remote configured); no fetch, ls-remote, or push |
  origin: per-package (recommended) | final | local-only + exact origin/ref/cmd + catch-up>
- pull request (end of /implement): <omit without origin; with origin: none | open PR (draft) |
  open PR (ready) — host/owner/repo base<-head; sanitized; invalid with local-only>
[Conditional — render ONLY when applicable; omit when absent (omitted = strictly unauthorized):]
- isolated lab tests (post-CLEAN): <non-prod profile or authorized one-off (recommended) | skip>
- sidecar: <exact command/ref/gate>
- target / hotfix / other: <exact separately authorized action>
- explicit limits: <cap and scope>
Stops:
- <semantic, safety, facts, non-convergence, limit, and publication stop boundaries>
Not authorized: any unlisted push, PR, isolated lab run, sidecar, target/hotfix merge, force, tag/release,
  delete, service/dependency, or destructive action.
Core runtime contract: available before approval on request.
Choose: approve auto-resolve | step-by-step | abort
```

## Post-Approval Rules

1. Record the choice in orchestration handoff; do not re-prompt for listed in-contract actions.
2. Before each action, bind concrete commands/paths/refs (later in-envelope bindings need no new approval once
   recorded before acting) and validate against visible authority, the Core Runtime Contract, and active on-demand
   envelopes; persist triggered envelopes across handoff/resume. Out-of-envelope actions stop or take their owning
   route.
3. Retain a local recovery commit/ref per accepted package; non-due or `local-only` policy runs no network and never
   blocks local integration or downstream readiness.
4. At a due remote gate, run the loaded source-publication push and verify remote SHA == integration `HEAD`. On any
   failure, stop with local safety nets retained.

## Stop if

- Summary boundaries cannot be derived safely, feasibility is unresolved, or plan vs execution approval is unclear
  (an unresolved binding stops that action, not a precise envelope).
- Remote push lacks explicit selection (or a non-`origin` remote lacks explicit remote/ref/command approval); a
  milestone trigger is ambiguous; `open PR` is paired with `local-only` or lacks `host/owner/repo/base/head`
  approval; opted-in lab lacks a non-production profile or user authorization; or catch-up lacks unified pipeline
  `review-code` `CLEAN`.
- Any action, command/write, service/dependency effect, cleanup, or publication exceeds visible scope or lacks
  binding, or package/Slice scope, delivery context, or testing authority is ambiguous.

## Output

Return the applicable-only summary, selected choice, plan-vs-execution state, Core Runtime Contract availability,
active envelopes (if any), testing provenance, covered/excluded effects, source/PR/lab selections, and unresolved
fields.
