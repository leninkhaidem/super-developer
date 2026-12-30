from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path


ASSETS_DIR = Path(__file__).resolve().parents[1]
SLICEPROOF_PATH = ASSETS_DIR / "sliceproof.py"
REPORT_CONTRACT_PATH = ASSETS_DIR.parent / "references" / "quality" / "package-verification-contract.md"
REPORT_COMMIT = "0123456789abcdef0123456789abcdef01234567"


def load_sliceproof_module():
    spec = importlib.util.spec_from_file_location("sliceproof_under_test", SLICEPROOF_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load sliceproof.py for tests")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


SLICEPROOF = load_sliceproof_module()


def remove_h3_section(text: str, section: str) -> str:
    return re.sub(rf"\n### {re.escape(section)}\n.*?(?=\n### |\n## |\Z)", "\n", text, count=1, flags=re.DOTALL)


def snapshot_regular_files(root: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


class SliceproofFixture:
    def __init__(self, *, separate_roots: bool = False) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.external_tmp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.tmp.name)
        if separate_roots:
            self.repo = self.workspace / "code"
            self.artifact_root = self.workspace / "artifacts"
            self.repo.mkdir()
            self.artifact_root.mkdir()
        else:
            self.repo = self.workspace
            self.artifact_root = self.workspace
        self.external_worktree = Path(self.external_tmp.name)
        self.feature_dir = self.artifact_root / ".tasks" / "fixture"
        self.package_dir = self.feature_dir / "packages"
        self.reports_dir = self.feature_dir / "reports"
        self.slice_dir = self.artifact_root / ".planning" / "fixture" / "slices"
        self.package_path = self.package_dir / "WP1.md"
        self.report_path = self.reports_dir / "WP1.package-verification.md"
        self.feature_report_path = self.reports_dir / "feature-verification.md"
        self.tasks_path = self.feature_dir / "tasks.json"
        self.slice_path = self.slice_dir / "helper.md"
        self.feature_dir.mkdir(parents=True)
        self.package_dir.mkdir()
        self.reports_dir.mkdir()
        self.slice_dir.mkdir(parents=True)
        self.evidence_asset = self.repo / "plugins" / "super-developer" / "assets" / "sliceproof.py"
        self.evidence_test = self.repo / "plugins" / "super-developer" / "assets" / "tests" / "test_sliceproof.py"
        self.evidence_ref = self.repo / "plugins" / "super-developer" / "references" / "runtime" / "tool-usage.md"
        self.evidence_test.parent.mkdir(parents=True)
        self.evidence_ref.parent.mkdir(parents=True)
        self.evidence_asset.write_text("def validate_plan():\n    pass\n", encoding="utf-8")
        self.evidence_test.write_text("def test_validate_plan_accepts_valid_registry_package_slice_fixture():\n    pass\n", encoding="utf-8")
        self.evidence_ref.write_text("# Tool Usage\n\n## sliceproof.py\n", encoding="utf-8")
        (self.feature_dir / "SPEC.md").write_text(self.spec_text(), encoding="utf-8")
        self.slice_path.write_text(self.slice_text(), encoding="utf-8")
        self.package_path.write_text(self.package_text(), encoding="utf-8")
        self.write_plan(self.plan())

    def cleanup(self) -> None:
        self.tmp.cleanup()
        self.external_tmp.cleanup()

    def run(
        self,
        *args: str,
        env: dict[str, str] | None = None,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SLICEPROOF_PATH), *args],
            cwd=cwd or self.repo,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
        )

    def root_args(self) -> tuple[str, str, str, str]:
        return ("--artifact-root", str(self.artifact_root), "--code-root", str(self.repo))

    def git_checked(self, *args: str) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=self.repo,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed: {result.stdout}{result.stderr}")
        return result.stdout.strip()

    def init_git(self, branch: str = "wp/fixture/WP1") -> None:
        self.git_checked("init")
        self.git_checked("config", "user.email", "sliceproof@example.invalid")
        self.git_checked("config", "user.name", "Sliceproof Fixture")
        self.git_checked("config", "commit.gpgsign", "false")
        self.git_checked("checkout", "-b", branch)
        self.git_checked("add", ".")
        self.git_checked("commit", "-m", "initial fixture")

    def plan(self, *, include_proof_path: bool = False) -> dict:
        package = {
            "id": "WP1",
            "path": ".tasks/fixture/packages/WP1.md",
            "report_path": ".tasks/fixture/reports/WP1.package-verification.md",
            "status": "pending",
            "depends_on": [],
        }
        if include_proof_path:
            package["proof_path"] = ".tasks/fixture/proofs/WP1.proof.md"
        return {
            "feature": "fixture",
            "title": "Fixture",
            "status": "planned",
            "spec_path": ".tasks/fixture/SPEC.md",
            "authoritative_slices": [".planning/fixture/slices/helper.md"],
            "work_packages": [package],
        }

    def write_plan(self, plan: dict) -> None:
        self.tasks_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")

    def spec_text(self) -> str:
        return textwrap.dedent(
            """
            # Fixture Spec

            ## Trust Context
            - Actors: local developer invoking the helper CLI.
            - Lifespan: maintained.
            - Out-of-boundary dimensions: None.

            ## Acceptance
            - AC-1: helper validates the fixture plan — check: `sliceproof.py validate-plan` — expected: exit 0.
            - AC-2: helper validates completed package results — check: `sliceproof.py validate-package-complete` — expected: exit 0.
            """
        ).lstrip()

    def slice_text(self) -> str:
        return textwrap.dedent(
            """
            # Slice: Helper Behavior

            ### HELPER-OUTSIDE-998 — non-shared-understanding headings are ignored

            ## Shared Understanding
            ```md
            ### HELPER-CODE-999 — fenced code headings are examples only
            ```

            ### HELPER-PLAN-001 — Registry and package references validate mechanically
            The helper validates paths, required package sections, dependencies, and H3 IDs.

            ### HELPER-PROOF-002 - Result files and checklist coverage are mechanical
            The helper checks result coverage without semantic scoring.

            ### HELPER-CONTEXT-003
            Context-only IDs must be readable but do not create required result rows.

            ### HELPER-PIPE-004 — Result rows preserve A | B table content
            Escaped pipe characters in generated result table cells must round-trip through validation.

            ### HELPER-INTERFACE-005 — Interface-bearing rows require exactness
            Fixture report validation must identify interface-bearing Slice rows.

            **Interface contract**
            - Must exist: a stable fixture command interface.
            - Consumer: helper tests.
            - Exact interface: `validate-package-complete` returns JSON.
            - Forbidden behaviors: missing matrix rows or dirty evidence must not pass.
            - Expected evidence: code/test/static evidence anchors plus forbidden-behavior falsification.
            """
        ).lstrip()

    def package_text(
        self,
        *,
        missing_section: str | None = None,
        must_id: str | None = "HELPER-PLAN-001",
        context_id: str | None = "HELPER-CONTEXT-003",
        primary_paths: list[str] | None = None,
        acceptance_checklist: str | None = None,
    ) -> str:
        must_line = (
            "- Registry and package references validate mechanically"
            if must_id is None
            else f"- `{must_id}` — Registry and package references validate mechanically"
        )
        context_line = (
            "- Context-only IDs stay required reading"
            if context_id is None
            else f"- `{context_id}` — Context-only IDs stay required reading"
        )
        primary_paths = primary_paths or ["plugins/super-developer/assets/sliceproof.py"]
        sections = {
            "Scope": "Validate the Slice-first helper behavior with deterministic fixtures.",
            "Assigned Slices": textwrap.dedent(
                f"""
                ### `.planning/fixture/slices/helper.md`
                Must satisfy:
                {must_line}
                - `HELPER-PROOF-002` — Result files and checklist coverage are mechanical

                Context only:
                {context_line}
                """
            ).strip(),
            "Primary Paths": "\n".join(f"- `{path}`" for path in primary_paths),
            "Verification Expectations": textwrap.dedent(
                """
                - `sliceproof.py validate-plan` succeeds for the valid fixture.
                - `sliceproof.py validate-package-complete` fails FAIL/blocker reports and passes complete results.
                """
            ).strip(),
            "Acceptance Checklist": (
                acceptance_checklist
                if acceptance_checklist is not None
                else textwrap.dedent(
                    """
                    - AC-1: HELPER-PLAN-001 — registry and package references validate mechanically — check: `sliceproof.py validate-plan` — expected: exit 0.
                    - AC-2: HELPER-PROOF-002 — completed package results validate mechanically — check: `sliceproof.py validate-package-complete` — expected: exit 0.
                    """
                ).strip()
            ),
            "Package Verification Report": "- `.tasks/fixture/reports/WP1.package-verification.md`",
            "Dependencies": "- None.",
        }
        if missing_section:
            sections.pop(missing_section)
        body = ["# Work Package: WP1 — Helper behavior", ""]
        for name, value in sections.items():
            body.extend([f"## {name}", value, ""])
        return "\n".join(body)

    def report_text(
        self,
        *,
        worktree: str | None = None,
        git_ref: str | None = None,
        commit: str | None = None,
        ac2_pointer: str | None = None,
        gaps: str = "- none",
        plan_gaps: str = "- none",
    ) -> str:
        worktree = str(self.repo.resolve(strict=False)) if worktree is None else worktree
        git_ref = "wp/fixture/WP1" if git_ref is None else git_ref
        commit = REPORT_COMMIT if commit is None else commit
        ac2_pointer = ac2_pointer or "`sliceproof.py validate-package-complete` (exit 0; fixture observed pass)"
        return textwrap.dedent(
            f"""
            ## Package Verification: WP1

            ### Verdict
            PASS

            ## Acceptance Checklist Result
            - AC-1: pass — pointer: `plugins/super-developer/assets/sliceproof.py` — observed: exit 0; fixture ran validate-plan.
            - AC-2: pass — pointer: {ac2_pointer}

            ## Blocking findings
            - none

            ## Advisory notes
            - none

            ## Plan gaps
            {plan_gaps}

            ## Reviewed state
            - Worktree: `{worktree}`
            - Git Ref: `{git_ref}`
            - Commit: `{commit}`

            ## Gaps
            {gaps}
            """
        ).lstrip()

    def write_completed_report(self, **kwargs) -> None:
        self.report_path.write_text(self.report_text(**kwargs), encoding="utf-8")

    def feature_report_text(
        self,
        *,
        acceptance_body: str | None = None,
        live_verification_body: str | None = "- Status: not run",
    ) -> str:
        body = (
            acceptance_body
            if acceptance_body is not None
            else textwrap.dedent(
                """
                | Item | Result | Evidence |
                |---|---|---|
                | `AC-1` | PASS | pointer: `plugins/super-developer/assets/sliceproof.py` — observed: exit 0; fixture validated plan. |
                | `AC-2` | PASS | pointer: `sliceproof.py validate-package-complete` — observed: exit 0; fixture validated package result. |
                """
            ).strip()
        )
        sections = [
            "# Feature Verification: fixture",
            "",
            "## Acceptance",
            body,
        ]
        if live_verification_body is not None:
            sections.extend(["", "## Live Verification", live_verification_body])
        return "\n".join(sections) + "\n"

    def write_feature_report(self, **kwargs) -> None:
        self.feature_report_path.write_text(self.feature_report_text(**kwargs), encoding="utf-8")

    def write_simple_package_artifacts(self, package_id: str, *, must_ids: list[str], context_ids: list[str] | None = None) -> None:
        context_ids = context_ids or []
        titles = {
            "HELPER-PLAN-001": "Registry and package references validate mechanically",
            "HELPER-PROOF-002": "Result files and checklist coverage are mechanical",
            "HELPER-CONTEXT-003": "Context-only IDs stay required reading",
            "HELPER-PIPE-004": "Result rows preserve table content",
            "HELPER-INTERFACE-005": "Interface-bearing rows require exactness",
        }
        report_rel = f".tasks/fixture/reports/{package_id}.package-verification.md"
        package_path = self.package_dir / f"{package_id}.md"
        report_path = self.reports_dir / f"{package_id}.package-verification.md"
        package_lines = [
            f"# Work Package: {package_id} — Helper behavior",
            "",
            "## Scope",
            f"Validate simple package {package_id} behavior with deterministic fixtures.",
            "",
            "## Assigned Slices",
            "### `.planning/fixture/slices/helper.md`",
            "Must satisfy:",
            *[f"- `{slice_id}` — {titles[slice_id]}" for slice_id in must_ids],
        ]
        if context_ids:
            package_lines.extend([
                "",
                "Context only:",
                *[f"- `{slice_id}` — {titles[slice_id]}" for slice_id in context_ids],
            ])
        package_lines.extend([
            "",
            "## Primary Paths",
            "- `plugins/super-developer/assets/sliceproof.py`",
            "",
            "## Verification Expectations",
            f"- `{package_id}` fixture report validates mechanically.",
            "",
            "## Acceptance Checklist",
            f"- AC-1: {', '.join(must_ids)} — {package_id} fixture report validates mechanically — check: `sliceproof.py validate-package-complete` — expected: exit 0.",
            "",
            "## Package Verification Report",
            f"- `{report_rel}`",
            "",
            "## Dependencies",
            "- None.",
            "",
        ])
        package_path.write_text("\n".join(package_lines), encoding="utf-8")
        report_path.write_text(self.report_text(git_ref=f"wp/fixture/{package_id}"), encoding="utf-8")


