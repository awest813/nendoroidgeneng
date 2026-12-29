"""MWMS (.mwm) UTF-16LE message table extractor and rebuilder for Nendoroid Generation."""
import struct
from typing import List, Dict, Tuple


def parse_mwm(data: bytes) -> Tuple[dict, List[dict]]:
    magic, ver, hdr_sz, count, entry_sz = struct.unpack_from("<4sIIII", data, 0)
    if magic != b"MWMS":
        raise ValueError(f"Invalid MWMS magic: {magic!r}")
    text_base = hdr_sz + count * entry_sz
    entries = []
    for i in range(count):
        eid, flags, blen, boff = struct.unpack_from("<IIII", data, hdr_sz + i * entry_sz)
        raw = data[text_base + boff : text_base + boff + blen]
        has_null = raw.endswith(b"\x00\x00")
        txt = raw[:-2].decode("utf-16-le") if has_null else raw.decode("utf-16-le")
        entries.append({
            "index": i,
            "id": eid,
            "flags": flags,
            "has_null": has_null,
            "text": txt,
        })
    hdr = {
        "ver": ver,
        "hdr_sz": hdr_sz,
        "count": count,
        "entry_sz": entry_sz,
        "raw_hdr": data[:hdr_sz],
    }
    return hdr, entries


def build_mwm(orig_data: bytes, translations: Dict[int, str]) -> bytes:
    """Rebuild an MWMS binary, replacing strings by entry index (or keeping original)."""
    hdr, entries = parse_mwm(orig_data)
    out_hdr = bytearray(hdr["raw_hdr"])
    out_table = bytearray()
    out_pool = bytearray()

    for ent in entries:
        idx = ent["index"]
        txt = translations.get(idx, ent["text"])
        encoded = txt.encode("utf-16-le")
        if ent["has_null"]:
            encoded += b"\x00\x00"
        blen = len(encoded)
        boff = 0 if blen == 0 else len(out_pool)
        out_table += struct.pack("<IIII", ent["id"], ent["flags"], blen, boff)
        out_pool += encoded

    return bytes(out_hdr) + bytes(out_table) + bytes(out_pool)
