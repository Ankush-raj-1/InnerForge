import struct, zlib, os

POLY_512 = [
    (256,364),(192,284),(112,324),(144,252),(32,236),(136,196),
    (192,236),(224,172),(256,212),(288,172),(320,236),(376,196),
    (480,236),(368,252),(400,324),(320,284)
]

def make_png(size, out_path):
    scale = size / 512.0
    poly = [(x * scale, y * scale) for x, y in POLY_512]
    bg = bytes([9, 10, 13])
    fg = bytes([229, 160, 13])
    raw = bytearray()
    n = len(poly)
    for y in range(size):
        raw.append(0)
        row = bytearray(bg * size)
        fy = y + 0.5
        xs = []
        j = n - 1
        for i in range(n):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if (yi > fy) != (yj > fy):
                xs.append(xi + (fy - yi) * (xj - xi) / (yj - yi))
            j = i
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            x0 = max(0, int(xs[k]))
            x1 = min(size, int(xs[k + 1]) + 1)
            for x in range(x0, x1):
                off = x * 3
                row[off:off+3] = fg
        raw.extend(row)

    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack("!IIBBBBB", size, size, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(out_path, "wb") as f:
        f.write(png)

base = os.path.join("frontend", "assets")
make_png(192, os.path.join(base, "icon-192.png"))
make_png(512, os.path.join(base, "icon-512.png"))
print("Generated icon-192.png and icon-512.png")