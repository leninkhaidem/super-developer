# Trust Context

## Boundary

Owns assurance-depth scoping: what Deployment surface and Lifespan mean, how approved exclusions apply, and the
Assurance floor. The planned-feature record is SPEC `## Trust Context` (template:
`../skills/implementation-plan/references/spec-template.md`); a direct task records the same fields in its task
contract. Trust Context scopes assurance depth only: it never lowers a stated requirement, never downgrades a
defect in promised behavior, and never relaxes control-plane/prompt-injection handling.

## Fields

- **Deployment surface** (`local-only`, `internal service`, `public network`, or `regulated`) sets security depth.
- **Lifespan** (`throwaway`, `prototype`, or `maintained`) sets robustness and design depth.
- **Out-of-boundary dimensions**: the user-approved list of excluded assurance/design dimensions, each with a
  reason, or an explicitly chosen `None.`

Lifespan only lets the planner *propose* exclusions (for `throwaway`/`prototype`, typically scalability,
performance targets, high availability, retry/backoff, defense-in-depth hardening, load tests, and seams/adapters
for speculative future change); the user approves the list. Exclusion decisions read only the approved list; the
label itself sets only routing, design-horizon, verification-depth, and the defense-in-depth severity defaults below
(unless the user explicitly declined those skips), which floor items and non-excluded risks override.

## Exclusion rule

An excluded dimension is advisory everywhere and cannot become a plan gap, blocker, override, seeded check,
verification trigger, or audit/review widening trigger unless a requirement, frozen item, or Slice
commitment names it. No exclusion may name an Assurance floor item or a dimension a requirement, constraint, or
Slice commitment relies on.

## Assurance floor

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

## User-Facing Prompts

Keep the canonical internal `SPEC.md ## Trust Context` field names (`Deployment surface`, `Lifespan`,
`Out-of-boundary dimensions`) unchanged, **but hide raw schema jargon from user-facing questions** (`ask_user`
or chat prompts). Ask in everyday language and map answers silently into the canonical fields:

- **Where/who will this run for?** (`Local/dev only`, `Internal team/company service`, `Public internet`,
  `Regulated / compliance-sensitive`) → maps internally to `Deployment surface` (`local-only`,
  `internal service`, `public network`, `regulated`).
- **How long-lived is this?** (`Maintained production code`, `Prototype / experiment`, `One-off / throwaway`) →
  maps internally to `Lifespan` (`maintained`, `prototype`, `throwaway`).
- **Proposed review skips (`prototype`/`throwaway`):** Proactively propose a short, surface-matched skip list for
  quick yes/no approval—first filtering out anything an existing requirement or Slice commitment relies on:
  - *Local/dev script or CLI:* defense-in-depth beyond operator mistakes, process death/power loss between syscalls,
    hostile local-filesystem/provenance hardening, concurrent multi-run locking, retry/backoff, speculative seams.
  - *Service or app:* scale/load targets, HA/failover, retry/backoff, defense-in-depth beyond declared surface,
    speculative seams.
  Record `Out-of-boundary dimensions: None.` only when the user explicitly declines proposed skips (or on
  `maintained` work with no proposed skips), without repeating `Out-of-boundary: None.` in every option label.

## Capture and change

- Ask the user once in plain language (see User-Facing Prompts above) when neither the request nor approved
  context states where it will run or how long-lived it is and the answer could change scope, checks, or
  design. Never infer them; an unasked fact defaults to the strictest surface.
- Record observed or user-approved fact, never a convenience downgrade to quiet reviewers. A pipeline SPEC
  missing `## Trust Context` is a required-input failure at every gate (fail closed; no legacy carve-out). Vague
  or unapproved context, or a direct task that omits the facts, is the **strictest surface**: public network,
  Lifespan `maintained`, no exclusions.
- When the user declines discretionary hardening during initial `review-plan` (choosing the simple default), persist
  that declined dimension in `SPEC.md ## Trust Context` `Out-of-boundary dimensions` with its reason and plan-review
  decision provenance so `implement`, `review-code`, and `audit` honor it instead of re-raising it.
- Lowering either field, or adding exclusions, after plan approval is a scope reduction needing provenance. It never
  closes an open plan gap or clears an open blocking finding, and plan review re-checks the new exclusions with
  the Security/Failure-Mode reviewer.
- Raising either field is a requirements change: planning continuation re-seeds the newly in-scope dimensions and
  plan review runs in initial (full) mode.
