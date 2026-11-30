# Security policy

Report vulnerabilities privately through the repository's GitHub Security Advisory workflow when it is available. Include the affected version, reproduction using synthetic files, and the security impact. Keep controller identifiers, credentials, native templates, and private captures out of reports.

## Trust boundaries

The offline tools parse local JSON and simulate communications in process. The integrated release workflow never invokes the native adapter. Lean verification executes the pinned local kernel on bundled or generated sources. Use an independently trusted Lean executable and run large or adversarial input in an isolated environment with resource limits.

Native commands require explicit approval. The adapter pins reviewed upstream files, stages them in a temporary workspace, uses bounded JSON-RPC over stdio, rejects duplicate keys and unsolicited client methods, and allows only specific builder and hidden-editor tools. It verifies tool identity and artifact boundaries and uses a Windows job for process cleanup. Treat upstream code, Python dependencies and ZelioSoft2 as trusted local executables. The job provides lifecycle containment. Host filesystem and network restrictions require separate host controls.

Native artifacts must stay in private run directories. Use trusted local project files and a workspace whose directories cannot be modified by untrusted processes. Artifact validation and exclusive output creation reduce overwrite risk. Check-then-use boundaries still exist between editor or upstream operations and local filesystem checks. PLC communication, program transfer, and live equipment operation are outside the project's scope.

Use the minimal offline install by default. Review advisories before enabling the opt-in native dependency group. The upstream MCP 1.x compatibility constraint is deliberate. Dependency resolution and scanner results change over time. [Official MCP security policy](https://github.com/modelcontextprotocol/python-sdk/blob/main/SECURITY.md) · [MCP security advisories](https://github.com/modelcontextprotocol/python-sdk/security/advisories/)

This project has undergone a scoped release review. Residual work includes hostile-input resource testing, comprehensive native dependency scanning and independent sandbox assessment.
