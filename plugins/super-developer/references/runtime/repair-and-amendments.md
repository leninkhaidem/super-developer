# Repair Progress, Execution Limits, and Mechanical Plan Amendments

## Boundary

Owns repair progress, non-convergence, applicable effort limits (implementation, planning repair, review-owned fixes,
and diagnose-and-fix), empirical-probe bounds, and the sole inline mechanical-amendment exception to planner-owned
artifact authoring. Load before authorizing/starting repair or classifying/applying an amendment, and pass explicitly
to cold repair workers. Grants no write, command, risk, planning, or delivery authority, and never replaces semantic
planning or review.

## Repair Rounds and Progress

- Keep one stable logical ID per coherent repair cluster: shared root cause, writable scope, and verification
  envelope. Carry its evidence and history through continuation, review, reclassification, and resumed sessions.
- A **repair round** takes one candidate correction through implementation, required verification, and independent
  review/closure when reachable. Plan repair uses its applicable validation/re-review. A blocked check ends the
  round without proving closure. Individual edits, test runs, worker launches, or reviewer handoffs are not rounds.
- Normal edit/test/self-review cycles may continue inside a round while scope, evidence, and applicable limits
  justify them. A routine failing test is not a reason to summon the user or restart a worker. Command timeout,
  unsafe state, uncertain termination/cleanup, or authority failure still stops that action; never retry it unchanged.
- Progress needs an observed change: eliminate a falsifiable cause, narrow a reproduced failure, restore verified
  behavior, or resolve a specific evidence gap. A new patch, renamed finding, different agent, greener unrelated
  tests, or a restated hypothesis is not progress. Second-order findings that add discretionary hardening or polish
  to machinery introduced by an earlier repair—rather than fixing a correctness, regression, or Assurance-floor
  defect—are a hardening spiral, not forward progress toward the original obligations; stop and return to the
  user-facing owner instead of chasing nested additions. Never weaken the check or hide a regression to claim progress.
- Before a failed correction's follow-up, use task-relevant observations to justify the next falsifiable strategy.
  A plausible strategy alone is not evidence. A bounded diagnostic check may earn continuation by resolving a
  concrete uncertainty; name the uncertainty and distinguishing signal, not a speculative patch. If no
  evidence-backed next check/correction exists, stop for non-convergence.
- Reassess the diagnosis, verification oracle, and scope when observations contradict the hypothesis or progress
  stalls, including recurring failures and oscillating regressions. Apply this rule after meaningful diagnostic or
  verification results inside a long round too; do not hide repeated ineffective work inside one invocation.
  This is not a new stage, per-command form, or automatic planning/fresh-agent handoff.
- Repeatedly spawning or renaming problems without advancing the agreed obligations is non-convergence. Several
  independently verified corrections are not, by their number alone, non-convergence or a change in approved scope.

## Applicable Limits

There is no default repair-round quota or count-triggered reassessment. Do not invent a replacement timer or require
consumed/remaining counters when no applicable count limit exists. Use existing authorizations and handoffs, not a
new budget framework, progress score, or ledger. Interactive initial-plan-review user gates in `review-plan`
(pre-Repair-1 discretionary tradeoffs and the Round 2 remaining-items checkpoint, without waiving required QA or
creating an abort quota) are the explicit exceptions—user-decision gates, not repair-round quotas or count-triggered
code-repair reassessments.

Honor explicit user limits, already-approved caps, and actual host-enforced limits within their stated scope. The
orchestrator preserves task-wide limits across parallel workers, continuation, reclassification, and resumed sessions;
a new worker, cluster, successful gate, or code→plan→review transition cannot reset them. Do not give each worker a
fresh copy of a task-wide allowance. Carry only the limit state needed to honor those constraints, alongside repair
evidence/history. If a binding limit's remaining capacity cannot be established, stop the governed work rather than
guess or reset it. Only explicit user authorization may extend a user-imposed limit; it does not bypass host limits.

For an explicit repair-round cap, count a started round once, including failed or interrupted work; interruption
never proves completion or creates a free retry. Initial planned implementation is not a repair round; an initial
localized bug fix is. A differently defined explicit limit retains its own counting semantics. An exhausted round
start-count forbids another round, not completion of already-authorized checks in the current round; deadlines and
other action limits retain their own stop conditions.

Existing command/worker timeout, termination, and cleanup rules still govern each action. These prompt instructions
do not enforce an aggregate runtime, cost, or turn ceiling; per-command timeouts do not bound the whole task.
Without an external task-level guard, overall effort control remains best-effort. A required check that cannot safely
run is blocked, not skipped or truncated into a pass. Required checks and independent review gates never become
optional because effort is high or a limit is reached. This policy never overrides an explicit fix gate.

## Route the Evidence, Not the Counter

