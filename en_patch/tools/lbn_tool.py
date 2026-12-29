"""Lua 5.1 bytecode (.lbn) constant-pool string extractor and binary patcher."""
import struct
from typing import Dict, List, Tuple


def scan_lbn_string_spans(data: bytes) -> List[Tuple[int, int, bytes]]:
    """Return list of (start_offset, end_offset, raw_bytes_without_nul) for all LUA_TSTRING constants."""
    if len(data) < 12 or data[:5] != b"\x1bLuaQ":
        raise ValueError(f"Not Lua 5.1 bytecode: {data[:8]!r}")
    # Header: 12 bytes, verified (sz_int=4, sz_sizet=4, sz_inst=4, sz_num=8, integral=0)
    pos = 12
    spans: List[Tuple[int, int, bytes]] = []

    def read_u32() -> int:
        nonlocal pos
        v = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        return v

    def skip_str() -> None:
        nonlocal pos
        n = read_u32()
        pos += n

    def read_const_str() -> None:
        nonlocal pos
        start = pos
        n = read_u32()
        if n == 0:
            raw = b""
        else:
            raw = data[pos : pos + n - 1]
            pos += n
        end = pos
        spans.append((start, end, raw))

    def walk_func() -> None:
        nonlocal pos
        skip_str()  # source name
        read_u32()  # linedefined
        read_u32()  # lastlinedefined
        pos += 4    # nups, numparams, is_vararg, maxstacksize
        code_n = read_u32()
        pos += code_n * 4
        const_n = read_u32()
        for _ in range(const_n):
            t = data[pos]
            pos += 1
            if t == 0:
                pass
            elif t == 1:
                pos += 1
            elif t == 3:
                pos += 8
            elif t == 4:
                read_const_str()
            else:
                raise ValueError(f"Unknown Lua 5.1 constant type {t} at 0x{pos - 1:x}")
        proto_n = read_u32()
        for _ in range(proto_n):
            walk_func()
        # Debug info
        lineinfo_n = read_u32()
        pos += lineinfo_n * 4
        locvars_n = read_u32()
        for _ in range(locvars_n):
            skip_str()
            read_u32()
            read_u32()
        upvals_n = read_u32()
        for _ in range(upvals_n):
            skip_str()

    walk_func()
    if pos != len(data):
        raise ValueError(f"Lua 5.1 parse ended at {pos}, expected {len(data)}")
    return spans


def extract_lbn_strings(data: bytes) -> List[str]:
    """Extract all UTF-8 string constants from a Lua 5.1 .lbn file."""
    out = []
    for _s, _e, raw in scan_lbn_string_spans(data):
        out.append(raw.decode("utf-8", errors="surrogateescape"))
    return out


def patch_lbn(data: bytes, replacements: Dict[str, str]) -> bytes:
    """Replace matching UTF-8 string constants in Lua 5.1 bytecode without altering opcodes."""
    spans = scan_lbn_string_spans(data)
    chunks: List[bytes] = []
    cursor = 0
    changed = False

    for start, end, raw in spans:
        try:
            orig_txt = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if orig_txt in replacements:
            new_txt = replacements[orig_txt]
            if new_txt != orig_txt:
                chunks.append(data[cursor:start])
                new_bytes = new_txt.encode("utf-8")
                if len(new_bytes) == 0:
                    chunks.append(struct.pack("<I", 1) + b"\x00")
                else:
                    chunks.append(struct.pack("<I", len(new_bytes) + 1) + new_bytes + b"\x00")
                cursor = end
                changed = True

    if not changed:
        return data
    chunks.append(data[cursor:])
    return b"".join(chunks)
