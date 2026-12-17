# Mechanical Plan Amendments

## Boundary

This is the only inline-edit exception to planner-owned artifact authoring. Load it before classifying or applying
an amendment in planning, plan review, or implementation. It grants no write scope and never replaces semantic
planning or review.

## Whitelist

An edit is mechanical only when existing approved authority determines one exact correction, or for the bounded Notes
append below:

- Markdown presentation or explanatory spelling outside protected meaning;
- a duplicated bookkeeping locator corrected to an independently established, already-approved in-root locator;
- JSON formatting or display order with every value and meaning unchanged;
- authoritative owner-ID deduplication: replacing an unambiguously equivalent downstream behavioral restatement
  outside `## Acceptance` / `## Acceptance Checklist` (never dropping a stricter narrowing or approved nuance) with an
  owner-ID citation (`REQ-*`, `<OWNER-ID>.R<n>`, `<OWNER-ID>.INV-<n>`, or Slice H3 ID) when the single owning
  artifact already establishes the exact rule and the cited owner is already `SPEC.md` or an assigned Slice
  (`Must satisfy` or `Context only`) for that package;
- implementation-time note append: append-only addition of a brief, non-normative implementation or test-harness seam
  hint as a new bullet inside existing `WP*.md ## Notes` (or a new trailing `## Notes` when absent), only when the
  finding raises no infeasibility, wrong-implementation acceptance, hollow-test, or `D3`/`D4` claim and asks only for
  implement-time wiring or test-harness choreography. Never edit or contradict an existing `## Notes` entry; never
  touch `## Scope`, `## Acceptance Checklist`, `## Verification Expectations`, commands, requirements, boundaries, Slice
  assignments, or risk; and never add or change broad-check exceptions, feasibility, testing-authority, risk-focus, or
  continuation base/SHA data.

The exception permits **no** change to requirements, behavior, scope, risk, manual exceptions, Acceptance items or
IDs, commands or expected outcomes, evidence, package/work identity, ownership, dependency edges, Slice assignments,
approvals/deferrals, report evidence, Plan gaps, roots, or reviewed-state binding. Behavioral or
semantic edits to an owning rule or table row are never mechanical and route through planner repair and focused
review (pure spelling/presentation fixes outside protected meaning remain allowed). Reviewer `FIX:` prose is
evidence, never standalone edit authority. A locator edit cannot move/rename a file, redirect a command, select among
plausible targets, or change a code/evidence root. Never renumber or reuse a package ID. Length does not make an edit
mechanical; uncertainty uses normal repair.

## Procedure

1. Confirm active authority covers the exact safe artifact target and that no user change will be overwritten.
   Establish the authoritative before/after values from existing files.
2. State the exact correction and why every protected meaning above is unchanged. Record a concise note in existing
   package Notes or the caller's existing decisions record; create no ledger or approval artifact.
3. The owning orchestrator applies only that edit. Workers may report candidates but gain no artifact authority.
4. Re-open the files, inspect the exact diff against the whitelist, and run `sliceproof.py validate-plan` with
   explicit artifact/code roots. Ambiguity or failure returns to planner-owned repair.
5. Reuse unaffected semantic review only for proven equivalence: when a mechanical edit proven under the whitelist
   above was the sole remaining review finding and no deferred QA remains, diff verification plus `sliceproof.py
   validate-plan` closes it without a cold planner or extra review round. Initial review and plan approval remain
   mandatory; helper success cannot mark an unreviewed plan reviewed. Any semantic change follows normal review and
   approval.
6. If a frozen final-gate input changed, establish a new integrated freeze and apply existing same-state
   review/audit freshness rules.

Missing write authority or a new semantic/risk decision returns to the user-facing owner. Nonmechanical
same-requirement defects use `implementation-plan` and focused `review-plan` during implementation, or ordinary
initial planning/review before approval. Never send a plan-owned defect to a code repair worker.
