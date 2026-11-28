"""Generate tests/pass_to_pass.json for a task: every existing test that PASSES at the base commit.

It builds the task's own Docker image (environment/Dockerfile) and runs the full test suite inside it,
so the list always matches the exact Python / pytest versions used for grading.

Usage (from the folder that contains your tasks; Docker Desktop must be running):
    python make_p2p.py tasks\\click-task-1
"""
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

PYTEST = ["python", "-m", "pytest", "-q", "-rA", "--no-header", "-p", "no:cacheprovider"]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    task = Path(sys.argv[1]).resolve()
    dockerfile_dir = task / "environment"
    if not (dockerfile_dir / "Dockerfile").is_file():
        print(f"No environment/Dockerfile in {task}")
        return 2

    override = os.environ.get("P2P_RUN_CMD")  # used only for testing without Docker
    if override:
        run_cmd = shlex.split(override)
    else:
        tag = f"p2p-{task.name}".lower()
        print(f"Building image {tag} ...")
        build = subprocess.run(["docker", "build", "-q", "-t", tag, str(dockerfile_dir)], capture_output=True, text=True)
        if build.returncode != 0:
            print(build.stdout, build.stderr)
            print("FAIL: docker build failed")
            return 1
        run_cmd = ["docker", "run", "--rm", tag, *PYTEST]

    print("Running the full test suite at the base commit ...")
    proc = subprocess.run(run_cmd, capture_output=True, text=True, cwd=os.environ.get("P2P_CWD"))
    out = proc.stdout
    passed = re.findall(r"^PASSED (.+?)\s*$", out, re.M)
    bad = re.findall(r"^(?:FAILED|ERROR) (.+?)(?: - .*)?\s*$", out, re.M)
    summary = out.strip().splitlines()[-1] if out.strip() else "(no output)"
    print(f"pytest: {summary}")

    if bad:
        print(f"FAIL: {len(bad)} tests fail at the base commit; the environment is not ready (e.g. missing system tools):")
        for name in bad[:10]:
            print("  -", name)
        return 1
    if not passed:
        print("FAIL: no passing tests found")
        return 1

    target = task / "tests" / "pass_to_pass.json"
    target.write_text(json.dumps(passed, indent=2), encoding="utf-8")
    print(f"OK: wrote {len(passed)} passing tests to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
