# Known limitations

Offline timer and counter models, ordered Ladder abstractions, FBD samples and process-word mocks represent their documented subsets. They provide no claims about native scans, electrical timing, continuous interlocking, register traffic over a network, or behavior of physical equipment.

| Formal class | Release decision |
|---|---|
| Full LD scan | Defer. Require a source-to-model translation with explicit writer ordering, latch priority, timed blocks, retention, and independent evidence. Bounded instruction abstractions are already available. |
| Stateful FBD export | Defer. A bounded feedback trace subset is feasible once initialization, prior-sample wiring, timer and counter correspondence are demonstrated. |
| General transition reachability | Defer. Finite explicit abstractions can use a separately justified environment and time partition before claiming completeness. |
| Native execution equivalence | Outside this release. Requires an independently instrumented native semantics and correspondence evidence. |
| Physical safety | Outside the framework. Model obligations do not cover installed protection, certification, feedback and failure modes. |

Native simulation is experimental and model-scoped. See the checklist for manual project provenance, measurement prerequisites and unsupported combinations. [Native checklist](native-reference-checklist.md)
