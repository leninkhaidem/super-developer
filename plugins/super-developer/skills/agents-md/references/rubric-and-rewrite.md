# AGENTS.md Rubric, Rewrite Audit, and Companion Extraction

Boundary: loaded by `agents-md` only when mode is `init`, `rewrite/refactor`, or includes creating
or extracting linked companion docs. Parent `SKILL.md` owns write boundaries, pre-write approval,
and post-write verification.

## 1. Keep / Extract / Prune Decision Rubric

Apply this inclusion test to every candidate block in root `AGENTS.md`: it belongs at the root only
if it is repo-wide, non-obvious from quick code inspection, grounded in verified repo evidence (or
explicitly confirmed team policy), and needed often enough to justify loading on every task.

- **Keep in root `AGENTS.md` (concise, high-signal):**
  - Verified essential commands (build, lint, typecheck, key dev workflows) when non-obvious or
    project-specific, citing the authoritative manifest or script;
  - Hard repo-wide invariants, safety guardrails, and non-obvious gotchas (for example, generated
    files not to edit by hand, migration rules, or constraints not enforced by automated tooling);
  - Brief repo orientation only where directory structure or ownership is genuinely non-obvious;
  - Lazy-loading pointers to companion docs and sibling-owned workflows (such as `testing`'s
    pointer to `docs/testing/workflow.md`), each with an exact relative path and concrete load
    trigger.
- **Extract to linked companion docs (only when user intent approves linked doc writes):**
  - Deep domain playbooks, subsystem-specific conventions, multi-step release or schema checklists,
    and detailed guidance that applies only to specific task types.
- **Prune outright (name explicitly in the proposal before removing):**
  - Rules already enforced mechanically by linters, formatters, typecheckers, or CI (keep only the
    verification command if non-obvious);
  - Generic agent advice ("write clean code", "follow best practices", "be thorough");
  - Full directory tree dumps or file-by-file inventories that drift and that agents can discover
    directly;
  - Stale or contradicted commands and paths (replace only if verified; otherwise flag or remove).
- **Lean-budget guidance (not a hard cap):** Aim for a short, scannable root `AGENTS.md` where
  critical invariants stand out immediately. Do not enforce rigid line or word limits, and never
  pack prose into dense, unreadable walls just to reduce line count.

## 2. Rewrite and Bloat Audit Procedure

1. Inventory every section and linked path in the existing root `AGENTS.md` against the live repo.
2. Classify each existing block into one explicit disposition:
   - `keep` — verified, repo-wide, high-signal, already concise;
   - `tighten` — valid invariant or command that can be stated more clearly without losing meaning;
   - `extract` — valid domain detail better placed in a linked companion doc (name proposed path);
   - `preserve-sibling` — valid pointer owned by another workflow (for example `testing`);
   - `verify-with-user` — ungrounded, ambiguous, or potentially load-bearing tribal rule;
   - `prune` — stale, generic, obvious, or duplicated by automated tooling (state exact reason).
3. Cross-check existing `CLAUDE.md` and nested `AGENTS.md` (read-only) for contradictions or
   duplicated instructions. Surface discrepancies in the proposal without proposing edits to those
   files.
4. Present the audit summary (keep / tighten / extract / preserve / verify / prune) inside the
   parent pre-write approval proposal so the user can approve, adjust, or rescue any pruned item
   before overwriting root `AGENTS.md`.

## 3. Recommendation-Led Interview (Only for Remaining Gaps)

Skip every question already answered by repository evidence or the user's request. Ask at most one
focused question at a time, leading with a concrete recommendation grounded in repo inspection:

1. **Extraction scope (for bloated rewrites or multi-domain repos):** Recommend whether deep domain
   sections should be extracted into specific linked companion docs or trimmed in place.
2. **Non-obvious invariants:** Ask for critical repo-wide constraints or gotchas that repository
   files cannot reveal (such as deployment hazards, forbidden edits, or team conventions).
3. **Conflicts and unverified claims:** Resolve stale commands, unclear existing rules, or
   contradictions with `CLAUDE.md` / nested `AGENTS.md` before finalizing the draft.

## 4. Companion Doc Extraction Rules

- **Reuse existing doc layout:** Place newly extracted companion docs under the repo's established
  documentation location (for example `docs/` or an existing agent-guidance directory) rather than
  inventing a parallel top-level directory. Name every target path in the pre-write approval
  proposal.
- **Keep scope strictly instructional:** Extracted companion docs hold actionable, domain-scoped
  agent instructions. Do not let extraction expand into whole-codebase documentation (`code-doc`),
  testing strategy or `docs/testing/*` policy (`testing`), or front-door README prose
  (`readme-polish`).
- **Require trigger-backed pointers:** Every link added to root `AGENTS.md` must use a repo-relative
  path and specify the concrete task condition under which an agent should load the companion doc.
  Avoid bare link lists without load triggers.
- **No speculative stubs:** Create companion docs only for domains with real verified content and
  user approval; never scaffold empty placeholder files.

## Stop if

- Extraction would overwrite unrelated human-maintained documentation, author `docs/testing/*`, or
  expand into whole-codebase documentation without explicit redirection to the owning skill.
- An existing root `AGENTS.md` section appears to encode a safety, compliance, or business rule
  that cannot be verified from repo files; ask the user before pruning or altering its meaning.
- The user declines companion-doc extraction for a bloated file; keep all writes confined to root
  `AGENTS.md` and ask whether to trim or retain the detailed sections in place.
