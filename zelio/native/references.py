"""Read-only inventory for the Phase 13 editor-authored fixture checklist."""

import hashlib

from .environment import NativeError

STEMS = (
    "ld_series_control", "ld_parallel_graphical", "ld_parallel_nested",
    "ld_timer_a_control", "ld_timer_a_pulse", "ld_timer_b", "ld_timer_c", "ld_timer_w",
    "ld_timer_d", "ld_timer_pd", "ld_timer_t", "ld_timer_ac", "ld_timer_l_held",
    "ld_timer_l_pulse", "ld_timer_a_retained", "ld_counter_to_control", "ld_counter_from",
    "ld_counter_retained", "ld_counter_comparator", "ld_impulse_coils", "ld_writer_priority",
    "ld_relay_retention", "traffic_sr3b261bd_manual",
)
MAX_ZM2_SIZE = 32 * 1024 * 1024


def inventory(directory):
    """Report exact and prefix-less fixture names without accepting semantics."""
    if not directory.is_dir():
        raise NativeError("reference_directory", "Expected an existing local reference directory")
    entries = []
    for stem in STEMS:
        exact = f"13_{stem}.zm2"
        alias = f"{stem}.zm2"
        row = {"expected": exact, "file": None, "status": "missing"}
        for name in (exact, alias):
            path = directory / name
            if path.exists() or path.is_symlink():
                row["file"] = name
                if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= MAX_ZM2_SIZE:
                    row["status"] = "invalid_local_file"
                    break
                with path.open("rb") as stream:
                    row["sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
                row["status"] = "exact_name_unqualified" if name == exact else "alias_unqualified"
                break
        entries.append(row)
    return {"requested": len(entries), "files": entries, "accepted": 0,
            "scope": "Filename and digest only. Content conformity requires separate evidence."}
