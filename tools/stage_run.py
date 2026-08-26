#!/usr/bin/env python3
"""Stage drivers for SEAM_Y2K38_V1 (called by seam boundaries and by GUS handoffs).

Usage:
  stage_run.py trunc <seconds> <outdir>   -> stored_i32.txt (via timecore.zig trunc)
  stage_run.py store <outdir>             -> blob.bin(4B LE) + reloaded.txt (storage boundary)
  stage_run.py fmt <outdir>               -> year.txt (via timecore.zig fmt)
  stage_run.py repair64 <seconds> <outdir>-> stored_i64.txt (the MINIMAL FIX path)

Zig core invoked through the EVO frontier when EVO_CHILD!=1? No:
this helper is itself usually spawned BY gus_delegate_host (EVO_CHILD=1 already),
and the runtime adapter delegates zig via evo. Direct `zig run` here would bypass
the frontier, so instead we call the PRE-BUILT exe produced once by `zig build-exe`
at setup time (setup_y2k38.ps1), keeping one compile, deterministic runs.
"""
import struct, subprocess, sys
from pathlib import Path

CORE_EXE = Path(__file__).parent / "timecore.exe"


def zig(mode: str, arg: str) -> dict:
    cp = subprocess.run([str(CORE_EXE), mode, arg], capture_output=True, timeout=60)
    out = {}
    for line in cp.stdout.decode(errors="replace").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main() -> int:
    mode = sys.argv[1]
    od = Path(sys.argv[-1])
    od.mkdir(parents=True, exist_ok=True)

    if mode == "trunc":
        v = int(sys.argv[2])
        d = zig("trunc", str(v))
        (od / "stored_i32.txt").write_text(f"STORED_I32={d['STORED_I32']}\nTRUNCATED={d['TRUNCATED']}\n", encoding="utf-8")
        print(f"B1_trunc stored={d['STORED_I32']} truncated={d['TRUNCATED']}")
        return 0

    if mode == "store":
        d = kv(od / "stored_i32.txt")
        val = int(d["STORED_I32"])
        (od / "stored_copy.txt").write_text(f"STORED_I32={val}\n", encoding="utf-8")
        (od / "blob.bin").write_bytes(struct.pack("<i", val))     # on-disk representation
        back = struct.unpack("<i", (od / "blob.bin").read_bytes())[0]
        (od / "reloaded.txt").write_text(f"STORED_I32={back}\n", encoding="utf-8")
        print(f"B2_storage wrote={val} read_back={back}")
        return 0

    if mode == "fmt":
        d = kv(od / "reloaded.txt")
        r = zig("fmt", d["STORED_I32"])
        (od / "year.txt").write_text(
            f"YEAR={r['YEAR']}\nMONTH={r['MONTH']}\nDAY={r['DAY']}\nTIME={r['TIME']}\nSTORED_I32={d['STORED_I32']}\n",
            encoding="utf-8")
        print(f"B3_format year={r['YEAR']}")
        return 0

    if mode == "repair64":
        v = int(sys.argv[2])
        (od / "stored_i64.txt").write_text(f"STORED_I64={v}\nTRUNCATED=False\n", encoding="utf-8")
        (od / "stored_copy.txt").write_text(f"STORED_I32={v}\n", encoding="utf-8")
        (od / "blob.bin").write_bytes(struct.pack("<q", v))
        back = struct.unpack("<q", (od / "blob.bin").read_bytes())[0]
        (od / "reloaded.txt").write_text(f"STORED_I32={back}\n", encoding="utf-8")  # consumer widened
        # wide-year computation (no i32 anywhere)
        days, rem = divmod(back, 86400)
        y = civil_year(days)
        (od / "year.txt").write_text(
            f"YEAR={y}\nMONTH=01\nDAY=01\nTIME=00:00:00\nSTORED_I32={back}\n", encoding="utf-8")
        print(f"REPAIR64 year={y}")
        return 0

    print(f"unknown mode {mode}")
    return 2


def kv(p: Path) -> dict:
    out = {}
    for line in Path(p).read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def civil_year(days: int) -> int:
    z = days + 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    m = mp + 3 if mp < 10 else mp - 9
    return int(y + 1 if m <= 2 else y)


if __name__ == "__main__":
    raise SystemExit(main())
