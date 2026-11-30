"""Lower symbolic networks to the reviewed straight-row builder interface."""

from dataclasses import dataclass

from .environment import NativeError

RELAY_SUFFIXES = "123456789ABCDEFGHJKLNPQRSTUV"
ACTIONS = {"direct": "direct", "set": "set", "reset": "reset",
           "timer_command": "command", "timer_reset": "reset",
           "count": "inc", "counter_reset": "reset"}


@dataclass(frozen=True)
class Target:
    model: str
    template_name: str
    capacity: tuple[int, int, int]
    reference_sha256: str | None = None


TARGETS = {
    "SR2A101FU": Target("SR2A101FU", "SR2B121BD_motor.zm2", (6, 0, 4)),
    # The upstream inventory flattens duplicate I/Q buckets. The catalog and
    # pinned editor-authored template determine which base addresses may be used.
    "SR3B261BD": Target("SR3B261BD", "reference-sr3-base.zm2", (8, 6, 6),
                        "ddc9e24745862463ac80effbc025bdcf194bf8ef1f091da11f4f61edc28ae6da"),
}


def address_parts(address):
    if len(address) != 2 or address[0] not in "IQMNTC":
        raise NativeError("unsupported_address", f"Cannot lower {address}")
    kind, suffix = address[0], address[1:]
    if suffix in "123456789":
        return kind, int(suffix)
    if kind == "I" and suffix == "A":
        return kind, 10
    if kind == "I" and suffix in "BCDEFG":
        return kind, suffix
    if kind == "Q" and suffix == "A":
        return kind, 10
    if kind in "MNTC" and suffix in RELAY_SUFFIXES:
        return kind, RELAY_SUFFIXES.index(suffix) + 1
    raise NativeError("unsupported_address", f"Cannot lower {address}")


def compile_rows(project, symbols):
    """Lower OR via De Morgan using reserved non-retained relay scratch writes.

    All generated networks have one coil and at most five series contacts.
    Scratch bits are dedicated to one network, so a previous scan cannot
    leak a value into a different network that reuses the same address.
    """
    scratch = iter((bank, index) for bank in ("M", "N")
                   for index, suffix in enumerate(RELAY_SUFFIXES, 1)
                   if bank + suffix not in symbols.values())
    rows = []

    def row(contacts, target):
        rows.append({"contacts": [[idx, *address, inverse]
                                 for idx, (address, inverse) in enumerate(contacts, 1)],
                     "coil": list(target)})

    def reserve():
        address = next(scratch, None)
        if address is None:
            raise NativeError("scratch_exhausted", "Parallel lowering exceeds available auxiliary relays")
        return address

    for net in project["networks"]:
        branches = [[(address_parts(symbols[item["signal"]]), item["nc"]) for item in branch]
                    for branch in net["branches"]]
        coil = net["coil"]
        target = (*address_parts(symbols[coil["target"]]), ACTIONS[coil["action"]])
        if len(branches) == 1:
            row(branches[0], target)
            continue
        terms = []
        for branch in branches:
            if len(branch) == 1:
                terms.append(branch[0])
            else:
                address = reserve()
                row(branch, (*address, "direct"))
                terms.append((address, False))
        while len(terms) > 5:
            address = reserve()
            row([(signal, not inverse) for signal, inverse in terms[:5]], (*address, "direct"))
            terms = [(address, True), *terms[5:]]
        complement = reserve()
        row([(signal, not inverse) for signal, inverse in terms], (*complement, "direct"))
        row([(complement, True)], target)
    if len(rows) > 240:
        raise NativeError("native_row_limit", "Lowered ladder exceeds the 240-row ceiling")
    return rows
