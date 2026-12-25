"""Bind the unchanged native coverage measurement to public package source.

The Test-Goblin coverage profile remains the 95% gate. This exporter reads its
database, JSON, Cobertura and execution receipt, without importing the measured
package. Only a minimal numerical report and a digest receipt leave the producer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import re
import shutil
import sqlite3
import subprocess  # ruff: ignore[suspicious-subprocess-import] - fixed Git argv
import tempfile
import tomllib
from collections import Counter
from contextlib import closing, contextmanager
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, cast
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - bounded native XML, declarations rejected

import coverage

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping

SCOPE = "src/australian_health_policy_atlas"
PYTHON_VERSION = "3.14.6"
COVERAGE_VERSION = "7.16.0"
JSON_FORMAT = 3
BRANCH_PAIR_LENGTH = 2
MAX_REPORT_BYTES = 32 * 1024 * 1024
MAX_DATABASE_BYTES = 64 * 1024 * 1024
NATIVE_RESULT = "build/quality/coverage-receipt.json"
NATIVE_LIMITS = {
    ".coverage": MAX_DATABASE_BYTES,
    "coverage.json": MAX_REPORT_BYTES,
    "coverage.xml": MAX_REPORT_BYTES,
    NATIVE_RESULT: 1024 * 1024,
}
GIT = shutil.which("git")


def _require(message: str, *, condition: bool) -> None:
    if not condition:
        raise ValueError(message)


def _record(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        message = "JSON object required"
        raise TypeError(message)
    mapping = cast("Mapping[object, object]", value)
    _require(
        "string keys required", condition=all(isinstance(key, str) for key in mapping)
    )
    return cast("dict[str, object]", value)


def _array(value: object) -> list[object]:
    if not isinstance(value, list):
        message = "JSON array required"
        raise TypeError(message)
    return cast("list[object]", value)


def _integer(value: object, *, minimum: int = 0) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        message = "integer required, excluding booleans"
        raise TypeError(message)
    _require("integer outside permitted range", condition=minimum <= value <= 2**63 - 1)
    return value


def _pairs(items: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for name, value in items:
        _require("duplicate JSON key", condition=name not in result)
        result[name] = value
    return result


def _bad_constant(value: str) -> None:
    message = f"non-finite JSON constant: {value}"
    raise ValueError(message)


def _finite_float(value: str) -> float:
    number = float(value)
    _require("non-finite JSON number", condition=math.isfinite(number))
    return number


def _json(raw: bytes) -> dict[str, object]:
    return _record(
        cast(
            "object",
            json.loads(
                raw,
                object_pairs_hook=_pairs,
                parse_constant=_bad_constant,
                parse_float=_finite_float,
            ),
        ),
    )


def _regular(path: Path, limit: int) -> bytes:
    _require(
        "input must be a bounded regular file",
        condition=not path.is_symlink()
        and path.is_file()
        and 0 < path.stat().st_size <= limit,
    )
    return path.read_bytes()


def _git(root: Path, *arguments: str) -> bytes:
    if GIT is None:
        message = "Git is required for exact source binding"
        raise RuntimeError(message)
    return subprocess.run(  # ruff: ignore[subprocess-without-shell-equals-true] - bounded Git argv
        [GIT, "-C", str(root), *arguments],
        check=True,
        capture_output=True,
        timeout=30,
    ).stdout


def _source_bytes(root: Path, name: str, blob: str) -> bytes:
    relative = PurePosixPath(name)
    _require(
        "source path must be canonical and relative",
        condition=not relative.is_absolute()
        and ".." not in relative.parts
        and str(relative) == name
        and "\\" not in name
        and ":" not in name,
    )
    path = root / name
    _require(
        "source must be a contained regular file",
        condition=not path.is_symlink() and path.is_file() and path.resolve() == path,
    )
    raw = path.read_bytes()
    _require("source is too large", condition=len(raw) <= MAX_REPORT_BYTES)
    _require(
        "source differs from Git", condition=raw == _git(root, "cat-file", "blob", blob)
    )
    return raw


@dataclass(frozen=True)
class SourceFile:
    """One regular, tracked Python source with exact raw-byte identity."""

    name: str
    blob: str
    sha256: str
    lines: int

    def receipt(self, executable_lines: int) -> dict[str, str | int]:
        """Return the path and numeric source binding for the data artifact.

        Returns:
            A source identity without source text or arbitrary metadata.

        """
        return {
            "path": self.name,
            "git_blob_sha": self.blob,
            "sha256": self.sha256,
            "source_lines": self.lines,
            "executable_lines": executable_lines,
        }


def _source_entry(root: Path, entry: bytes) -> SourceFile | None:
    header, raw_name = entry.split(b"\t", 1)
    name = raw_name.decode("utf-8")
    if not name.endswith(".py"):
        return None
    mode, kind, blob = header.decode().split()
    _require(
        "regular Git source required",
        condition=mode in {"100644", "100755"} and kind == "blob",
    )
    raw = _source_bytes(root, name, blob)
    return SourceFile(
        name,
        blob,
        hashlib.sha256(raw).hexdigest(),
        len(raw.decode("utf-8").splitlines()),
    )


def _inventory(root: Path, commit: str) -> dict[str, SourceFile]:
    result: dict[str, SourceFile] = {}
    entries = _git(root, "ls-tree", "-r", "-z", commit, "--", SCOPE).split(b"\0")
    for raw in filter(None, entries):
        source = _source_entry(root, raw)
        if source is not None:
            result[source.name] = source
    observed: set[str] = set()
    for path in (root / SCOPE).rglob("*"):
        _require("symlink in measured package", condition=not path.is_symlink())
        if path.suffix == ".py":
            observed.add(path.relative_to(root).as_posix())
    _require(
        "complete Git inventory required",
        condition=bool(result) and observed == result.keys(),
    )
    return result


def _configuration(root: Path, commit: str, name: str) -> dict[str, str]:
    blob = _git(root, "rev-parse", f"{commit}:{name}").decode().strip()
    raw = _source_bytes(root, name, blob)
    return {"git_blob_sha": blob, "sha256": hashlib.sha256(raw).hexdigest()}


def _native_inputs(root: Path) -> dict[str, bytes]:
    return {name: _regular(root / name, limit) for name, limit in NATIVE_LIMITS.items()}


def _validate_native(
    root: Path,
    native: dict[str, bytes],
    expected_commit: str,
    lock: dict[str, str],
) -> dict[str, object]:
    _require(
        "exact Python runtime required",
        condition=platform.python_version() == PYTHON_VERSION,
    )
    _require(
        "pinned coverage runtime required",
        condition=coverage.__version__ == COVERAGE_VERSION,
    )
    config = _record(cast("object", tomllib.loads((root / "uv.lock").read_text())))
    versions = [
        item["version"]
        for value in _array(config["package"])
        if (item := _record(value)).get("name") == "coverage"
    ]
    _require(
        "coverage runtime differs from lock", condition=versions == [COVERAGE_VERSION]
    )
    result = _json(native[NATIVE_RESULT])
    _require(
        "successful complete native coverage result required",
        condition=result.get("lane") == "coverage"
        and result.get("status") == "passed"
        and _integer(result.get("returncode")) == 0,
    )
    _require(
        "native result has a different source or lock",
        condition=result.get("git_sha") == expected_commit
        and result.get("lock_sha256") == lock["sha256"],
    )
    _require(
        "native runtime differs",
        condition=str(result.get("python")).split(maxsplit=1)[0] == PYTHON_VERSION,
    )
    with closing(
        sqlite3.connect((root / ".coverage").as_uri() + "?mode=ro", uri=True)
    ) as connection:
        version = cast(
            "object",
            connection.execute("SELECT value FROM meta WHERE key='version'").fetchone(),
        )
    _require(
        "native database version differs", condition=version == (COVERAGE_VERSION,)
    )
    report = _json(native["coverage.json"])
    meta = _record(report.get("meta"))
    _require(
        "native branch-aware JSON format3 required",
        condition=meta.get("version") == COVERAGE_VERSION
        and _integer(meta.get("format")) == JSON_FORMAT
        and meta.get("branch_coverage") is True,
    )
    return report


def _lines(value: object, limit: int) -> frozenset[int]:
    result: set[int] = set()
    for item in _array(value):
        number = _integer(item, minimum=1)
        _require(
            "duplicate or out-of-source line",
            condition=number <= limit and number not in result,
        )
        result.add(number)
    return frozenset(result)


def _arcs(
    value: object,
    statements: frozenset[int],
    limit: int,
) -> frozenset[tuple[int, int]]:
    result: set[tuple[int, int]] = set()
    for item in _array(value):
        pair = _array(item)
        _require(
            "branch must have two endpoints", condition=len(pair) == BRANCH_PAIR_LENGTH
        )
        start = _integer(pair[0], minimum=1)
        end = _integer(pair[1], minimum=-limit)
        _require(
            "duplicate or out-of-source branch",
            condition=start in statements
            and end != 0
            and end <= limit
            and (start, end) not in result,
        )
        result.add((start, end))
    return frozenset(result)


@dataclass(frozen=True)
class FileMeasurement:
    """Validated source and native statement/branch states for one file."""

    source: SourceFile
    executed: frozenset[int]
    missing: frozenset[int]
    excluded: frozenset[int]
    covered: frozenset[tuple[int, int]]
    absent: frozenset[tuple[int, int]]

    @property
    def statements(self) -> frozenset[int]:
        """All executable lines, including unexecuted statements."""
        return self.executed | self.missing

    @property
    def branches(self) -> frozenset[tuple[int, int]]:
        """All reported branch destinations."""
        return self.covered | self.absent

    def summary(self) -> dict[str, int]:
        """Return counters derived only from validated native states.

        Returns:
            Exact line and edge counters, preserving excluded-line semantics.

        """
        return {
            "num_statements": len(self.statements),
            "covered_lines": len(self.executed),
            "missing_lines": len(self.missing),
            "excluded_lines": len(self.excluded),
            "num_branches": len(self.branches),
            "covered_branches": len(self.covered),
            "missing_branches": len(self.absent),
        }

    def branch_stats(self) -> dict[int, tuple[int, int]]:
        """Return total and covered exits at each branch line.

        Returns:
            The same per-line domain as coverage.py's public branch_stats API.

        """
        total = Counter(start for start, _ in self.branches)
        covered = Counter(start for start, _ in self.covered)
        return {line: (count, covered[line]) for line, count in total.items()}


def _summary(value: object, expected: dict[str, int]) -> None:
    record = _record(value)
    _require(
        "summary differs from measured source",
        condition=all(
            _integer(record.get(key)) == count for key, count in expected.items()
        ),
    )


def _reported_file(source: SourceFile, value: object) -> FileMeasurement:
    entry = _record(value)
    executed = _lines(entry.get("executed_lines"), source.lines)
    missing = _lines(entry.get("missing_lines"), source.lines)
    excluded = _lines(entry.get("excluded_lines"), source.lines + 1)
    statements = executed | missing
    _require(
        "overlapping line states",
        condition=not executed & missing and not statements & excluded,
    )
    covered = _arcs(entry.get("executed_branches"), statements, source.lines)
    absent = _arcs(entry.get("missing_branches"), statements, source.lines)
    _require(
        "conflicting branch states",
        condition=not covered & absent
        and all(start in executed for start, _ in covered),
    )
    measured = FileMeasurement(source, executed, missing, excluded, covered, absent)
    _summary(entry.get("summary"), measured.summary())
    return measured


@contextmanager
def _analysis_directory(root: Path) -> Generator[None]:
    previous = Path.cwd()
    os.chdir(root)
    try:
        yield
    finally:
        os.chdir(previous)
        # Restore coverage.py's path base without starting or stopping a collector.
        coverage.Coverage(data_file=None, config_file=False).load()


def _measure_file(
    root: Path,
    source: SourceFile,
    native: object,
    fresh: object,
    analyser: coverage.Coverage,
) -> FileMeasurement:
    measured = _reported_file(source, native)
    _require(
        "JSON differs from the native database",
        condition=measured == _reported_file(source, fresh),
    )
    analysis = analyser.analysis2(str(root / source.name))
    _require(
        "measurement differs from executable source analysis",
        condition=measured.statements == frozenset(analysis[1])
        and measured.excluded == frozenset(analysis[2])
        and measured.missing == frozenset(analysis[3]),
    )
    _require(
        "branch counters differ from native analysis",
        condition=measured.branch_stats()
        == analyser.branch_stats(str(root / source.name)),
    )
    return measured


def _measure(
    root: Path,
    native: dict[str, object],
    sources: dict[str, SourceFile],
) -> tuple[dict[str, FileMeasurement], dict[str, int]]:
    files = _record(native.get("files"))
    _require(
        "complete tracked report inventory required",
        condition=files.keys() == sources.keys(),
    )
    result: dict[str, FileMeasurement] = {}
    totals: Counter[str] = Counter()
    with (
        _analysis_directory(root),
        tempfile.TemporaryDirectory(prefix="atlas-codecov-") as temporary,
    ):
        analyser = coverage.Coverage(
            data_file=str(root / ".coverage"),
            config_file=str(root / "pyproject.toml"),
            source=[str(root / SCOPE)],
            branch=True,
        )
        analyser.load()
        data = analyser.get_data()
        _require("native database lacks branch measurement", condition=data.has_arcs())
        recorded = {Path(name).resolve() for name in data.measured_files()}
        _require(
            "database source outside scope",
            condition=bool(recorded) and recorded <= {root / name for name in sources},
        )
        path = Path(temporary) / "coverage.json"
        analyser.json_report(outfile=str(path))
        fresh = _record(_json(_regular(path, MAX_REPORT_BYTES)).get("files"))
        _require(
            "complete native database inventory required",
            condition=fresh.keys() == sources.keys(),
        )
        for name, source in sources.items():
            measured = _measure_file(root, source, files[name], fresh[name], analyser)
            result[name] = measured
            totals.update(measured.summary())
    _summary(native.get("totals"), dict(totals))
    _require(
        "nonempty executed package and branches required",
        condition=all(
            totals[key] > 0
            for key in ("num_statements", "covered_lines", "num_branches")
        ),
    )
    return result, dict(totals)


def _native_xml_file(node: ET.Element, measured: FileMeasurement) -> None:
    lines = node.findall("./lines/line")
    numbers = [int(line.attrib["number"]) for line in lines]
    _require(
        "native XML statement mismatch",
        condition=len(numbers) == len(set(numbers))
        and frozenset(numbers) == measured.statements,
    )
    branches = measured.branch_stats()
    for line in lines:
        number = int(line.attrib["number"])
        _require(
            "native XML hit mismatch",
            condition=line.get("hits") == str(int(number in measured.executed)),
        )
        if number in branches:
            total, covered = branches[number]
            _require(
                "native XML branch mismatch",
                condition=line.get("branch") == "true"
                and line.get("condition-coverage")
                == f"{100 * covered // total}% ({covered}/{total})",
            )
        else:
            _require(
                "unexpected native XML branch", condition=line.get("branch") is None
            )


def _validate_native_xml(
    raw: bytes, measured: dict[str, FileMeasurement], totals: dict[str, int]
) -> None:
    _require(
        "unsafe XML declaration",
        condition=b"<!DOCTYPE" not in raw.upper() and b"<!ENTITY" not in raw.upper(),
    )
    root = ET.fromstring(raw)  # ruff: ignore[suspicious-xml-element-tree-usage] - declarations rejected, bounded native report
    _require(
        "Cobertura required; JUnit is not coverage",
        condition=root.tag == "coverage" and root.get("version") == COVERAGE_VERSION,
    )
    classes = root.findall("./packages/package/classes/class")
    names = [node.attrib["filename"] for node in classes]
    _require(
        "native XML inventory mismatch",
        condition=len(names) == len(set(names)) and set(names) == measured.keys(),
    )
    for node in classes:
        _native_xml_file(node, measured[node.attrib["filename"]])
    for attribute, key in (
        ("lines-valid", "num_statements"),
        ("lines-covered", "covered_lines"),
        ("branches-valid", "num_branches"),
        ("branches-covered", "covered_branches"),
    ):
        _require(
            "native XML total mismatch",
            condition=root.get(attribute) == str(totals[key]),
        )


def _xml_file(classes: ET.Element, measured: FileMeasurement) -> None:
    name = measured.source.name
    node = ET.SubElement(classes, "class", name=name, filename=name, complexity="0")
    lines = ET.SubElement(node, "lines")
    branches = measured.branch_stats()
    for number in sorted(measured.statements):
        attributes = {
            "number": str(number),
            "hits": str(int(number in measured.executed)),
        }
        if number in branches:
            total, covered = branches[number]
            attributes["branch"] = "true"
            attributes["condition-coverage"] = (
                f"{100 * covered // total}% ({covered}/{total})"
            )
        ET.SubElement(lines, "line", attributes)


def _xml(measured: dict[str, FileMeasurement], totals: dict[str, int]) -> bytes:
    root = ET.Element("coverage", version=COVERAGE_VERSION, complexity="0")
    ET.SubElement(ET.SubElement(root, "sources"), "source").text = "."
    package = ET.SubElement(
        ET.SubElement(root, "packages"),
        "package",
        name="australian_health_policy_atlas",
    )
    classes = ET.SubElement(package, "classes")
    for _, item in sorted(measured.items()):
        _xml_file(classes, item)
    root.attrib.update({
        "lines-valid": str(totals["num_statements"]),
        "lines-covered": str(totals["covered_lines"]),
        "branches-valid": str(totals["num_branches"]),
        "branches-covered": str(totals["covered_branches"]),
        "line-rate": str(totals["covered_lines"] / totals["num_statements"]),
        "branch-rate": str(totals["covered_branches"] / totals["num_branches"]),
    })
    ET.indent(root)
    with BytesIO() as buffer:
        ET.ElementTree(root).write(buffer, encoding="utf-8", xml_declaration=True)
        return buffer.getvalue() + b"\n"


def _identity(
    root: Path, output: Path, expected_commit: str, run_id: str, run_attempt: str
) -> None:
    _require(
        "full source SHA required",
        condition=re.fullmatch(r"[0-9a-f]{40}", expected_commit) is not None,
    )
    _require(
        "tested checkout SHA mismatch",
        condition=_git(root, "rev-parse", "HEAD").decode().strip() == expected_commit,
    )
    _require(
        "positive run identities required",
        condition=all(
            re.fullmatch(r"[1-9][0-9]*", value) for value in (run_id, run_attempt)
        ),
    )
    _require(
        "new output directory outside source required",
        condition=not output.exists()
        and not output.is_symlink()
        and not output.resolve().is_relative_to(root),
    )


def export_report(
    root: Path,
    output: Path,
    *,
    expected_commit: str,
    run_id: str,
    run_attempt: str,
) -> dict[str, object]:
    """Validate one successful native measurement and emit its exact data artifact.

    Returns:
        The source, runtime, numerical and digest receipt accompanying the XML.

    """
    root = root.resolve()
    _identity(root, output, expected_commit, run_id, run_attempt)
    sources = _inventory(root, expected_commit)
    config = _configuration(root, expected_commit, "pyproject.toml")
    lock = _configuration(root, expected_commit, "uv.lock")
    native = _native_inputs(root)
    measured, totals = _measure(
        root, _validate_native(root, native, expected_commit, lock), sources
    )
    _validate_native_xml(native["coverage.xml"], measured, totals)
    _require(
        "native source or measurement changed during export",
        condition=_native_inputs(root) == native
        and _inventory(root, expected_commit) == sources,
    )
    _require(
        "configuration changed during export",
        condition=_configuration(root, expected_commit, "pyproject.toml") == config
        and _configuration(root, expected_commit, "uv.lock") == lock,
    )
    report = _xml(measured, totals)
    receipt: dict[str, object] = {
        "schema_version": 1,
        "measurement": "native_atlas_python_branch_coverage",
        "source_sha": expected_commit,
        "source_tree": _git(root, "rev-parse", f"{expected_commit}^{{tree}}")
        .decode()
        .strip(),
        "run_id": run_id,
        "run_attempt": run_attempt,
        "python_version": PYTHON_VERSION,
        "coverage_version": COVERAGE_VERSION,
        "configuration": config,
        "lock": lock,
        "database_sha256": hashlib.sha256(native[".coverage"]).hexdigest(),
        "native_json_sha256": hashlib.sha256(native["coverage.json"]).hexdigest(),
        "native_xml_sha256": hashlib.sha256(native["coverage.xml"]).hexdigest(),
        "native_result_sha256": hashlib.sha256(native[NATIVE_RESULT]).hexdigest(),
        "report": {
            "file": "coverage.xml",
            "sha256": hashlib.sha256(report).hexdigest(),
            "bytes": len(report),
        },
        "totals": {"files": len(measured), **totals},
        "source_files": [
            item.source.receipt(len(item.statements))
            for _, item in sorted(measured.items())
        ],
    }
    output.mkdir(parents=True, exist_ok=False)
    (output / "coverage.xml").write_bytes(report)
    (output / "receipt.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
    )
    return receipt


class Arguments(argparse.Namespace):
    """Typed CLI options for the fixed native producer boundary."""

    root: Path = Path.cwd()
    output: Path = Path()
    expected_commit: str = ""
    run_id: str = ""
    run_attempt: str = ""


def main() -> int:
    """Export the validated report and publish only fixed digest job outputs.

    Returns:
        Zero after a successful export; invalid inputs raise before publication.

    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--run-attempt", required=True)
    args = parser.parse_args(namespace=Arguments())
    receipt = export_report(
        args.root,
        args.output,
        expected_commit=args.expected_commit,
        run_id=args.run_id,
        run_attempt=args.run_attempt,
    )
    outputs = {key: receipt[key] for key in ("source_sha", "source_tree")}
    outputs["report_sha256"] = hashlib.sha256(
        (args.output / "coverage.xml").read_bytes()
    ).hexdigest()
    outputs["receipt_sha256"] = hashlib.sha256(
        (args.output / "receipt.json").read_bytes()
    ).hexdigest()
    if "GITHUB_OUTPUT" in os.environ:
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as stream:
            stream.writelines(f"{key}={value}\n" for key, value in outputs.items())
    print(
        json.dumps({"source_sha": receipt["source_sha"], "totals": receipt["totals"]})
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
