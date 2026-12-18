"""Qualify the exact native measurement and its isolated publication boundary."""

import copy
import hashlib
import json
import os
import shutil
import subprocess  # ruff: ignore[suspicious-subprocess-import] - fixed fixture/verifier argv
import sys
import textwrap
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - generated synthetic XML only

import coverage
import pytest
from scripts.prepare_codecov import export_report
from scripts.test_goblin import LANES

from australian_health_policy_atlas.records import array, decode_json, record

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/test-goblin.yml"
SOURCE = "src/australian_health_policy_atlas/choice.py"
GIT = shutil.which("git")

if TYPE_CHECKING:
    from collections.abc import Mapping


def _environment() -> dict[str, str]:
    return {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(("COVERAGE_", "COV_CORE_"))
    }


def _json_file(path: Path) -> dict[str, object]:
    return record(decode_json(path.read_bytes()))


def _write_json(path: Path, value: Mapping[str, object]) -> None:
    path.write_text(json.dumps(value), encoding="utf-8")


def _git(root: Path, *args: str) -> str:
    if GIT is None:
        message = "Git is required for synthetic source fixtures"
        raise RuntimeError(message)
    result = subprocess.run(  # ruff: ignore[subprocess-without-shell-equals-true] - synthetic Git repository only
        [GIT, *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result.stdout.strip()


@pytest.fixture
def measurement(tmp_path: Path) -> tuple[Path, str]:
    root = tmp_path / "source with spaces"
    package = root / "src/australian_health_policy_atlas"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text(
        '"""Synthetic source, never provider evidence."""\n', encoding="utf-8"
    )
    (package / "choice.py").write_text(
        'LABEL = (\n    "left"\n    "right"\n)\n'
        "def choose(value):\n    if value:\n"
        "        return 7\n    return 9\n\nchoose(True)\n",
        encoding="utf-8",
    )
    (package / "unused.py").write_text(
        "def unused():\n    return 11\n", encoding="utf-8"
    )
    (package / "protocol.py").write_text(
        "from typing import Protocol\nclass Interface(Protocol):\n"
        "    def call(self) -> None: ...\n",
        encoding="utf-8",
    )
    (root / "pyproject.toml").write_text(
        "[tool.coverage.run]\nbranch = true\nrelative_files = true\n"
        'source = ["australian_health_policy_atlas"]\n',
        encoding="utf-8",
    )
    (root / "uv.lock").write_text(
        f'[[package]]\nname = "coverage"\nversion = "{coverage.__version__}"\n',
        encoding="utf-8",
    )
    for args in (
        ("init", "-q"),
        ("config", "core.autocrlf", "false"),
        ("config", "user.name", "Synthetic fixture"),
        ("config", "user.email", "fixture@example.invalid"),
        ("add", "."),
        ("commit", "-qm", "ordinary synthetic fixture"),
    ):
        _git(root, *args)
    commit = _git(root, "rev-parse", "HEAD")
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            (
                "import coverage,importlib,sys; sys.path.insert(0,'src'); "
                "c=coverage.Coverage(data_file='.coverage',"
                "config_file='pyproject.toml'); "
                "c.start(); importlib.import_module("
                "'australian_health_policy_atlas.choice'); "
                "c.stop(); c.save(); c.json_report(outfile='coverage.json'); "
                "c.xml_report(outfile='coverage.xml')"
            ),
        ],
        cwd=root,
        env=_environment(),
        check=True,
        capture_output=True,
        timeout=30,
    )
    quality = root / "build/quality"
    quality.mkdir(parents=True)
    # This deliberately shares the real coverage basename; it is a JUnit decoy.
    (quality / "coverage.xml").write_text("<testsuites/>\n", encoding="utf-8")
    _write_json(
        quality / "coverage-receipt.json",
        {
            "lane": "coverage",
            "status": "passed",
            "returncode": 0,
            "python": sys.version,
            "git_sha": commit,
            "lock_sha256": hashlib.sha256((root / "uv.lock").read_bytes()).hexdigest(),
        },
    )
    return root, commit


