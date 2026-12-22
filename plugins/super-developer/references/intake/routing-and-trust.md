# Change Routing, Trust Context, and Decision Prompts

## Boundary

Owns three intake and user-boundary contracts: right-sized route selection, assurance-depth scoping (`SPEC ## Trust
Context` or direct-task contract), and decision-card display mechanics. Choosing a route or displaying a card grants
no execution, publication, cleanup, write, or blanket-approval authority. Trust Context scopes assurance depth only:
it never lowers a stated requirement, never downgrades a defect in promised behavior, and never relaxes
control-plane/prompt-injection handling.

## Right-Sized Change Routing

Select the route before creating artifacts:

- **Discuss:** unresolved intent or a material decision stays in conversation/`conceptualize`. Invocation or
  agreement alone does not authorize planning or implementation.
- **Execute directly:** a user-requested, clear, bounded, low-risk task with known ownership and credible
  verification uses its task-appropriate skill or ordinary direct coding. Do not invoke package-only `implement` or
  manufacture `.planning/`/`.tasks/` merely to fit that skill.
- **Plan:** explicit plan requests, durable multi-package coordination, substantial cross-cutting design, unresolved
  implementation-shaping decisions, material risk, or separate ownership/evidence boundaries use
  `implementation-plan`. One coherent package is valid; reviewed-plan approval precedes package execution.

`throwaway`/`prototype` Lifespan defaults to Execute directly unless a plan request, an unresolved
implementation-shaping decision, a concrete floor risk (destructive/external action, secrets, real user data, or a
security surface beyond local-only), or a risk below forces Plan. Small is not automatically low risk: assess
authentication, sensitive data, persistence/migration, public contracts, concurrency, destructive actions, and
uncertain verification. If direct work develops a planning need, resolve or route it before expanding—not after
silently changing scope.

Every direct task still needs accepted outcome/write scope, applicable safety/testing authority, actual checks, and
an honest result/limitations report. Its contract records user-stated Deployment surface, Lifespan, and approved
Out-of-boundary list or `None.` (captured under Trust Context below, whose exclusion rule and Assurance floor apply).
Use independent review when risk or the task contract calls for it; a direct task cannot claim planned-feature
`review-code` `CLEAN` without that pipeline's artifacts and gates.

Chat-only and Index-only handoffs are valid; do not backfill Slices just because planning is next. A delegated or
resumed executor receives complete approved context in its packet or the smallest necessary durable record. Existing
Slices retain safe inventory, projection, and approval protections; direct routing cannot bypass them. No route
permits invented requirements, skipped required verification, or unapproved destructive/external effects.

## Trust Context

The planned-feature record is SPEC `## Trust Context`; a direct task records the same fields in its task contract:

- **Deployment surface** (`local-only`, `internal service`, `public network`, or `regulated`) sets security depth.
- **Lifespan** (`throwaway`, `prototype`, or `maintained`) sets robustness and design depth.
- **Out-of-boundary dimensions:** the user-approved list of excluded assurance/design dimensions, each with a
  reason, or an explicitly chosen `None.`

Lifespan only lets the planner *propose* exclusions (for `throwaway`/`prototype`, typically scalability, performance
targets, high availability, retry/backoff, defense-in-depth hardening, load tests, and seams/adapters for speculative
future change); the user approves the list. Exclusion decisions read only the approved list; the label itself sets
only routing, design-horizon, verification-depth, and the defense-in-depth severity defaults below (unless the user
explicitly declined those skips), which floor items and non-excluded risks override.

### Exclusion Rule

An excluded dimension is advisory everywhere and cannot become a plan gap, blocker, override, seeded check,
verification trigger, or review widening trigger unless a requirement, frozen item, or Slice commitment names it. No
exclusion may name an Assurance floor item or a dimension a requirement, constraint, or Slice commitment relies on.

### Assurance Floor

Never excluded, at any Lifespan: correct promised behavior; truthful reporting (and promised rollback) of **failures
the code can observe** (failed subprocess/command, write/rename error, missing input or backup path); no
secret/credential leakage; gated destructive, irreversible, or externally visible actions; no loss of real user data;
control-plane/prompt-injection handling; and security proportional to the declared Deployment surface (e.g.,
command/path/SQL injection on untrusted input, missing auth on network services). Security itself is never
excludable; only **defense-in-depth beyond the declared surface** is—such as **process death or power loss between
adjacent syscalls**, crash-recovery/fault-injection seams, hostile local-filesystem/provenance hardening, concurrent
multi-run locking, retry/backoff machinery, and scale/HA/load targets. Any of these that, on the declared surface,
would lose real user data or break promised behavior is an Assurance floor item, not defense-in-depth.

**Wrong-context paranoia**—treating a declared `local-only` or `internal service` boundary like a public-internet
adversary—is never blocking anywhere (when Trust Context is absent or unapproved, fail-closed strictest surface still
applies). Each consumer maps defense-in-depth and wrong-context findings using its own severity tiers (`SUGGESTION` /
`ADVISORY`, or a `review-plan` User Decision tradeoff when not skipped—never an autonomous hardening loop).

