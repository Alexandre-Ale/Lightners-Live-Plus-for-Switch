"""Minimal reader/writer for Godot 4 PCK files (pack format v3 written by Godot 4.4-4.6, v4 by 4.7; same layout)."""
import hashlib
import struct


def read_index(path):
    """Returns (file object, {res_path: (absolute_offset, size, md5, flags)}, header)."""
    f = open(path, 'rb')
    magic, ver, major, minor, patch, flags, fbase, doff = struct.unpack('<4sIIIIIQQ', f.read(40))
    if magic != b'GDPC' or ver not in (3, 4):
        raise ValueError(f'{path}: not a Godot 4 v3 pack ({magic}, {ver})')
    rel = bool(flags & 2)
    f.seek(doff)
    n, = struct.unpack('<I', f.read(4))
    ents = {}
    for _ in range(n):
        ln, = struct.unpack('<I', f.read(4))
        p = f.read(ln).rstrip(b'\0').decode('utf-8')
        off, size = struct.unpack('<QQ', f.read(16))
        md5 = f.read(16)
        fl, = struct.unpack('<I', f.read(4))
        ents[p] = ((off + fbase) if rel else off, size, md5, fl)
    return f, ents, (major, minor, patch)


def get(f, ents, p):
    off, size = ents[p][:2]
    f.seek(off)
    return f.read(size)


def write_pack(path, files, version=(4, 6, 0)):
    """files: list of (res_path, bytes) or (res_path, (src_file_obj, offset, size)). Directory at end, relative file base."""
    header_size = 40 + 16 * 4  # same layout Godot uses: 40-byte header + 16 reserved u32
    with open(path, 'wb') as out:
        out.write(b'\0' * header_size)
        fbase = header_size
        index = []
        for p, data in files:
            pos = out.tell()
            h = hashlib.md5()
            if isinstance(data, (bytes, bytearray)):
                out.write(data)
                h.update(data)
                size = len(data)
            else:
                src, off, size = data
                src.seek(off)
                left = size
                while left:
                    chunk = src.read(min(left, 1 << 20))
                    out.write(chunk)
                    h.update(chunk)
                    left -= len(chunk)
            pad = (-out.tell()) % 32
            out.write(b'\0' * pad)
            index.append((p, pos - fbase, size, h.digest()))
        doff = out.tell()
        out.write(struct.pack('<I', len(index)))
        for p, off, size, md5 in index:
            b = p.encode('utf-8')
            b += b'\0' * ((-len(b)) % 4)
            out.write(struct.pack('<I', len(b)) + b + struct.pack('<QQ', off, size) + md5 + struct.pack('<I', 0))
        out.seek(0)
        out.write(struct.pack('<4sIIIIIQQ', b'GDPC', 3, version[0], version[1], version[2], 2, fbase, doff))
