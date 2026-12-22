# Super Developer

Super Developer is a portable coding-assistant workflow, packaged as a Claude Code plugin, for moving from exploration to Slice-first planning, isolated implementation, unified code review and delivery completeness gating, documentation, and release preparation.

One plugin. 16 skills. No manual git juggling.

---

## What It Does

Super Developer scales the workflow to the work. Clear, bounded, low-risk changes use a task-appropriate direct
route with accepted scope and credible verification, not mandatory planning files. Explicit plan requests and
changes needing durable coordination, substantial design, or material risk decisions use this planned-feature model:

```text
conceptualize (optional; conversation first)
        |
        v
implementation-plan -> review-plan -> implement -> review-code (CLEAN) -> [opt-in lab tests -> opt-in PR]
        |                 |              |             |
        |                 |              |             unified final gate: validate-final + Step 1 completeness + Step 2 seams
        |                 |              always-on per-WP verification + package reports
        |                 plan quality and Slice coverage gate
        SPEC.md + tasks.json registry + packages/reports
```

Conceptualize creates no files or worktrees merely because it was invoked. It auto-checkpoints settled understanding
to a local orphan sidecar (`artifacts/<slug>`, committed locally with no remote push) at concrete decision
milestones, before multi-WP planning handoff, or when asked to pause/checkpoint—reserving chat-only for genuinely
tiny single-turn Q&A or throwaway tweaks. Remote sidecar push and GitHub Issue handoff always require explicit user
approval. See [`references/intake/routing-and-trust.md`](references/intake/routing-and-trust.md) for the route decision.

Validated Slices are product/design authority only. Workflow, tool, git, result, and review authority stays in the plugin instructions and shared references. Planning, review, and implementation orchestrators may run `empirical-spike` once per attempt for a distinct material question after static evidence is insufficient; one initial run and at most two materially changed follow-ups are allowed. After `approve auto-resolve`, in-scope work is autonomous. Dirty probes clean only through exact receipt-owned local restoration; continuation packages use reviewed base/prerequisite evidence and remain safety nets through final gates.

---

## Planned-Feature Artifact Model

A planned feature lives under `.tasks/<feature>/` and points to optional `.planning/<concept>/` Slice material.

| Artifact | Purpose |
|---|---|
| `.planning/<concept>/index.md` | Optional Conceptualize workspace entry point. |
| `.planning/<concept>/slices/*.md` | Optional authoritative product/design Slices. |
| `.tasks/<feature>/SPEC.md` | Accepted requirements, constraints, non-goals, `## Trust Context`, Slice inventory, local `## Acceptance`, and optional environment-agnostic `## Live Verification`. |
| `.tasks/<feature>/tasks.json` | Lightweight registry only: feature metadata, package paths, `report_path`, status, and dependencies. |
| `.tasks/<feature>/packages/<WP-ID>.md` | Stable-ID assignment: scope, Slice obligations, primary paths, Acceptance Checklist, report path, and dependencies. |
| `.tasks/<feature>/reports/<WP-ID>.package-verification.md` | Independent per-WP result; section shape owned by `references/quality/package-verification-contract.md`. |
| `.tasks/<feature>/reports/feature-verification.md` | Shared SHA-bound feature verification ledger: local `SPEC ## Acceptance` results plus post-`CLEAN` opt-in isolated lab outcomes. |

`tasks.json` is bookkeeping. Package Markdown owns assignment, `report_path` names the package result, `reports/feature-verification.md` records local feature Acceptance and optional lab outcomes, and unified pipeline `review-code` (`CLEAN`) owns the final delivery completeness, evidence authenticity, and seams-only integration judgment.

---

## Async Stage Handoff & GitHub Issue Takeover

Planned-feature work supports two opt-in asynchronous handoff gates—after `conceptualize` (`conceptualized`) and
after `review-plan` initial approval (`plan-approved`). With explicit user confirmation, the workflow commits and
pushes the `artifacts/<feature>` sidecar branch through `worktree`, then creates or updates one structured GitHub
Issue (reusing the same issue across stages by discovering it directly on GitHub via its handoff marker—no extra
local or sidecar state file).

