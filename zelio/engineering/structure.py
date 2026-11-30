"""Apply the structural keywords used by the bundled JSON Schema."""

import json
import re
from pathlib import Path

SCHEMA = json.loads(Path(__file__).with_name("project.schema.json").read_text(encoding="utf-8"))
TYPES = {"object": dict, "array": list, "integer": int, "string": str, "boolean": bool}


def check_shape(value, schema, path, findings, *, root=SCHEMA):
    if "anyOf" in schema:
        if not any(type(value) is TYPES[option["type"]] for option in schema["anyOf"]):
            findings.add("error", "schema", path, "Expected a Boolean or integer")
        return
    if "$ref" in schema:
        schema = root["$defs"][schema["$ref"].split("/")[-1]]
    kind = schema.get("type")
    if kind and type(value) is not TYPES[kind]:
        findings.add("error", "schema", path, f"Expected {kind}")
        return
    if "const" in schema and value != schema["const"]:
        findings.add("error", "schema", path, f"Expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        findings.add("error", "schema", path, f"Expected one of {schema['enum']}")
    if kind == "object":
        properties = schema.get("properties", {})
        extra = schema.get("additionalProperties", {})
        for key in sorted(set(schema.get("required", ())) - value.keys()):
            findings.add("error", "schema", f"{path}.{key}", "Required field")
        for key, item in value.items():
            child = f"{path}.{key}"
            if "propertyNames" in schema:
                check_shape(key, schema["propertyNames"], child, findings, root=root)
            if key in properties:
                check_shape(item, properties[key], child, findings, root=root)
            elif extra is False:
                findings.add("error", "schema", child, "Unexpected field")
            else:
                check_shape(item, extra, child, findings, root=root)
    elif kind == "array":
        if not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", len(value)):
            findings.add("error", "schema", path, "Invalid number of items")
        for index, item in enumerate(value):
            check_shape(item, schema["items"], f"{path}[{index}]", findings, root=root)
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            findings.add("error", "schema", path, "Duplicate items")
    elif kind == "string":
        if len(value) < schema.get("minLength", 0) or (
            "pattern" in schema and not re.fullmatch(schema["pattern"], value)
        ):
            findings.add("error", "schema", path, "Invalid string")
    elif kind == "integer" and not schema.get("minimum", value) <= value <= schema.get("maximum", value):
        findings.add("error", "schema", path, "Out of range")
