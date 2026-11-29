"""Grades a Click task: reward 0.0 if any regression test fails, otherwise the
share of feature tests (fail_to_pass) that pass. Runs inside the task container."""
import json
import os
import pathlib
import re
import shutil
import subprocess

TESTS_DIR = pathlib.Path(os.environ.get("TESTS_DIR", "/tests"))
APP_DIR = pathlib.Path(os.environ.get("APP_DIR", "/app"))
REWARD_FILE = pathlib.Path(os.environ.get("REWARD_FILE", "/logs/verifier/reward.txt"))


def run_pytest(node_ids):
    """Run the test files that contain the given ids; return the ids that passed.

    Whole files are run (not individual ids) so the command stays short and does
    not break when parametrized ids are formatted differently."""
    if not node_ids:
        return set()
    files = sorted({node_id.split("::")[0] for node_id in node_ids})
    proc = subprocess.run(
        ["python", "-m", "pytest", "-q", "-rA", "--no-header", "-p", "no:cacheprovider", *files],
        cwd=APP_DIR,
        capture_output=True,
        text=True,
    )
    print(proc.stdout[-6000:])
    return set(re.findall(r"^PASSED (.+?)\s*$", proc.stdout, re.M))


def main():
    f2p = json.loads((TESTS_DIR / "fail_to_pass.json").read_text())
    p2p = json.loads((TESTS_DIR / "pass_to_pass.json").read_text())

    # Feature tests live in the task's tests/ folder; copy them into the repo.
    for test_file in TESTS_DIR.glob("test_*.py"):
        shutil.copy(test_file, APP_DIR / "tests" / test_file.name)

    passed_f2p = run_pytest(f2p)
    passed_p2p = run_pytest(p2p)

    regressions = [t for t in p2p if t not in passed_p2p]
    if regressions:
        reward = 0.0
        print(f"REGRESSIONS: {len(regressions)} existing tests failed")
    else:
        reward = len([t for t in f2p if t in passed_f2p]) / len(f2p)

    print(f"feature tests passed: {len([t for t in f2p if t in passed_f2p])}/{len(f2p)}")
    REWARD_FILE.parent.mkdir(parents=True, exist_ok=True)
    REWARD_FILE.write_text(str(reward))


if __name__ == "__main__":
    main()
