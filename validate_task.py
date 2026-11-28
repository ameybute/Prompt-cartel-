"""Validate a Harbor task folder: structure check + nop (must be 0.0) + oracle (must be 1.0).

Usage (from the folder that contains your tasks):
    python validate_task.py tasks\\click-task-1
    python validate_task.py tasks\\click-task-1 --out validation_logs

Exit code 0 = task is VALID, 1 = INVALID. Safe to call from the pipeline.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tomllib
from datetime import datetime
from pathlib import Path

REQUIRED = [
    "instruction.md",
    "task.toml",
    "environment/Dockerfile",
    "solution/solve.sh",
    "tests/test.sh",
    "tests/fail_to_pass.json",
    "tests/pass_to_pass.json",
]
# Harbor is run through Python because some Windows laptops block pip-made .exe files.
HARBOR = shlex.split(os.environ["HARBOR_CMD"]) if "HARBOR_CMD" in os.environ else [sys.executable, "-m", "harbor.cli.main"]


def check_structure(task: Path) -> list[str]:
    problems = [f"missing file: {p}" for p in REQUIRED if not (task / p).is_file()]
    toml_path = task / "task.toml"
    if toml_path.is_file():
        meta = tomllib.loads(toml_path.read_text(encoding="utf-8")).get("metadata", {})
        commit = str(meta.get("base_commit", ""))
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            problems.append("task.toml [metadata] base_commit must be a full 40-character hash")
        dockerfile = task / "environment" / "Dockerfile"
        if dockerfile.is_file() and commit and commit not in dockerfile.read_text(encoding="utf-8"):
            problems.append("base_commit in task.toml is not the commit checked out in the Dockerfile")
    for name in ("fail_to_pass.json", "pass_to_pass.json"):
        path = task / "tests" / name
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(data, list) or not data:
                    problems.append(f"tests/{name} must be a non-empty list")
            except json.JSONDecodeError:
                problems.append(f"tests/{name} is not valid JSON")
    return problems


def run_agent(task: Path, agent: str, out_dir: Path) -> tuple[float | None, str]:
    """Run one Harbor agent and return (reward or None, log text)."""
    cmd = [*HARBOR, "run", "-p", str(task), "-a", agent, "-k", "1", "-o", str(out_dir), "--no-delete", "-y"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    log = f"$ {subprocess.list2cmdline(cmd)}\n{proc.stdout}\n{proc.stderr}"
    rewards = sorted(out_dir.glob("*/*/verifier/reward.txt"), key=lambda p: p.stat().st_mtime)
    if not rewards:
        return None, log  # environment crash: no reward written
    try:
        return float(rewards[-1].read_text().strip()), log
    except ValueError:
        return None, log


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("task", type=Path)
    ap.add_argument("--out", type=Path, default=Path("validation_logs"))
    args = ap.parse_args()
    task = args.task.resolve()
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = args.out.resolve() / f"{task.name}-{stamp}"
    run_dir.mkdir(parents=True, exist_ok=True)

    report = {"task": task.name, "time": stamp, "problems": [], "nop": None, "oracle": None}
    report["problems"] += check_structure(task)

    if not report["problems"]:
        for agent, expected in (("nop", 0.0), ("oracle", 1.0)):
            reward, log = run_agent(task, agent, run_dir / f"out_{agent}")
            (run_dir / f"{agent}.log").write_text(log, encoding="utf-8")
            report[agent] = reward
            if reward is None:
                report["problems"].append(f"{agent}: no reward (environment crash, see {agent}.log)")
            elif reward != expected:
                report["problems"].append(f"{agent}: reward {reward}, expected {expected}")

    report["valid"] = not report["problems"]
    (run_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n{'PASS' if report['valid'] else 'FAIL'}: {task.name}  nop={report['nop']}  oracle={report['oracle']}")
    for problem in report["problems"]:
        print(f"  - {problem}")
    print(f"logs: {run_dir}")
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
