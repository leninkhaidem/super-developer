---
name: agents-md
description: >-
  Author, update, or rewrite a repo's root AGENTS.md and user-approved linked instruction docs
  as a lean progressive-disclosure router. Use for AGENTS.md init, surgical edits, or bloat
  rewrites. Do not use for README, codebase docs, testing policy, or skills.
---

# Agents-MD

Author, surgically update, or rewrite a repository's root `AGENTS.md`—and user-approved linked
instruction docs—as a concise, repo-grounded progressive-disclosure router, applying edits only
after explicit user approval.

## Always

- **Lean router + progressive disclosure:** Keep root `AGENTS.md` concise and high-signal for
  repo-wide guidance agents cannot cheaply infer. Offload deep domain rules into linked companion
  docs when user intent supports it. Treat leanness as guidance, not a rigid line or word cap.
- **Strict write boundary:** Create or edit only root `AGENTS.md` and referenced/linked companion
  docs explicitly authorized by user intent and approval. Inspect existing `CLAUDE.md`, nested
  `AGENTS.md`, and other agent instruction files as read-only context to catch real invariants,
  overlaps, or contradictions; never modify them.
- **Pre-write approval gate:** Never create, overwrite, or edit root `AGENTS.md` or any linked
  doc before explicit user approval of the proposal. Invocation alone is not write approval.
- **Static repo grounding:** Inspect repository files read-only before interviewing or drafting.
  Every proposed command, path, and convention must trace to verified repo evidence or explicit
  user confirmation. Flag uncertain items for confirmation instead of fabricating details or
  running arbitrary side-effecting commands.
- **Preserve sibling-owned pointers and boundaries:** Keep valid pointers owned by other workflows
  (such as `testing`'s pointer to `docs/testing/workflow.md`) intact unless the user explicitly
  asks to change or remove them. Do not author `docs/testing/*` policy, `README.md`, whole-codebase
  docs, or skills here.
- **Adaptive workflow:** Classify the task before acting as `init`, `surgical update`, or
  `rewrite/refactor`, plus whether companion-doc creation or extraction is in scope. Use the
  lightweight preview-and-approve path only for clear, targeted surgical updates; use the rubric,
  recommendation-led interview (only when material gaps remain), and full proposal gate for
  `init`, `rewrite/refactor`, or companion-doc extraction.
- **Sanitization:** Never write secrets, credentials, tokens, PII, or machine-local usernames or
  absolute local paths into `AGENTS.md` or linked docs.

## Do

1. **Resolve target and mode:** Identify the target repository path (default: cwd), check whether
   root `AGENTS.md` exists, and classify the request as `init` (author from scratch), `surgical
   update` (targeted change preserving unrelated content), or `rewrite/refactor` (audit and
   restructure a bloated, stale, or poorly written `AGENTS.md`). Note whether creating or updating
   linked companion docs is requested or implied. Confirm the request is not a near miss better
   owned by `readme-polish`, `code-doc`, `testing`, or `skill-authoring`.
2. **Inspect repository evidence (read-only):** Ground recommendations before interviewing or
   drafting by checking:
   - existing root `AGENTS.md` (if present) and every local file it links;
   - existing `CLAUDE.md`, nested `AGENTS.md`, or other repo instruction files (read-only: note
     invariants, overlaps, or contradictions to surface in the proposal);
   - package manifests, build/lint/typecheck/test scripts, CI workflows, linter/formatter configs,
     and established documentation directories (e.g., `docs/`).
   Complete this step with a concrete inventory of verified commands, existing links, sibling-owned
   pointers, and detected bloat, staleness, or conflicts.
3. **Select path and close material gaps:**
   - For `init`, `rewrite/refactor`, or any companion-doc creation/extraction, load
     `references/rubric-and-rewrite.md` before interviewing or drafting. If repo evidence and the
     user's request still leave material gaps (non-obvious team invariants, extraction scope, or
     conflicting claims), ask focused, recommendation-led questions one at a time, skipping
     anything the repo or user already answered.
   - For a targeted `surgical update` with clear scope and no companion-doc extraction, skip the
     interview and move directly to Step 4.
4. **Present the pre-write approval proposal:** Before modifying any file, name exact target paths
   and ask once for explicit approval:
   - For `init`, `rewrite/refactor`, or companion-doc extraction: list every file to create or edit,
     summarize what is kept, extracted, pruned, or preserved (including sibling-owned pointers),
     surface any read-only overlaps or contradictions from `CLAUDE.md` or nested `AGENTS.md`, list
     any unverified commands/claims needing confirmation, and present the proposed outline or draft.
   - For `surgical update`: show a concise preview of the exact proposed edit to root `AGENTS.md`
     (and any specifically requested linked doc), confirm unrelated sections and sibling pointers
     remain untouched, and note any link changes.
   Allow the user to approve, trim, or edit before writing.
5. **Apply only approved edits:** After explicit approval, create or update only the approved root
   `AGENTS.md` and approved linked companion docs using ordinary in-place edits (no `.bak` files or
   scratch duplicates). Pair every lazy-loading pointer in root `AGENTS.md` with an exact relative
   path and a clear "when to load" trigger. Preserve unrelated content and sibling-owned pointers
   surgically, and leave `CLAUDE.md` and nested `AGENTS.md` untouched.
6. **Verify written files:** Before reporting completion, check every created or modified file:
   - every relative path and markdown link in root `AGENTS.md` and edited companion docs resolves
     to an existing file in the target repository;
   - every documented command and path traces to verified repo evidence or explicit user
     confirmation;
   - unrelated sections and sibling-owned pointers remained intact, and no out-of-scope files
     (`CLAUDE.md`, nested `AGENTS.md`, `README.md`, `docs/testing/*`) were modified;
   - no secrets, tokens, PII, or machine-local paths were introduced.

## Load if needed

- Mode is `init`, `rewrite/refactor`, or includes companion-doc creation or extraction →
  `references/rubric-and-rewrite.md`
- Request is front-door `README.md` or GitHub/GHE repo metadata → invoke `readme-polish`
- Request is whole-codebase or multi-file architecture/developer documentation → invoke `code-doc`
- Request is testing strategy or `docs/testing/*` workflow documentation → invoke `testing`
- Request is creating or revising agent skills (`SKILL.md`) → invoke `skill-authoring`

## Stop if

- The user has not explicitly approved the pre-write proposal naming exact files to create or edit.
- Target repository path or intended mode (surgical update vs. rewrite/extraction) remains
  ambiguous after inspection and one focused clarification.
- Fulfilling the request requires editing `CLAUDE.md`, nested `AGENTS.md`, `docs/testing/*`,
  `README.md`, or files outside root `AGENTS.md` and user-approved linked instruction docs.
- A proposed command, path, or invariant lacks repo evidence and user confirmation; surface it as
  an open question instead of inventing it or running arbitrary commands.
- Observed repository state changes after approval and invalidates the proposal; re-present the
  delta before writing.

## Output

Return mode used (`init`, `surgical update`, or `rewrite/refactor`), approval status, exact files
created or modified (or state that no files changed), summary of sections kept/extracted/pruned and
sibling pointers preserved, read-only overlaps or conflicts noticed in `CLAUDE.md` or nested
`AGENTS.md`, verification results (link/path resolution and repo grounding), and any unverified
items or deferred follow-ups.
