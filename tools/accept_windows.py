"""Exercise the installed Windows wheel in a fresh venv outside the checkout."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def accept(wheel, lean, temporary):
    workspace = Path(temporary)
    subprocess.run([sys.executable, "-m", "venv", str(workspace / "venv")], cwd=workspace, check=True)
    python = workspace / "venv" / "Scripts" / "python.exe"

    def run(*args):
        return subprocess.check_output([str(python), *map(str, args)], cwd=workspace,
                                       encoding="utf-8", timeout=120)

    def cli(*args):
        return json.loads(run("-m", "zelio", *args))

    run("-m", "pip", "install", "--no-index", "--no-deps", wheel)
    run("-m", "pip", "check")
    doctor = cli("release", "doctor")
    expected_version = wheel.name.split("-")[1]
    if doctor["packages"]["zelio-engineering-skills"] != expected_version:
        raise ValueError(f"Expected the installed wheel version {expected_version}")
    if not cli("hardware", "recommend", "--digital-inputs", "1", "--digital-outputs", "6")["candidates"]:
        raise ValueError("Hardware recommendation produced no candidate")

    traffic = ROOT / "examples/traffic-light/engineering.json"
    fbd = ROOT / "fbd-examples/boolean/project.json"
    industrial = ROOT / "industrial-examples"
    tank = industrial / "tank-level"
    report = workspace / "report.json"
    cases = (
        ("validate", traffic),
        ("simulate", traffic),
        ("fbd", "simulate", fbd),
        ("release", "workflow", tank / "configuration.json", "--samples", tank / "samples.json"),
        ("expansion", "validate", industrial / "digital-expansion/configuration.json",
         "--project", industrial / "digital-expansion/engineering.json"),
        ("communication", "simulate", industrial / "loss/communication.json"),
        ("release", "workflow", traffic, "--output", report),
    )
    for command in cases:
        if cli(*command)["valid"] is not True:
            raise ValueError(f"Validation failed for {command}")
    if not json.loads(report.read_text(encoding="utf-8"))["report"]["simulation"]:
        raise ValueError("Installed workflow did not write its simulation report")
    proof = cli("formal", "verify", traffic, "--lean", lean)
    if proof["status"] != "verified" or proof["compiled_count"] != 31:
        raise ValueError("Installed traffic and library proof check failed")
    run("-m", "pip", "uninstall", "-y", "zelio-engineering-skills")
    run("-c", "import importlib.util; assert importlib.util.find_spec('zelio') is None")
    print(f"Installed acceptance and uninstall passed on Python {doctor['python']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="zelio-candidate-") as directory:
        accept(args.wheel.resolve(), args.lean.resolve(), directory)
