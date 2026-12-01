"""Fixture-only container entry point. No live inference or deployment."""
import argparse
import json
import os

from preflight import CASES, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    args = parser.parse_args()
    uid, gid = os.getuid(), os.getgid()
    if (uid, gid) != (10001, 10001):
        raise ValueError("Unexpected workload identity")
    report = run(args.case, "fixture")
    if report["execution_authorized"] is not False:
        raise ValueError("Unexpected execution authority")
    print(json.dumps({"uid": uid, "gid": gid, "report": report}))
    return {"ALLOW": 0, "REVIEW": 2, "REJECT": 3}[report["decision"]]


if __name__ == "__main__":
    raise SystemExit(main())