class ReportContractTemplateTests(unittest.TestCase):
    """The canonical template must hand authors every required section.

    A required section is only frictionless if copying the contract's own template satisfies it. If the two ever
    drift, every report authored from the contract fails the helper for a reason the contract does not mention.
    """

    def test_contract_template_carries_every_required_report_section(self) -> None:
        contract = REPORT_CONTRACT_PATH.read_text(encoding="utf-8")
        fences = re.findall(r"^```md\n(.*?)^```", contract, flags=re.DOTALL | re.MULTILINE)
        self.assertTrue(fences, f"{REPORT_CONTRACT_PATH} no longer contains a ```md report template")
        template_sections = set(SLICEPROOF.split_h2_sections(fences[0]))
        self.assertEqual(set(), SLICEPROOF.REQUIRED_REPORT_SECTIONS - template_sections)


class SliceproofTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = SliceproofFixture()

    def tearDown(self) -> None:
        self.fixture.cleanup()

    def test_validate_plan_accepts_new_shape_registry_without_proof_path(self) -> None:
        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(["WP1"], data["packages"])
        self.assertNotIn("proof_path", self.fixture.plan()["work_packages"][0])
        self.assertNotIn("create-proof", SLICEPROOF_PATH.read_text(encoding="utf-8"))
        self.assertNotIn("validate-proof", SLICEPROOF_PATH.read_text(encoding="utf-8"))
        self.assertNotIn("proof_path", SLICEPROOF.REGISTRY_PACKAGE_KEYS)

    def test_validate_plan_accepts_bootstrap_registry_that_still_declares_proof_path(self) -> None:
        proofs = self.fixture.feature_dir / "proofs"
        proofs.mkdir()
        (proofs / "WP1.proof.md").write_text("# leftover historical proof\n", encoding="utf-8")
        self.fixture.write_plan(self.fixture.plan(include_proof_path=True))
        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_validate_plan_supports_explicit_sidecar_artifact_and_code_roots(self) -> None:
        fixture = SliceproofFixture(separate_roots=True)
        try:
            self.assertFalse((fixture.artifact_root / "plugins").exists())
            self.assertTrue((fixture.repo / "plugins" / "super-developer" / "assets" / "sliceproof.py").is_file())

            result = fixture.run("validate-plan", *fixture.root_args(), ".tasks/fixture/tasks.json")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(str(fixture.artifact_root.resolve(strict=False)), data["artifact_root"])
            self.assertEqual(str(fixture.repo.resolve(strict=False)), data["code_root"])

            default_root_result = fixture.run("validate-plan", ".tasks/fixture/tasks.json")
            self.assertNotEqual(0, default_root_result.returncode, default_root_result.stdout + default_root_result.stderr)
            self.assertIn("file not found", "\n".join(json.loads(default_root_result.stderr)["errors"]))

            swapped_roots = fixture.run(
                "validate-plan",
                "--artifact-root",
                str(fixture.repo),
                "--code-root",
                str(fixture.artifact_root),
                ".tasks/fixture/tasks.json",
            )
            self.assertNotEqual(0, swapped_roots.returncode, swapped_roots.stdout + swapped_roots.stderr)
            self.assertIn("file not found", "\n".join(json.loads(swapped_roots.stderr)["errors"]))
        finally:
            fixture.cleanup()

    def test_explicit_roots_apply_to_remaining_helper_commands(self) -> None:
        fixture = SliceproofFixture(separate_roots=True)
        try:
            fixture.write_completed_report()
            package_check = fixture.run("validate-package-complete", *fixture.root_args(), ".tasks/fixture/tasks.json", "--package", "WP1")
            self.assertEqual(0, package_check.returncode, package_check.stdout + package_check.stderr)

            plan = fixture.plan()
            plan["work_packages"][0]["status"] = "done"
            fixture.write_plan(plan)
            fixture.write_feature_report()
            final_check = fixture.run("validate-final", *fixture.root_args(), ".tasks/fixture/tasks.json")
            self.assertEqual(0, final_check.returncode, final_check.stdout + final_check.stderr)
        finally:
            fixture.cleanup()

    def test_render_report_is_deterministic_read_only_and_incomplete(self) -> None:
        expected = textwrap.dedent(
            """
            ## Package Verification: WP1

            ### Verdict
            PENDING_VERIFICATION

            ## Acceptance Checklist Result
            | Item | Result | Evidence |
            |---|---|---|
            | `AC-1` | pending | missing evidence: AC-1 not verified; replace with pointer plus observed output. |
            | `AC-2` | pending | missing evidence: AC-2 not verified; replace with pointer plus observed output. |

            ## Blocking findings
            - none

            ## Advisory notes
            - generated skeleton only; replace pending rows with verifier-observed evidence.

            ## Plan gaps
            - none

            ## Reviewed state
            - Worktree/ref/commit of the code verified: pending; missing verifier-observed state.

            ## Gaps
            - none
            """
        ).lstrip()
        before = snapshot_regular_files(self.fixture.workspace)

        first = self.fixture.run("render-report", str(self.fixture.tasks_path), "--package", "WP1")
        second = self.fixture.run("render-report", str(self.fixture.tasks_path), "--package", "WP1")

        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self.assertEqual(0, second.returncode, second.stdout + second.stderr)
        self.assertEqual(expected, first.stdout)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual("", first.stderr)
        self.assertEqual(before, snapshot_regular_files(self.fixture.workspace))
        self.assertFalse(self.fixture.report_path.exists())

        self.fixture.report_path.write_text(first.stdout, encoding="utf-8")
        completion = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertNotEqual(0, completion.returncode, completion.stdout + completion.stderr)
        errors = "\n".join(json.loads(completion.stderr)["errors"])
        self.assertIn("Verdict must be PASS (found PENDING_VERIFICATION)", errors)
        self.assertIn("checklist item AC-1 result must be pass (found 'pending')", errors)

    @unittest.skipUnless(shutil.which("bash"), "documented create-only recipe requires bash")
    def test_documented_report_creation_is_exclusive_and_failure_leaves_no_file(self) -> None:
        usage = (ASSETS_DIR.parent / "references" / "runtime" / "tool-usage.md").read_text(encoding="utf-8")
        recipe_section = usage.split("A safe create-only pattern is:", 1)[1]
        recipe = recipe_section.split("```bash\n", 1)[1].split("```", 1)[0]
        recipe = recipe.replace("<feature>", "fixture")
        env = {
            **os.environ,
            "SUPER_DEVELOPER_PLUGIN_ROOT": str(ASSETS_DIR.parent),
            "ARTIFACT_ROOT": str(self.fixture.artifact_root),
            "CODE_ROOT": str(self.fixture.repo),
            "REPORT_PATH": str(self.fixture.report_path),
        }

        def run(prefix: str = "") -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                ["bash", "-c", prefix + recipe], cwd=self.fixture.repo, env=env,
                text=True, capture_output=True, timeout=10, check=False,
            )

        # A failed producer, even one with partial stdout, must not consume the destination.
        failed = run("python3() { printf 'partial report'; return 7; };\n")
        self.assertEqual(7, failed.returncode, failed.stderr)
        self.assertFalse(self.fixture.report_path.exists())
        empty = run("python3() { return 0; };\n")
        self.assertNotEqual(0, empty.returncode)
        self.assertFalse(self.fixture.report_path.exists())

        invalid = self.fixture.plan()
        invalid["work_packages"][0]["report_path"] = "../invalid.package-verification.md"
        self.fixture.write_plan(invalid)
        rejected = run()
        self.assertNotEqual(0, rejected.returncode, rejected.stdout + rejected.stderr)
        self.assertFalse(self.fixture.report_path.exists())
        self.fixture.write_plan(self.fixture.plan())

        created = run()
        self.assertEqual(0, created.returncode, created.stdout + created.stderr)
        self.assertIn("PENDING_VERIFICATION", self.fixture.report_path.read_text(encoding="utf-8"))
        # Existing result and gap history are never replaced by a fresh skeleton.
        history = b"Existing evidence\n## Plan gaps\n- warrant: plan-gap open historical obligation\n"
        self.fixture.report_path.write_bytes(history)
        existing = run()
        self.assertNotEqual(0, existing.returncode)
        self.assertEqual(history, self.fixture.report_path.read_bytes())

    def test_render_report_supports_sidecar_code_root_and_missing_package_error(self) -> None:
        fixture = SliceproofFixture(separate_roots=True)
        try:
            result = fixture.run("render-report", *fixture.root_args(), ".tasks/fixture/tasks.json", "--package", "WP1")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("## Plan gaps\n- none", result.stdout)
            self.assertIn("## Reviewed state", result.stdout)
            self.assertFalse(fixture.report_path.exists())

            unknown = fixture.run("render-report", *fixture.root_args(), ".tasks/fixture/tasks.json", "--package", "WP9")
            self.assertNotEqual(0, unknown.returncode, unknown.stdout + unknown.stderr)
            self.assertIn("unknown package id WP9", "\n".join(json.loads(unknown.stderr)["errors"]))
        finally:
            fixture.cleanup()

    def test_render_report_uses_plan_validation_for_malformed_paths_and_acceptance_items(self) -> None:
        cases = []

        def malformed_report_path(fixture: SliceproofFixture) -> None:
            plan = fixture.plan()
            plan["work_packages"][0]["report_path"] = "../WP1.package-verification.md"
            fixture.write_plan(plan)

        cases.append((malformed_report_path, "path must not contain"))

        def malformed_acceptance_item(fixture: SliceproofFixture) -> None:
            fixture.package_path.write_text(
                fixture.package_text(acceptance_checklist="- verifies without a stable id — check: `x`"),
                encoding="utf-8",
            )

        cases.append((malformed_acceptance_item, "must start with a stable ID"))

        for mutate, expected_error in cases:
            with self.subTest(expected_error=expected_error):
                fixture = SliceproofFixture()
                try:
                    mutate(fixture)
                    render = fixture.run("render-report", str(fixture.tasks_path), "--package", "WP1")
                    validate = fixture.run("validate-plan", str(fixture.tasks_path))
                    self.assertNotEqual(0, render.returncode, render.stdout + render.stderr)
                    self.assertNotEqual(0, validate.returncode, validate.stdout + validate.stderr)
                    self.assertIn(expected_error, "\n".join(json.loads(render.stderr)["errors"]))
                    self.assertIn(expected_error, "\n".join(json.loads(validate.stderr)["errors"]))
                finally:
                    fixture.cleanup()

    def test_render_report_markdown_table_pipe_escaping_matches_parser(self) -> None:
        escaped = SLICEPROOF.markdown_table_cell("AC-1: A | B")
        self.assertEqual(r"AC-1: A \| B", escaped)
        self.assertEqual(
            ["AC-1: A | B", "pending", "missing evidence"],
            SLICEPROOF.split_markdown_table_row(f"| {escaped} | pending | missing evidence |"),
        )

    def test_validate_plan_accepts_stable_gap_reordered_ids_and_rejects_duplicate_or_dangling(self) -> None:
        self.fixture.write_simple_package_artifacts("WP3", must_ids=["HELPER-PIPE-004"])
        self.fixture.write_simple_package_artifacts("WP10", must_ids=["HELPER-INTERFACE-005"])
        plan = self.fixture.plan()
        wp1 = plan["work_packages"][0]
        wp3 = {
            "id": "WP3",
            "path": ".tasks/fixture/packages/WP3.md",
            "report_path": ".tasks/fixture/reports/WP3.package-verification.md",
            "status": "pending",
            "depends_on": [],
        }
        wp10 = {
            "id": "WP10",
            "path": ".tasks/fixture/packages/WP10.md",
            "report_path": ".tasks/fixture/reports/WP10.package-verification.md",
            "status": "pending",
            "depends_on": [],
        }
        plan["work_packages"] = [wp3, wp1, wp10]
        self.fixture.write_plan(plan)
        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["WP3", "WP1", "WP10"], json.loads(result.stdout)["packages"])

        duplicate = {**plan, "work_packages": [wp3, wp1, {**wp10, "id": "WP1"}]}
        self.fixture.write_plan(duplicate)
        dup_result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, dup_result.returncode, dup_result.stdout + dup_result.stderr)
        self.assertIn("duplicate package id WP1", "\n".join(json.loads(dup_result.stderr)["errors"]))

        dangling = {**plan, "work_packages": [{**wp3, "depends_on": ["WP9"]}, wp1, wp10]}
        self.fixture.write_plan(dangling)
        dangling_result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, dangling_result.returncode, dangling_result.stdout + dangling_result.stderr)
        self.assertIn("unknown package id WP9", "\n".join(json.loads(dangling_result.stderr)["errors"]))

    def test_explicit_roots_reject_artifact_and_code_path_escape_masking(self) -> None:
        if not hasattr(os, "symlink"):
            self.skipTest("symlink not available on this platform")
        cases = []

        def artifact_symlink_mask(fixture: SliceproofFixture) -> None:
            fixture.package_path.unlink()
            outside = fixture.external_worktree / "WP1.md"
            outside.write_text(fixture.package_text(), encoding="utf-8")
            fixture.package_path.symlink_to(outside)
            code_package = fixture.repo / ".tasks" / "fixture" / "packages" / "WP1.md"
            code_package.parent.mkdir(parents=True)
            code_package.write_text(fixture.package_text(), encoding="utf-8")

        cases.append(("artifact symlink escape masked by code root", artifact_symlink_mask, "path escapes artifact root"))

        def missing_artifact_mask(fixture: SliceproofFixture) -> None:
            fixture.package_path.unlink()
            code_package = fixture.repo / ".tasks" / "fixture" / "packages" / "WP1.md"
            code_package.parent.mkdir(parents=True)
            code_package.write_text(fixture.package_text(), encoding="utf-8")

        cases.append(("missing artifact file masked by code root", missing_artifact_mask, "file not found"))

        def code_symlink_mask(fixture: SliceproofFixture) -> None:
            fixture.package_path.write_text(fixture.package_text(primary_paths=["src/escape.py"]), encoding="utf-8")
            artifact_source = fixture.artifact_root / "src" / "escape.py"
            artifact_source.parent.mkdir()
            artifact_source.write_text("# artifact-only source must not mask code-root escape\n", encoding="utf-8")
            outside = fixture.external_worktree / "escape.py"
            outside.write_text("# outside code root\n", encoding="utf-8")
            (fixture.repo / "src").symlink_to(fixture.external_worktree)

        cases.append(("code symlink escape masked by artifact root", code_symlink_mask, "path escapes code root"))

        def absolute_code_primary(fixture: SliceproofFixture) -> None:
            fixture.package_path.write_text(fixture.package_text(primary_paths=[str(fixture.repo / "absolute.py")]), encoding="utf-8")

        cases.append(("absolute code primary", absolute_code_primary, "not absolute/home/drive-qualified"))

        def parent_artifact_path(fixture: SliceproofFixture) -> None:
            plan = fixture.plan()
            plan["spec_path"] = "../SPEC.md"
            fixture.write_plan(plan)

        cases.append(("parent artifact path", parent_artifact_path, "path must not contain"))

        for name, mutate, expected_error in cases:
            with self.subTest(name=name):
                fixture = SliceproofFixture(separate_roots=True)
                try:
                    mutate(fixture)
                    result = fixture.run("validate-plan", *fixture.root_args(), ".tasks/fixture/tasks.json")
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    self.assertIn(expected_error, "\n".join(json.loads(result.stderr)["errors"]))
                finally:
                    fixture.cleanup()

    def test_validate_plan_rejects_registry_path_package_report_and_h3_failures(self) -> None:
        cases = []

        unsupported_plan = self.fixture.plan()
        unsupported_plan["schema_extra"] = 4
        cases.append(("unsupported registry field", lambda fixture: fixture.write_plan(unsupported_plan), "unsupported registry field"))

        unsafe_plan = self.fixture.plan()
        unsafe_plan["work_packages"][0]["path"] = "../escape.md"
        cases.append(("unsafe path", lambda fixture: fixture.write_plan(unsafe_plan), "path must not contain"))

        unsafe_report = self.fixture.plan()
        unsafe_report["work_packages"][0]["report_path"] = "/tmp/WP1.package-verification.md"
        cases.append(("unsafe report path", lambda fixture: fixture.write_plan(unsafe_report), "not absolute/home/drive-qualified"))

        missing_section_text = self.fixture.package_text(missing_section="Package Verification Report")
        cases.append(("missing report section", lambda fixture: fixture.package_path.write_text(missing_section_text, encoding="utf-8"), "missing required section ## Package Verification Report"))

        unknown_dependency = self.fixture.plan()
        unknown_dependency["work_packages"][0]["depends_on"] = ["WP9"]
        cases.append(("unknown dependency", lambda fixture: fixture.write_plan(unknown_dependency), "unknown package id WP9"))

        missing_h3 = self.fixture.package_text(must_id="HELPER-MISSING-404")
        cases.append(("missing H3", lambda fixture: fixture.package_path.write_text(missing_h3, encoding="utf-8"), "not found as H3"))

        fenced_h3 = self.fixture.package_text(must_id="HELPER-CODE-999")
        cases.append(("fenced H3 ignored", lambda fixture: fixture.package_path.write_text(fenced_h3, encoding="utf-8"), "not found as H3"))

        outside_shared_h3 = self.fixture.package_text(must_id="HELPER-OUTSIDE-998")
        cases.append(("outside Shared Understanding H3 ignored", lambda fixture: fixture.package_path.write_text(outside_shared_h3, encoding="utf-8"), "not found as H3"))

        for name, mutate, expected_error in cases:
            with self.subTest(name=name):
                fixture = SliceproofFixture()
                try:
                    mutate(fixture)
                    result = fixture.run("validate-plan", str(fixture.tasks_path))
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    self.assertIn(expected_error, "\n".join(json.loads(result.stderr)["errors"]))
                finally:
                    fixture.cleanup()

    def test_validate_plan_rejects_malformed_assignment_ids_in_must_and_context_lists(self) -> None:
        cases = [
            ("must lowercase", lambda fixture: fixture.package_path.write_text(fixture.package_text(must_id="helper-plan-001"), encoding="utf-8"), "must_satisfy ID 'helper-plan-001' has unsupported shape"),
            ("must bad shape", lambda fixture: fixture.package_path.write_text(fixture.package_text(must_id="HELPER-PLAN"), encoding="utf-8"), "must_satisfy ID 'HELPER-PLAN' has unsupported shape"),
            ("must missing", lambda fixture: fixture.package_path.write_text(fixture.package_text(must_id=None), encoding="utf-8"), "must_satisfy ID 'Registry and package references validate mechanically' has unsupported shape"),
            ("context lowercase", lambda fixture: fixture.package_path.write_text(fixture.package_text(context_id="helper-context-003"), encoding="utf-8"), "context_only ID 'helper-context-003' has unsupported shape"),
            ("context bad shape", lambda fixture: fixture.package_path.write_text(fixture.package_text(context_id="HELPER-CONTEXT"), encoding="utf-8"), "context_only ID 'HELPER-CONTEXT' has unsupported shape"),
            ("context missing", lambda fixture: fixture.package_path.write_text(fixture.package_text(context_id=None), encoding="utf-8"), "context_only ID 'Context-only IDs stay required reading' has unsupported shape"),
        ]
        for name, mutate, expected_error in cases:
            with self.subTest(name=name):
                fixture = SliceproofFixture()
                try:
                    mutate(fixture)
                    result = fixture.run("validate-plan", str(fixture.tasks_path))
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    self.assertIn(expected_error, "\n".join(json.loads(result.stderr)["errors"]))
                finally:
                    fixture.cleanup()

    def test_cli_reports_structured_json_for_common_io_failures(self) -> None:
        directory_input = self.fixture.run("validate-plan", str(self.fixture.feature_dir))
        self.assertNotEqual(0, directory_input.returncode)
        self.assertNotIn("Traceback", directory_input.stderr)
        directory_errors = json.loads(directory_input.stderr)["errors"]
        self.assertIn("unable to read", "\n".join(directory_errors))

        self.fixture.slice_path.write_bytes(b"\xff")
        decode_error = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, decode_error.returncode)
        self.assertNotIn("Traceback", decode_error.stderr)
        self.assertIn("unable to decode UTF-8", "\n".join(json.loads(decode_error.stderr)["errors"]))

    def test_missing_assigned_h3_fails_closed_with_section_scoped_error(self) -> None:
        self.fixture.slice_path.write_text(remove_h3_section(self.fixture.slice_path.read_text(encoding="utf-8"), "HELPER-CONTEXT-003"), encoding="utf-8")

        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))

        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "assigned H3 'HELPER-CONTEXT-003' not found in Slice '.planning/fixture/slices/helper.md'",
            "\n".join(json.loads(result.stderr)["errors"]),
        )

    def test_validate_package_complete_accepts_new_shape_without_eight_section_proof(self) -> None:
        self.fixture.write_completed_report()
        fake_bin = self.fixture.repo / "fake-bin"
        fake_bin.mkdir()
        marker = self.fixture.repo / "git-was-called"
        fake_git = fake_bin / "git"
        fake_git.write_text(
            "#!/bin/sh\n"
            "echo invoked > \"$SLICEPROOF_FAKE_GIT_MARKER\"\n"
            "exit 99\n",
            encoding="utf-8",
        )
        fake_git.chmod(0o700)
        env = os.environ.copy()
        env["PATH"] = f"{fake_bin}{os.pathsep}{env.get('PATH', '')}"
        env["SLICEPROOF_FAKE_GIT_MARKER"] = str(marker)

        result = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1", env=env)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual("pending", data["package_status"])
        self.assertTrue(data["new_shape"])
        self.assertTrue(data["mechanical_only"])
        self.assertFalse(data["semantic_done"])
        self.assertNotIn("proof_path", data)
        self.assertFalse((self.fixture.feature_dir / "proofs" / "WP1.proof.md").exists())
        self.assertFalse(marker.exists(), "validate-package-complete unexpectedly invoked git")

        unknown = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP9")
        self.assertNotEqual(0, unknown.returncode)
        self.assertIn("unknown package id WP9", "\n".join(json.loads(unknown.stderr)["errors"]))

    def test_proof_path_plus_report_path_cannot_cheap_pass_as_new_shape(self) -> None:
        proofs = self.fixture.feature_dir / "proofs"
        proofs.mkdir()
        (proofs / "WP1.proof.md").write_text("# leftover historical proof\n", encoding="utf-8")
        self.fixture.write_plan(self.fixture.plan(include_proof_path=True))
        self.fixture.write_completed_report()

        result = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("cannot apply new-shape PASS while proof_path is declared", "\n".join(json.loads(result.stderr)["errors"]))

        plan = self.fixture.plan(include_proof_path=True)
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        final = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertNotEqual(0, final.returncode, final.stdout + final.stderr)
        self.assertIn("cannot apply new-shape PASS while proof_path is declared", "\n".join(json.loads(final.stderr)["errors"]))

    def test_fail_or_blocker_report_cannot_complete(self) -> None:
        good = self.fixture.report_text()
        cases = [
            ("fail verdict", good.replace("\nPASS\n", "\nFAIL\n"), "Verdict must be PASS"),
            (
                "open blocker",
                good.replace("## Blocking findings\n- none", "## Blocking findings\n- data loss risk"),
                "open blocking findings",
            ),
            (
                "non-pass item",
                good.replace("- AC-2: pass —", "- AC-2: fail —"),
                "result must be pass",
            ),
        ]
        for name, report_text, expected in cases:
            with self.subTest(name=name):
                self.fixture.report_path.write_text(report_text, encoding="utf-8")
                result = self.fixture.run(
                    "validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1"
                )
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(expected, "\n".join(json.loads(result.stderr)["errors"]))

    def test_hollow_non_path_pass_is_not_semantic_done(self) -> None:
        self.fixture.write_completed_report(ac2_pointer="looks good, observed success")
        result = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        self.assertTrue(data["mechanical_only"])
        self.assertFalse(data["semantic_done"])

    def test_pointer_resolve_keeps_symlink_and_escape_coverage(self) -> None:
        if not hasattr(os, "symlink"):
            self.skipTest("symlink not available on this platform")

        cases = []

        def missing_path(fixture: SliceproofFixture) -> None:
            fixture.write_completed_report(ac2_pointer="`plugins/super-developer/assets/missing.py`")

        cases.append(("missing path", missing_path, "file not found"))

        def absolute_path(fixture: SliceproofFixture) -> None:
            fixture.write_completed_report(ac2_pointer="`/tmp/escape.py`")

        cases.append(("absolute path", absolute_path, "not absolute/home/drive-qualified"))

        def home_path(fixture: SliceproofFixture) -> None:
            fixture.write_completed_report(ac2_pointer="`~/escape.py`")

        cases.append(("home path", home_path, "not absolute/home/drive-qualified"))

        def parent_escape(fixture: SliceproofFixture) -> None:
            fixture.write_completed_report(ac2_pointer="`../escape.py`")

        cases.append(("parent escape", parent_escape, "path must not contain"))

        def symlink_escape(fixture: SliceproofFixture) -> None:
            outside = fixture.external_worktree / "outside.py"
            outside.write_text("escaped\n", encoding="utf-8")
            link = fixture.repo / "plugins" / "super-developer" / "assets" / "escaped.py"
            os.symlink(outside, link)
            fixture.write_completed_report(ac2_pointer="`plugins/super-developer/assets/escaped.py`")

        cases.append(("symlink escape", symlink_escape, "refusing symlink-escaped pointer"))

        for name, mutate, expected in cases:
            with self.subTest(name=name):
                fixture = SliceproofFixture()
                try:
                    mutate(fixture)
                    result = fixture.run("validate-package-complete", str(fixture.tasks_path), "--package", "WP1")
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    self.assertIn(expected, "\n".join(json.loads(result.stderr)["errors"]))
                finally:
                    fixture.cleanup()

        self.fixture.write_completed_report(ac2_pointer="`test:plugins/super-developer/assets/tests/test_sliceproof.py::missing`")
        test_id = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertEqual(0, test_id.returncode, test_id.stdout + test_id.stderr)

        self.fixture.write_completed_report(ac2_pointer="`python3 -m pytest plugins/super-developer/assets/tests/missing.py`")
        command = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertEqual(0, command.returncode, command.stdout + command.stderr)

    def test_validate_final_passes_without_git_metadata_and_does_not_call_git(self) -> None:
        self.fixture.write_completed_report()
        self.fixture.write_feature_report()
        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        fake_bin = self.fixture.repo / "fake-bin"
        fake_bin.mkdir()
        marker = self.fixture.repo / "git-was-called"
        fake_git = fake_bin / "git"
        fake_git.write_text(
            "#!/bin/sh\n"
            "echo invoked > \"$SLICEPROOF_FAKE_GIT_MARKER\"\n"
            "exit 99\n",
            encoding="utf-8",
        )
        fake_git.chmod(0o700)
        env = os.environ.copy()
        env["PATH"] = f"{fake_bin}{os.pathsep}{env.get('PATH', '')}"
        env["SLICEPROOF_FAKE_GIT_MARKER"] = str(marker)

        result = self.fixture.run("validate-final", str(self.fixture.tasks_path), env=env)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertFalse(json.loads(result.stdout)["semantic_done"])
        self.assertFalse(marker.exists(), "validate-final unexpectedly invoked git")

    def test_validate_final_does_not_compare_report_git_fields_to_current_checkout(self) -> None:
        self.fixture.init_git(branch="current/branch")
        self.fixture.write_completed_report(
            worktree=str(self.fixture.repo.parent / "other-worktree"),
            git_ref="refs/heads/not-current",
            commit=REPORT_COMMIT,
        )
        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        self.fixture.write_feature_report()

        result = self.fixture.run("validate-final", str(self.fixture.tasks_path))

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_validate_plan_requires_non_empty_package_acceptance_checklist(self) -> None:
        present = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, present.returncode, present.stdout + present.stderr)

        cases = [
            (
                "missing section",
                self.fixture.package_text(missing_section="Acceptance Checklist"),
                "missing required section ## Acceptance Checklist",
            ),
            (
                "empty section",
                self.fixture.package_text(acceptance_checklist=""),
                "## Acceptance Checklist must list at least one checklist item",
            ),
        ]
        for name, package_text, expected_error in cases:
            with self.subTest(name=name):
                fixture = SliceproofFixture()
                try:
                    fixture.package_path.write_text(package_text, encoding="utf-8")
                    result = fixture.run("validate-plan", str(fixture.tasks_path))
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    self.assertIn(expected_error, "\n".join(json.loads(result.stderr)["errors"]))
                finally:
                    fixture.cleanup()

    def test_validate_plan_rejects_package_with_no_executable_acceptance_item(self) -> None:
        self.fixture.package_path.write_text(
            self.fixture.package_text(
                acceptance_checklist=(
                    "- AC-1: operator confirms the rendered result — check: manual (approved) "
                    "— verify: inspect the fixture output."
                )
            ),
            encoding="utf-8",
        )
        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "at least one independently confirmable executable check",
            "\n".join(json.loads(result.stderr)["errors"]),
        )

    def test_validate_package_complete_rejects_pass_prefixed_verdict_tokens(self) -> None:
        for token in ("PASS_PENDING", "PASS_WITH_NOTES"):
            with self.subTest(token=token):
                self.fixture.write_completed_report()
                report = self.fixture.report_path.read_text(encoding="utf-8").replace(
                    "### Verdict\nPASS", f"### Verdict\n{token}", 1
                )
                self.fixture.report_path.write_text(report, encoding="utf-8")
                result = self.fixture.run(
                    "validate-package-complete",
                    *self.fixture.root_args(),
                    str(self.fixture.tasks_path),
                    "--package",
                    "WP1",
                )
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(
                    f"Verdict must be PASS (found {token})",
                    "\n".join(json.loads(result.stderr)["errors"]),
                )

    PLAN_GAPS_SLOT = "## Plan gaps\n- none"

    def run_with_plan_gaps(self, body: str | None):
        """Rewrite the report's ``## Plan gaps`` section, or drop it entirely when ``body`` is None."""
        self.fixture.write_completed_report()
        original = self.fixture.report_path.read_text(encoding="utf-8")
        self.assertIn(self.PLAN_GAPS_SLOT, original)
        replacement = "" if body is None else f"## Plan gaps\n{body}"
        report = original.replace(self.PLAN_GAPS_SLOT, replacement, 1)
        self.fixture.report_path.write_text(report, encoding="utf-8")
        return self.fixture.run(
            "validate-package-complete", *self.fixture.root_args(), str(self.fixture.tasks_path), "--package", "WP1"
        )

    def run_plan_gap_routes(self, body: str | None) -> dict[str, subprocess.CompletedProcess[str]]:
        """Exercise one Plan-gaps body through both completion commands."""
        replacement = "" if body is None else f"## Plan gaps\n{body}"
        return self.run_plan_gap_report_replacement(replacement)

    def run_plan_gap_report_replacement(
        self, replacement: str
    ) -> dict[str, subprocess.CompletedProcess[str]]:
        """Exercise an exact replacement for the canonical Plan-gaps section through both routes."""
        self.fixture.write_completed_report()
        original = self.fixture.report_path.read_text(encoding="utf-8")
        self.fixture.report_path.write_text(
            original.replace(self.PLAN_GAPS_SLOT, replacement, 1), encoding="utf-8"
        )
        package = self.fixture.run(
            "validate-package-complete",
            *self.fixture.root_args(),
            str(self.fixture.tasks_path),
            "--package",
            "WP1",
        )
        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        self.fixture.write_feature_report()
        final = self.fixture.run(
            "validate-final", *self.fixture.root_args(), str(self.fixture.tasks_path)
        )
        return {"package": package, "final": final}

    def assert_plan_gap_failure(self, body: str | None, expected: str) -> None:
        for route, result in self.run_plan_gap_routes(body).items():
            with self.subTest(route=route, body=body):
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                errors = json.loads(result.stderr)["errors"]
                self.assertTrue(any(expected in error and "## Plan gaps" in error for error in errors), errors)
                self.assertFalse(any("missing ## Gaps section" in error for error in errors), errors)

    def test_plan_gap_flat_grammar_accepts_canonical_shapes_in_both_routes(self) -> None:
        cases = (
            "- none",
            "\n- none   \t\n",
            "- warrant: plan-gap — cancellation. closed: repaired by WP1b",
            "- warrant: plan-gap — cancellation. Closed: WP1b adds the missing AC",
            "- warrant: plan-gap — cancellation. Approved by user; provenance: plan gate 2026-08-16; scope: resilience feature.",
            "- warrant: plan-gap — A. closed: repaired by WP1b\n\n- warrant: plan-gap — B. closed: repaired by WP1c   ",
        )
        for body in cases:
            for route, result in self.run_plan_gap_routes(body).items():
                with self.subTest(route=route, body=body):
                    self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_plan_gap_flat_grammar_rejects_noncanonical_shapes_in_both_routes(self) -> None:
        self.assert_plan_gap_failure(None, "missing ## Plan gaps section")

        hidden_sections = (
            ("terminated HTML comment", "<!--\n## Plan gaps\n- none\n## -->", False),
            ("unclosed HTML comment through EOF", "<!--\n## Plan gaps\n- none", True),
        )
        for name, replacement, hides_gaps in hidden_sections:
            for route, result in self.run_plan_gap_report_replacement(replacement).items():
                with self.subTest(route=route, body=name):
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    errors = json.loads(result.stderr)["errors"]
                    self.assertTrue(any("missing ## Plan gaps section" in error for error in errors), errors)
                    self.assertEqual(
                        hides_gaps,
                        any("missing ## Gaps section" in error for error in errors),
                        errors,
                    )

        fenced_comment = "```md\n<!--\n## hidden example\n```\n\n## Plan gaps\n- none"
        for route, result in self.run_plan_gap_report_replacement(fenced_comment).items():
            with self.subTest(route=route, body="unclosed comment literal inside real fence"):
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)

        closed = "- warrant: plan-gap — cancellation. closed: repaired by WP1b"
        cases = (
            "",
            "   ",
            "- NONE",
            "- none.",
            "- none\n" + closed,
            "-",
            "- ",
            "- cancellation. closed: repaired by WP1b",
            "- warrant plan-gap — cancellation. closed: repaired by WP1b",
            "- warrant: Plan-gap — cancellation. closed: repaired by WP1b",
            "- warrant: plan gap — cancellation. closed: repaired by WP1b",
            "- warrant: plan-gapish — cancellation. closed: repaired by WP1b",
            "- warrant: plan-gap_foo — cancellation. closed: repaired by WP1b",
            "- warrant: plan-gap\u200bfoo — cancellation. closed: repaired by WP1b",
            "- warrant: plan-gap\u0301 — cancellation. closed: repaired by WP1b",
            " " + closed,
            "\t" + closed,
            closed + "\n continuation text",
            closed + "\n  closed: repaired by WP1c",
            closed + "\n  - evidence: fixture",
            "* warrant: plan-gap — cancellation. closed: repaired by WP1b",
            "+ warrant: plan-gap — cancellation. closed: repaired by WP1b",
            "1. warrant: plan-gap — cancellation. closed: repaired by WP1b",
            "<!-- plan gap -->",
            closed + " <!-- comment -->",
            "```\n" + closed + "\n```",
            "prose about a plan gap",
            closed + "\nunknown nonblank line",
            closed + "\n " + closed,
            closed + "\n\t" + closed,
        )
        for body in cases:
            self.assert_plan_gap_failure(body, "single-line entries beginning exactly")

    def test_plan_gap_flat_grammar_rejects_open_dispositions_in_both_routes(self) -> None:
        cases = (
            "- warrant: plan-gap — cancellation is missing",
            "- warrant: plan-gap — cancellation. closed:",
            "- warrant: plan-gap — cancellation. closed: TBD",
            "- warrant: plan-gap — cancellation. closed: repaired but still open",
            "- warrant: plan-gap — cancellation. Approved by user; provenance: plan gate 2026-08-16.",
            "- warrant: plan-gap — A. closed: repaired by WP1b\n- warrant: plan-gap — B remains missing",
        )
        for body in cases:
            self.assert_plan_gap_failure(body, "entry is still open")

    def test_plan_gap_flat_grammar_preserves_cli_schema_and_semantic_boundary(self) -> None:
        success_keys = {
            "package": {
                "ok", "command", "package", "package_status", "report_path", "new_shape",
                "mechanical_only", "semantic_done", "semantic_done_note",
                "acceptance_checklist_items", "advisories",
            },
            "final": {
                "ok", "command", "feature", "packages", "reports_validated", "mechanical_only",
                "semantic_done", "semantic_done_note", "advisories",
            },
        }
        for route, result in self.run_plan_gap_routes("- none").items():
            data = json.loads(result.stdout)
            self.assertEqual(success_keys[route], set(data))
            self.assertTrue(data["mechanical_only"])
            self.assertFalse(data["semantic_done"])
            self.assertNotIn("score", json.dumps(data).lower())

        for route, result in self.run_plan_gap_routes("prose").items():
            data = json.loads(result.stderr)
            self.assertEqual({"ok", "command", "errors", "advisories"}, set(data))
            self.assertFalse(data["ok"])
            self.assertNotIn("score", json.dumps(data).lower())

    def test_validate_package_complete_reports_pending_verification_verdict_intact(self) -> None:
        self.fixture.write_completed_report()
        report = self.fixture.report_path.read_text(encoding="utf-8").replace(
            "### Verdict\nPASS", "### Verdict\nPENDING_VERIFICATION", 1
        )
        self.fixture.report_path.write_text(report, encoding="utf-8")
        result = self.fixture.run(
            "validate-package-complete",
            *self.fixture.root_args(),
            str(self.fixture.tasks_path),
            "--package",
            "WP1",
        )
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        errors = "\n".join(json.loads(result.stderr)["errors"])
        self.assertIn("Verdict must be PASS (found PENDING_VERIFICATION)", errors)


    def test_validate_plan_requires_non_empty_spec_acceptance(self) -> None:
        present = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, present.returncode, present.stdout + present.stderr)

        spec_path = self.fixture.feature_dir / "SPEC.md"
        cases = [
            ("missing section", "# Fixture Spec\n", "missing required section ## Acceptance"),
            (
                "empty section",
                "# Fixture Spec\n\n## Acceptance\n",
                "## Acceptance must list at least one feature-level acceptance item",
            ),
        ]
        for name, spec_text, expected_error in cases:
            with self.subTest(name=name):
                spec_path.write_text(spec_text, encoding="utf-8")
                result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(expected_error, "\n".join(json.loads(result.stderr)["errors"]))
        spec_path.write_text(self.fixture.spec_text(), encoding="utf-8")

    def test_validate_plan_rejects_weak_acceptance_items(self) -> None:
        cases = [
            ("placeholder", "- TODO", "is a placeholder"),
            (
                "TODO-leading requirement description",
                "- AC-1: TODO later — check: `x`",
                "requirement description is missing or placeholder",
            ),
            (
                "TBD-leading requirement description",
                "- AC-1: TBD later — check: `x`",
                "requirement description is missing or placeholder",
            ),
            (
                "to-be-determined requirement description",
                "- AC-1: to-be-determined later — check: `x`",
                "requirement description is missing or placeholder",
            ),
            ("empty check payload", "- AC-1: finished — check:", "must include a non-empty 'check:' payload"),
            (
                "expected clause without check payload",
                "- AC-1: finished — check: — expected: exit 0",
                "must include a non-empty 'check:' payload",
            ),
            (
                "verify label without manual description",
                "- AC-1: operator confirms result — manual (approved) — verify:",
                "must include a non-empty description",
            ),
            ("no check grammar", "- AC-1: something is finished", "must name an executable 'check:'"),
            (
                "duplicate id",
                "- AC-1: a — check: `x`\n- AC-1: b — check: `y`",
                "duplicate acceptance item ID",
            ),
            ("no id", "- finished without an id — check: `x`", "must start with a stable ID"),
        ]
        for name, checklist, expected in cases:
            with self.subTest(name=name):
                fixture = SliceproofFixture()
                try:
                    fixture.package_path.write_text(
                        fixture.package_text(acceptance_checklist=checklist), encoding="utf-8"
                    )
                    result = fixture.run("validate-plan", str(fixture.tasks_path))
                    self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                    self.assertIn(expected, "\n".join(json.loads(result.stderr)["errors"]))
                finally:
                    fixture.cleanup()

        mixed = SliceproofFixture()
        try:
            mixed.package_path.write_text(
                mixed.package_text(
                    acceptance_checklist=(
                        "- AC-1: HELPER-PLAN-001 — helper validates the fixture plan — check: `sliceproof.py validate-plan` — expected: exit 0.\n"
                        "- AC-2: HELPER-PROOF-002 — operator confirms the rendered result — check: manual (approved) "
                        "— verify: inspect the fixture output."
                    )
                ),
                encoding="utf-8",
            )
            mixed_result = mixed.run("validate-plan", str(mixed.tasks_path))
            self.assertEqual(0, mixed_result.returncode, mixed_result.stdout + mixed_result.stderr)
        finally:
            mixed.cleanup()

        spec_path = self.fixture.feature_dir / "SPEC.md"
        spec_path.write_text("# Fixture Spec\n\n## Acceptance\n- TODO\n", encoding="utf-8")
        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("is a placeholder", "\n".join(json.loads(result.stderr)["errors"]))
        spec_path.write_text(self.fixture.spec_text(), encoding="utf-8")

    def test_report_verdict_rejects_fenced_smuggling_and_duplicates(self) -> None:
        fixture = SliceproofFixture()
        try:
            fixture.write_completed_report()
            good = fixture.report_text()
            cases = [
                (
                    "fenced pass before actual fail",
                    "```md\n## Verdict\nPASS\n```\n\n" + good.replace("### Verdict\nPASS", "## Verdict\nFAIL"),
                    "Verdict must be PASS",
                ),
                (
                    "mixed fence cannot hide actual fail",
                    "```md\n~~~\n" + good + "```\n\n" + good.replace("### Verdict\nPASS", "## Verdict\nFAIL"),
                    "Verdict must be PASS",
                ),
                (
                    "duplicate verdict",
                    good.replace("### Verdict\nPASS", "### Verdict\nPASS\n\n## Verdict\nPASS"),
                    "exactly one canonical Verdict heading/value",
                ),
            ]
            for name, report_text, expected in cases:
                with self.subTest(name=name):
                    fixture.report_path.write_text(report_text, encoding="utf-8")
                    package = fixture.run(
                        "validate-package-complete", str(fixture.tasks_path), "--package", "WP1"
                    )
                    self.assertNotEqual(0, package.returncode, package.stdout + package.stderr)
                    self.assertIn(expected, "\n".join(json.loads(package.stderr)["errors"]))

                    plan = fixture.plan()
                    plan["work_packages"][0]["status"] = "done"
                    fixture.write_plan(plan)
                    final = fixture.run("validate-final", str(fixture.tasks_path))
                    self.assertNotEqual(0, final.returncode, final.stdout + final.stderr)
                    self.assertIn(expected, "\n".join(json.loads(final.stderr)["errors"]))
        finally:
            fixture.cleanup()

    def test_report_verdict_accepts_valid_report_after_nonclosing_fence_markers(self) -> None:
        fixture = SliceproofFixture()
        try:
            fixture.write_completed_report()
            good = fixture.report_text()
            examples = [
                "```md\n~~~\n## Verdict\nFAIL\n```\n\n",
                "````md\n```\n## Verdict\nFAIL\n````\n\n",
            ]
            for example in examples:
                with self.subTest(example=example.splitlines()[0]):
                    fixture.report_path.write_text(example + good, encoding="utf-8")
                    package = fixture.run(
                        "validate-package-complete", str(fixture.tasks_path), "--package", "WP1"
                    )
                    self.assertEqual(0, package.returncode, package.stdout + package.stderr)
        finally:
            fixture.cleanup()

    def test_validate_package_complete_enforces_checklist_outcome_and_gaps_metadata(self) -> None:
        good = self.fixture.report_text()
        cases = [
            ("fail verdict", good.replace("\nPASS\n", "\nFAIL\n"), "Verdict must be PASS"),
            (
                "missing frozen item",
                good.replace(
                    "- AC-2: pass — pointer: `sliceproof.py validate-package-complete` (exit 0; fixture observed pass)\n",
                    "",
                ),
                "missing frozen item AC-2",
            ),
            (
                "open blocker",
                good.replace("## Blocking findings\n- none", "## Blocking findings\n- data loss risk"),
                "open blocking findings",
            ),
            ("no reviewed state", good.split("## Reviewed state")[0] + "\n## Gaps\n- none\n", "Reviewed state"),
            ("missing gaps", good.split("## Gaps")[0], "missing ## Gaps section"),
            (
                "gaps without approval",
                good.replace("## Gaps\n- none", "## Gaps\n- leftover historical proof not migrated."),
                "approval, provenance, and scope",
            ),
        ]
        for name, report_text, expected in cases:
            with self.subTest(name=name):
                self.fixture.write_completed_report()
                self.fixture.report_path.write_text(report_text, encoding="utf-8")
                result = self.fixture.run(
                    "validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1"
                )
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(expected, "\n".join(json.loads(result.stderr)["errors"]))

        approved = self.fixture.report_text(
            gaps="- Approved by user; provenance: product owner accepted leftover note; scope: WP1 result only."
        )
        self.fixture.report_path.write_text(approved, encoding="utf-8")
        ok = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)

    def test_validate_report_rejects_placeholder_pending_and_missing_sha_reviewed_state(self) -> None:
        base = self.fixture.report_text()
        prefix, rest = base.split("## Reviewed state\n", 1)
        _, suffix = rest.split("\n## Gaps\n", 1)

        def with_reviewed_state(body: str) -> str:
            return f"{prefix}## Reviewed state\n{body}\n\n## Gaps\n{suffix}"

        invalid_cases = [
            (
                "skeleton pending text",
                "- Worktree/ref/commit of the code verified: pending; missing verifier-observed state.",
                ("placeholder or pending", "real commit SHA"),
            ),
            ("bare pending", "- pending", ("placeholder or pending", "real commit SHA")),
            ("bare TBD", "- TBD", ("placeholder or pending", "real commit SHA")),
            ("bare TODO", "- TODO", ("placeholder or pending", "real commit SHA")),
            ("bare N/A", "- N/A", ("placeholder or pending", "real commit SHA")),
            ("bare none", "- none", ("placeholder or pending", "real commit SHA")),
            (
                "pending field alongside sha",
                f"- Worktree: `/repo`\n- Git Ref: pending\n- Commit: `{REPORT_COMMIT}`",
                ("placeholder or pending",),
            ),
            (
                "N/A field alongside sha",
                f"- Worktree: `/repo`\n- Git Ref: N/A\n- Commit: `{REPORT_COMMIT}`",
                ("placeholder or pending",),
            ),
            (
                "template angle placeholder",
                "- Worktree/ref/commit of the code verified: `<worktree>` `<ref>` `<commit>`",
                ("placeholder or pending", "real commit SHA"),
            ),
            (
                "missing commit sha (HEAD only)",
                "- Worktree: `/repo`\n- Git Ref: `wp/fixture/WP1`\n- Commit: `HEAD`",
                ("real commit SHA",),
            ),
            (
                "too-short 6-char hex",
                "- Worktree: `/repo`\n- Git Ref: `wp/fixture/WP1`\n- Commit: `abcdef`",
                ("real commit SHA",),
            ),
            (
                "too-long 41-char hex",
                f"- Worktree: `/repo`\n- Git Ref: `wp/fixture/WP1`\n- Commit: `{REPORT_COMMIT}0`",
                ("real commit SHA",),
            ),
            (
                "hex segment inside worktree path only",
                "- Worktree: `/tmp/deadbeef/repo`\n- Git Ref: `wp/fixture/WP1`\n- Commit: `HEAD`",
                ("real commit SHA",),
            ),
            (
                "sha hidden inside html comment",
                f"- Worktree: `/repo`\n- Commit: <!-- {REPORT_COMMIT} -->",
                ("real commit SHA",),
            ),
            (
                "8-digit calendar date is not a sha",
                "- Worktree: `/repo`\n- Date: 20240115\n- Commit: `HEAD`",
                ("real commit SHA",),
            ),
            (
                "sha hidden inside fenced block only",
                f"```text\n- Commit: {REPORT_COMMIT}\n```",
                ("missing or empty ## Reviewed state",),
            ),
        ]

        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        self.fixture.write_feature_report()

        for name, body, expected_snippets in invalid_cases:
            with self.subTest(name=name):
                self.fixture.report_path.write_text(with_reviewed_state(body), encoding="utf-8")
                pkg = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
                fin = self.fixture.run("validate-final", str(self.fixture.tasks_path))
                for label, result in (("validate-package-complete", pkg), ("validate-final", fin)):
                    self.assertNotEqual(0, result.returncode, f"{label}: {result.stdout + result.stderr}")
                    errors = "\n".join(json.loads(result.stderr)["errors"])
                    for snippet in expected_snippets:
                        self.assertIn(snippet, errors, f"{label}: {errors}")

        valid_cases = [
            (
                "7-char short sha",
                "- Worktree/ref/commit of the code verified: `/repo` `wp/fixture/WP1` `a1b2c3d`",
            ),
            (
                "pending-orders slug with real sha",
                "- Worktree: `/repo/.worktrees/pending-orders`\n- Git Ref: `wp/pending-orders/WP1`\n"
                "- Commit: `deadbeef`\n- Uncommitted changes: none",
            ),
            (
                "no pending changes phrase with real sha",
                f"- Worktree: `/repo`\n- Git Ref: `wp/fixture/WP1`\n"
                f"- Commit: `{REPORT_COMMIT}`\n- Status: no pending changes",
            ),
            (
                "commit url sha",
                "- Worktree: `/repo`\n- Git Ref: `wp/fixture/WP1`\n"
                "- Commit: https://github.com/org/repo/commit/a1b2c3d4e5f67890",
            ),
            (
                "64-char sha-256 commit",
                "- Worktree: `/repo`\n- Git Ref: `wp/fixture/WP1`\n"
                "- Commit: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`",
            ),
        ]
        for name, body in valid_cases:
            with self.subTest(valid=name):
                self.fixture.report_path.write_text(with_reviewed_state(body), encoding="utf-8")
                pkg = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
                fin = self.fixture.run("validate-final", str(self.fixture.tasks_path))
                self.assertEqual(0, pkg.returncode, pkg.stdout + pkg.stderr)
                self.assertEqual(0, fin.returncode, fin.stdout + fin.stderr)

    def test_validate_final_requires_done_status_and_lightweight_report(self) -> None:
        self.fixture.write_completed_report()
        self.fixture.write_feature_report()
        not_done = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertNotEqual(0, not_done.returncode)
        self.assertIn("expected 'done'", "\n".join(json.loads(not_done.stderr)["errors"]))

        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        done = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertEqual([], json.loads(done.stdout)["advisories"])

        self.fixture.report_path.write_text("", encoding="utf-8")
        empty_report = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertNotEqual(0, empty_report.returncode)
        self.assertIn("must be non-empty", "\n".join(json.loads(empty_report.stderr)["errors"]))

        self.fixture.report_path.unlink()
        missing_report = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertNotEqual(0, missing_report.returncode)
        self.assertIn("report: file not found", "\n".join(json.loads(missing_report.stderr)["errors"]))

    def test_zero_slice_registry_allows_index_only_package_assignment(self) -> None:
        plan = self.fixture.plan()
        plan["authoritative_slices"] = []
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        self.fixture.package_path.write_text(
            self.fixture.package_text().replace(
                textwrap.dedent(
                    """
                    ### `.planning/fixture/slices/helper.md`
                    Must satisfy:
                    - `HELPER-PLAN-001` — Registry and package references validate mechanically
                    - `HELPER-PROOF-002` — Result files and checklist coverage are mechanical

                    Context only:
                    - `HELPER-CONTEXT-003` — Context-only IDs stay required reading
                    """
                ).strip(),
                "- None.",
            ),
            encoding="utf-8",
        )
        self.fixture.write_completed_report()
        self.fixture.write_feature_report()
        result = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_must_satisfy_ids_require_checklist_coverage_and_allow_cross_package_sharing(self) -> None:
        # Missing must_satisfy ID from Acceptance Checklist fails both validate-plan and validate-package-complete.
        self.fixture.package_path.write_text(
            self.fixture.package_text(
                acceptance_checklist=(
                    "- AC-1: HELPER-PLAN-001 — registry validates mechanically — check: `sliceproof.py validate-plan` — expected: exit 0.\n"
                    "- AC-2: completed package results validate mechanically — check: `sliceproof.py validate-package-complete` — expected: exit 0."
                )
            ),
            encoding="utf-8",
        )
        plan_fail = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, plan_fail.returncode, plan_fail.stdout + plan_fail.stderr)
        self.assertIn(
            "must_satisfy Slice ID 'HELPER-PROOF-002' is not referenced by any ## Acceptance Checklist item",
            "\n".join(json.loads(plan_fail.stderr)["errors"]),
        )
        self.fixture.write_completed_report()
        pkg_fail = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertNotEqual(0, pkg_fail.returncode, pkg_fail.stdout + pkg_fail.stderr)
        self.assertIn(
            "must_satisfy Slice ID 'HELPER-PROOF-002' is not referenced by any ## Acceptance Checklist item",
            "\n".join(json.loads(pkg_fail.stderr)["errors"]),
        )

        # Qualified row citations like HELPER-PROOF-002.R1 satisfy coverage, while substring collisions do not.
        self.fixture.package_path.write_text(
            self.fixture.package_text(
                acceptance_checklist=(
                    "- AC-1: HELPER-PLAN-001 — registry validates mechanically — check: `sliceproof.py validate-plan` — expected: exit 0.\n"
                    "- AC-2: covers HELPER-PROOF-002.R1 — check: `sliceproof.py validate-package-complete` — expected: exit 0."
                )
            ),
            encoding="utf-8",
        )
        qualified_ok = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, qualified_ok.returncode, qualified_ok.stdout + qualified_ok.stderr)

        # Cross-package sharing of the same Must satisfy H3 ID across producer (WP1) and consumer (WP2) is allowed.
        self.fixture.package_path.write_text(self.fixture.package_text(), encoding="utf-8")
        self.fixture.write_simple_package_artifacts("WP2", must_ids=["HELPER-PLAN-001", "HELPER-INTERFACE-005"])
        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        plan["work_packages"].append(
            {
                "id": "WP2",
                "path": ".tasks/fixture/packages/WP2.md",
                "report_path": ".tasks/fixture/reports/WP2.package-verification.md",
                "status": "done",
                "depends_on": [],
            }
        )
        self.fixture.write_plan(plan)
        self.fixture.write_completed_report()
        self.fixture.write_feature_report()
        shared_plan = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, shared_plan.returncode, shared_plan.stdout + shared_plan.stderr)
        shared_final = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertEqual(0, shared_final.returncode, shared_final.stdout + shared_final.stderr)

    def test_validate_plan_requires_non_empty_spec_trust_context(self) -> None:
        spec_path = self.fixture.feature_dir / "SPEC.md"
        acceptance = (
            "## Acceptance\n"
            "- AC-1: helper validates the fixture plan — check: `sliceproof.py validate-plan` — expected: exit 0.\n"
        )
        cases = [
            ("missing section", f"# Fixture Spec\n\n{acceptance}", "missing required section ## Trust Context"),
            ("empty section", f"# Fixture Spec\n\n## Trust Context\n\n{acceptance}", "## Trust Context must be non-empty"),
            ("placeholder section", f"# Fixture Spec\n\n## Trust Context\nTODO\n\n{acceptance}", "## Trust Context must be non-empty"),
            (
                "commented out section",
                f"# Fixture Spec\n\n<!--\n## Trust Context\n- Actors: dev\n-->\n\n{acceptance}",
                "missing required section ## Trust Context",
            ),
        ]
        for name, spec_text, expected_error in cases:
            with self.subTest(name=name):
                spec_path.write_text(spec_text, encoding="utf-8")
                result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(expected_error, "\n".join(json.loads(result.stderr)["errors"]))
        spec_path.write_text(self.fixture.spec_text(), encoding="utf-8")
        ok = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)

    def test_validate_final_checks_feature_verification_local_acceptance_and_ignores_live_verification(self) -> None:
        self.fixture.write_completed_report()
        plan = self.fixture.plan()
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)

        # validate-package-complete succeeds without feature-verification.md, while validate-final requires it.
        pkg_ok = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertEqual(0, pkg_ok.returncode, pkg_ok.stdout + pkg_ok.stderr)
        missing = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertNotEqual(0, missing.returncode, missing.stdout + missing.stderr)
        self.assertIn("feature verification report: file not found", "\n".join(json.loads(missing.stderr)["errors"]))

        # SPEC with both ## Acceptance and ## Live Verification passes when local Acceptance is PASS,
        # regardless of whether ## Live Verification is omitted, not run, blocked, or passed.
        spec_with_live = (
            self.fixture.spec_text()
            + "\n## Live Verification\n"
            + "- LV-1: end-to-end lab check against logical profile `lab-default`.\n"
        )
        (self.fixture.feature_dir / "SPEC.md").write_text(spec_with_live, encoding="utf-8")

        passing_cases = [
            ("table + live omitted", None, None),
            ("table + live not run", None, "- Status: not run"),
            ("table + live blocked", None, "- Status: blocked — lab profile unreachable"),
            ("table + live passed", None, f"- Status: passed ({REPORT_COMMIT})"),
            (
                "bullet list + live not run",
                "- AC-1: PASS — pointer: `plugins/super-developer/assets/sliceproof.py` — observed: exit 0.\n"
                "- AC-2: pass — pointer: `sliceproof.py validate-package-complete` — observed: exit 0.",
                "- Status: not run",
            ),
        ]
        for name, acceptance_body, live_body in passing_cases:
            with self.subTest(case=name):
                self.fixture.write_feature_report(
                    acceptance_body=acceptance_body,
                    live_verification_body=live_body,
                )
                result = self.fixture.run("validate-final", str(self.fixture.tasks_path))
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(
                    ".tasks/fixture/reports/feature-verification.md",
                    json.loads(result.stdout)["reports_validated"],
                )

        # Invalid feature verification reports fail validate-final.
        failing_cases = [
            ("empty file", "", "feature verification report must be non-empty"),
            ("missing Acceptance section", "# Feature Verification\n\n## Live Verification\n- Status: not run\n", "missing required section ## Acceptance"),
            (
                "missing SPEC AC-2",
                self.fixture.feature_report_text(
                    acceptance_body="- AC-1: PASS — pointer: `sliceproof.py validate-plan` — observed: exit 0."
                ),
                "missing local SPEC item AC-2",
            ),
            (
                "non-PASS AC-2",
                self.fixture.feature_report_text(
                    acceptance_body=(
                        "- AC-1: PASS — pointer: `sliceproof.py validate-plan` — observed: exit 0.\n"
                        "- AC-2: FAIL — pointer: `sliceproof.py validate-package-complete` — observed: exit 1."
                    )
                ),
                "local Acceptance item AC-2 result must be PASS",
            ),
            (
                "PASS without evidence",
                self.fixture.feature_report_text(
                    acceptance_body=(
                        "- AC-1: PASS — pointer: `sliceproof.py validate-plan` — observed: exit 0.\n"
                        "- AC-2: PASS"
                    )
                ),
                "local Acceptance item AC-2 is marked PASS without evidence",
            ),
            (
                "missing file pointer",
                self.fixture.feature_report_text(
                    acceptance_body=(
                        "- AC-1: PASS — pointer: `plugins/super-developer/assets/missing.py` — observed: exit 0.\n"
                        "- AC-2: PASS — pointer: `sliceproof.py validate-package-complete` — observed: exit 0."
                    )
                ),
                "file not found",
            ),
        ]
        for name, content, expected in failing_cases:
            with self.subTest(case=name):
                self.fixture.feature_report_path.write_text(content, encoding="utf-8")
                result = self.fixture.run("validate-final", str(self.fixture.tasks_path))
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn(expected, "\n".join(json.loads(result.stderr)["errors"]))

    def test_validate_slice_accepts_canonical_slice_and_supports_artifact_root(self) -> None:
        result = self.fixture.run("validate-slice", str(self.fixture.slice_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual("validate-slice", data["command"])
        self.assertTrue(data["mechanical_only"])
        self.assertEqual(
            [
                "HELPER-PLAN-001",
                "HELPER-PROOF-002",
                "HELPER-CONTEXT-003",
                "HELPER-PIPE-004",
                "HELPER-INTERFACE-005",
            ],
            data["h3_ids"],
        )
        self.assertEqual(5, data["h3_count"])

        sep = SliceproofFixture(separate_roots=True)
        try:
            sep_result = sep.run(
                "validate-slice",
                "--artifact-root",
                str(sep.artifact_root),
                ".planning/fixture/slices/helper.md",
            )
            self.assertEqual(0, sep_result.returncode, sep_result.stdout + sep_result.stderr)
            self.assertEqual(5, json.loads(sep_result.stdout)["h3_count"])
        finally:
            sep.cleanup()

    def test_validate_slice_rejects_malformed_headings_duplicates_and_empty_slices(self) -> None:
        cases = [
            (
                "near-match H2",
                "# Slice: Wave 2\n\n## Shared Understanding & Detailed Recon\n### `DISC-001` — Discovery\n",
                "rename to '## Shared Understanding'",
            ),
            (
                "missing Shared Understanding",
                "# Slice: Wave 2\n\n## Notes\n### `DISC-001` — Discovery\n",
                "missing required '## Shared Understanding' section",
            ),
            (
                "numbered H3",
                "# Slice: Wave 2\n\n## Shared Understanding\n### 1. `DISC-001` — Discovery\n",
                "remove leading numbering",
            ),
            (
                "colon separator H3",
                "# Slice: Wave 2\n\n## Shared Understanding\n### `DISC-001`: Discovery\n",
                "use em-dash '—' or hyphen '-'",
            ),
            (
                "en-dash separator H3",
                "# Slice: Wave 2\n\n## Shared Understanding\n### `DISC-001` – Discovery\n",
                "use em-dash '—' or hyphen '-'",
            ),
            (
                "zero H3 IDs",
                "# Slice: Wave 2\n\n## Shared Understanding\nJust prose without any H3 IDs.\n",
                "yielded 0 parsed H3 IDs",
            ),
            (
                "duplicate H3 ID",
                "# Slice: Wave 2\n\n## Shared Understanding\n### `DISC-001` — First\n### `DISC-001` — Second\n",
                "duplicate H3 ID 'DISC-001'",
            ),
            (
                "exact plus near-match H2",
                "# Slice: Wave 2\n\n## Shared Understanding\n### `DISC-001` — First\n\n## Shared Understanding (Wave 2)\n### `DISC-002` — Second\n",
                "unexpected near-match H2 '## Shared Understanding (Wave 2)'",
            ),
            (
                "indented numbered H3",
                "# Slice: Wave 2\n\n## Shared Understanding\n  ### 1. `DISC-001` — Indented numbered\n",
                "remove leading numbering",
            ),
        ]
        for name, content, expected_error in cases:
            with self.subTest(case=name):
                bad_slice = self.fixture.slice_path.parent / "bad.md"
                bad_slice.write_text(content, encoding="utf-8")
                result = self.fixture.run("validate-slice", str(bad_slice))
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                payload = json.loads(result.stderr)
                self.assertFalse(payload["ok"])
                self.assertIn(expected_error, "\n".join(payload["errors"]))

        indented_valid = self.fixture.slice_path.parent / "indented.md"
        indented_valid.write_text(
            "# Slice: Indented\n\n## Shared Understanding\n  ### `DISC-001` — Indented valid\n",
            encoding="utf-8",
        )
        indented_ok = self.fixture.run("validate-slice", str(indented_valid))
        self.assertEqual(0, indented_ok.returncode, indented_ok.stdout + indented_ok.stderr)
        self.assertEqual(["DISC-001"], json.loads(indented_ok.stdout)["h3_ids"])

        escape = self.fixture.run("validate-slice", "--artifact-root", str(self.fixture.artifact_root), "../outside.md")
        self.assertNotEqual(0, escape.returncode)
        self.assertIn("escapes artifact root", "\n".join(json.loads(escape.stderr)["errors"]))

        outside_target = self.fixture.artifact_root.parent / "outside-slice.md"
        outside_target.write_text("# Slice\n\n## Shared Understanding\n### `DISC-001` — Outside\n", encoding="utf-8")
        symlink_slice = self.fixture.slice_path.parent / "escape-link.md"
        symlink_slice.symlink_to(outside_target)
        try:
            sym_escape = self.fixture.run(
                "validate-slice",
                "--artifact-root",
                str(self.fixture.artifact_root),
                ".planning/fixture/slices/escape-link.md",
            )
            self.assertNotEqual(0, sym_escape.returncode)
            self.assertIn("escapes artifact root", "\n".join(json.loads(sym_escape.stderr)["errors"]))
        finally:
            symlink_slice.unlink(missing_ok=True)
            outside_target.unlink(missing_ok=True)

    def test_validate_plan_fails_on_unassigned_authoritative_slice_with_malformed_headings(self) -> None:
        wave2 = self.fixture.slice_path.parent / "wave2.md"
        wave2.write_text(
            "# Slice: Wave 2\n\n## Shared Understanding & Detailed Recon\n### 1. `DISC-001` — Discovery\n",
            encoding="utf-8",
        )
        plan = self.fixture.plan()
        plan["authoritative_slices"].append(".planning/fixture/slices/wave2.md")
        self.fixture.write_plan(plan)

        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stderr)
        self.assertFalse(payload["ok"])
        self.assertIn("advisories", payload)
        self.assertIn("rename to '## Shared Understanding'", "\n".join(payload["errors"]))

        wave2.write_text(
            "# Slice: Wave 2\n\n## Shared Understanding\n### 1. `DISC-001` — Discovery\n",
            encoding="utf-8",
        )
        numbered = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, numbered.returncode, numbered.stdout + numbered.stderr)
        self.assertIn("remove leading numbering", "\n".join(json.loads(numbered.stderr)["errors"]))

    def test_validate_plan_emits_non_blocking_advisories_for_unassigned_slices_and_unreferenced_h3s(self) -> None:
        wave2 = self.fixture.slice_path.parent / "wave2.md"
        wave2.write_text(
            "# Slice: Wave 2\n\n## Shared Understanding\n### `DISC-001` — Discovery\n",
            encoding="utf-8",
        )
        plan = self.fixture.plan()
        plan["authoritative_slices"].append(".planning/fixture/slices/wave2.md")
        self.fixture.write_plan(plan)

        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        advisories = data["advisories"]
        by_kind = {item["kind"]: item for item in advisories}
        self.assertIn("unassigned_authoritative_slice", by_kind)
        self.assertEqual(".planning/fixture/slices/wave2.md", by_kind["unassigned_authoritative_slice"]["slice"])
        self.assertEqual(["DISC-001"], by_kind["unassigned_authoritative_slice"]["h3_ids"])
        self.assertIn("unreferenced_slice_h3", by_kind)
        self.assertEqual(
            ["HELPER-INTERFACE-005", "HELPER-PIPE-004"],
            by_kind["unreferenced_slice_h3"]["h3_ids"],
        )
        self.assertIn("h3_id_outside_shared_understanding", by_kind)
        self.assertEqual(["HELPER-OUTSIDE-998"], by_kind["h3_id_outside_shared_understanding"]["h3_ids"])

        # Explicit deferrals in SPEC.md ## Out of Scope suppress unreferenced advisories for those IDs.
        spec_file = self.fixture.feature_dir / "SPEC.md"
        spec_text = spec_file.read_text(encoding="utf-8")
        spec_file.write_text(
            spec_text
            + "\n## Out of Scope\n- `DISC-001`, `HELPER-PIPE-004`, `HELPER-INTERFACE-005` — deferred by user decision.\n",
            encoding="utf-8",
        )
        deferred = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, deferred.returncode, deferred.stdout + deferred.stderr)
        deferred_kinds = {item["kind"] for item in json.loads(deferred.stdout)["advisories"]}
        self.assertNotIn("unassigned_authoritative_slice", deferred_kinds)
        self.assertNotIn("unreferenced_slice_h3", deferred_kinds)

        # When every authoritative Slice and every H3 ID is referenced and no outside H3 exists, advisories is empty.
        plan["authoritative_slices"] = [".planning/fixture/slices/helper.md"]
        self.fixture.write_plan(plan)
        self.fixture.slice_path.write_text(
            textwrap.dedent(
                """
                # Slice: Helper Behavior

                ## Shared Understanding
                ### HELPER-PLAN-001 — Registry and package references validate mechanically
                ### HELPER-PROOF-002 - Result files and checklist coverage are mechanical
                ### HELPER-CONTEXT-003
                """
            ).lstrip(),
            encoding="utf-8",
        )
        clean = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, clean.returncode, clean.stdout + clean.stderr)
        self.assertEqual([], json.loads(clean.stdout)["advisories"])

    def test_in_flight_package_and_final_checks_do_not_retroactively_fail_unassigned_legacy_slices(self) -> None:
        legacy_wave = self.fixture.slice_path.parent / "legacy-wave.md"
        legacy_wave.write_text(
            "# Slice: Legacy\n\n## Shared Understanding & Recon\n### 1. `DISC-001` — Legacy format\n",
            encoding="utf-8",
        )
        plan = self.fixture.plan()
        plan["authoritative_slices"].append(".planning/fixture/slices/legacy-wave.md")
        plan["work_packages"][0]["status"] = "done"
        self.fixture.write_plan(plan)
        self.fixture.write_completed_report()
        self.fixture.write_feature_report()

        plan_check = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertNotEqual(0, plan_check.returncode)
        self.assertIn("rename to '## Shared Understanding'", "\n".join(json.loads(plan_check.stderr)["errors"]))

        pkg_check = self.fixture.run("validate-package-complete", str(self.fixture.tasks_path), "--package", "WP1")
        self.assertEqual(0, pkg_check.returncode, pkg_check.stdout + pkg_check.stderr)

        final_check = self.fixture.run("validate-final", str(self.fixture.tasks_path))
        self.assertEqual(0, final_check.returncode, final_check.stdout + final_check.stderr)

    def test_validate_plan_accepts_none_beyond_acceptance_checklist_and_slice_without_acceptance_section(self) -> None:
        self.assertNotIn("## Acceptance / Verification Expectations", self.fixture.slice_path.read_text(encoding="utf-8"))
        wp_path = self.fixture.package_path
        wp_text = wp_path.read_text(encoding="utf-8")
        updated = re.sub(
            r"(## Verification Expectations\n).*?(\n\n## Acceptance Checklist)",
            r"\1- None beyond Acceptance Checklist.\2",
            wp_text,
            count=1,
            flags=re.DOTALL,
        )
        self.assertNotEqual(wp_text, updated)
        wp_path.write_text(updated, encoding="utf-8")

        result = self.fixture.run("validate-plan", str(self.fixture.tasks_path))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
