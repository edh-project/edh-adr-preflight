"""Offline workflow audits and a tracked-tree secret scan on an ephemeral Linux x64 runner."""
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import tarfile
import tempfile

REPORT = Path("reports/ci-security")
TOOLS = {
    "actionlint": (
        "v1.7.12",
        "https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz",
        "8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8",
    ),
    "zizmor": (
        "v1.33.1",
        "https://github.com/zizmorcore/zizmor/releases/download/v1.33.1/zizmor-x86_64-unknown-linux-gnu.tar.gz",
        "3e6a301c7a820a2501915f5a9de8c0486da82bdec7965f068477538a98743d43",
    ),
    "gitleaks": (
        "v8.30.1",
        "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz",
        "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb",
    ),
}


ASSET_API = {
    "actionlint": "https://api.github.com/repos/rhysd/actionlint/releases/assets/384924896",
    "zizmor": "https://api.github.com/repos/zizmorcore/zizmor/releases/assets/780655958",
    "gitleaks": "https://api.github.com/repos/gitleaks/gitleaks/releases/assets/378332058",
}


def install(name, directory, metadata):
    version, url, digest = TOOLS[name]
    archive = directory / f"{name}.tar.gz"
    attempts = metadata["download_attempts"] = []
    # A second official route is allowed only after a transport failure.
    # An integrity mismatch is fatal, not a reason to try different bytes.
    for route, endpoint in (("release", url), ("asset_api", ASSET_API[name])):
        print(f"Downloading {name} {version} via {route}", flush=True)
        args = ["curl", "--fail", "--silent", "--show-error", "--location",
                "--proto", "=https", "--proto-redir", "=https", "--max-time", "45",
                "--output", str(archive)]
        if route == "asset_api":
            args += ["--header", "Accept: application/octet-stream"]
        response = subprocess.run(args + [endpoint], check=False, timeout=60)
        attempts.append({"route": route, "curl_exit_code": response.returncode})
        if response.returncode != 0:
            archive.unlink(missing_ok=True)
            continue
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} release checksum mismatch ({route})")
        metadata["verified_route"] = route
        break
    else:
        raise ValueError(f"{name} release download failed on both routes")
    with tarfile.open(archive, "r:gz") as bundle:
        members = [m for m in bundle.getmembers()
                   if m.isfile() and Path(m.name).name == name]
        if len(members) != 1 or members[0].size > 128 * 1024 * 1024:
            raise ValueError(f"{name} unexpected release layout")
        binary = directory / name
        with bundle.extractfile(members[0]) as source:
            binary.write_bytes(source.read())
        binary.chmod(0o700)
    return str(binary)

def run(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=120)


