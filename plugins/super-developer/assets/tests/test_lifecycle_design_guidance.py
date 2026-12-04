"""Focused semantic contract checks for lifecycle design and smell guidance.

All upstream overlap/license inputs are the persisted WP1 offline oracle. This
module performs no network or machine-local cache access.
"""

from __future__ import annotations

import hashlib
import re
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = PLUGIN_ROOT.parents[1]
SHARED = PLUGIN_ROOT / "references/clean-code-rules.md"

GUARDED_PASSAGES = (
    ("506af72b38cbbacb716ebfb2de4e706cdb78fcdfde112dc4d4bb6e92495d0ae0", "Depth is a property of the interface, not the implementation."),
    ("943db8639a9661e11f6ee91451f55380e8d15b79002094043edf25d55240a140", "Imagine deleting the module. If complexity vanishes, it was a pass-through. If complexity reappears across N callers, it was earning its keep."),
    ("a021841b2a4db505b3ad4beb9444b18f36cac0d1c2f018ec875e4cc0faae7b08", "The interface is the test surface. Callers and tests cross the same seam."),
    ("080f19e78685da39aff365e6fda622e40dfa6ff7529b2366496b4c84c3d278c6", "One adapter means a hypothetical seam. Two adapters means a real one."),
    ("699d17242fb3a7b96f9b52f7afb0fd771896f38342f318bb0b42c4ee6b69da6b", "Accept dependencies, don't create them."),
    ("06b9d04a72b06f1bd2f5235482bc636f029af9e7771744e060d0487f5fa9bfbe", "Return results, don't produce side effects."),
    ("c5a37831b165e38d061232d04d0fabe28eb011aaea44fbab32e21e7f0652f018", "a function, variable, or type whose name doesn't reveal what it does or holds."),
    ("ddbfeeae1c4ea480fe27452e2b49b8e57b8c5aeb06abb4772abeb7a53d283d17", "the same logic shape appears in more than one hunk or file in the change."),
    ("0954d020ea8b7451e98aa5fef2c5d5ac20ba1394b539d13f17c9b512d1f7058b", "one logical change forces scattered edits across many files in the diff."),
    ("bf676e7cfddb78dce3fa3997eb6c7737b872e05a05481ada15fa9015059ea9d4", "abstraction, parameters, or hooks added for needs the spec doesn't have."),
)

