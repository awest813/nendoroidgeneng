"""PARAM.SFO title patcher for PSP."""
import struct


def patch_sfo_title(sfo_bytes: bytes, new_title: str) -> bytes:
    buf = bytearray(sfo_bytes)
    magic, ver, key_off, data_off, count = struct.unpack_from("<4sIIII", buf, 0)
    if magic != b"\x00PSF":
        raise ValueError("Invalid PARAM.SFO")
    for i in range(count):
        entry_pos = 20 + i * 16
        k_rel, fmt, dlen, dmax, d_rel = struct.unpack_from("<HHIII", buf, entry_pos)
        k_end = buf.index(b"\x00", key_off + k_rel)
        key = buf[key_off + k_rel : k_end].decode("ascii")
        if key == "TITLE":
            enc = new_title.encode("utf-8") + b"\x00"
            if len(enc) > dmax:
                raise ValueError(f"Title too long ({len(enc)} > {dmax})")
            struct.pack_into("<I", buf, entry_pos + 4, len(enc))
            pos = data_off + d_rel
            buf[pos : pos + dmax] = enc + b"\x00" * (dmax - len(enc))
            return bytes(buf)
    raise KeyError("TITLE key not found in PARAM.SFO")
