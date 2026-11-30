# Engineering validation architecture

The v1 parser and traffic simulator remain in `zelio/spec.py` and `zelio/traffic.py`. The CLI selects that path for the legacy schema, preserving its validation message and 11-record default NDJSON trace. The two schema versions have different contracts.

Phase 3 extends v2 in place. `catalog.py` holds independently sourced reference data, `behavior.py` preprocesses sampled input blocks and fault observations through the existing state model, and `reports.py` renders structured table views without changing the default report. See [advanced simulation](advanced-simulation.md).

Phase 4 adds `zelio/native/` as a separate CLI path. Discovery reads metadata. The stdio transport negotiates tools with a reviewed local server, and the adapter restricts calls to builder and hidden simulator operations. Project translation and evidence comparison reuse offline analysis. Subprocesses, staged templates and Windows Job Objects stay outside the offline engine. The Phase 3 evidence types remain import-compatible. [Native integration](native-integration.md)

For v2, `zelio/engineering/structure.py` applies the structural keywords used by the bundled Draft 2020-12 schema. It uses the Python standard library. The engine does not implement arbitrary JSON Schema. The parser rejects duplicate JSON keys and requires integer literals for integer fields.

1. `hardware.py` checks base-terminal address sets, unique allocations, shared analog terminals, resource budgets and block parameters.
2. `ladder.py` checks contact and coil usage, branch widths and row counts, duplicate writers, and an input-only disable bypass. It compares direct writer branches for declared conflicting output pairs. Input-only overlap is a definite conflict. Shared relay or output feedback is scan-dependent evidence. The engine does not solve the ladder's temporal behavior.
3. `state.py` checks lifecycle states, state output conflicts, transition targets, guards and timers, and scenario references. It warns for structurally unreachable states and compatible adjacent untimed guards that could form a loop. Reachability uses the graph, overapproximating which states can actually occur.
4. `simulation.py` runs each scenario with a fresh model. It advances held inputs in ideal integer milliseconds, skips repeated positive-time cycles, and errors on a witnessed zero-time cycle. The simulation executes the operating-state model.
5. `engine.py` coordinates these passes. Shape errors prevent semantic passes. Static errors prevent simulation. `issues.py` provides a common diagnostic shape.

## Decisions and limits

- The LD representation is one coil per network, with a parallel list of complete series branches and one estimated row per branch. The grid join between lines 120 and 121 is flagged for native review. Native placement and optimization can change the actual budget.
- A set/reset pair has distinct actions and is allowed. Repeated same-action writers and other mixed relay actions violate this project's single-writer policy. That policy is stricter than the compatibility behaviors described by Schneider.
- The behavioral model and LD declarations are separate artifacts in the same project. A native trace comparison is required to establish equivalence, including phase-bit writes, timer input and output sampling, reset priority and retained state. This repository contains no native program files.
- The [hardware catalog](hardware-catalog.md) covers five base modules and verified extension subsets. Shared analog channels can be scheduled and modeled through sampled thresholds. The SR2COM01 flag applies documented LD capacity ceilings and emits a native compatibility check. Firmware-specific lower limits are not inferred.
- The engine validates declared conflicting pairs. Command exclusion gives no evidence of a certified safety function, actual contact position, welded contacts, phase behavior of a load, or safe field wiring.

## Phase 6 hardware engine

Catalog facts and provenance live in `catalog_data.py` and `catalog.py`. The old five-profile listing is retained as a compatibility view. The validator and reports use the expanded profile projection, which resolves base and extension terminals by exact reference. The recommendation and migration operations in `hardware_engine.py` consume the same terminal map and invoke the existing validation pipeline for candidate projects. Native target descriptors and pinned templates remain separate and model-specific.

Digital inputs include physically shared analog-capable terminals. Recommendation subtracts channels allocated in analog mode from the same digital pool and prefers dedicated extension channels when available. Migration preserves compatible assignments when possible, allocates the narrower analog pool first and revalidates the proposed project in memory. Each result separates logical validity from electrical and operator differences. Analog-output capabilities are available for hardware planning, while native FBD worksheets and communications remain independent verification tasks. [Hardware catalog](hardware-catalog.md)

## Phase 7 FBD graph pipeline

`zelio/fbd/catalog.py` defines the evidence-graded block vocabulary. `graph.py` validates against the separate `fbd_version: 1` schema, expands the Phase 6 hardware configuration and compiles typed links into an immediate evaluation order plus previous-sample edges. `simulation.py` evaluates that graph against scenario expectations. `diagram.py` renders the compiled graph as deterministic SVG. The existing LD validator and v2 state worksheet path retain their original semantics. Native project readers reject the FBD graph format before starting the reviewed backend. [FBD graph format](fbd-ir.md)

## Phase 8 industrial engine

`zelio/industrial/configuration.py` uses the Phase 6 capability projection and adds exact supply, cartridge firmware, allocation and resource checks to a separate versioned record. `analog.py` maps source-backed electrical spans to deterministic codes and engineering scales. `registers.py` holds distinct serial LD implicit and FBD application maps. FBD consumes the latter as typed sample endpoints. `communication.py` evaluates mock transactions and client freshness with virtual time and no transport. `integration.py` binds either existing project format to a proposed configuration without writing it. [Industrial engine](industrial-engine.md)

## Formal proof layer

The formal package isolates reviewed Lean source and a reproducible toolchain pin. The Python translator validates existing engineering, FBD or communications JSON before exporting project-specific obligations. Only validated constants and generated identifiers enter certificate expressions. The Lean runner checks the bundled and generated sources in a temporary directory and audits each theorem's axiom dependencies. Python correspondence observations and historical native evidence remain independent of those kernel results. [Verification architecture and assumptions](formal-verification.md)

## Release orchestration

The release command uses the existing LD, FBD, industrial and proof engines. It validates versioned inputs, leaves design and scenario semantics in their owning modules, and reports rather than automatically rewriting address assignments. The optional hardware requirements document feeds the existing recommendation engine. The capability registry assembles hardware, FBD and module facts from their owning catalogs. Fixture-qualified proof records are checked against obligations produced by the translator in acceptance tests.

Legacy formats retain separate semantics. The earlier native evidence protocol remains for Python API compatibility and existing tests. The installed wheel includes the executable runtime, the schemas and the Lean sources. The source archive also carries examples and skill manifests. Both exclude private reference files. [Release workflow CLI](cli.md)