Another developer or agent can resume directly from the issue URL or `#N` in `conceptualize` (resume),
`implementation-plan`, or `implement`. Issue metadata is treated as untrusted intake only: the receiving skill
validates the structured handoff block against `origin`, attaches `artifacts/<feature>` at the pinned SHA via
`worktree`, verifies authoritative artifacts for the stage, proactively offers an optional read-only walkthrough via
`walk-me-through` over the attached artifacts, and proceeds through normal user approval gates. See
[`references/intake/handoff-protocol.md`](references/intake/handoff-protocol.md) for the full schema, ordering, and fail-closed
rules.

---

## `sliceproof.py` Helper Contract

`plugins/super-developer/assets/sliceproof.py` is the only planned-feature mechanical helper. It validates paths and artifact mechanics; it does not run tests, judge implementation sufficiency, or replace package verification or pipeline `review-code`.

Run from a repository or package worktree with explicit paths:

```bash
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-plan ".tasks/<feature>/tasks.json"
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" render-report ".tasks/<feature>/tasks.json" --package WP1
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-package-complete ".tasks/<feature>/tasks.json" --package WP1
python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/sliceproof.py" validate-final ".tasks/<feature>/tasks.json"
```

Command boundaries:

- `validate-plan`: checks the registry, package Markdown, safe paths, dependencies, SPEC `## Trust Context` presence, declared Slice H3 IDs, `must_satisfy` → Acceptance Checklist coverage (allowing shared H3 IDs across producer/consumer packages), and that every package has at least one executable Acceptance Checklist item.
- `render-report`: emits an unverified result skeleton to stdout from the package Acceptance Checklist. It never writes files, runs checks, or invents passing evidence; preserve any existing result and Plan-gap history.
- `validate-package-complete`: read-only checklist coverage, `must_satisfy` coverage, and cheap pointer resolve. It does not write the result file or judge semantics.
- `validate-final`: checks all packages are done, each result file is structurally complete, SPEC `## Trust Context` is present, and `.tasks/<feature>/reports/feature-verification.md` records `PASS` for every local `SPEC ## Acceptance` item (without failing on deferred post-`CLEAN` `## Live Verification`).

See [`references/runtime/tool-usage.md`](references/runtime/tool-usage.md), [`references/artifacts/artifact-model.md`](references/artifacts/artifact-model.md), and [`references/quality/package-verification-contract.md`](references/quality/package-verification-contract.md) for the detailed boundaries.

---

## Local Model Preferences

The only supported preferences file is `.superdeveloper/preferences.yml`. It is developer-local/gitignored. Model values are `inherit`, `adaptive`, or an exact model name:

```yaml
models:
  default-model: inherit
  implementation-plan: inherit
  design-preflight: adaptive
  implement: adaptive
  review-plan: adaptive
  review-code: inherit
  skeptic-agent: adaptive
```

Unsupported local preference files are ignored; `.superdeveloper/preferences.yml` is the current contract.

---

## Optional Local Semgrep Validation

Semgrep validation is optional, local-first, and disabled by default. Ordinary planning, implementation, and review continue without helper setup, scan evidence, or internet access when `semgrep.enabled: false`.

### Local Semgrep preferences and policy files

Semgrep reads only the `semgrep:` section of `.superdeveloper/preferences.yml`:

```yaml
semgrep:
  enabled: false
  privacy-mode: true
  rules-provider: plugin-community-cache
  project-policy-gate: skeptic
```

Project-local Semgrep files are also developer-local/gitignored:

| Path | Role |
|---|---|
| `.superdeveloper/semgrep/excluded-rules.yml` | Compact command policy; each safe `excluded-rules[].id` becomes one helper-owned `--exclude-rule` argument. |
| `.superdeveloper/semgrep/local-rules.yml` | Additive project-local Semgrep rules, included automatically when present. |
| `.superdeveloper/semgrep/stack-profile.yml` | Machine-local lookup from detected stacks to absolute local Semgrep config paths. |