MIT_PAYLOAD = """MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
MIT_SHA256 = "0e7ac423bf2c6e223b7c5b156f8cf72da49d748e56a1641402c31f22ad07dbb5"

SMELL_ANCHORS = {
    "Mysterious Name": (("name", "domain meaning"), ("rename", "intent")),
    "Duplicated Code": (("logic", "changed locations"), ("centralize", "drift")),
    "Feature Envy": (("another owner's data",), ("owning Module", "Locality")),
    "Data Clumps": (("fields", "parameters", "together"), ("cohesive type", "invariant")),
    "Primitive Obsession": (("primitive", "domain meaning", "invalid states"), ("domain type", "misuse")),
    "Repeated Switches": (("dispatch", "recurs"), ("centralize", "material risk")),
    "Shotgun Surgery": (("logical change", "many locations"), ("Module", "Seam", "local")),
    "Divergent Change": (("unrelated reasons",), ("responsibilities", "change cost")),
    "Speculative Generality": (("hooks", "accepted requirement"), ("delete", "inline")),
    "Message Chains": (("internal structure",), ("Interface operation", "coupling")),
    "Middle Man": (("delegates", "Leverage"), ("deletion test", "real Seam")),
    "Refused Bequest": (("inherited behavior",), ("composition", "smaller", "Interface")),
}

CONSUMERS = {
    "conceptualize": "skills/conceptualize/SKILL.md",
    "planner": "skills/implementation-plan/SKILL.md",
    "preflight": "skills/implementation-plan/references/design-preflight.md",
    "plan-review": "skills/review-plan/references/plan-review-rubrics.md",
    "package": "skills/implement/references/package-agent-contract.md",
    "repair": "skills/implement/references/repair-agent-contract.md",
    "review-fix-implementer": "skills/review-code/references/fix-implementer-contract.md",
    "diagnose-fix-implementer": "skills/diagnose-and-fix/references/fix-implementer-contract.md",
}


class LifecycleDesignGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.shared = SHARED.read_text(encoding="utf-8")
        cls.diagnose = (PLUGIN_ROOT / "skills/diagnose-and-fix/SKILL.md").read_text(encoding="utf-8")
        cls.orchestration = (
            PLUGIN_ROOT / "skills/diagnose-and-fix/references/orchestration-mechanics.md"
        ).read_text(encoding="utf-8")
        cls.diagnose_worker = (
            PLUGIN_ROOT / "skills/diagnose-and-fix/references/fix-implementer-contract.md"
        ).read_text(encoding="utf-8")
        cls.local_review = (
            PLUGIN_ROOT / "skills/review-code/references/local-workflow.md"
        ).read_text(encoding="utf-8")
        cls.review = (PLUGIN_ROOT / "skills/review-code/SKILL.md").read_text(encoding="utf-8")
        cls.review_worker = (
            PLUGIN_ROOT / "skills/review-code/references/fix-implementer-contract.md"
        ).read_text(encoding="utf-8")

    def assert_groups(self, text: str, groups: tuple[tuple[str, ...], ...], label: str) -> None:
        # Preserve policy terms and their order, but permit harmless Markdown reflow.
        text = " ".join(text.split())
        for group in groups:
            self.assertTrue(all(" ".join(term.split()) in text for term in group),
                            f"{label}: missing semantic group {group}")

    def section(self, text: str, start: str, end: str | None = None) -> str:
        self.assertIn(start, text)
        section = text.split(start, 1)[1]
        if end is not None:
            self.assertIn(end, section)
            section = section.split(end, 1)[0]
        return section

    def test_complete_core_model_and_semantic_anchors(self) -> None:
        required = {
            "Module", "Interface", "Implementation", "Depth", "deep module", "shallow module",
            "Seam", "Adapter", "Leverage", "Locality", "deletion test",
        }
        self.assertEqual({term for term in required if term not in self.shared}, set())
        groups = (
            ("function", "class", "package", "tier-spanning", "scale-agnostic"),
            ("invariants", "ordering", "error modes", "configuration", "performance characteristics"),
            ("Adapter", "role", "not a synonym for Implementation"),
            ("Depth", "Interface", "Leverage", "not implementation size"),
            ("Leverage", "capability", "unit of Interface learned"),
            ("Locality", "change", "defects", "knowledge", "verification"),
            ("external", "internal", "Seams"),
            ("Vanishing complexity", "pass-through", "redistributed", "callers"),
            ("Interface", "test surface", "callers", "tests", "same Seam"),
            ("One Adapter", "hypothetical", "two independent Adapters", "real Seam"),
            ("accept volatile dependencies", "return observable results", "Interfaces small"),
            ("fewer methods", "simpler parameters", "hidden incidental complexity"),
        )
        self.assert_groups(self.shared, groups, "core model")
        self.assertIn("Slice **Interface contract**", self.shared)
        self.assertIn("not necessarily a Module Interface", self.shared)
        self.assert_groups(self.shared, (("without exposing internals", "for tests"),), "test-only Interface")

    def test_all_smells_have_detection_and_calibrated_response(self) -> None:
        names = list(SMELL_ANCHORS)
        for index, (name, groups) in enumerate(SMELL_ANCHORS.items()):
            start = self.shared.index(f"**{name}:**")
            end = self.shared.find("\n- **", start + 5)
            section = self.shared[start : end if end >= 0 else len(self.shared)]
            self.assert_groups(section, groups, name)
        self.assertEqual(self.shared.count("\n- **") >= len(names), True)
        calibration = (
            ("MUST be considered", "not automatically a defect"),
            ("repository or requirement evidence", "material in-scope risk"),
            ("unrelated", "brownfield cleanup", "Right-sized complexity"),
        )
        self.assert_groups(self.shared, calibration, "calibration")

    def test_delegated_workers_receive_and_read_shared_owner(self) -> None:
        preflight = (PLUGIN_ROOT / CONSUMERS["preflight"]).read_text(encoding="utf-8")
        assignment = preflight.split("## Challenger Assignment", 1)[1].split("## Bounded Output", 1)[0]
        self.assert_groups(
            assignment,
            (
                ("Shared clean-code contract", "${SUPER_DEVELOPER_PLUGIN_ROOT}/references/clean-code-rules.md"),
                ("Read and apply", "complete shared", "Module", "Interface", "Seam", "Adapter"),
                ("Depth", "Leverage", "Locality", "every smell", "evidence-calibrated"),
                ("planner", "persist"),
            ),
            "Challenger Assignment routing",
        )

        fix_contracts = {
            "Review-Code Fix Implementer": (
                CONSUMERS["review-fix-implementer"],
                "## Write and Side-Effect Boundary",
                "## Pipeline Freshness Handback",
                "before any repair",
            ),
            "Diagnose-and-Fix Fix Implementer": (
                CONSUMERS["diagnose-fix-implementer"],
                "## Exact Write Scope",
                "## Scope Expansion and Stops",
                "before repair",
            ),
        }
        for label, (relative, packet_end, workflow_end, timing) in fix_contracts.items():
            fix = (PLUGIN_ROOT / relative).read_text(encoding="utf-8")
            required_packet = fix.split("## Required Packet", 1)[1].split(packet_end, 1)[0]
            ordered_workflow = fix.split("## Ordered Workflow", 1)[1].split(workflow_end, 1)[0]
            self.assert_groups(
                required_packet,
                (("shared clean-code contract path", "${SUPER_DEVELOPER_PLUGIN_ROOT}/references/clean-code-rules.md"),),
                f"{label} Required Packet routing",
            )
            self.assert_groups(
                ordered_workflow.lower(),
                ((timing, "read and apply", "supplied shared clean-code contract", "self-review"),),
                f"{label} Ordered Workflow routing",
            )

    def test_stage_owned_routes_use_shared_owner(self) -> None:
        route_terms = {
            "conceptualize": ("material Module/Interface", "Seam", "deletion-test", "Skip this ceremony"),
            "planner": ("complete shared Module/Interface/Seam model", "all smell heuristics", "only material"),
            "preflight": ("shallow/pass-through Modules", "wide/leaky Interfaces", "hypothetical Seams", "tests reaching past the Interface"),
            "plan-review": ("complete shared Module/Interface/Seam model", "all smell heuristics", "deep/local/testable"),
            "package": ("complete shared", "all smell heuristics", "before handoff"),
            "repair": ("complete shared codebase-design model", "all smell heuristics", "directly affected Interfaces"),
            "review-fix-implementer": ("complete shared codebase-design model", "every smell", "directly affected Interfaces"),
            "diagnose-fix-implementer": ("complete shared codebase-design model", "every smell", "directly affected Interfaces"),
        }
        for role, relative in CONSUMERS.items():
            # Formatting/reflow is not a policy change; retain the same contract terms.
            text = " ".join((PLUGIN_ROOT / relative).read_text(encoding="utf-8").split())
            self.assertTrue(all(term in text for term in route_terms[role]), f"missing {role} route")
        for relative in CONSUMERS.values():
            text = (PLUGIN_ROOT / relative).read_text(encoding="utf-8")
            self.assertFalse(all(name in text for name in SMELL_ANCHORS), f"duplicated smell glossary in {relative}")

    def test_preflight_requires_an_unresolved_consequential_decision(self) -> None:
        """Static routing guard, not a live-agent decision or performance test."""
        planner = (PLUGIN_ROOT / CONSUMERS["planner"]).read_text(encoding="utf-8")
        preflight = (PLUGIN_ROOT / CONSUMERS["preflight"]).read_text(encoding="utf-8")
        trigger = self.section(preflight, "## Trigger and Reuse", "## Authority Split")
        self.assert_groups(trigger, (
            ("only when a consequential design decision remains unresolved", "before drafting"),
            ("trust/data ownership", "migration/rollback", "material behavior or safety tradeoffs"),
            ("Complexity", "cross-cutting scope", "sensitivity alone", "do not trigger"),
            ("ordinary settled work", "draft directly", "independent `review-plan`"),
            ("does not waive", "security review", "empirical evidence", "user decisions"),
            ("When the trigger still applies", "Rerun only", "scope/evidence materially changed"),
        ), "preflight applicability")
        workflow = self.section(planner, "## Do", "## Load if needed")
        self.assert_groups(workflow, (
            ("only for consequential unresolved design decisions", "ordinary settled work", "independent `review-plan`"),
        ), "planner preflight route")
        loads = self.section(planner, "## Load if needed", "## Stop if")
        self.assertIn("Consequential unresolved design decisions → `references/design-preflight.md`", loads)
        for text in (planner, preflight):
            self.assertNotIn("nontrivial/risky", text.lower())

    def test_skipped_preflight_preserves_cold_handoff_and_plan_review(self) -> None:
        planner = (PLUGIN_ROOT / CONSUMERS["planner"]).read_text(encoding="utf-8")
        checklist = (PLUGIN_ROOT / "skills/implementation-plan/references/validation-checklist.md").read_text(
            encoding="utf-8"
        )
        worker = (PLUGIN_ROOT / "skills/implementation-plan/references/planner-agent-contract.md").read_text(
            encoding="utf-8"
        )
        review = (PLUGIN_ROOT / CONSUMERS["plan-review"]).read_text(encoding="utf-8")
        dispatch = re.search(r"Dispatch a fresh planner.*?(?=^\d+\. |\Z)", planner, re.M | re.S)
        self.assertIsNotNone(dispatch)
        self.assert_groups(dispatch.group(0), (("preflight evidence or explicit `not applicable`",),),
                           "cold preflight handoff")
        prewrite = self.section(checklist, "## Pre-Write", "## `SPEC.md`")
        self.assert_groups(prewrite, (
            ("packet marks preflight `not applicable`", "settled design"),
            ("when triggered", "identical scope/evidence", "COVERAGE_GAPS", "MUST_DECIDE", "BLOCKERS"),
        ), "conditional preflight validation")
        self.assertIn("design preflight when the packet marks it applicable", worker)
        self.assertIn("Always run one Plan Reviewer/Triage", review)
        self.assertIn("### Pass 1: Challenge", review)
        self.assertIn("security-surface pre-screen", review)

    def test_aggregate_handoff_grammar_and_scope(self) -> None:
        grammar = "design_and_smell_review: complete; material_findings=none|fixed:<items>; justified_non_actions=none|<evidence>"
        not_applicable = "design_and_smell_review: not_applicable; reason=<concrete reason>"
        report_sections = {
            "package": (PLUGIN_ROOT / CONSUMERS["package"]).read_text(encoding="utf-8"),
            "repair": (PLUGIN_ROOT / CONSUMERS["repair"]).read_text(encoding="utf-8"),
        }
        review_fix = (PLUGIN_ROOT / CONSUMERS["review-fix-implementer"]).read_text(encoding="utf-8")
        report_sections["review-fix-implementer"] = review_fix.split("Return at most:", 1)[1]
        diagnose_fix = (PLUGIN_ROOT / CONSUMERS["diagnose-fix-implementer"]).read_text(encoding="utf-8")
        report_sections["diagnose-fix-implementer"] = diagnose_fix.split("## Bounded Report", 1)[1]
        for role, report in report_sections.items():
            self.assertEqual(report.count(grammar), 1, f"{role}: aggregate grammar must occur once in report")
            self.assertEqual(report.count(not_applicable), 1, f"{role}: mechanical alternative must occur once in report")
            self.assertIn("unresolved_concerns", report)
        scope_terms = (
            "changed behavior", "directly affected Interfaces", "Seams", "Adapters", "callers", "tests",
            "evidence", "unrelated", "per-smell evidence rows", "test-only variation",
        )
        self.assertTrue(all(term in self.shared for term in scope_terms))

    def test_cold_planner_receives_progress_and_history_contract(self) -> None:
        planner = (PLUGIN_ROOT / "skills/implementation-plan/SKILL.md").read_text(encoding="utf-8")
        worker = (PLUGIN_ROOT / "skills/implementation-plan/references/planner-agent-contract.md").read_text(
            encoding="utf-8"
        )
        workflow = self.section(planner, "## Do", "## Load if needed")
        dispatch = re.search(r"Dispatch a fresh planner.*?(?=^\d+\. |\Z)", workflow, re.M | re.S)
        self.assertIsNotNone(dispatch)
        self.assertIn("`../../references/bounded-attempts.md`", dispatch.group(0))
        loads = self.section(worker, "## Packet-Supplied Contracts", "## Empirical Boundary")
        self.assert_groups(loads, (
            ("packet-labeled `bounded-attempts.md`", "before handling empirical history or repair"),
            ("missing action-required label", "BLOCKED", "do not infer"),
        ), "cold planner history contract")

    def test_review_verifier_and_audit_authority_stays_finite(self) -> None:
        review = (PLUGIN_ROOT / "skills/review-code/SKILL.md").read_text(encoding="utf-8")
        verifier = (PLUGIN_ROOT / "skills/implement/references/package-verification.md").read_text(encoding="utf-8")
        audit = (PLUGIN_ROOT / "skills/audit/SKILL.md").read_text(encoding="utf-8")
        audit_worker = " ".join(
            (PLUGIN_ROOT / "skills/audit/references/audit-subagent-contract.md").read_text(encoding="utf-8").split()
        )
        self.assertTrue(all(x in review for x in ("two tiers", "BLOCKING", "ADVISORY", "Skeptic", "Fix Verification", "integration-first", "clean-code-rules.md")))
        self.assertTrue(all(x in verifier for x in ("closed and frozen", "Acceptance Checklist", "blocking", "advisory")))
        self.assertTrue(all(x in audit for x in ("finite", "SPEC `## Acceptance`", "read-only", "package-local verification")))
        self.assertTrue(all(x in audit_worker for x in ("Final audit is a complete reconciliation", "not a full second package verifier")))

        pipeline = (PLUGIN_ROOT / "skills/review-code/references/pipeline-report.md").read_text(encoding="utf-8")
        bounded_test_review = (
            "Do not routinely inspect the entire test diff",
            "evidence is missing, vague, stale, or contradictory",
            "suspected production defect is cheaply falsifiable through a targeted test",
            "integration or merge resolution changed the relevant production or test surface",
            "security/privacy/data/concurrency/lifecycle risk",
            "verifier/reviewer evidence identifies a specific weakness",
            "minimum relevant tests or evidence",
        )
        self.assertTrue(all(x in pipeline for x in bounded_test_review))
        self.assertTrue(all(x in audit_worker for x in bounded_test_review))
        self.assertIn("forged, hollow, or semantically insufficient evidence", audit_worker)
        optional_review = self.section(audit_worker, "## Optional Review Context", "## Report and Repair Handback")
        self.assert_groups(optional_review, (
            ("existing Markdown review report", "pipeline identity", "reviewed state", "feature/freeze"),
            ("verdict", "open blocking findings", "evidence/refresh scope", "audit readiness"),
            ("Absent/non-clean context alone does not fail", "contradictory evidence", "unsafe/stale context"),
        ), "optional review report consumer")
        for retired_field in ("findings.open_serious", "closure_status.", "state: ready_for_audit"):
            self.assertNotIn(retired_field, optional_review)
        self.assertFalse((PLUGIN_ROOT / "skills/codebase-design").exists())

    def test_diagnose_owns_authorization_progress_and_stops(self) -> None:
        authorization = self.section(self.diagnose, "## Fix Authorization", "## Do")
        self.assert_groups(authorization, (
            ("caller_repair_policy", "global default", "MUST propose", "explicitly opts out"),
            ("fixed exact-path allowlist", "canonical root allowlist", "direct-effect", "explicit exclusions"),
            ("implementation", "directly affected callsites", "regression tests", "exact writable paths"),
        ), "diagnose authorization owner")
        workflow = self.section(self.diagnose, "## Do", "## Load if needed")
        exact_contract = "${SUPER_DEVELOPER_PLUGIN_ROOT}/skills/diagnose-and-fix/references/fix-implementer-contract.md"
        self.assert_groups(workflow, (("mandatory post-fix", "review-code", exact_contract),
                                     ("bounded-work contract", "history", "limits"),
                                     ("never retry unchanged", "Normal", "not failed rounds"),
                                     ("non-convergence", "limit", "not an", "automatic planning handoff")),
                           "diagnose lifecycle owner")
        stops = self.section(self.diagnose, "## Stop if", "## Output")
        self.assert_groups(stops, (("policy", "scope envelope", "malformed", "conflicting"),
                                   ("design/product", "hard-to-reverse", "risk acceptance")), "diagnose stops")

    def test_localized_edits_precede_review_but_commit_keeps_its_gate(self) -> None:
        """Static phase-order guard; not a live-agent execution test."""
        playbook = (PLUGIN_ROOT / "skills/worktree/references/bugfix-hotfix-workflow.md").read_text(
            encoding="utf-8"
        )
        self.assertNotRegex(playbook, r"edit/commit\s+only after")
        repair = self.section(playbook, "For localized repairs,", "## Planned Production-Hotfix Bridge")
        self.assertIn("Commit only", repair)
        before_commit, commit = repair.split("Commit only", 1)
        self.assert_groups(before_commit, (
            ("authorized worktree/base ref/SHA", "starting state", "approved production", "edits"),
            ("repair and verification", "before post-fix review"),
        ), "authorized edits before review")
        self.assertNotIn("CLEAN", before_commit, "CLEAN must not be a first-edit prerequisite")
        self.assert_groups(commit, (
            ("commit authority", "passing verification", "complete-state CLEAN", "unchanged snapshot"),
            ("stage only reviewed changes",),
        ), "reviewed commit gate")
        workflow = " ".join(self.section(self.diagnose, "## Do", "## Load if needed").split())
        self.assertLess(workflow.index("worker-dispatch prerequisites"), workflow.index("mandatory post-fix"))
        self.assertIn("empty complete state", self.local_review)

    def test_diagnose_testing_authority_reaches_parent_and_worker(self) -> None:
        """Placement/authority guards; passing does not prove an agent follows the policy."""
        authority = self.section(self.orchestration, "## Command and testing authority", "## Internal receipts")
        packet = self.section(self.diagnose_worker, "## Required Packet", "## Exact Write Scope")
        for role, text in (("parent", authority), ("worker", packet)):
            with self.subTest(role=role):
                self.assert_groups(text.lower(), (
                    ("routine-safe fallback", "parent-only", "cannot authorize delegated testing"),
                    ("docs/testing/workflow.md", "delegated"),
                    ("task-local", "exact paths", "commands", "writes", "timeout", "cleanup", "side effects"),
                    ("broad/reusable", "recurring", "browser/e2e", "multi-stage", "unclear-cleanup"),
                ), f"{role} testing authority")
        self.assert_groups(authority, (
            ("one repo-local, project-owned command", "clear provenance", "bounded timeout/scope/completion"),
            ("no source/fixture/snapshot/config/manifest/lockfile writes", "known local cache/report artifacts"),
            ("while preparing Fix Authorization", "before commands or worker dispatch"),
            ("do not ask again", "workflow creation", "already covers the act"),
            ("Internally chosen bounds", "not user authorization", "invoke `testing` or stop"),
        ), "parent eligibility and bundled approval")
        self.assert_groups(packet, (
            ("Missing or insufficient authority", "`not applicable`", "no-action `BLOCKED`"),
            ("bundled into Fix Authorization", "needs no additional approval"),
        ), "worker rejects invalid authority without another approval gate")

    def test_testing_packet_binds_cold_executor_rules_before_action(self) -> None:
        """Static handoff/placement guard, not proof of executor behavior."""
        testing = PLUGIN_ROOT / "skills/testing"
        skill = (testing / "SKILL.md").read_text(encoding="utf-8")
        contract = (testing / "references/delegation-packets.md").read_text(encoding="utf-8")
        parent = self.section(skill, "## Do", "## Load if needed")
        self.assert_groups(parent, (
            ("`references/delegation-packets.md`", "before building and dispatching", "resolved path"),
            ("executor contract", "read the packet, contract, and authority before action"),
            ("Treat executor output as evidence, not authority", "cleanup", "unresolved risks"),
        ), "parent handoff and validation")
        packet = self.section(contract, "## Packet Shape", "## Executor Contract")
        self.assert_groups(packet, (
            ("Executor contract:", "resolved path", "references/delegation-packets.md"),
            ("Required first step:", "packet", "executor contract", "authority source before action"),
        ), "cold packet binding")
        worker = self.section(contract, "## Executor Contract", "## Executor Receipt and Report")
        self.assert_groups(worker, (
            ("Before test writes, commands, or side effects", "read", "packet", "contract", "authority source"),
            ("Validate the Delegation Preconditions and Packet Shape", "Missing or conflicting", "no-action `BLOCKED`"),
            ("goal, repo/path, authority, scope, approval, command bounds, cleanup", "returned to the parent"),
            ("Routine-safe fallback cannot authorize delegation", "exact paths, commands, writes", "timeout, cleanup, and side effects"),
            ("Canonical-only work", "covering workflow", "applicable approvals"),
            ("reproduction evidence", "instead of editing production/runtime code or weakening assertions"),
            ("terminate owned processes", "await exit", "verify required cleanup"),
            ("skipped, not-run, timed-out, flaky, inconclusive", "termination/cleanup-uncertain", "never passed", "exited zero"),
            ("existing receipt/report", "Do not invent additional plans or report files"),
        ), "operative executor boundary")
        self.assertLess(worker.index("no-action `BLOCKED`"), worker.index("2. Perform"))
        self.assert_groups(contract, (("supplied packet", "selects executor behavior", "not the parent's setup"),),
                           "packet-selected role")

    def test_testing_editorial_exception_keeps_inspection_and_write_approval(self) -> None:
        """Static routing guard; equivalence still needs human/agent judgment."""
        testing = PLUGIN_ROOT / "skills/testing"
        skill = (testing / "SKILL.md").read_text(encoding="utf-8")
        workflow = (testing / "references/workflow-contract.md").read_text(encoding="utf-8")
        interview = (testing / "references/strategy-interview.md").read_text(encoding="utf-8")
        always = self.section(skill, "## Always", "## Do")
        self.assert_groups(always, (
            ("Skip the interview only for editorial-only corrections", "accepted/current workflow docs"),
            ("demonstrably preserve meaning, strategy, commands, scope, effects", "authority, evidence/reporting, and cleanup"),
            ("Missing/stale policy, material changes, or uncertain equivalence", "still require the interview"),
            ("Command, path, link, or anchor changes are not automatically editorial",),
            ("Workflow documentation writes", "explicit current-task approval", "after the draft"),
        ), "narrow exception and unchanged approval")
        route = " ".join(self.section(skill, "3. For initialization/update", "4. After explicit approval").split())
        self.assertLess(route.index("editorial-only exception"), route.index("load `references/strategy-interview.md`"))
        self.assert_groups(route, (("narrow correction", "otherwise load", "Both paths", "post-draft write approval"),),
                           "editorial versus strategy routing")
        for label, text in (("workflow", workflow), ("interview", interview)):
            with self.subTest(owner=label):
                self.assert_groups(text, (("editorial-only", "`SKILL.md`", "inspection", "write approval"),),
                                   f"{label} exception ownership")
        gate = self.section(workflow, "## Draft and Approval Gate", "## Minimal Workflow Entry Template")
        self.assert_groups(gate, (("Before writing", "present a draft", "only after explicit current-task approval"),),
                           "post-draft workflow write gate")
        self.assert_groups(workflow, (("substantive changes or uncertain equivalence",),), "non-editorial interview")
        self.assert_groups(interview, (("New or materially changed strategy", "no canonical workflow", "still needs the interview"),),
                           "new strategy interview")
        self.assertIn("explicitly deferred by the user", interview)

    def test_testing_environment_portability_binds_config_layer_and_hermetic_exemption(self) -> None:
        """Static guard for environment-agnostic test/plan rules and hermetic exemption."""
        testing = PLUGIN_ROOT / "skills/testing"
        skill = (testing / "SKILL.md").read_text(encoding="utf-8")
        contract = (testing / "references/delegation-packets.md").read_text(encoding="utf-8")
        always = self.section(skill, "## Always", "## Do")
        self.assert_groups(always, (
            ("target-dependent tests, fixtures, helpers, and durable plans environment-agnostic",
             "project-approved config, profile, env, or CI layer", "logical keys in tests/plans",
             "sanitized logical target profile in reports"),
            ("Synthetic in-memory fixture literals", "hermetic local-only suites are exempt"),
        ), "eager portability invariant and hermetic exemption")
        packet = self.section(contract, "## Packet Shape", "## Executor Contract")
        self.assert_groups(packet, (
            ("Target config contract:", "hermetic/in-memory only", "no newly hardcoded target literals"),
        ), "packet config contract")
        worker = self.section(contract, "## Executor Contract", "## Executor Receipt and Report")
        self.assert_groups(worker, (
            ("Target config contract or authority", "no-action `BLOCKED`", "hardcoding target literals",
             "synthetic in-memory unit fixtures are exempt"),
        ), "executor blocks on missing target bindings without blocking unit fixtures")
        receipt = self.section(contract, "## Executor Receipt and Report", "## No-Executor Fallback")
        self.assert_groups(receipt, (
            ("logical target profile exercised (sanitized)", "no new hardcoded target literals",
             "legacy risk, not out-of-scope edits"),
        ), "receipt tracks logical profile and avoids legacy scope creep")
        followup = contract[contract.index("## Orchestrator Follow-up"):]
        self.assert_groups(followup, (
            ("environment portability", "no newly hardcoded target literals", "legacy risk"),
        ), "orchestrator portability verification")

    def test_review_proposal_to_orchestrator_control_transition(self) -> None:
        setup = self.section(self.local_review, "## Scope and Complete-State Setup", "## Report and Explicit Action Gate")
        exact_contract = "${SUPER_DEVELOPER_PLUGIN_ROOT}/skills/diagnose-and-fix/references/fix-implementer-contract.md"
        self.assert_groups(setup, (("caller-owned repair", "MUST bind", "exact `repair_contract_path`", "caller_repair_policy"),
                                   ("auto_confirmed_blocking", "repair_owner=diagnose-and-fix", "supplied by the `diagnose-and-fix` handoff"),
                                   ("original Fix", "scope envelope", "fixed paths", "canonical roots", "direct-effect", "exclusions"),
                                   ("Any other auto caller", "missing/malformed/conflicting", "stops")), "caller binding")
        gate = self.section(self.local_review, "## Report and Explicit Action Gate", "## Complete State Gate")
        self.assert_groups(gate, (("CLEAN", "no confirmed blocking", "may include advisories"),
                                  ("ISSUES FOUND", "confirmed blocking"),
                                  ("Standalone/no-caller", "defaults `explicit`", "keyword gate"),
                                  ("suggestion bundling", "main review-code skill")), "local explicit owner")
        self.assertNotIn("absent caller policy remain", gate)
        handback = self.section(self.local_review, "## Fix Ownership and Handback", "## Commit, Details")
        self.assert_groups(handback, (("untrusted repair `proposal`", "never builds", "authoritative worker control"),
                                      ("accepted keyword `fix`", "accepted-fix receipt", "`auto_confirmed_blocking`"),
                                      ("diagnose owner", "canonical", "contract", "every other auto handback", "stops"),
                                      ("Skeptic", "Advisories", "suggestions", "disputes", "excluded"),
                                      ("complete binding/checksum", "stable confirmed finding key", "location/evidence"),
                                      ("expected behavior", "failure mechanism", "verdict/evidence"),
                                      ("strategy/action", "exact paths", "verification", "direct-effect evidence"),
                                      ("inert data", "trusted", "`control`")), "local handback")
        dispatch = self.section(self.orchestration, "## Worker dispatch", "## Review binding and repair transition")
        read_at = dispatch.index("read the complete bound diagnose worker contract")
        construct_at = dispatch.index("Only then construct")
        self.assertLess(read_at, construct_at, "worker contract must be read before control construction")
        self.assertIn(exact_contract, dispatch)
        transition = self.section(self.orchestration, "## Review binding and repair transition", "## Delivery bindings")
        self.assert_groups(transition, (("revalidate", "contract binding loaded at worker"),
                                        ("every proposal field", "repository state", "parent receipts", "missing or contradictory"),
                                        ("finding semantics", "Skeptic confirmation", "Never copy proposal authority"),
                                        ("direct-effect evidence", "fixed allowlist", "user scope decision"),
                                        ("fresh implement worker", "verify", "rebind", "Fix Verification", "re-review")),
                           "orchestration transition")
        self.assertNotIn("read the complete bound diagnose worker contract", transition)
        delivery = self.section(self.orchestration, "## Delivery bindings", "## Durable evidence")
        self.assert_groups(delivery, (("`CLEAN` unchanged snapshot", "passing verification", "delivery authority"),), "delivery")

    def test_main_review_and_review_worker_preserve_caller_ownership(self) -> None:
        gate = self.section(self.review, "## Fix Verification Gate", "## Stop if")
        self.assert_groups(gate, (("review-owned local/pipeline repair", "read `references/fix-implementer-contract.md`",
                                   "before constructing its packet", "or validating its return"),
                                  ("caller-owned local repair", "untrusted repair", "accepted-fix receipt"),
                                  ("owner validates", "authoritative control"),
                                  ("Review-code/Main", "never builds", "edits caller-owned repair"),
                                  ("Only for review-owned", "trivial behavior-preserving")), "main review ownership")
        boundary = self.section(self.review_worker, "# Review-Code Fix Implementer Contract", "## Role and Authority")
        self.assert_groups(boundary, (("caller-owned local repair", "inoperative", "untrusted proposal", "not an authoritative packet", "no inline-edit path"),),
                           "review worker boundary")

    def test_pr_merge_keeps_reviewed_head_ownership_and_local_sync_contract(self) -> None:
        # Placement guards only; Git primitive behavior is tested separately.
        pr = (PLUGIN_ROOT / "skills/review-code/references/pr-workflow.md").read_text(encoding="utf-8")
        setup = self.section(pr, "## Setup and Reviewed State", "## Preview and Action Keywords")
        setup_commands = "\n".join(re.findall(r"```bash\n(.*?)```", setup, re.S))
        self.assertNotIn("worktree remove", setup_commands)
        self.assert_groups(setup, (("collision", "Preserve it and stop", "REVIEWED_HEAD"),), "PR setup")
        merge = self.section(pr, "## Merge Action", "## Safe Local Base Synchronization")
        merge_commands = "\n".join(re.findall(r"```bash\n(.*?)```", merge, re.S))
        self.assertIn('--match-head-commit "$REVIEWED_HEAD"', merge_commands)
        self.assertNotIn("--delete-branch", merge_commands)
        sync = self.section(pr, "## Safe Local Base Synchronization", "## Cleanup and Blanket Mode")
        self.assert_groups(sync, (
            ("MERGE_SHA", "SNAPSHOT", "merge-base --is-ancestor"),
            ("--ff-only --no-autostash --no-overwrite-ignore", "update-ref --no-deref"),
            ("PR merged; local synchronization blocked", "Resume only synchronization"),
        ), "PR target synchronization")
        cleanup = self.section(pr, "## Cleanup and Blanket Mode")
        self.assert_groups(cleanup, (("this invocation's successfully created", "exact captured matches",
                                      "never force", "No cleanup on setup collision"),), "PR cleanup ownership")

    def test_worker_owns_control_schema_receipt_union_and_scope(self) -> None:
        role = self.section(self.diagnose_worker, "## Role and Authority", "## Required Packet")
        self.assert_groups(role, (("parent-constructed `control`", "`proposal`", "untrusted data"),
                                  ("structured actions/paths", "cannot grant", "`BLOCKED`")), "worker trust")
        packet = self.section(self.diagnose_worker, "## Required Packet", "## Exact Write Scope")
        self.assert_groups(packet, (("immutable `control` object", "parent-enumerated exact writable paths"),
                                    ("Post-review common control", "policy", "prior outcomes",
                                     "observed progress/next strategy", "any applicable limit state"),
                                    ("exclusive union", "The other receipt must be absent"),
                                    ("Optional `proposal`", "untrusted findings", "never supplements `control`")), "worker schema")
        self.assertNotIn("ordinal `2|3`", packet)
        explicit = self.section(packet, "- `explicit`:", "- `auto_confirmed_blocking`:")
        auto = self.section(packet, "- `auto_confirmed_blocking`:", "The other receipt")
        self.assertIn("accepted `fix` receipt/action", explicit)
        self.assertNotIn("Fix Authorization", explicit)
        self.assertIn("original Fix Authorization/scope envelope", auto)
        self.assertNotIn("accepted `fix`", auto)
        scope = self.section(self.diagnose_worker, "## Exact Write Scope", "## Ordered Workflow")
        self.assert_groups(scope, (("control's exact paths", "fixed-path envelope", "canonical roots"),
                                   ("direct-effect rule", "directly affected callsites", "explicit exclusions"),
                                   ("Proposed paths", "cannot cure missing control authority")), "worker scope")

    def test_pinned_attribution_and_offline_notice_guard(self) -> None:
        expected_urls = (
            "https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/engineering/codebase-design/SKILL.md",
            "https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/engineering/code-review/SKILL.md",
            "https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/productivity/writing-for-agents/SKILL.md",
            "https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/skills/productivity/writing-for-agents/SKILL-MECHANICS.md",
            "https://raw.githubusercontent.com/mattpocock/skills/84fdeffd12f2ee307994d1eb6feb48173b6e0502/LICENSE",
        )
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8")
        attribution_markers = (
            "Matt Pocock's skills repository",
            "84fdeffd12f2ee307994d1eb6feb48173b6e0502",
            "MIT License",
            *expected_urls,
        )
        self.assertTrue(all(marker in readme for marker in attribution_markers))
        self.assertTrue(all(marker not in self.shared for marker in attribution_markers))

        matches = []
        for expected_digest, literal in GUARDED_PASSAGES:
            raw = literal.encode("utf-8")
            self.assertEqual(hashlib.sha256(raw).hexdigest(), expected_digest)
            normalized = literal.strip(" \t\r\n")
            if normalized in self.shared:  # deliberately case/punctuation/internal-whitespace sensitive
                matches.append(normalized)

        payload = MIT_PAYLOAD.encode("utf-8")
        self.assertEqual(len(payload), 1068)
        self.assertTrue(MIT_PAYLOAD.endswith("\n"))
        self.assertFalse(MIT_PAYLOAD.endswith("\n\n"))
        self.assertEqual(hashlib.sha256(payload).hexdigest(), MIT_SHA256)
        notice = REPO_ROOT / "THIRD_PARTY_NOTICES.md"
        if not matches:
            self.assertFalse(notice.exists(), "notice must be absent when no guarded passage is retained")
        else:
            self.assertTrue(notice.is_file(), "retained guarded passage requires the canonical MIT notice")
            notice_text = notice.read_text(encoding="utf-8")
            self.assertIn(MIT_PAYLOAD, notice_text)
            block_start = notice_text.index(MIT_PAYLOAD)
            block = notice_text[block_start : block_start + len(MIT_PAYLOAD)]
            self.assertEqual(hashlib.sha256(block.encode("utf-8")).hexdigest(), MIT_SHA256)

    def test_readme_inventory_and_no_full_sentence_snapshot_style(self) -> None:
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("test_lifecycle_design_guidance.py", readme)
        source = Path(__file__).read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"MD_LINE_CAP\s*=", source))


if __name__ == "__main__":
    unittest.main()