def _export(measurement: tuple[Path, str], output: Path) -> dict[str, object]:
    root, commit = measurement
    return export_report(
        root, output, expected_commit=commit, run_id="123", run_attempt="2"
    )


def test_real_database_preserves_partial_unused_empty_and_multiline_source(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    current = coverage.Coverage.current()
    previous = Path.cwd()
    root, commit = measurement
    original = (root / "coverage.xml").read_bytes()
    output = tmp_path / "artifact"
    receipt = _export(measurement, output)
    assert coverage.Coverage.current() is current
    assert Path.cwd() == previous
    assert receipt["source_sha"] == commit
    assert record(receipt["totals"])["files"] == 4
    assert (root / "coverage.xml").read_bytes() == original
    xml = ET.fromstring((output / "coverage.xml").read_bytes())  # ruff: ignore[suspicious-xml-element-tree-usage] - locally generated report
    classes = {item.attrib["filename"]: item for item in xml.findall(".//class")}
    assert (
        len(
            classes["src/australian_health_policy_atlas/__init__.py"].findall(
                "./lines/line"
            )
        )
        == 0
    )
    assert all(
        line.get("hits") == "0"
        for line in classes["src/australian_health_policy_atlas/unused.py"].findall(
            "./lines/line"
        )
    )
    assert any(
        line.get("condition-coverage") == "50% (1/2)"
        for line in classes[SOURCE].findall("./lines/line")
    )
    assert (
        record(receipt["report"])["sha256"]
        == hashlib.sha256((output / "coverage.xml").read_bytes()).hexdigest()
    )


def test_actual_excluded_virtual_eof_is_bound_to_source_analysis(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    root, _ = measurement
    value = _json_file(root / "coverage.json")
    protocol = record(
        record(value["files"])["src/australian_health_policy_atlas/protocol.py"]
    )
    assert 4 in array(protocol["excluded_lines"])
    _export(measurement, tmp_path / "valid")
    array(protocol["excluded_lines"]).remove(4)
    record(protocol["summary"])["excluded_lines"] = len(
        array(protocol["excluded_lines"])
    )
    _write_json(root / "coverage.json", value)
    with pytest.raises(ValueError, match="database"):
        _export(measurement, tmp_path / "rejected")


@pytest.mark.parametrize(
    "fault", ["omit", "hit", "branch", "summary", "alias", "boolean"]
)
def test_rejects_incomplete_or_tampered_json(
    measurement: tuple[Path, str],
    tmp_path: Path,
    fault: str,
) -> None:
    root, _ = measurement
    value = _json_file(root / "coverage.json")
    files = record(value["files"])
    item = record(files[SOURCE])
    if fault == "omit":
        del files["src/australian_health_policy_atlas/unused.py"]
    elif fault == "hit":
        executed, missing = array(item["executed_lines"]), array(item["missing_lines"])
        executed[0], missing[0] = missing[0], executed[0]
    elif fault == "branch":
        covered, absent = (
            array(item["executed_branches"]),
            array(item["missing_branches"]),
        )
        covered[0], absent[0] = absent[0], covered[0]
    elif fault == "summary":
        record(item["summary"])["covered_lines"] = 999
    elif fault == "alias":
        files["./" + SOURCE] = files.pop(SOURCE)
    else:
        array(item["executed_lines"])[0] = True
    _write_json(root / "coverage.json", value)
    output = tmp_path / "rejected"
    with pytest.raises((TypeError, ValueError)):
        _export(measurement, output)
    assert not output.exists()


@pytest.mark.parametrize("fault", ["source", "untracked", "configuration", "symlink"])
def test_rejects_changed_source_inventory(
    measurement: tuple[Path, str],
    tmp_path: Path,
    fault: str,
) -> None:
    root, _ = measurement
    if fault == "source":
        with (root / SOURCE).open("a", encoding="utf-8") as stream:
            stream.write("# changed\n")
    elif fault == "untracked":
        (root / "src/australian_health_policy_atlas/other.py").write_text(
            "value = 1\n", encoding="utf-8"
        )
    elif fault == "configuration":
        (root / "pyproject.toml").write_text("# altered\n", encoding="utf-8")
    else:
        (root / SOURCE).unlink()
        (root / SOURCE).symlink_to(
            root / "src/australian_health_policy_atlas/unused.py"
        )
    output = tmp_path / "rejected"
    with pytest.raises(ValueError, match=r"Git|inventory|symlink|regular"):
        _export(measurement, output)
    assert not output.exists()


@pytest.mark.parametrize("fault", ["junit", "hit", "branch", "duplicate"])
def test_native_xml_must_correspond_to_the_same_database(
    measurement: tuple[Path, str],
    tmp_path: Path,
    fault: str,
) -> None:
    root, _ = measurement
    path = root / "coverage.xml"
    if fault == "junit":
        path.write_bytes((root / "build/quality/coverage.xml").read_bytes())
    else:
        xml = ET.fromstring(path.read_bytes())  # ruff: ignore[suspicious-xml-element-tree-usage] - synthetic native report
        line = xml.find(".//line[@branch='true']")
        assert line is not None
        if fault == "hit":
            line.set("hits", "0")
        elif fault == "branch":
            line.set("condition-coverage", "100% (2/2)")
        else:
            lines = xml.find(".//class[@filename='" + SOURCE + "']/lines")
            assert lines is not None
            lines.append(copy.deepcopy(line))
        path.write_bytes(ET.tostring(xml))
    with pytest.raises(ValueError, match=r"native XML|Cobertura"):
        _export(measurement, tmp_path / "rejected")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", "failed"),
        ("lane", "unit"),
        ("returncode", True),
        ("git_sha", "0" * 40),
        ("python", "3.14.11"),
        ("lock_sha256", "0" * 64),
    ],
)
def test_native_execution_receipt_is_required(
    measurement: tuple[Path, str],
    tmp_path: Path,
    field: str,
    value: object,
) -> None:
    path = measurement[0] / "build/quality/coverage-receipt.json"
    result = _json_file(path)
    result[field] = value
    _write_json(path, result)
    with pytest.raises((ValueError, TypeError)):
        _export(measurement, tmp_path / "rejected")