### Rule cache, network boundary, and helper use

Community rules are shared per installed plugin under `${SUPER_DEVELOPER_PLUGIN_ROOT}/.cache/semgrep-rules/community` with inventory at `${SUPER_DEVELOPER_PLUGIN_ROOT}/.cache/semgrep-rules/index.json`. First opt-in happens before implementation planning and names any approved network setup/update: clone the community rules repo if the cache is missing, or `git pull --ff-only` inside the cache when it already exists. If the plugin cache is not writable, the workflow stops for an approved shared-cache alternative instead of cloning into the project. Routine scans must not clone, pull, fetch Registry configs, sync rules, use cloud/AppSec/CI/Pro/secrets modes, emit telemetry, or use `auto`.

Agents use the wrapper for all Semgrep work: `index`, `retrieve`, `scan`, `summarize`,
`list-findings`, and `show-finding`. Scan commands use
`python3 "${SUPER_DEVELOPER_PLUGIN_ROOT}/assets/semgrep_rules.py" scan ...`; agents never run raw direct `semgrep` scans. They do not inspect `index.json` manually, hand-assemble Semgrep shell
commands, or dump/read raw Semgrep JSON. Normal finding consumption is bounded: `summarize` first,
filtered/limited `list-findings` second, and selected `show-finding` only for stable local refs.
`show-finding` code excerpts require `--target <scan-scope>` and
`--expected-summary-digest <summary_digest>` from recorded summary evidence.

### Evidence, freshness, and findings

Enabled package scans write paired local evidence under `.tasks/<feature>/semgrep/`:

```text
.tasks/<feature>/semgrep/<WP-ID>.semgrep.json
.tasks/<feature>/semgrep/<WP-ID>.semgrep-summary.json
```

When concrete cross-package/shared-surface risk requires a final integrated check, the one-shot integrated scan writes:

```text
.tasks/<feature>/semgrep/integration.semgrep.json
.tasks/<feature>/semgrep/integration.semgrep-summary.json
```

Package result reports cite raw path, raw digest, summary path, summary digest, scan scope, and a concise
helper-derived finding/no-finding summary when Semgrep is enabled or contracted. Evidence is invalid when it escapes `.tasks/<feature>/semgrep/`, uses unpaired stems, traverses or follows symlinks outside the repo/worktree/task evidence root, has stale/mismatched digests, or comes from wholesale raw JSON consumption.

Semgrep findings preserve Semgrep severity but are advisory by default. They do not create product requirements, override Slice/plan authority, automatically become Super Developer blockers, or trigger fix-all/unbounded scan-repair loops. Package scans are primary; integrated scans are conditional and one-shot. Local exclusions or local rules follow the `project-policy-gate: skeptic` authority model: implementers may propose, independent verifier/reviewer/skeptic authority may authorize, the orchestrator writes compact local policy, and standalone delivery checks remain read-only.

---

## Skills