Classify each blocker: code defect, missing regression evidence, actual plan defect, proposed requirement, or
advisory. Advisories are report-only. Revisit diagnosis when observations contradict the assumed mechanism. Invoke
planning only for an evidenced plan/Acceptance defect or a genuinely broad/risky design decision under the owning
workflow's authority—not because repairs took several rounds. Same-requirement plan repair preserves
evidence/history and applicable limits; scope, behavior, risk, manual exceptions, or authority changes return to the
user-facing owner before action. Recover missing repair context from authorized evidence; if safe continuation cannot
be established, stop with the missing facts rather than invent history or repeat failed approaches.

## Empirical Questions

A standalone empirical attempt is one invocation for a single material behavior unresolved by bounded repository or
official evidence. Routine work, cost alone, or static resolution does not require a probe. Attempt 1 is initial;
attempts 2 and 3 need incremented IDs and a named material method/packet/signal change. Never retry unchanged. Carry
identity and outcomes across callers; no relabeling resets history.

Accept `resolved-static`, `supported`, or `rejected` only after checking identity, provenance, method, authority,
bounds, limitations, and cleanup. Correct `blocked`, `inconclusive`, or malformed results only through a changed
attempt. Three total empirical attempts exhaust the question; there is no automatic escalation. Independent questions
may run in parallel; sequential questions need accepted evidence. Continually emerging questions are non-convergence,
not unlimited new attempt-1 work. A repair-related probe remains part of its originating repair and inherits
applicable task limits as well as this separate empirical cap. Evidence never approves product behavior, scope,
architecture, deferral, or risk.

## Stops and Evidence

Stop for non-convergence, a limit blocking required work, unsafe state/actions, scope/risk expansion, or necessary
unavailable facts/access. Safely terminate owned work when required. Return observed progress, failed hypotheses,
remaining blocker, applicable limit state, work state, and the smallest useful next step; never claim completion or
halt silently. Preserve a reproducer when authorized.

For a planned-feature stop, append only within the authorized non-root artifact store's **existing**
`.tasks/<feature>/reports/`: `stop-<logical-id>-<event-ordinal>.md`. Include repair/probe history and outcomes,
blocker, applicable limits, and current work/refs. Verify safe filename, exact write authority, unused ordinal, and
nonexistence. Never overwrite, edit, or delete an earlier report or obscure user changes. Diagnose-and-fix uses its
existing safe diagnosis/reproducer handback; review-owned work uses its existing report. No new receipt/registry is
required. If safe durable writing is unavailable, write nothing and return the same evidence in chat with the reason.

## Mechanical Plan Amendments

### Whitelist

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
  touch `## Scope`, `## Acceptance Checklist`, `## Verification Expectations`, commands, requirements, boundaries,
  Slice assignments, or risk; and never add or change broad-check exceptions, feasibility, testing-authority,
  risk-focus, or continuation base/SHA data.

The exception permits **no** change to requirements, behavior, scope, risk, manual exceptions, Acceptance items or
IDs, commands or expected outcomes, evidence, package/work identity, ownership, dependency edges, Slice assignments,
approvals/deferrals, report evidence, Plan gaps, roots, or reviewed-state binding. Behavioral or semantic edits to an
owning rule or table row are never mechanical and route through planner repair and focused review (pure
spelling/presentation fixes outside protected meaning remain allowed). Reviewer `FIX:` prose is evidence, never
standalone edit authority. A locator edit cannot move/rename a file, redirect a command, select among plausible
targets, or change a code/evidence root. Never renumber or reuse a package ID. Length does not make an edit
mechanical; uncertainty uses normal repair.

### Procedure

1. Confirm active authority covers the exact safe artifact target and that no user change will be overwritten.
   Establish authoritative before/after values from existing files.
2. State the exact correction and why every protected meaning above is unchanged. Record a concise note in existing
   package Notes or the caller's existing decisions record; create no ledger or approval artifact.
3. The owning orchestrator applies only that edit. Workers may report candidates but gain no artifact authority.
4. Re-open the files, inspect the exact diff against the whitelist, and run `sliceproof.py validate-plan` with
   explicit artifact/code roots. Ambiguity or failure returns to planner-owned repair.
5. Reuse unaffected semantic review only for proven equivalence: when a mechanical edit proven under the whitelist
   was the sole remaining review finding and no deferred QA remains, diff verification plus `sliceproof.py
   validate-plan` closes it without a cold planner or extra review round. Initial review and plan approval remain
   mandatory; helper success cannot mark an unreviewed plan reviewed. Any semantic change follows normal review and
   approval.
6. If a frozen final-gate input changed, establish a new integrated freeze and apply existing same-state
   `review-code` freshness rules.

Missing write authority or a new semantic/risk decision returns to the user-facing owner. Nonmechanical
same-requirement defects use `implementation-plan` and focused `review-plan` during implementation, or ordinary
initial planning/review before approval. Never send a plan-owned defect to a code repair worker.
