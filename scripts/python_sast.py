"""Scan tracked Python files with hash-locked Bandit and a never-executed negative control."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REPORT = Path("reports/python-sast")
LOCK = Path("security/requirements.txt")
LEVELS = ("LOW", "MEDIUM", "HIGH")
PACKAGES = ("bandit", "PyYAML", "stevedore", "rich", "markdown-it-py", "mdurl", "Pygments")


def scan(files, output):
    process = subprocess.run(
        [sys.executable, "-m", "bandit", "--ignore-nosec", "-f", "json",
         "-o", str(output), *files],
        capture_output=True, text=True, timeout=90,
    )
    if process.returncode not in (0, 1) or not output.is_file():
        raise ValueError("Bandit execution failed")
    raw = json.loads(output.read_text())
    if raw["errors"]:
        raise ValueError("Bandit reported scan errors")
    # No source excerpts or raw scanner output are published.
    findings = [
        {key: item[key] for key in ("filename", "line_number", "test_id",
                                    "issue_severity", "issue_confidence")}
        for item in raw["results"]
    ]
    if any(item["issue_severity"] not in LEVELS for item in findings):
        raise ValueError("Unexpected severity")
    if bool(findings) != (process.returncode == 1):
        raise ValueError("Bandit exit and findings disagree")
    metrics = raw["metrics"]
    if any(path not in metrics and "./" + path not in metrics for path in files):
        raise ValueError("Incomplete file coverage")
    return findings, process.returncode


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    result = {"passed": False, "checks": {}}
    try:
        result["commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, timeout=10).strip()
        result["python"] = sys.version.split()[0]
        result["lock_sha256"] = hashlib.sha256(LOCK.read_bytes()).hexdigest()
        result["versions"] = {p: importlib.metadata.version(p) for p in PACKAGES}
        paths = subprocess.check_output(
            ["git", "ls-files", "-z", "--", "*.py"], timeout=10
        ).decode().split("\0")
        paths = sorted(p for p in paths if p)
        if not paths or any(not Path(p).is_file() or Path(p).is_symlink() for p in paths):
            raise ValueError("Unexpected Python source inventory")
        result["files"] = paths
        with tempfile.TemporaryDirectory(prefix="edh-bandit-") as temp:
            temp = Path(temp)
            findings, code = scan(paths, temp / "baseline.json")
            counts = {level: sum(f["issue_severity"] == level for f in findings)
                      for level in LEVELS}
            result["findings"] = findings
            result["counts"] = counts
            result["checks"]["source_scan"] = {
                "passed": counts["HIGH"] == 0, "exit_code": code,
                "policy": "HIGH blocks; LOW/MEDIUM recorded for triage; no suppressed rules",
            }
            # Text only. The fixture is never executed or added to the repository.
            control = temp / "unsafe.py"
            control.write_text(
                "import subprocess\n"
                "def unsafe(command):\n"
                "    subprocess.run(command, " + "shell" + "=True)\n"
            )
            negative, neg_code = scan([str(control)], temp / "negative.json")
            caught = any(f["test_id"] == "B602" and f["issue_severity"] == "HIGH"
                         for f in negative)
            result["checks"]["unsafe_python_rejected"] = {
                "passed": caught and neg_code == 1,
                "exit_code": neg_code,
                "finding_ids": sorted({f["test_id"] for f in negative}),
            }
        result["passed"] = (len(result["checks"]) == 2
                            and all(c["passed"] for c in result["checks"].values()))
        print(f"Bandit: {len(paths)} tracked Python files; {counts}")
        print(f"Unsafe Python control: {'PASS' if caught else 'FAIL'}")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        result["error_type"] = type(exc).__name__
        print(f"Python SAST execution error: {type(exc).__name__}")
    (REPORT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