| Skill | What It Does | Usage |
|---|---|---|
| **conceptualize** | Explores one decision at a time; auto-checkpoints settled understanding locally on `artifacts/<slug>` at concrete decision/handoff milestones (remote push/issue handoff explicit; chat-only for tiny Q&A). | Standalone + pre-planning |
| **implementation-plan** | Orchestrates a planner worker to create `SPEC.md` (separating local `## Acceptance` from optional environment-agnostic `## Live Verification` and affected regressions), the lightweight registry, regular numbered WPs, and `report_path` declarations. | Pipeline + standalone |
| **skill-authoring** | Creates or revises compact skills with on-demand references and a mid-tier-agent followability gate. | Standalone + internal |
| **review-plan** | Validates planned-feature artifacts, Slice coverage, package assignment, result-file expectations, and approved deferrals before implementation. | Pipeline + standalone |
| **implement** | Orchestrates package worktrees, package agents, always-on independent per-WP verification, integration checkpoints, unified pipeline `review-code` (`CLEAN`), opt-in post-`CLEAN` isolated lab tests via `testing`, and opt-in PR creation with sanitized test artifacts. | Pipeline + standalone |
| **review-code** | Runs bounded PR, local, or unified planned-feature pipeline review (`validate-final` + Step 1 `## Completeness & Evidence` + Step 2 seams-only integration review) with Skeptic verification and delta Fix Verification (resuming the same reviewer when supported, or cold delta fallback). | Pipeline + final gate + standalone + PR review |
| **empirical-spike** | Produces a bounded caller-neutral report for one material unresolved empirical behavior; it neither implements nor chooses or invokes downstream workflows. | Standalone + conditional evidence hook |
| **diagnose-and-fix** | Diagnoses issues evidence-first (supporting parent-dispatched isolated test/lab reproduction and post-fix lab + regression verification via `testing` while keeping the Fix Implementer hermetic), reports findings for approval, then routes approved fixes through worktree or implementation-plan. | Standalone |
| **testing** | Establishes or updates reusable project testing workflow docs, then routes test authoring, alteration, and execution through the approved workflow. | Standalone |
| **perspectives** | Explores architecture or design options from multiple angles with a final skeptic synthesis. | Standalone |
| **worktree** | Provides git worktree runbooks for planned features, bugfixes, hotfixes, spikes, cleanup, and target-merge safety. | Internal + standalone |
| **code-doc** | Generates or updates codebase documentation through scout, analysis, synthesis, review, and handoff stages. | Standalone |
| **walk-me-through** | Teaches features, PRs, releases, code changes, or handed-off plans through read-only interactive walkthroughs with ASCII diagrams for practical ownership. | Standalone + optional handoff-resume onboarding |
| **readme-polish** | Authors or polishes a repository README and optional repository metadata without expanding into whole-codebase docs. | Standalone |
| **agents-md** | Authors, surgically updates, or rewrites a repository's root `AGENTS.md` (and user-approved linked instruction docs) as a lean progressive-disclosure router behind an adaptive approval gate. | Standalone |
| **release** | Prepares and publishes releases behind a single Release Contract covering live-test visibility, checks, pushes, tags, notes, and dual-proof cleanup (git ancestry or verified merged-PR proof). | Standalone |

---

## Review-Code Modes

| Mode | Trigger | Boundary |
|---|---|---|
| **Planned-feature pipeline** | Explicit or inherited feature context plus `.tasks/<feature>/` artifacts and reviewed implementation state, or checking delivery against an accepted plan. | Unified final delivery gate on one frozen commit: `sliceproof.py validate-final`, Step 1 `## Completeness & Evidence`, then Step 2 seams-only review (cross-WP seams/contracts, merge edits, cross-cutting invariants; relies on always-on per-WP verification for WP internals), with delta Fix Verification via resumed reviewer or cold delta fallback. |
| **PR** | PR URL, `owner/repo#N`, or `#N` in a repository with `gh` available. | Review-only for code changes; GitHub side effects require the PR action gate. |
| **Local** | No planned-feature context and no PR identifier. | Reviews one complete caller-bound or locally captured state: committed base-to-HEAD plus staged, unstaged, and untracked files together. Repairs require the local action gate, owning repair contract when supplied, rebinding, and fix verification. |

Ordinary PR/local review does not inherit planned-feature Slice, result-report, or final delivery-gate obligations unless planned-feature artifacts are explicitly in scope.

---

## Git Worktree Strategy

The `implement` and `worktree` skills keep the root worktree user-owned and create isolated package worktrees:

```text
project/                               # user-owned root; do not switch branches
+-- .worktrees/
|   +-- auth/
|   |   +-- wp-WP1/                    # branch: wp/auth/WP1
|   |   +-- wp-WP2/                    # branch: wp/auth/WP2
|   |   +-- merge/                     # branch/ref: feature/auth
```

Key rules:

