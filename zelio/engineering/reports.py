"""Structured engineering reports and portable renderers."""

import csv
from dataclasses import asdict
from io import StringIO
import json

from .catalog import VALIDATION_PROFILES as PROFILES, terminal_limits
from .hardware import SECTIONS, SUFFIXES

SECTIONS_REPORT = ("summary", "io", "resources", "validation", "simulation", "interlocks", "transitions", "bom")


def tables(project, findings, trace):
    validation = [asdict(item) for item in findings]
    result = dict.fromkeys(SECTIONS_REPORT, ())
    result.update(validation=validation, simulation=[
        {"scenario": case["id"], **row} for case in trace for row in case["steps"]])
    if any(issue.code == "schema" for issue in findings):
        return result

    hardware = project["hardware"]
    profile = PROFILES.get(hardware["model"])
    language = hardware.get("language", "LD")
    capacities = {key: len(value) for key, value in terminal_limits(hardware).items()}
    if language == "LD":
        com = hardware["communication"]
        capacities.update(internal_relays=len(SUFFIXES) * (1 if com else 2),
                          timers=16 if com else len(SUFFIXES),
                          counters=16 if com else len(SUFFIXES))
    result["summary"] = [{"name": project["name"], "hardware": hardware["model"], "language": language,
                          "valid": findings.valid, "requirements": project["requirements"],
                          "states": len(project["states"]), "scenarios": len(project["scenarios"])}]
    result["io"] = [{"kind": kind, "symbol": name, **point}
                    for kind in SECTIONS[:3] for name, point in project[kind].items()]
    result["resources"] = [{"kind": kind, "used": len(project[kind]), "catalog_limit": capacities.get(kind)}
                           for kind in SECTIONS]
    rows = sum(len(net["branches"]) for net in project["networks"])
    if language == "LD":
        max_rows = min(120, profile.max_lines) if profile and hardware["communication"] else (
            profile.max_lines if profile else None)
        result["resources"].append({"kind": "LD estimated rows", "used": rows, "catalog_limit": max_rows})
    else:
        result["resources"].append({"kind": "FBD control scheme ceiling", "used": None,
                                    "catalog_limit": profile.max_fbd_lines if profile else None})
    result["transitions"] = project["transitions"]
    result["bom"] = project.get("bom", [])
    result["interlocks"] = interlock_matrix(project, findings)
    return result


def interlock_matrix(project, findings):
    rows = []
    for i, pair in enumerate(project["safety"]["mutually_exclusive"]):
        path = f"$.safety.mutually_exclusive[{i}]"
        rows.append({"output_a": pair[0], "output_b": pair[1],
                     "conflicting_states": [name for name, state in project["states"].items()
                                            if set(pair) <= set(state["outputs"])],
                     "diagnostics": [issue.code for issue in findings if issue.path == path],
                     "native_status": "unverified"})
    return rows


def cell(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=True, sort_keys=True)


def csv_cell(value):
    text = cell(value)
    # User-supplied text may be opened by a spreadsheet application.
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def render(data, section, fmt):
    if fmt == "json":
        return json.dumps(data if section == "all" else data[section], ensure_ascii=True, indent=2)
    if fmt == "csv":
        if section == "all":
            raise ValueError("CSV requires a single --section")
        rows = data[section]
        fields = list(dict.fromkeys(key for row in rows for key in row))
        if not fields:
            return ""
        stream = StringIO()
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows({key: csv_cell(value) for key, value in row.items()} for row in rows)
        return stream.getvalue().rstrip("\n")
    sections = data if section == "all" else {section: data[section]}
    return "\n\n".join(markdown_table(key, rows) for key, rows in sections.items())


def markdown_table(name, rows):
    title = f"## {name.title()}"
    fields = list(dict.fromkeys(key for row in rows for key in row))
    if not fields:
        return f"{title}\n\nNo entries."
    def line(values):
        return "| " + " | ".join(cell(value).replace("|", r"\|").replace("\r", " ").replace("\n", " ")
                                  for value in values) + " |"
    return "\n".join([title, "", line(fields), line(["---"] * len(fields)),
                      *(line(row.get(key, "") for key in fields) for row in rows)])
