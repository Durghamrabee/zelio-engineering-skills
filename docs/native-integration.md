# Future native simulation boundary

The [upstream ZelioSoft2 MCP repository](https://github.com/martinmangos/zeliosoft2-mcp) describes a template-based LD builder plus visible and isolated Windows desktop control servers. It documents ZelioSoft2 V5.4.3 for desktop control, a ladder grid specification, simulation and I/O observation endpoints. Its file builder uses a reverse-engineered format. These are upstream claims. This repository did not run the servers, install an adapter, or implement the format.

The isolated `zelio/engineering/native.py` protocol accepts a project digest, native configuration, scenario identity and timed discrete samples, and returns versioned observations. Callers can correlate the evidence with the exact request and sample schedule. This check establishes identity and alignment only. A future implementation must acquire and compare real simulator observations, record deviations and enforce a simulation-only adapter surface. Binary generation, device transfer, live monitoring and network operations are outside this interface. Python report generation never invokes an adapter.

| Capability | Documented | Implemented here | Tested here | Unsupported or native verification |
|---|---|---|---|---|
| Base I/O and supported extension allocation | Schneider catalog and terminal sheets | Yes, five bases and specified combinations | Positive and negative allocation tests | Editor palette, firmware and fitted combinations need native verification |
| LD branch geometry and writer analysis | Schneider LD guide | Bounded static checks | Positive and negative structure tests | Real LD grid and scan execution need native verification |
| FBD | Schneider block and language guide | Worksheets and model only | I/O, scenarios and LD/FBD separation | FBD graph execution and pin verification unsupported here |
| State, timer, analog and counter simulation | Schneider guide plus documented local semantics | Ideal-time behavioral subset | Boundary and fault tests | Native timing, retention and counter threshold nuances require verification |
| Offline editor start, Simulation and sample reads | Upstream desktop backends | Typed protocol only | Request/evidence matching | No adapter or native run |
| Native ZM2 creation | Upstream reverse-engineered builder | No | No | Unsupported here |
| Physical transfer, device control and certified protection | Outside scope | No | No | Unsupported here |

For a future native trace comparison, map tested logical signals to editor endpoints, hash the exact worksheet revision, pin the editor and adapter versions, run with a one-cycle refresh for transients, and record scan granularity. A comparison result should explicitly distinguish native samples, expected model samples, skipped observations, and any intentionally forced values.