def secret_locations(report, snapshot):
    """Return only allowlisted metadata; never return match, secret or fingerprint."""
    raw = json.loads(report.read_text())
    if not isinstance(raw, list) or not raw:
        raise ValueError("Missing secret finding details")
    root = snapshot.resolve()
    locations = []
    for item in raw:
        rule = item["RuleID"]
        source = Path(item["File"])
        # Gitleaks can report absolute or source-relative paths.
        candidate = source.resolve() if source.is_absolute() else (root / source).resolve()
        if not candidate.is_relative_to(root) or not candidate.is_file():
            raise ValueError("Unexpected finding path")
        start, end = item["StartLine"], item["EndLine"]
        if (not isinstance(rule, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", rule)
                or type(start) is not int or type(end) is not int
                or not 1 <= start <= end):
            raise ValueError("Unexpected finding metadata")
        locations.append({"rule": rule, "path": candidate.relative_to(root).as_posix(),
                          "start_line": start, "end_line": end})
    return sorted(locations, key=lambda x: (x["path"], x["start_line"], x["rule"]))


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    result = {
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "tools": {name: {"release": spec[0], "archive_sha256": spec[2]}
                  for name, spec in TOOLS.items()},
        "checks": {},
        "scope": "workflow syntax, offline workflow security, tracked tree secrets",
        "source_sast": "pending",
    }
    checks = result["checks"]

    def record(name, passed, code, **details):
        checks[name] = {"passed": passed, "exit_code": code, **details}
        print(f"{name}: {'PASS' if passed else 'FAIL'} (exit {code})")

    try:
        with tempfile.TemporaryDirectory(prefix="edh-ci-security-") as tmp:
            root = Path(tmp)
            binaries = {name: install(name, root, result["tools"][name]) for name in TOOLS}
            files = sorted(Path(".github/workflows").glob("*.y*ml"))
            template = Path("docs/examples/adr-live.private.yml")
            # actionlint checks active workflows; external shellcheck/pyflakes
            # are deliberately disabled rather than using unpinned runner tools.
            lint = run([binaries["actionlint"], "-shellcheck=", "-pyflakes=",
                        *map(str, files)])
            (REPORT / "actionlint.txt").write_text(lint.stdout + lint.stderr)
            record("actionlint", bool(files) and lint.returncode == 0, lint.returncode,
                   workflow_count=len(files))
            audit = run([binaries["zizmor"], "--offline", "--strict-collection",
                         "--format=json", *map(str, files), str(template)])
            (REPORT / "zizmor.json").write_text(audit.stdout)
            (REPORT / "zizmor.stderr.txt").write_text(audit.stderr)
            # Informational and low findings remain visible. Medium/high and
            # scanner errors fail the gate; no rule is silently ignored.
            try:
                findings = json.loads(audit.stdout)
                valid = isinstance(findings, list)
            except json.JSONDecodeError:
                findings, valid = [], False
            record("zizmor", valid and audit.returncode in (0, 11, 12),
                   audit.returncode, finding_count=len(findings),
                   audited_files=len(files) + 1)

            # Deliberately vulnerable text is generated in a temporary file,
            # never installed under .github/workflows or executed.
            unsafe = root / "unsafe.yml"
            unsafe.write_text(
                "name: Synthetic unsafe example\n"
                "on: pull_request\npermissions:\n  contents: read\n"
                "jobs:\n  demo:\n    runs-on: ubuntu-latest\n"
                "    steps:\n      - uses: actions/checkout@v4\n"
                "        with:\n          persist-credentials: false\n"
                "      - run: echo \"$" + "{{ github.event.pull_request.title }}\"\n"
            )
            negative = run([binaries["zizmor"], "--offline", "--strict-collection",
                            "--format=json", str(unsafe)])
            try:
                negative_findings = json.loads(negative.stdout)
                ids = sorted({f["ident"] for f in negative_findings})
            except (json.JSONDecodeError, TypeError, KeyError):
                ids = []
            record("unsafe_workflow_rejected",
                   negative.returncode in (13, 14)
                   and {"unpinned-uses", "template-injection"}.issubset(ids),
                   negative.returncode, finding_ids=ids)
            # Scan only tracked file bytes at the tested revision, without
            # .git, build outputs, runner credentials, or historical objects.
            snapshot = root / "tracked"
            snapshot.mkdir()
            archive = root / "tracked.tar"
            with archive.open("wb") as stream:
                subprocess.run(["git", "archive", "HEAD"], stdout=stream, check=True)
            with tarfile.open(archive) as bundle:
                for member in bundle.getmembers():
                    if not member.isfile():
                        continue
                    target = snapshot / member.name
                    if not target.resolve().is_relative_to(snapshot.resolve()):
                        raise ValueError("Unexpected archive path")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.extractfile(member) as source:
                        target.write_bytes(source.read())
            # Raw report stays in the temporary directory, never uploaded.
            raw_secret_report = root / "gitleaks-private.json"
            scan = run([binaries["gitleaks"], "dir", "--redact=100",
                        "--no-banner", "--exit-code=23", "--report-format=json",
                        "--report-path", str(raw_secret_report), str(snapshot)])
            record("gitleaks_tracked_tree", scan.returncode == 0, scan.returncode)
            if scan.returncode == 23:
                try:
                    locations = secret_locations(raw_secret_report, snapshot)
                    checks["gitleaks_tracked_tree"]["locations"] = locations
                    checks["gitleaks_tracked_tree"]["finding_count"] = len(locations)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    checks["gitleaks_tracked_tree"]["diagnostic_error"] = type(exc).__name__
            raw_secret_report.unlink(missing_ok=True)
            # Locally generated, nonfunctional token-shaped fixture.
            seed = root / "secret-control"
            seed.mkdir()
            token = "gh" + "p_" + hashlib.sha256(b"edh-synthetic-negative-control").hexdigest()[:36]
            (seed / "synthetic.txt").write_text("token=" + token + "\n")
            leak = run([binaries["gitleaks"], "dir", "--redact=100",
                        "--no-banner", "--exit-code=23", str(seed)])
            record("synthetic_secret_rejected", leak.returncode == 23, leak.returncode)
    except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as exc:
        # Do not print captured scanner output that might include a secret.
        result["error_type"] = type(exc).__name__
        print(f"Security check execution error: {type(exc).__name__}")
    result["passed"] = (len(checks) == 5 and all(c["passed"] for c in checks.values())
                        and "error_type" not in result)
    (REPORT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