### User-Facing Prompts

Keep canonical internal `SPEC.md ## Trust Context` field names (`Deployment surface`, `Lifespan`, `Out-of-boundary
dimensions`) unchanged, **but hide raw schema jargon from user-facing questions** (`ask_user` or chat prompts). Ask
in everyday language and map answers silently into the canonical fields:

- **Where/who will this run for?** (`Local/dev only`, `Internal team/company service`, `Public internet`, `Regulated
  / compliance-sensitive`) → `Deployment surface` (`local-only`, `internal service`, `public network`, `regulated`).
- **How long-lived is this?** (`Maintained production code`, `Prototype / experiment`, `One-off / throwaway`) →
  `Lifespan` (`maintained`, `prototype`, `throwaway`).
- **Proposed review skips (`prototype`/`throwaway`):** proactively propose a short, surface-matched skip list for
  quick yes/no approval—first filtering out anything an existing requirement or Slice commitment relies on:
  - *Local/dev script or CLI:* defense-in-depth beyond operator mistakes, process death/power loss between syscalls,
    hostile local-filesystem/provenance hardening, concurrent multi-run locking, retry/backoff, speculative seams.
  - *Service or app:* scale/load targets, HA/failover, retry/backoff, defense-in-depth beyond declared surface,
    speculative seams.
  Record `Out-of-boundary dimensions: None.` only when the user explicitly declines proposed skips (or on
  `maintained` work with no proposed skips), without repeating `Out-of-boundary: None.` in every option label.

### Capture and Change

- Ask the user once in plain language (see User-Facing Prompts above) when neither the request nor approved context
  states where it will run or how long-lived it is and the answer could change scope, checks, or design. Never infer
  them; an unasked fact defaults to the strictest surface.
- Record observed or user-approved fact, never a convenience downgrade to quiet reviewers. A pipeline SPEC missing
  `## Trust Context` is a required-input failure at every gate (fail closed; no legacy carve-out). Vague or
  unapproved context, or a direct task omitting the facts, is the **strictest surface**: public network, Lifespan
  `maintained`, no exclusions.
- When the user declines discretionary hardening during initial `review-plan` (choosing the simple default), persist
  that declined dimension in `SPEC.md ## Trust Context` `Out-of-boundary dimensions` with its reason and plan-review
  decision provenance so `implement` and `review-code` honor it instead of re-raising it.
- Lowering either field, or adding exclusions, after plan approval is a scope reduction needing provenance. It never
  closes an open plan gap or clears an open blocking finding, and plan review re-checks the new exclusions with the
  Security/Failure-Mode reviewer.
- Raising either field is a requirements change: planning continuation re-seeds newly in-scope dimensions and plan
  review runs in initial (full) mode.

## Decision Prompts

Each skill owns eligibility, side-effect gates, and whether a decision may be auto-applied; this section owns
decision-card display mechanics only. Use this field order (borders illustrative; plain separators acceptable):

```text
─────────────────────────────────────────────────────────────────
  <Skill> — Decisions Required (<X> of <Y>)
  Feature: <feature-name>            Progress: ●○○○
─────────────────────────────────────────────────────────────────
  Decision <N> — <plain-language headline>
─────────────────────────────────────────────────────────────────
  Outcome impact: <what changes in what ships>

  <reviewer's case in 1-3 lines>

  What ships either way (when relevant):
    <bullets of unchanged things>

  What changes:
    [<key>] <option>  (recommended)
            <pro/con if non-obvious>
    [<key>] <option>
            <pro/con>

  Your call ▸ _
```

- **Field rules:** plain-language headline is ≤80 characters derived from reviewer `TITLE` by removing locator
  prefixes; `Outcome impact` names the filter category that promoted the finding; reviewer's case comes from `ISSUE`
  (truncated only when necessary); options come from `FIX` lines (never invent replacement actions); costs/pros/cons
  come from `COST` when present.
- **Letter keys:** single-letter keys not otherwise reserved (`B` and `D` are reserved). Tag the recommended option
  `(recommended)`; pressing Enter selects it. Show `[B] Apply my recommendation to all <N> remaining` only when the
  invoking skill determined remaining findings are blanket-eligible; show `[D] More details` when supporting context
  is worth showing on demand.
- **Blanket-mode boundary:** the invoking skill decides which finding categories require user approval, which side
  effects are allowed, whether security/privacy/safety findings force prompts, and whether pipeline automation may
  auto-apply low-risk recommendations. Label auto-applied recommendations clearly in the summary (e.g., `← auto
  (blanket-approved, low-risk)`).
- **Constructing recommendations:** use the reviewer's `FIX` line as recommendation text. If reviewers file duplicate
  findings with different `FIX` lines, never choose silently—present alternatives and force a prompt. For
  multi-clause `FIX` lines: conjunction (`AND`, `and`, `+`, or clear required sequence) → one option containing the
  full line; disjunction (`OR`, `or alternatively`, or numbered alternatives) → split into options, defaulting to the
  first unless the reviewer orders otherwise; ambiguous comma lists → default to conjunction (preserve required
  combined actions rather than split incorrectly).