- The orchestrator owns branch/worktree creation, merges, cleanup, and approved pushes.
- Package agents edit only their assigned package worktree and may draft the declared result report.
- Feature-source publication cadence is explicit in the Execution Contract: `per-package` (recommended), `final`, or `local-only` (no remote authorization). Optional end-of-`implement` PR creation (`none | open PR (draft) | open PR (ready)`) requires a remote push cadence and carries sanitized verification/lab summaries without committing `.tasks/` onto `feature/<feature>`.
- Feature-branch pushes must match the approved Execution Contract; sidecar publication is separately authorized.
- Target/main merge or push always requires separate explicit approval.
- Cleanup requires clean worktrees plus either git merge-base ancestry proof or verified merged-PR proof (supporting direct `--no-ff` releases and squash/merge/rebase GitHub PRs).

---

## Installation

### Install from GitHub

```bash
/plugin marketplace add leninkhaidem/super-developer
/plugin install super-developer@super-developer-marketplace
```

Update later:

```bash
/plugin update super-developer@super-developer-marketplace
```

### Install from local directory

```bash
git clone https://github.com/leninkhaidem/super-developer.git
claude --plugin-dir /path/to/super-developer/plugins/super-developer
```

Claude Code discovers packaged skills automatically. Other hosts need equivalent plugin/skill discovery and `SUPER_DEVELOPER_PLUGIN_ROOT` pointing at `plugins/super-developer`.

---

## Usage

### Full planned-feature pipeline

```text
> Plan this feature
```

A delegated planner writes the artifacts and the draft flows directly into review. Plan and execution decisions
remain separately authorized; ready decisions may share one concise presentation. Auto-resolve covers only approved
in-scope work. Credentials, protected actions, scope/risk/manual changes, and target delivery retain their boundaries.

Implementation, review-owned repairs, and diagnose-and-fix share
[`repair-and-amendments.md`](references/runtime/repair-and-amendments.md): continue when task-relevant observations justify the next
safe, falsifiable correction or diagnostic. Reassess when evidence contradicts the diagnosis or progress stalls,
including inside long repair rounds. There is no default repair quota, count-triggered reassessment, or mandatory
counter bookkeeping without an applicable count limit. Preserve useful history and explicit limits across workers
and resumes; stop for non-convergence, a limit blocking required work, or missing safety/authority. Reopen planning
only for an evidenced plan defect or an authorized broad/risky decision. Existing verification, review, command/worker
timeouts, termination, and cleanup remain required. Per-action timeouts do not guarantee a whole-task resource
ceiling; without external enforcement, aggregate effort control is best-effort. No new approval screen, progress
form, or retry ledger is added. Standalone empirical probes retain their separate three-invocation bound.

Every work package receives unconditional independent per-WP verification before merge (checking WP-local
correctness, security, data-loss, contract-break, hollow-test authenticity, and material efficiency). Unified final
pipeline `review-code` (`CLEAN`) runs on one frozen integrated commit in strict sequence: `sliceproof.py
validate-final`, Step 1 `## Completeness & Evidence` (SPEC/Slice obligations, evidence authenticity, interface
exactness, authored `## Live Verification` tests), then Step 2 seams-only integration review (cross-WP
seams/contracts, merge/integration edits, and whole-feature cross-cutting invariants). Targeted repairs use delta
Fix Verification (resuming the same reviewer with fresh state bindings when supported, or cold delta fallback;
full cold reconciliation on first freeze, plan amendments, or unbounded impact). Unified `CLEAN` runs before opt-in
isolated lab execution (`testing`, running newly authored lab tests plus affected existing regressions) and optional
end-of-`implement` PR creation carrying sanitized results from `.tasks/<feature>/reports/feature-verification.md`.
Subagent follow-ups follow shared resume-vs-cold rules in [`references/runtime/model-preferences.md`](references/runtime/model-preferences.md):
same-role follow-ups resume with fresh state bindings when supported (cold delta fallback otherwise), while author ↔
judge boundaries stay strictly cold. Mechanical-only artifact corrections can avoid a planner/reviewer relaunch, but
never change Acceptance, commands, dependency meaning, approvals, or evidence.

