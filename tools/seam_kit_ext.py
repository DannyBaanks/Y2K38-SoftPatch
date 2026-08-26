"""Caller-declared contracts for SEAM_Y2K38_V1.
All contracts come from DOCUMENTED requirements:
  - POSIX/Y2038-safety: era years [1970,2100] representable without loss.
"""
from pathlib import Path


def kv(path) -> dict:
    out = {}
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def check(contract, out_files):
    c = contract
    if c == "no_truncation":
        d = kv(out_files[0])
        t = str(d.get("TRUNCATED", "")).strip().lower()
        return None if t == "false" else f"truncation occurred: {d}"
    if c.startswith("year_range:"):
        lo, hi = (int(x) for x in c.split(":")[1:3])
        d = kv(out_files[0])
        y = int(d.get("YEAR", "-1"))
        return None if lo <= y <= hi else f"YEAR={y} outside [{lo},{hi}]"
    if c == "storage_identity":
        da, db = kv(out_files[0]), kv(out_files[1])
        va = da.get("STORED_I32", Path(out_files[0]).read_text().strip())
        vb = db.get("STORED_I32", Path(out_files[1]).read_text().strip())
        return None if va == vb else f"storage changed value {va!r} -> {vb!r}"
    return "SKIP"