def test_duplicate_json_and_existing_output_fail_closed(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    output = tmp_path / "existing"
    output.mkdir()
    sentinel = output / "preserved"
    sentinel.write_text("keep", encoding="utf-8")
    with pytest.raises(ValueError, match="output directory"):
        _export(measurement, output)
    assert sentinel.read_text(encoding="utf-8") == "keep"
    (measurement[0] / "coverage.json").write_text(
        '{"files":{},"files":{}}', encoding="utf-8"
    )
    with pytest.raises(ValueError, match="duplicate"):
        _export(measurement, tmp_path / "rejected")


@pytest.mark.parametrize("name", ["pyproject.toml", "uv.lock"])
def test_configuration_cannot_change_during_export(
    measurement: tuple[Path, str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
) -> None:
    original = coverage.Coverage.json_report

    def change_after_report(self: coverage.Coverage, *, outfile: str) -> float:
        value = original(self, outfile=outfile)
        with (measurement[0] / name).open("a", encoding="utf-8") as stream:
            stream.write("# changed during analysis\n")
        return value

    monkeypatch.setattr(coverage.Coverage, "json_report", change_after_report)
    with pytest.raises(ValueError, match="Git"):
        _export(measurement, tmp_path / "rejected")


def test_missing_database_and_wrong_source_commit_are_rejected(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    root, _ = measurement
    with pytest.raises(ValueError, match="SHA"):
        export_report(
            root,
            tmp_path / "wrong",
            expected_commit="0" * 40,
            run_id="123",
            run_attempt="2",
        )
    (root / ".coverage").unlink()
    with pytest.raises(ValueError, match="regular"):
        _export(measurement, tmp_path / "missing")


def test_actual_cli_exports_the_data_and_fixed_job_digests(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    root, commit = measurement
    output = tmp_path / "artifact"
    environment_file = tmp_path / "job outputs"
    result = subprocess.run(  # ruff: ignore[subprocess-without-shell-equals-true] - fixed local CLI smoke
        [
            sys.executable,
            "-I",
            str(ROOT / "scripts/prepare_codecov.py"),
            "--root",
            str(root),
            "--output",
            str(output),
            "--expected-commit",
            commit,
            "--run-id",
            "123",
            "--run-attempt",
            "2",
        ],
        env={**_environment(), "GITHUB_OUTPUT": str(environment_file)},
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    outputs = dict(
        line.split("=", 1)
        for line in environment_file.read_text(encoding="utf-8").splitlines()
    )
    assert outputs["source_sha"] == commit
    assert (
        outputs["report_sha256"]
        == hashlib.sha256((output / "coverage.xml").read_bytes()).hexdigest()
    )
    assert (
        outputs["receipt_sha256"]
        == hashlib.sha256((output / "receipt.json").read_bytes()).hexdigest()
    )


def _verify(
    output: Path,
    receipt: dict[str, object],
    tmp_path: Path,
) -> subprocess.CompletedProcess[str]:
    prefix = "uv run --no-project --python 3.14.6 python -I - <<'PY'\n"
    code = textwrap.dedent(
        _publisher().split(prefix, 1)[1].split("\n          PY", 1)[0]
    )
    network = tmp_path / "empty network"
    network.mkdir(exist_ok=True)
    env = {
        **_environment(),
        "CODECOV_ARTIFACT_DIR": str(output),
        "CODECOV_NETWORK_DIR": str(network),
        "EXPECTED_SOURCE_SHA": str(receipt["source_sha"]),
        "EXPECTED_SOURCE_TREE": str(receipt["source_tree"]),
        "EXPECTED_REPORT_SHA256": hashlib.sha256(
            (output / "coverage.xml").read_bytes()
        ).hexdigest(),
        "EXPECTED_RECEIPT_SHA256": hashlib.sha256(
            (output / "receipt.json").read_bytes()
        ).hexdigest(),
        "EXPECTED_RUN_ID": "123",
        "EXPECTED_RUN_ATTEMPT": "2",
    }
    return subprocess.run(
        [sys.executable, "-I", "-"],
        input=code,
        text=True,
        env=env,
        cwd=network,
        capture_output=True,
        check=False,
        timeout=30,
    )


def test_actual_inline_verifier_accepts_only_the_exact_data_artifact(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    output = tmp_path / "artifact"
    receipt = _export(measurement, output)
    result = _verify(output, receipt, tmp_path)
    assert result.returncode == 0, result.stderr
    sentinel = tmp_path / "must not execute"
    (output / "extra.py").write_text(
        f"from pathlib import Path;Path({str(sentinel)!r}).touch()", encoding="utf-8"
    )
    assert _verify(output, receipt, tmp_path).returncode != 0
    assert not sentinel.exists()


@pytest.mark.parametrize(
    "fault", ["attribute", "text", "element", "comment", "condition"]
)
def test_actual_inline_verifier_rejects_unrelated_xml_and_forged_counts(
    measurement: tuple[Path, str],
    tmp_path: Path,
    fault: str,
) -> None:
    output = tmp_path / "artifact"
    receipt = _export(measurement, output)
    xml = ET.fromstring((output / "coverage.xml").read_bytes())  # ruff: ignore[suspicious-xml-element-tree-usage] - synthetic exported fixture
    node = xml.find(".//class")
    assert node is not None
    if fault == "attribute":
        node.set("unrelated", "fictional payload")
    elif fault == "text":
        node.text = "fictional payload"
    elif fault == "element":
        ET.SubElement(node, "extra")
    elif fault == "comment":
        node.append(ET.Comment("fictional payload"))
    else:
        line = xml.find(".//line[@branch='true']")
        assert line is not None
        line.set("condition-coverage", "100% (1/2)")
    with BytesIO() as buffer:
        ET.ElementTree(xml).write(buffer, encoding="utf-8", xml_declaration=True)
        raw = buffer.getvalue() + b"\n"
    (output / "coverage.xml").write_bytes(raw)
    record(receipt["report"]).update(
        sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw)
    )
    _write_json(output / "receipt.json", receipt)
    assert _verify(output, receipt, tmp_path).returncode != 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("source_sha", "0" * 40),
        ("source_tree", "0" * 40),
        ("run_attempt", "1"),
        ("python_version", "3.14.11"),
        ("coverage_version", "7.18.0"),
        ("execute", "fictional"),
    ],
)
def test_actual_verifier_rejects_receipt_identity_drift(
    measurement: tuple[Path, str],
    tmp_path: Path,
    field: str,
    value: object,
) -> None:
    output = tmp_path / "artifact"
    original = _export(measurement, output)
    changed = copy.deepcopy(original)
    changed[field] = value
    _write_json(output / "receipt.json", changed)
    assert _verify(output, original, tmp_path).returncode != 0


def test_actual_verifier_rejects_network_inventory_and_source_path_escape(
    measurement: tuple[Path, str],
    tmp_path: Path,
) -> None:
    output = tmp_path / "artifact"
    receipt = _export(measurement, output)
    network = tmp_path / "empty network"
    network.mkdir()
    decoy = network / "unrelated.json"
    decoy.write_text("{}", encoding="utf-8")
    assert _verify(output, receipt, tmp_path).returncode != 0
    decoy.unlink()
    record(array(receipt["source_files"])[0])["path"] = "../outside.py"
    _write_json(output / "receipt.json", receipt)
    assert _verify(output, receipt, tmp_path).returncode != 0


def _publisher() -> str:
    text = WORKFLOW.read_text(encoding="utf-8")
    marker = "\n  codecov-publication:\n"
    assert marker in text, (
        "the successful native measurement needs an isolated publisher"
    )
    return text.split(marker, 1)[1]


def test_native_coverage_profile_and_complete_test_scope_are_preserved() -> None:
    assert LANES["coverage"] == (
        "tests",
        "--cov=australian_health_policy_atlas",
        "--cov-branch",
        "--cov-report=term-missing",
        "--cov-report=xml",
        "--cov-report=json",
        "--cov-fail-under=95",
    )
    assert LANES["parallel"] == ("tests", "-n", "2", "--dist=loadscope")


def test_publication_depends_on_every_native_job_without_source_checkout() -> None:
    publisher = _publisher()
    assert "needs: [tests, coverage-and-benchmarks]" in publisher
    assert "id-token: write" in publisher
    assert "actions/checkout@" not in publisher
    assert (
        "github.event.pull_request.head.repo.full_name == github.repository"
        in publisher
    )


def test_publication_selects_one_explicit_report_and_empty_enumeration_root() -> None:
    publisher = _publisher()
    assert "files: ${{ env.CODECOV_ARTIFACT_DIR }}/coverage.xml" in publisher
    assert "root_dir: ${{ env.CODECOV_NETWORK_DIR }}" in publisher
    assert "working-directory: ${{ env.CODECOV_NETWORK_DIR }}" in publisher
    assert "disable_search: true" in publisher
    assert "disable_file_fixes: true" in publisher
    assert "plugins: noop" in publisher
    assert "fail_ci_if_error: true" in publisher


def test_publication_binds_tested_merge_sha_and_exact_artifact() -> None:
    publisher = _publisher()
    assert (
        "artifact-ids: ${{ needs.coverage-and-benchmarks.outputs.artifact_id }}"
        in publisher
    )
    assert "digest-mismatch: error" in publisher
    assert (
        "override_commit: ${{ needs.coverage-and-benchmarks.outputs.source_sha }}"
        in publisher
    )
    assert "version: v11.3.2" in publisher
