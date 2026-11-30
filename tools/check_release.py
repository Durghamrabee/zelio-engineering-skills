"""Release checks for local links, all project schemas and proof fixtures."""

import argparse
import json
from pathlib import Path
import re
import sys
import tarfile
import zipfile
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^\s)]+)\)")


def links():
    files = [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md"), *ROOT.glob(".agents/skills/*/SKILL.md")]
    for folder in ("examples", "fbd-examples", "industrial-examples"):
        files.extend((ROOT / folder).rglob("*.md"))
    ignored = {".venv", ".git", "native-runs", "reference-projects", "build"}
    errors = []
    for path in sorted(set(files)):
        if ignored & set(path.relative_to(ROOT).parts):
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8-sig")):
            if ":" in target or target.startswith(("#", "//")):
                continue
            destination = unquote(target.split("#", 1)[0])
            if destination and not (path.parent / destination).exists():
                errors.append(f"{path.relative_to(ROOT)} -> {target}")
    if errors:
        raise ValueError("Broken local links:\n" + "\n".join(errors))
    return len(set(files))


def schemas():
    from jsonschema import Draft202012Validator

    groups = [
        ("examples/traffic-light/project.schema.json", "examples/traffic-light/project.json"),
        ("zelio/engineering/project.schema.json", "examples/*/engineering.json"),
        ("zelio/fbd/project.schema.json", "fbd-examples/*/project.json"),
    ]
    groups.extend([
        ("zelio/engineering/project.schema.json", "industrial-examples/*/engineering.json"),
        ("zelio/fbd/project.schema.json", "industrial-examples/*/fbd.json"),
    ])
    total = 0
    for schema, rule in groups:
        validator = Draft202012Validator(json.loads((ROOT / schema).read_text(encoding="utf-8")))
        validator.check_schema(validator.schema)
        matches = sorted(ROOT.glob(rule))
        if not matches:
            raise ValueError(f"No instances found for {rule}")
        for path in matches:
            validator.validate(json.loads(path.read_text(encoding="utf-8")))
            total += 1
    return total


def archives(paths):
    required = ("zelio/engineering/project.schema.json", "zelio/fbd/project.schema.json",
                "formal/ZelioFormal/Clock.lean", "formal/ZelioFormal/Core.lean")
    if not paths:
        raise ValueError("Provide one or more wheel or source archive filenames")
    for path in paths:
        if path.suffix == ".whl":
            with zipfile.ZipFile(path) as package:
                names = package.namelist()
        elif path.suffix == ".zip":
            with zipfile.ZipFile(path) as package:
                names = package.namelist()
            expected = {item.relative_to(ROOT).as_posix() for item in ROOT.glob(".agents/skills/*/SKILL.md")}
            actual = {name for name in names if name.endswith("/SKILL.md")}
            if len(expected) != 24 or actual != expected or "LICENSE" not in names:
                raise ValueError(f"{path} must include all 24 skill manifests and the license")
        else:
            with tarfile.open(path, "r:gz") as package:
                names = [entry.name.split("/", 1)[-1] for entry in package.getmembers()]
            if sum(name.endswith("/SKILL.md") for name in names) != 24:
                raise ValueError(f"{path} must include all 24 skill manifests")
        if path.suffix != ".zip" and not set(required).issubset(names):
            raise ValueError(f"Required schemas or proof sources missing from {path}")
        for name in names:
            parts = name.split("/")
            if (name.lower().endswith((".zm2", ".exe", ".dll", ".png", ".jpg", ".jpeg", ".pem", ".key", ".pfx", ".log", ".ndjson"))
                    or {"reference-projects", "native-runs", "acceptance", ".lake", "..", "private", "screenshots"} & set(parts)):
                raise ValueError(f"Unexpected private or generated asset in {path}: {name}")
    return len(paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("check", choices=("links", "schemas", "archives"))
    parser.add_argument("paths", type=Path, nargs="*")
    options = parser.parse_args()
    try:
        if options.check == "archives":
            total = archives(options.paths)
        else:
            total = links() if options.check == "links" else schemas()
        print(f"{options.check} checked {total}")
    except (ValueError, OSError, ImportError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from exc
