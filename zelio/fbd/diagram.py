"""Deterministic, escaped SVG design views for a validated FBD graph."""

from collections import defaultdict
from html import escape
import re

from .catalog import BLOCKS


INVALID_XML = re.compile(r"[^\x09\x0a\x0d\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


def xml_text(value):
    return escape(INVALID_XML.sub("\ufffd", value))


def render(graph):
    project = graph.project
    columns = defaultdict(list)
    levels = {}
    wire_rows = []
    for name, point in sorted(project["inputs"].items()):
        levels[name] = 0
        columns[0].append((name, f"{point['address']} {point.get('label', name)}", {},
                           {"value": point["type"]}, "Input"))
    for name in graph.order:
        node = graph.nodes[name]
        block = BLOCKS[node["block"]]
        immediate = node.get("inputs", {})
        level = max((levels[wire.split(".")[0]] for wire in immediate.values()), default=0) + 1
        levels[name] = level
        params = ", ".join(f"{k}={v}" for k, v in sorted(node.get("parameters", {}).items()))
        columns[level].append((name, f"{name} · {block.name}", block.inputs, block.outputs, params))
        wire_rows.extend((source, f"{name}.{pin}", False) for pin, source in sorted(immediate.items()))
        wire_rows.extend((wire["source"], f"{name}.{pin}", True) for pin, wire in sorted(node.get("feedback", {}).items()))
    final = max(columns, default=0) + 1
    for name, point in sorted(project["outputs"].items()):
        key = f"out:{name}"
        columns[final].append((key, f"{point['address']} {point.get('label', name)}", {"in": point["type"]}, {}, "Output"))
        wire_rows.append((point["source"], f"{key}.in", False))

    box_width, stride = 248, 338
    input_ports, output_ports, boxes = {}, {}, []
    height = 115
    for column, entries in sorted(columns.items()):
        x, y = 36 + stride * column, 90
        for key, title, incoming, outgoing, annotation in entries:
            size = 62 + 20 * max(len(incoming), len(outgoing))
            boxes.append(f'<rect x="{x}" y="{y}" width="{box_width}" height="{size}" rx="6"/>')
            boxes.append(label(x + 10, y + 23, title, "title"))
            if annotation:
                boxes.append(label(x + 10, y + 43, annotation, "annotation"))
            for direction, ports, store in (("in", incoming, input_ports), ("out", outgoing, output_ports)):
                for index, (pin, kind) in enumerate(ports.items()):
                    px, py = (x if direction == "in" else x + box_width), y + 59 + 20 * index
                    store[f"{key}.{pin}"] = px, py
                    boxes.append(f'<circle cx="{px}" cy="{py}" r="3"/>')
                    right = direction == "out"
                    boxes.append(label(px - 7 if right else px + 7, py + 4,
                                       f"{pin} ({kind})", "pin", "end" if right else "start"))
            y += size + 24
        height = max(height, y)
    wires = []
    for index, (source, target, delayed) in enumerate(wire_rows):
        x1, y1 = output_ports[source]
        x2, y2 = input_ports[target]
        if delayed:
            lane = height + 14 * (index + 1)
            d = f"M{x1},{y1} h18 V{lane} H{x2-18} V{y2} H{x2}"
        else:
            elbow = x1 + min(44, (x2 - x1) // 2)
            d = f"M{x1},{y1} H{elbow} V{y2} H{x2}"
        mode = " delayed" if delayed else ""
        wires.append(f'<path class="wire{mode}" d="{d}"><title>{escape(source)} → {escape(target)}</title></path>')
    height += 30 + 14 * (len(wire_rows) if any(row[2] for row in wire_rows) else 0)
    width = 72 + stride * final + box_width
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>{xml_text(project['name'])}</title>
<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#256083"/></marker></defs>
<style>
svg{{background:#f7fafc;font:13px sans-serif;fill:#183343}}
rect{{fill:white;stroke:#557888}}
.title{{font-weight:bold}}
.annotation{{fill:#536676}}
.pin{{font:12px monospace}}
.wire{{stroke:#256083;stroke-width:1.3;fill:none;marker-end:url(#arrow)}}
.delayed{{stroke-dasharray:5 3}}
</style>
{label(36, 30, project['name'], 'title')}
{label(36, 52, f"{project['hardware']['model']} · Offline FBD engineering diagram · dashed = previous sample", 'annotation')}
{''.join(wires)}
{''.join(boxes)}
</svg>
"""


def label(x, y, text, style, anchor="start"):
    return f'<text x="{x}" y="{y}" class="{style}" text-anchor="{anchor}">{xml_text(text)}</text>'
