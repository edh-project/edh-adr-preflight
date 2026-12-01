"""Bounded Docker/kind fixture integration on an ephemeral hosted Linux runner."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import time

REPORT = Path("reports/platform-fixtures")
IMAGE = "edh-preflight:p1"
CLUSTER = "edh-p1"
NAMESPACE = "edh-fixtures"
BASE = "docker.io/library/python:3.12-alpine3.24@sha256:e064671ca452259bab50e8e2c7bd896e39e9a343bb06ca25234adf6fe18d0fc7"
NODE = "kindest/node:v1.35.8@sha256:07b2536e30b803ed61d1677a79df6115f798ce64c80f9e22f6ed45afd09323c0"
TOOLS = {
    "kind": ("v0.33.0",
             "https://github.com/kubernetes-sigs/kind/releases/download/v0.33.0/kind-linux-amd64",
             "https://api.github.com/repos/kubernetes-sigs/kind/releases/assets/531396433",
             "aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d", False),
    "trivy": ("v0.76.2",
              "https://github.com/aquasecurity/trivy/releases/download/v0.76.2/trivy_0.76.2_Linux-64bit.tar.gz",
              "https://api.github.com/repos/aquasecurity/trivy/releases/assets/713401165",
              "bc0fc726e017b8927a62b2d3531d7a84ee01769daf5c99ed866dced54089fdbf", True),
}
CASES = {"clean": ("ADR-0002.md", "ALLOW", 0),
         "conflict": ("ADR-0003.md", "REVIEW", 2),
         "incomplete": ("ADR-0004.md", "REJECT", 3)}


def command(args, *, timeout=60, data=None, allowed=(0,)):
    result = subprocess.run(args, input=data, text=True, capture_output=True,
                            timeout=timeout)
    if result.returncode not in allowed:
        # No kubeconfig, environment, credentials or raw diagnostic output.
        raise ValueError(f"{Path(args[0]).name} failed with exit {result.returncode}")
    return result


def install(name, root, evidence):
    version, url, api, digest, archive = TOOLS[name]
    target = root / (name + ".download")
    info = evidence[name] = {"release": version, "sha256": digest, "attempts": []}
    for route, endpoint in (("release", url), ("asset_api", api)):
        args = ["curl", "--fail", "--silent", "--show-error", "--location",
                "--proto", "=https", "--proto-redir", "=https", "--max-time", "45",
                "--output", str(target)]
        if route == "asset_api":
            args.extend(["--header", "Accept: application/octet-stream"])
        result = subprocess.run(args + [endpoint], capture_output=True, timeout=60)
        info["attempts"].append({"route": route, "exit_code": result.returncode})
        if result.returncode != 0:
            target.unlink(missing_ok=True)
            continue
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} checksum mismatch")
        info["verified_route"] = route
        break
    else:
        raise ValueError(f"{name} download failed")
    binary = root / name
    if archive:
        with tarfile.open(target, "r:gz") as bundle:
            members = [m for m in bundle.getmembers()
                       if m.isfile() and Path(m.name).name == name]
            if len(members) != 1 or members[0].size > 200 * 1024 * 1024:
                raise ValueError("Unexpected scanner archive layout")
            with bundle.extractfile(members[0]) as source:
                binary.write_bytes(source.read())
    else:
        target.rename(binary)
    binary.chmod(0o700)
    return str(binary)


def kube(*args, data=None, timeout=45):
    # kubectl is included in the digest-pinned kind control-plane image.
    # Do not use an ambient host kubeconfig or expose the cluster credentials.
    return command(["docker", "exec", "-i", CLUSTER + "-control-plane",
                    "kubectl", "--kubeconfig=/etc/kubernetes/admin.conf", *args],
                   data=data, timeout=timeout).stdout


def apply(resource):
    kube("apply", "-f", "-", data=json.dumps(resource))


def job(case):
    return {
        "apiVersion": "batch/v1", "kind": "Job",
        "metadata": {"name": "fixture-" + case, "namespace": NAMESPACE},
        "spec": {"backoffLimit": 0, "activeDeadlineSeconds": 90,
                 "template": {"metadata": {"labels": {"app": "adr-preflight"}},
                              "spec": {"restartPolicy": "Never",
                                       "serviceAccountName": "fixture",
                                       "automountServiceAccountToken": False,
                                       "securityContext": {"runAsNonRoot": True,
                                                           "runAsUser": 10001,
                                                           "runAsGroup": 10001,
                                                           "seccompProfile": {"type": "RuntimeDefault"}},
                                       "containers": [{"name": "fixture", "image": IMAGE,
                                                       "imagePullPolicy": "Never", "args": [case],
                                                       "securityContext": {"allowPrivilegeEscalation": False,
                                                                           "readOnlyRootFilesystem": True,
                                                                           "capabilities": {"drop": ["ALL"]}},
                                                       "resources": {"requests": {"cpu": "50m", "memory": "64Mi"},
                                                                     "limits": {"cpu": "250m", "memory": "128Mi"}}}]}}}
    }


def expected_report(case, payload, code):
    candidate, decision, expected_code = CASES[case]
    report = payload["report"]
    expected_sources = {p.name: hashlib.sha256(p.read_text().encode()).hexdigest()
                        for p in sorted(Path("adr/accepted").glob("*.md"))}
    path = Path("adr/proposed") / candidate
    expected_sources[candidate] = hashlib.sha256(path.read_text().encode()).hexdigest()
    policy = hashlib.sha256(Path("preflight.py").read_bytes()).hexdigest()
    if not (payload["uid"] == payload["gid"] == 10001
            and code == expected_code and report["candidate"] == candidate
            and report["mode"] == "fixture" and report["decision"] == decision
            and report["execution_authorized"] is False
            and report["policy_sha256"] == policy
            and report["source_sha256"] == expected_sources):
        raise ValueError("Fixture evidence mismatch")
    return report


def completed_jobs(evidence):
    for case in CASES:
        apply(job(case))
    deadline = time.monotonic() + 125
    while time.monotonic() < deadline:
        jobs = json.loads(kube("-n", NAMESPACE, "get", "jobs", "-o", "json"))["items"]
        terminal = {}
        for item in jobs:
            conditions = item["status"].get("conditions", [])
            terminal[item["metadata"]["name"]] = [c["type"] for c in conditions
                                                   if c["status"] == "True"
                                                   and c["type"] in ("Complete", "Failed")]
        if all(terminal.get("fixture-" + c) for c in CASES):
            break
        time.sleep(2)
    else:
        raise ValueError("Jobs did not reach terminal status")
    for case, (_, decision, exit_code) in CASES.items():
        name = "fixture-" + case
        pods = json.loads(kube("-n", NAMESPACE, "get", "pods",
                               "-l", "job-name=" + name, "-o", "json"))["items"]
        if len(pods) != 1:
            raise ValueError("Expected exactly one pod per fixture")
        pod = pods[0]
        status = pod["status"]["containerStatuses"]
        if len(status) != 1 or status[0]["restartCount"] != 0:
            raise ValueError("Unexpected container count or restart")
        terminated = status[0]["state"]["terminated"]
        actual = terminated["exitCode"]
        expected_condition = "Complete" if exit_code == 0 else "Failed"
        if terminal[name] != [expected_condition]:
            raise ValueError("Unexpected Job terminal condition")
        payload = json.loads(kube("-n", NAMESPACE, "logs", pod["metadata"]["name"],
                                  "-c", "fixture"))
        report = expected_report(case, payload, actual)
        if report != evidence["docker"][case]["report"]:
            raise ValueError("Docker and Kubernetes fixture reports differ")
        image_id = status[0].get("imageID", "")
        if not image_id:
            raise ValueError("Missing runtime image identity")
        evidence["jobs"][case] = {"decision": decision, "exit_code": actual,
                                   "job_condition": expected_condition, "image_id": image_id,
                                   "uid": payload["uid"], "gid": payload["gid"],
                                   "report": report}
        (REPORT / (case + ".json")).write_text(json.dumps(report, indent=2) + "\n")


def main():
    start = time.monotonic()
    REPORT.mkdir(parents=True, exist_ok=True)
    evidence = {"passed": False, "stage": "precondition", "tools": {}, "docker": {},
                "jobs": {}, "base_image": BASE, "node_image": NODE,
                "cleanup": "not_required", "scope": "synthetic fixtures only",
                "network_policy": "not tested", "terraform": "not implemented"}
    kind = None
    created = False
    try:
        # Refuse ambient/local execution: this script creates a privileged kind
        # node in the runner's Docker daemon, not a sandbox for arbitrary agents.
        if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
            raise ValueError("Standard GitHub-hosted runner required")
        evidence["commit"] = command(["git", "rev-parse", "HEAD"]).stdout.strip()
        evidence["docker_version"] = command(["docker", "version", "--format", "{{.Server.Version}}"]).stdout.strip()
        with tempfile.TemporaryDirectory(prefix="edh-platform-") as directory:
            root = Path(directory)
            try:
                evidence["stage"] = "tools"
                kind = install("kind", root, evidence["tools"])
                trivy = install("trivy", root, evidence["tools"])
                evidence["stage"] = "build"
                command(["docker", "build", "--platform", "linux/amd64", "--pull",
                         "--network=default", "-t", IMAGE, "."], timeout=180)
                config = json.loads(command(["docker", "image", "inspect", IMAGE]).stdout)[0]
                if config["Config"]["User"] != "10001:10001" or config["Architecture"] != "amd64":
                    raise ValueError("Unexpected image user or architecture")
                evidence["local_image_id"] = config["Id"]
                evidence["image_size_bytes"] = config["Size"]
                evidence["stage"] = "image_scan"
                cache = str(root / "trivy-cache")
                common = [trivy, "--cache-dir", cache, "image", "--image-src", "docker",
                          "--timeout", "3m"]
                vulnerability = REPORT / "vulnerability.json"
                command(common + ["--scanners", "vuln", "--format", "json",
                                  "--output", str(vulnerability), IMAGE], timeout=200)
                scan = json.loads(vulnerability.read_text())
                if scan.get("ArtifactType") != "container_image" or not scan.get("Results"):
                    raise ValueError("Missing image scan results")
                counts = {}
                for result in scan["Results"]:
                    for item in result.get("Vulnerabilities") or []:
                        severity = item["Severity"]
                        counts[severity] = counts.get(severity, 0) + 1
                evidence["vulnerability_counts"] = counts
                evidence["trivy_version_and_db"] = command([trivy, "--cache-dir", cache, "--version"]).stdout.strip()
                sbom = REPORT / "sbom.cdx.json"
                command(common + ["--skip-db-update", "--format", "cyclonedx",
                                  "--output", str(sbom), IMAGE], timeout=120)
                bom = json.loads(sbom.read_text())
                if bom.get("bomFormat") != "CycloneDX" or not bom.get("components"):
                    raise ValueError("Missing SBOM components")
                evidence["sbom_components"] = len(bom["components"])
                patched = [c.get("version") for c in bom["components"]
                           if c.get("name") == "krb5-libs"]
                evidence["krb5_libs_versions"] = patched
                if patched != ["1.22.3-r0"]:
                    raise ValueError("Expected patched Kerberos library in SBOM")
                if counts.get("HIGH", 0) or counts.get("CRITICAL", 0):
                    raise ValueError("HIGH or CRITICAL image findings block integration")
                evidence["stage"] = "docker_fixtures"
                for case in CASES:
                    run = command(["docker", "run", "--rm", "--network", "none", "--read-only",
                                   "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                                   "--pids-limit", "32", "--memory", "128m", "--cpus", "0.25",
                                   IMAGE, case], allowed=(0, 2, 3))
                    payload = json.loads(run.stdout)
                    report = expected_report(case, payload, run.returncode)
                    evidence["docker"][case] = {"exit_code": run.returncode, **payload}
                evidence["stage"] = "kind_bootstrap"
                if CLUSTER in command([kind, "get", "clusters"]).stdout.splitlines():
                    raise ValueError("Refuse to reuse existing cluster")
                created = True  # attempt cleanup even if create fails partway
                command([kind, "create", "cluster", "--name", CLUSTER, "--image", NODE,
                         "--kubeconfig", str(root / "kubeconfig"), "--wait", "90s"], timeout=210)
                evidence["kubernetes_version"] = json.loads(kube("version", "-o", "json"))
                command([kind, "load", "docker-image", IMAGE, "--name", CLUSTER], timeout=90)
                evidence["loaded_image"] = json.loads(command(
                    ["docker", "exec", CLUSTER + "-control-plane", "crictl", "inspecti", IMAGE]
                ).stdout)["status"]["id"]
                if evidence["loaded_image"] != evidence["local_image_id"]:
                    raise ValueError("Loaded image config identity differs")
                evidence["stage"] = "jobs"
                apply({"apiVersion": "v1", "kind": "Namespace",
                       "metadata": {"name": NAMESPACE,
                                    "labels": {"pod-security.kubernetes.io/enforce": "restricted",
                                               "pod-security.kubernetes.io/enforce-version": "v1.35"}}})
                apply({"apiVersion": "v1", "kind": "ServiceAccount",
                       "metadata": {"name": "fixture", "namespace": NAMESPACE},
                       "automountServiceAccountToken": False})
                completed_jobs(evidence)
                evidence["stage"] = "verified"
                evidence["passed"] = True
            finally:
                if created:
                    try:
                        command([kind, "delete", "cluster", "--name", CLUSTER], timeout=90)
                        absent = CLUSTER not in command([kind, "get", "clusters"]).stdout.splitlines()
                        evidence["cleanup"] = "verified_absent" if absent else "cluster_present"
                    except (OSError, ValueError, subprocess.SubprocessError) as exc:
                        evidence["cleanup"] = type(exc).__name__
                    if evidence["cleanup"] != "verified_absent":
                        evidence["passed"] = False
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError,
            tarfile.TarError) as exc:
        evidence["passed"] = False
        evidence["error_type"] = type(exc).__name__
        print(f"Platform stage {evidence['stage']}: {type(exc).__name__}: {exc}")
    evidence["elapsed_seconds"] = round(time.monotonic() - start, 3)
    (REPORT / "summary.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"Platform integration: {'PASS' if evidence['passed'] else 'FAIL'}; stage={evidence['stage']}; cleanup={evidence['cleanup']}")
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
