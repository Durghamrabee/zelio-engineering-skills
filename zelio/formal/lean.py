"""Run the pinned local kernel and audit the reported theorem dependencies."""

from pathlib import Path
import os
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .model import CLOCK, CORE

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "formal"
PIN = "4.19.0"
FOUNDATIONAL = {"propext", "Quot.sound", "Classical.choice"}
AUDIT = re.compile(r"'([A-Za-z0-9_.]+)' (does not depend on any axioms|depends on axioms: \[([^\]]*)\])")


def call(argv, timeout, cwd=None):
    try:
        # Keep external Lean plugins and import locations out of the verification run.
        env = {key: value for key, value in os.environ.items()
               if not key.upper().startswith(("LEAN_", "LAKE_", "ELAN_"))}
        env["ELAN_NO_NETWORK"] = "1"
        result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, encoding="utf-8",
                                errors="replace", timeout=timeout, check=False)
        return {"exit_code": result.returncode, "output": result.stdout + result.stderr}
    except subprocess.TimeoutExpired:
        return {"exit_code": None, "output": f"Lean command timed out after {timeout:g} seconds"}
    except OSError as exc:
        return {"exit_code": None, "output": str(exc)}


def locate(tool, explicit=None):
    if explicit is not None:
        return Path(explicit).resolve()
    leaf = tool + (".exe" if os.name == "nt" else "")
    portable = ROOT / "native-runs" / f"lean-{PIN}-windows" / "bin" / leaf
    if portable.is_file():
        return portable
    elan_home = Path(os.environ.get("ELAN_HOME", Path.home() / ".elan"))
    installed = elan_home / "toolchains" / f"leanprover--lean4---v{PIN}" / "bin" / leaf
    if installed.is_file():
        return installed.resolve()
    found = shutil.which(tool)
    if found and Path(found).resolve().parent != (elan_home / "bin").resolve():
        return Path(found).resolve()
    return None


def doctor(explicit=None, timeout=15):
    lean = locate("lean", explicit)
    lake = lean.with_name("lake" + lean.suffix) if lean else None
    if not lake or not lake.is_file():
        lake = locate("lake")
    lean_result = call([str(lean), "--version"], timeout, PACKAGE) if lean else None
    lake_result = call([str(lake), "--version"], timeout, PACKAGE) if lake else None
    ready = bool(lean_result and lean_result["exit_code"] == 0
                 and re.search(rf"\bversion {re.escape(PIN)}(?:,|\s|$)", lean_result["output"]))
    return {"ready": ready, "pinned_lean": PIN, "lean": str(lean) if lean else None,
            "lake": str(lake) if lake else None, "lean_probe": lean_result, "lake_probe": lake_result}


def audit(output, names):
    results = {}
    for match in AUDIT.finditer(output):
        name, _, dependencies = match.groups()
        if name in results:
            raise ValueError(f"Duplicate proof report for {name}")
        results[name] = [entry.strip() for entry in dependencies.split(",")] if dependencies else []
    if results.keys() != set(names):
        raise ValueError("Lean did not report exactly the expected theorem dependencies")
    for name, dependencies in results.items():
        if set(dependencies) - FOUNDATIONAL:
            raise ValueError(f"Unexpected proof dependency for {name}: {dependencies}")
    return results


def verify(certificate=None, *, explicit=None, timeout=60):
    status = doctor(explicit, min(15, timeout))
    if not status["ready"]:
        return {"status": "toolchain_unavailable", "compiled_theorems": {}, "toolchain": status}
    sources = [
        ("Core.lean", PACKAGE / "ZelioFormal" / "Core.lean", "ZelioFormal", CORE),
        ("Clock.lean", PACKAGE / "ZelioFormal" / "Clock.lean", "ZelioFormal", CLOCK),
    ]
    if certificate:
        sources.append(("Project.lean", certificate.source, "ProjectCertificate", certificate.theorems))
    result = {"status": "verified", "compiled_theorems": {}, "toolchain": status, "checks": []}
    with TemporaryDirectory(prefix="zelio-formal-") as directory:
        for name, source, namespace, names in sources:
            file = Path(directory) / name
            file.write_text(source.read_text(encoding="utf-8") if isinstance(source, Path) else source,
                            encoding="utf-8")
            completed = call([status["lean"], "-DwarningAsError=true", file.name], timeout, directory)
            result["checks"].append({"source": name, **completed})
            if completed["exit_code"] != 0:
                result["status"] = "kernel_failed"
                continue
            try:
                result["compiled_theorems"].update(
                    audit(completed["output"], [f"{namespace}.{theorem}" for theorem in names]))
            except ValueError as exc:
                result["checks"][-1]["audit_error"] = str(exc)
                result["status"] = "audit_failed"
    if certificate:
        result["counterexamples"] = certificate.counterexamples
        result["correspondence"] = certificate.correspondence
        if (result["status"] == "verified"
                and (certificate.counterexamples or certificate.correspondence.get("mismatches"))):
            result["status"] = "model_mismatch"
    return result
