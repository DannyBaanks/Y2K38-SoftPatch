// SEAM_Y2K38_V1 core stage (zig 0.16). STDOUT-only on purpose:
// every representation boundary stays observable by the seam ports.
//
//   timecore.zig trunc <seconds_i64>   -> INPUT_I64 / STORED_I32 / TRUNCATED
//   timecore.zig fmt <stored_i32>      -> YEAR/MONTH/DAY/TIME from an i32 time_t
const std = @import("std");

const Date = struct { y: i64, m: u8, d: u8 };

fn civil_from_days(z_in: i64) Date {
    var z = z_in;
    z += 719468;
    const era: i64 = @divFloor(z, 146097);
    const doe: i64 = z - era * 146097;
    const yoe: i64 = @divTrunc(doe - @divFloor(doe, 1460) + @divFloor(doe, 36524) - @divFloor(doe, 146096), 365);
    const y: i64 = yoe + era * 400;
    const doy: i64 = doe - (365 * yoe + @divFloor(yoe, 4) - @divFloor(yoe, 100));
    const mp: i64 = @divTrunc(5 * doy + 2, 153);
    const d: u8 = @intCast(doy - @divTrunc(153 * mp + 2, 5) + 1);
    const m: u8 = @intCast(if (mp < 10) mp + 3 else mp - 9);
    return .{ .y = if (m <= 2) y + 1 else y, .m = m, .d = d };
}

pub fn main(init: std.process.Init) !void {
    var it = try init.minimal.args.iterateAllocator(init.gpa);
    defer it.deinit();
    _ = it.next();
    const mode = it.next() orelse "";
    const a1 = it.next() orelse "";

    var buf: [256]u8 = undefined;
    const out = std.Io.File.stdout();

    if (std.mem.eql(u8, mode, "trunc")) {
        const v: i64 = std.fmt.parseInt(i64, a1, 10) catch 0;
        const t32: i32 = @truncate(v); // <-- the 2038 representation boundary
        try out.writeStreamingAll(init.io, try std.fmt.bufPrint(
            &buf,
            "MODE=trunc\nINPUT_I64={d}\nSTORED_I32={d}\nTRUNCATED={}\n",
            .{ v, t32, v != t32 },
        ));
        return;
    }

    if (std.mem.eql(u8, mode, "fmt")) {
        const t32: i32 = std.fmt.parseInt(i32, a1, 10) catch 0;
        const t: i64 = t32;
        const dt = civil_from_days(@divFloor(t, 86400));
        const rem: u32 = @intCast(@mod(t, 86400));
        try out.writeStreamingAll(init.io, try std.fmt.bufPrint(
            &buf,
            "MODE=fmt\nSTORED_I32={d}\nYEAR={d}\nMONTH={d:0>2}\nDAY={d:0>2}\nTIME={d:0>2}:{d:0>2}:{d:0>2}\n",
            .{ t32, dt.y, dt.m, dt.d, rem / 3600, (rem % 3600) / 60, rem % 60 },
        ));
        return;
    }

    try out.writeStreamingAll(init.io, "ERROR=unknown_mode\n");
}
