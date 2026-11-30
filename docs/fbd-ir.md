# FBD graph format v1

The schema is [zelio/fbd/project.schema.json](../zelio/fbd/project.schema.json). The top-level `fbd_version: 1` selects a separate graph representation. Existing `schema_version` projects retain their original validators and behavioral state machines.

A graph declares a name, optional description, a hardware base and optional I/O/network extensions. Input mappings name the terminal and type. Outputs additionally name their driver. Nodes name a catalog key, carry exact `parameters`, and connect each input pin to a source such as `enable.value` or `delay.q`. A Boolean and signed integer port cannot be wired together. Unconnected required ports, missing references and unsupported IDs fail validation.

With a supported FBD network extension, i16 mappings can use J1XT1–J4XT1 as input endpoints and O1XT1–O4XT1 as output endpoints. These are signed graph samples. Native exchanges and timing require separate evidence. [Industrial process-word model](industrial-engine.md)

```json
{
  "fbd_version": 1,
  "name": "FBD direct lamp",
  "hardware": {"model": "SR2B121BD"},
  "inputs": {"enable": {"type": "bool", "address": "I1"}},
  "outputs": {"lamp": {"type": "bool", "address": "Q1", "source": "enable.value"}},
  "nodes": [],
  "scenarios": [{"id": "check", "steps": [
    {"ms": 0, "inputs": {"enable": true}, "expect": {"lamp": true}}
  ]}]
}
```

Immediate connections determine the topological evaluation order. An immediate dependency cycle is invalid. A stateful block can declare `feedback` per input pin, with a typed `initial` and source endpoint. Such a pin reads the previous powered sample. Each input pin has a single driver, and a delayed link is an offline convention that requires separate native design.

A scenario step supplies every input and expected output. Its `ms` is time since the previous sample. At a newly observed timer command edge, the timer starts at zero. A subsequent sample with command still held adds the interval. A downstream timer first sees an upstream completion at that sample, with no retroactive elapsed time. Inputs and internal states can change between real scans that this model cannot observe. `powered: false` clears model state and returns zero or false commands.

Use `fbd diagram` for the SVG engineering diagram. Dashed arrows indicate prior-sample links. The diagram is separate from an editor project. Use the native checklists in the [eight sample packages](../fbd-examples/README.md) to plan independent verification.