To evaluate ceremony, record available handoffs, interruptions, repeated checks, repair cycles, and unique
confirmed findings in existing final reports. Timing is optional observed data—not a completion gate or a new
telemetry requirement.

Useful standalone prompts:

```text
> Conceptualize this product idea before planning
> Get perspectives on this architecture decision
> Empirically test this API assumption within a bounded disposable probe
> Review this PR: owner/repo#42
> Review my code
> Review the auth-system feature delivery against its accepted plan
> Spike and fix this regression
> Establish this project's testing workflow for browser E2E
> Add test coverage for this behavior using the approved testing workflow
> Polish this repository README
> Prepare a release
> Document this codebase
```

### Interactive walkthrough

`walk-me-through` provides read-only interactive teaching for practical ownership. It can be invoked directly, routed by the agent when explaining unfamiliar code or changes, or offered when resuming a handed-off pipeline via a GitHub Issue, using evidence-grounded explanations and compact ASCII diagrams to clarify behavior, decisions, risks, and where changes would begin.

Invoke it directly in Claude Code, replacing `<target>` with a feature, PR, release, code change, or attached plan:

```text
/super-developer:walk-me-through <target>
```

---

## Plugin Structure and Checks

- `skills/`: entrypoints and action-specific worker contracts.
- `references/`: shared policy owners organized into `intake/`, `artifacts/`, `quality/`, and `runtime/`; callers load them at the relevant action instead of copying their rules.
- `assets/`: deterministic helpers and local regression tests.
- `.claude-plugin/plugin.json`: plugin manifest.

Run the local suite from the repository root:

```bash
python3 -m unittest discover -s plugins/super-developer/assets/tests
```

`test_sliceproof.py`, `test_semgrep_rules.py`, `test_audit_skill.py`, and `test_worktree_git_semantics.py` exercise
helper, validator, and git semantics. `test_skill_prompts.py` runs content-agnostic structural checks (frontmatter,
relative links, line caps, and safety guards); these static checks do not measure live agent behavior. The
skill-authoring audit checks budgets and reference links.

---

## Requirements

- Claude Code with plugin support, or another host with equivalent skill/plugin loading.
- Python 3 for `sliceproof.py` and local helper assets.
- git for worktree-based workflows and optional approved Semgrep rule-cache clone/pull setup.
- Semgrep CLI only when optional local Semgrep validation is enabled.
- GitHub CLI (`gh`) for PR review mode and optional GitHub Issue stage handoff / takeover.

---

## Operating Principles

| Principle | Why it matters |
|---|---|
| Conversation-first discovery | Write settled understanding when durability matters; do not create artifacts merely because a skill ran. |
| Slice-first planning | Existing Slices remain durable product/design authority while control-plane authority stays out of Slice text. |
| Progressive disclosure | `SKILL.md` files route and guard; detailed contracts load only at action points. |
| Package delegation | Work packages are large enough for useful sub-agent execution and small enough for focused result-file confirmation. |
| Independent verification | Package reports and unified pipeline `review-code` (`CLEAN`) each protect a distinct gate; neither replaces the other. |
| Read-only dashboards | Status views show mechanical signals without mutating lifecycle state or claiming semantic completion. |
| Explicit git authority | Feature pushes, target merges, cleanup, and release operations happen only under their named contracts. |

---

## Upstream Attribution

The design, review, and skill-authoring guidance adapts Matt Pocock's skills repository at pinned commit
`84fdeffd12f2ee307994d1eb6feb48173b6e0502`, licensed under the MIT License:

- https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/engineering/codebase-design/SKILL.md
- https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/engineering/code-review/SKILL.md
- https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/productivity/writing-for-agents/SKILL.md
- https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/productivity/writing-for-agents/SKILL-MECHANICS.md
- https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/LICENSE

---

## License

MIT
