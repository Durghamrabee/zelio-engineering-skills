# Offline project library

Every `engineering.json` includes exact I/O labels and addresses, functional requirements, LD networks, operating states, guarded transitions, command interlocks and executable test cases.

| Project | Hardware | Primary behavior |
|---|---|---|
| [Traffic light](traffic-light/README.md) | SR3B261BD | Alternating green and yellow phases with both-red clearance |
| [Forward/reverse](forward-reverse/README.md) | SR2B121BD | A single direction request after rearm |
| [Star-delta](star-delta/README.md) | SR2B121BD | Main-plus-star, main-only gap, main-plus-delta |
| [Water tank](water-tank/README.md) | SR2B121BD | Fill hysteresis and contradictory-sensor alarm |

These examples are for offline command modeling. Keep physical equipment disconnected. Native LD placement and scan behavior require separate ZelioSoft2 simulation.
