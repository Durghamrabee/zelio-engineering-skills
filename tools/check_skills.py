"""Validate the two-field YAML manifest format used by this repository."""

from pathlib import Path
import re

SKILLS = {
    "core", "ladder", "timers", "counters", "hardware", "debug",
    "validation", "wiring", "documentation", "testing",
    "fbd", "analog", "sequential", "communications", "troubleshooting", "panel-design",
    "mcp", "native-project", "native-simulation", "native-diagnostics",
    "formal-modeling", "lean4-verification", "invariant-proof", "model-correspondence",
}
PLAIN = re.compile(r"[A-Za-z][^\r\n]*")


def check_manifest(path):
    opening, name_line, description_line, closing, *body = (
        path.read_text(encoding="utf-8").splitlines()
    )
    name = name_line.removeprefix("name: ")
    description = description_line.removeprefix("description: ")
    if (
        opening != "---" or closing != "---"
        or not name_line.startswith("name: ") or not description_line.startswith("description: ")
        or name != path.parent.name or len(name) > 64
        or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
        or not PLAIN.fullmatch(description) or len(description) > 1024
        or re.search(r":(?:\s|$)|\s#|[<>]", description)
        or not any(line.strip() for line in body) or any("[TODO:" in line for line in body)
    ):
        raise ValueError(f"Invalid repository skill manifest: {path}")


def main():
    root = Path(__file__).resolve().parents[1] / ".agents/skills"
    expected = {f"zelio-{name}" for name in SKILLS}
    directories = {path.name for path in root.iterdir() if path.is_dir()}
    missing = expected - directories
    if missing:
        raise SystemExit(f"Missing skill folders: {', '.join(sorted(missing))}")
    for name in sorted(expected):
        check_manifest(root / name / "SKILL.md")
        print(f"Valid manifest: {name}")


if __name__ == "__main__":
    main()
