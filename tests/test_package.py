"""Offline source checks; no backend, credentials, uploads or conversions."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = re.compile(r"/home/|/data_drive/|file://|192\.168\.|"
                     r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|"
                     r"\.cursor-secrets|\.skillspector-baseline", re.I)


def load(path):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError("duplicate JSON key")
            value[key] = item
        return value
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def local(root, path, relative):
    if not relative or Path(relative).is_absolute():
        raise ValueError("empty/absolute reference")
    target = (path.parent / relative).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        raise ValueError("missing/unconfined reference")
    return target


def validate(root):
    if root.is_symlink():
        raise ValueError("source symlink")
    root = root.resolve()
    for path in root.rglob("*"):
        if ".git" in path.relative_to(root).parts:
            continue
        if path.is_symlink():
            raise ValueError("source symlink")
        if path.name.startswith(".skillspector-baseline") or path.name == "hansei.md":
            raise ValueError("private source history/baseline")
        if path.is_file() and path.suffix in {".md", ".json", ".yml"}:
            text = path.read_text(encoding="utf-8")
            if PRIVATE.search(text):
                raise ValueError("private source marker")
            if path.suffix == ".md":
                for target in re.findall(r"\]\(([^)]+)\)", text):
                    if "://" in target:
                        raise ValueError("undeclared external dependency")
                    local(root, path, target.split("#", 1)[0])
    index = load(root / "dependencies.json")
    if set(index["skills"]) != {"document-convert"}:
        raise ValueError("wrong collection owner")
    entries = list(root.rglob("SKILL.md"))
    entry = root / "skills/document-convert/SKILL.md"
    if entries != [entry]:
        raise ValueError("missing/duplicate skill owner")
    header = entry.read_text().split("---", 2)
    if len(header) != 3 or header[0] != "" or "\nname: document-convert\n" not in header[1]:
        raise ValueError("bad frontmatter")
    if "disable-model-invocation: true" not in header[1] or "agent-skills-exchange-dependencies: dependencies.json" not in header[1]:
        raise ValueError("activation/declaration mismatch")
    manifest_path = local(root, root / "dependencies.json", index["skills"]["document-convert"]["manifest"])
    if manifest_path != entry.parent / "dependencies.json":
        raise ValueError("wrong manifest owner")
    manifest = load(manifest_path)
    if manifest["schema_version"] != 1 or manifest["features"] != ["guidance"]:
        raise ValueError("unsupported runtime claim")
    for key in ("hosts", "software", "skills", "network", "credentials", "lockfiles"):
        if manifest[key]:
            raise ValueError("undeclared execution dependency")
    contract_path = entry.parent / "project-contract.json"
    project = load(contract_path)
    for relative in project["references"]:
        local(root, contract_path, relative)
    contract = project["project_adapter_contract"]
    local(root, contract_path, contract["path"])
    if contract["bundled"] is not False or "blocks" not in contract["required_for"]:
        raise ValueError("false bundling or missing stop condition")
    example = load(entry.parent / "examples/capabilities.json")
    if example["qualified"] is not False or example["network_endpoint"] is not None:
        raise ValueError("synthetic example cannot be operational")
    if example["kind"] != "synthetic-capability-example" or example["limits"] != {"request_bytes": None, "response_bytes": None, "execution_ms": None}:
        raise ValueError("invented operational limits")
    return 1


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "package"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.addCleanup(self.tmp.cleanup)

    def change(self, file, before, after):
        path = self.root / file
        content = path.read_text()
        self.assertIn(before, content)
        path.write_text(content.replace(before, after))

    def fails(self):
        with self.assertRaises(ValueError):
            validate(self.root)

    def test_complete_source(self):
        self.assertEqual(validate(self.root), 1)

    def test_missing_reference(self):
        (self.root / "skills/document-convert/reference.md").unlink()
        self.fails()

    def test_missing_example(self):
        (self.root / "skills/document-convert/examples/capabilities.json").unlink()
        self.fails()

    def test_missing_project_contract(self):
        (self.root / "skills/document-convert/project-contract.json").unlink()
        with self.assertRaises((ValueError, OSError)):
            validate(self.root)

    def test_validator_requires_checkout(self):
        result = subprocess.run(
            [sys.executable, "-I", str(self.root / "scripts/validate-marketplace.py")],
            capture_output=True, text=True, timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("supply the separate pinned marketplace checkout", result.stderr)

    def test_validator_rejects_modified_upstream(self):
        upstream = Path(self.tmp.name) / "upstream"
        package = upstream / "src/agent_skills_exchange"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("raise RuntimeError('must not execute')")
        result = subprocess.run(
            [sys.executable, "-I", str(self.root / "scripts/validate-marketplace.py"), str(upstream)],
            capture_output=True, text=True, timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("marketplace source identity mismatch", result.stderr)
        self.assertNotIn("must not execute", result.stderr)

    def test_path_escape(self):
        self.change("skills/document-convert/SKILL.md", "(reference.md)", "(../../../../outside.md)")
        self.fails()

    def test_symlink(self):
        (self.root / "link").symlink_to(self.root / "README.md")
        self.fails()

    def test_extra_owner(self):
        path = self.root / "extra/SKILL.md"
        path.parent.mkdir()
        path.write_text("unexpected")
        self.fails()

    def test_wrong_name(self):
        self.change("skills/document-convert/SKILL.md", "name: document-convert", "name: wrong")
        self.fails()

    def test_duplicate_json(self):
        (self.root / "dependencies.json").write_text('{"skills":{},"skills":{}}')
        self.fails()

    def test_private_marker(self):
        (self.root / "private.md").write_text("file:///private-example")
        self.fails()

    def test_private_baseline(self):
        (self.root / ".skillspector-baseline.yaml").write_text("exceptions: []")
        self.fails()

    def test_no_implicit_credentials(self):
        self.change("skills/document-convert/dependencies.json", '"credentials": []', '"credentials": ["implicit"]')
        self.fails()

    def test_no_false_backend_bundling(self):
        self.change("skills/document-convert/project-contract.json", '"bundled": false', '"bundled": true')
        self.fails()

    def test_example_not_qualified(self):
        self.change("skills/document-convert/examples/capabilities.json", '"qualified": false', '"qualified": true')
        self.fails()

    def test_no_example_endpoint(self):
        self.change("skills/document-convert/examples/capabilities.json", '"network_endpoint": null', '"network_endpoint": "https://example.invalid"')
        self.fails()

    def test_unknown_limits_not_invented(self):
        self.change("skills/document-convert/examples/capabilities.json", '"request_bytes": null', '"request_bytes": 1024')
        self.fails()

    def test_keeps_interfaces_and_acceptance(self):
        core = " ".join((self.root / "skills/document-convert/SKILL.md").read_text().split())
        for phrase in ("convert_health", "list_formats", "convert_file", "/v1/convert", "base64", "multipart", "actual returned bytes", "stops the operation", "before retrying"):
            self.assertTrue(phrase in core, phrase)
        reference = (self.root / "skills/document-convert/reference.md").read_text()
        for phrase in ("immutable", "retention", "recoverable", "privacy", "no such sandbox"):
            self.assertTrue(phrase in reference, phrase)

    def test_license_disclosure_readonly_ci(self):
        self.assertIn("Version 3, 29 June 2007", (self.root / "LICENSE").read_text())
        self.assertIn("Assisted-by: Briar", (self.root / "README.md").read_text())
        ci = (self.root / ".github/workflows/validate.yml").read_text()
        self.assertIn("contents: read", ci)
        self.assertIn("persist-credentials: false", ci)
        self.assertRegex(ci, r"uses: actions/checkout@[0-9a-f]{40}")
        self.assertNotIn("secrets.", ci)


if __name__ == "__main__":
    unittest.main()
