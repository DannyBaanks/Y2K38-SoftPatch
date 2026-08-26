# Y2K38 Oracle & Reference Implementation

Pure userspace reproduction of the Year 2038 problem (32-bit time_t overflow).

## Core
- `src/timecore.zig` — Zig 0.16, pure userspace arithmetic (Hinnant civil_from_days).
  Modes: `trunc <i64>`, `fmt <i32>`.

## Oracle (raw data)
```
data/oracle_safe.txt     # 1735689600 (2025) → no truncation
data/oracle_limit.txt    # 2147483647 (2038-01-19 03:14:07) → last valid
data/oracle_overflow.txt # 2147483648 → wraps to 1901-12-13 20:45:52
```

## Build & Run
```bash
zig build-exe src/timecore.zig -O ReleaseSafe -femit-bin=timecore.exe
timecore.exe trunc 2147483648
timecore.exe fmt -2147483648
```

## Contracts (documented requirements)
- `no_truncation`: era dates [1970,2100] must store loss-free.
- `year_range:1970:2100`: POSIX-era requirement.

## Scope & Reproducibility

This repository is intentionally **not the complete internal research artifact**. It contains the public reference implementation, raw oracle data, and the material required to reproduce the published behavior independently.

The public result is fully reproducible from the contents of this repository; omitted material is not required to reproduce the Y2K38 boundary behavior shown here.

If you are researching this problem, need additional context, or want help reproducing or extending the experiment, please contact me through GitHub. I’ll be happy to help. :P

## License
MIT / Public Domain — pure algorithmic reference.
