# Upstream compatibility and security assessment

Reviewed actual Git objects for [martinmangos/zeliosoft2-mcp at 1ff1f0b9dc057b2ee98842906fb90b038dbf4003](https://github.com/martinmangos/zeliosoft2-mcp/tree/1ff1f0b9dc057b2ee98842906fb90b038dbf4003). The source was downloaded without installing dependencies, running installation scripts or starting an MCP process. An explicitly approved read-only probe ran the reviewed template reader on copies of two bundled templates.

## Reviewed components

| Source | Finding | Adapter consequence |
|---|---|---|
| `requirements.txt` | Declares MCP ≥1.29.0, pywin32 ≥312 and Pillow ≥12.0.0, with no lockfile. | Doctor examines installed package metadata. No automatic installation. Use a separately approved environment. |
| `server.py` | FastMCP stdio server for row DSL description, template listing, validation and generation. Tool arguments accept output and template paths. Validation delegates to the builder. | Use only allowlisted operations and adapter-owned paths. Treat a validation warning as a blocker for generation. |
| `zm2builder.py` and `zm2codec.py` | The builder starts from a proprietary template, derives its symbols and writes LD row and preset data. The codec re-encodes a reverse-engineered compressed and integrity-protected container. `save` directly writes the named path. | Delegate only. No codec, keys, templates or binary-generation code is shipped here. Use a fresh path. Exclude parallel branch translation, timer and counter configuration, analog features and retention from the generated subset. |
| `hidden_desktop_server.py` and `hidden_desktop.py` | Local Win32 desktop and editor process. Menu matching uses Spanish captions. Start/stop, simulated inputs, sampled digital panel I/O and PNG capture are exposed. An open reply identifies a window, while panel reads classify pixels after forced repaint. The output naming code uses numeric suffixes even beyond Q9. | Allow isolated desktop only. Supervise the process tree with a kill-on-close Windows Job Object. Check a returned I/O map and project points. Avoid relying on arbitrary or high-channel mapping. Report stale, missing and timing-sensitive samples as evidence limitations. |
| `desktop_server.py` and `zelio_driver.py` | Visible automation uses pyautogui and pywinauto in addition to Win32. The driver disables pyautogui's fail-safe and uses calibration that depends on the desktop. These extra dependencies are absent from `requirements.txt`. | Visible backend is unsupported. |
| `README.md`, `HANDOFF.md` and repository tree | Describes ZelioSoft2 V5.4.3, 32-bit app automation caveats, stale DIG panel bitmaps, parallel branch uncertainty and backend APIs. No license file or explicit redistribution grant was found in the reviewed revision. | No vendoring. Use only a separately obtained and authorized checkout. Upstream claims about generated files remain separate from this repository's test evidence. |

## Template identities

| Bundled filename | Embedded model reported by the reviewed reader | Digital inventory reported |
|---|---|---|
| SR2B121BD_motor.zm2 | SR2A101FU | 6 numbered inputs, 4 outputs |
| SR2B201BD.zm2 | SR2B201JD | 6 numbered and 6 lettered inputs, 8 outputs |

The adapter only maps SR2A101FU, which also has a verified profile in this repository. It pins the exact template and rechecks the server's capacity listing. The other template is outside this catalog. No SR3B261BD template was found. Never select by filename or substitute a template based only on output count.

## Execution boundary

The adapter checks Git blob fingerprints, stages only the reviewed entry point, its relevant local modules and necessary templates, starts standard I/O in a private temporary directory, and rejects unrecognized server identities and unallowlisted tools. It bounds frames, requests, tool-list pages, artifact sizes, and native stimulus duration. It does not open a listening socket, expose generic RPC, send data to industrial links or use the visible GUI driver. It records operation names, elapsed time and outcomes in a local audit log. It does not persist raw server output.

Process isolation manages lifecycle and reduces desktop interaction. It is not a security sandbox for the upstream interpreter, installed dependencies or the native editor. Use trusted local project files and an explicitly authorized environment. The CLI does not change Windows settings. Unsupported process isolation or a mismatched source pin blocks launch. Do not bypass it by running the visible backend.

[MCP stdio transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) · [MCP lifecycle and timeouts](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle)
