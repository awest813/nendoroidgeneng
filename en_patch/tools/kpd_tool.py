"""DPLK (.kpd) archive parser, extractor, and repacker for Nendoroid Generation (ULJS-00441)."""
import os
import struct
from pathlib import Path
from typing import BinaryIO, Dict, List, Tuple, Optional

ALIGN = 0x800


def align_up(val: int, alignment: int = ALIGN) -> int:
    return (val + alignment - 1) & ~(alignment - 1)


def parse_kpd_entries(f: BinaryIO, base_off: int = 0) -> Tuple[dict, List[Tuple[str, int, int]]]:
    """Return (header_dict, list of (path, abs_offset, size))."""
    f.seek(base_off)
    hdr = f.read(0x40)
    magic, ver, total_size, align, toc_off, toc_size, data_off, data_size = struct.unpack_from(
        "<4sIQQQQQQ", hdr, 0
    )
    if magic != b"DPLK":
        raise ValueError(f"Invalid DPLK magic at 0x{base_off:x}: {magic!r}")
    info = {
        "version": ver,
        "total_size": total_size,
        "align": align,
        "toc_off": toc_off,
        "toc_size": toc_size,
        "data_off": data_off,
        "data_size": data_size,
    }
    f.seek(base_off + toc_off)
    toc = f.read(toc_size)
    files: List[Tuple[str, int, int]] = []

    def walk(block_rel: int, prefix: str) -> None:
        btype, hdr_sz, entry_tbl_sz, sub_off, sub_sz, blk_data_off, blk_data_sz = struct.unpack_from(
            "<IIQQQQQ", toc, block_rel
        )
        count, _hsz, _prime = struct.unpack_from("<HHH", toc, block_rel + 0x30)
        entry_base = block_rel + hdr_sz
        for i in range(count):
            eo = entry_base + i * 0x50
            u0, off, sz, _next_idx = struct.unpack_from("<QQQH", toc, eo)
            name = toc[eo + 0x1a : eo + 0x50].split(b"\x00", 1)[0].decode("cp932", errors="replace")
            full_path = f"{prefix}/{name}" if prefix else name
            if u0 == 0:
                walk(block_rel + sub_off + off, full_path)
            elif u0 == 1:
                files.append((full_path, base_off + data_off + blk_data_off + off, sz))
            else:
                raise ValueError(f"Unknown KPD entry type {u0} for {full_path}")

    walk(0, "")
    return info, files


def rebuild_kpd_to_bytes(src_bytes: bytes, replacements: Dict[str, bytes]) -> bytes:
    """Rebuild an in-memory DPLK archive with replaced file payloads, preserving hash tables."""
    magic, ver, total_size, align, toc_off, toc_size, data_off, data_size = struct.unpack_from(
        "<4sIQQQQQQ", src_bytes, 0
    )
    if magic != b"DPLK":
        raise ValueError(f"Invalid DPLK magic: {magic!r}")
    if align == 0:
        align = ALIGN

    out_hdr = bytearray(src_bytes[:toc_off])
    out_toc = bytearray(src_bytes[toc_off : toc_off + toc_size])
    data_chunks: List[bytes] = []
    cur_data_pos = 0

    def walk_rebuild(block_rel: int, prefix: str) -> Tuple[int, int]:
        nonlocal cur_data_pos
        btype, hdr_sz, entry_tbl_sz, sub_off, sub_sz, orig_blk_data_off, orig_blk_data_sz = (
            struct.unpack_from("<IIQQQQQ", out_toc, block_rel)
        )
        count, _hsz, _prime = struct.unpack_from("<HHH", out_toc, block_rel + 0x30)
        entry_base = block_rel + hdr_sz
        blk_start = cur_data_pos

        for i in range(count):
            eo = entry_base + i * 0x50
            u0, off, sz, next_idx = struct.unpack_from("<QQQH", out_toc, eo)
            name = out_toc[eo + 0x1a : eo + 0x50].split(b"\x00", 1)[0].decode("cp932", errors="replace")
            full_path = f"{prefix}/{name}" if prefix else name
            if u0 == 0:
                walk_rebuild(block_rel + sub_off + off, full_path)
            elif u0 == 1:
                if full_path in replacements:
                    payload = replacements[full_path]
                else:
                    src_pos = data_off + orig_blk_data_off + off
                    payload = src_bytes[src_pos : src_pos + sz]
                new_rel_off = cur_data_pos - blk_start
                new_sz = len(payload)
                struct.pack_into("<QQ", out_toc, eo + 8, new_rel_off, new_sz)
                data_chunks.append(payload)
                padded = align_up(new_sz, align)
                if padded > new_sz:
                    data_chunks.append(b"\x00" * (padded - new_sz))
                cur_data_pos += padded
            else:
                raise ValueError(f"Unknown KPD entry type {u0} for {full_path}")

        blk_len = cur_data_pos - blk_start
        struct.pack_into("<QQ", out_toc, block_rel + 0x20, blk_start, blk_len)
        return blk_start, blk_len

    walk_rebuild(0, "")

    new_data_size = cur_data_pos
    new_total_size = data_off + new_data_size
    struct.pack_into("<Q", out_hdr, 0x08, new_total_size)
    struct.pack_into("<Q", out_hdr, 0x30, new_data_size)

    return bytes(out_hdr) + bytes(out_toc) + b"".join(data_chunks)


def rebuild_kpd_streaming(
    src_f: BinaryIO,
    src_base_off: int,
    dst_path: Path,
    replacements: Dict[str, bytes],
) -> int:
    """Stream-rebuild a large DPLK archive (like 300MB DATAPACK.KPD) directly to disk."""
    src_f.seek(src_base_off)
    hdr_prefix = src_f.read(0x40)
    magic, ver, total_size, align, toc_off, toc_size, data_off, data_size = struct.unpack_from(
        "<4sIQQQQQQ", hdr_prefix, 0
    )
    if magic != b"DPLK":
        raise ValueError(f"Invalid DPLK magic: {magic!r}")
    if align == 0:
        align = ALIGN

    src_f.seek(src_base_off)
    out_hdr = bytearray(src_f.read(toc_off))
    src_f.seek(src_base_off + toc_off)
    out_toc = bytearray(src_f.read(toc_size))

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    with open(dst_path, "wb") as out_f:
        # Reserve space for header + TOC
        out_f.write(b"\x00" * (toc_off + toc_size))
        cur_data_pos = 0

        def walk_rebuild(block_rel: int, prefix: str) -> Tuple[int, int]:
            nonlocal cur_data_pos
            btype, hdr_sz, entry_tbl_sz, sub_off, sub_sz, orig_blk_data_off, orig_blk_data_sz = (
                struct.unpack_from("<IIQQQQQ", out_toc, block_rel)
            )
            count, _hsz, _prime = struct.unpack_from("<HHH", out_toc, block_rel + 0x30)
            entry_base = block_rel + hdr_sz
            blk_start = cur_data_pos

            for i in range(count):
                eo = entry_base + i * 0x50
                u0, off, sz, next_idx = struct.unpack_from("<QQQH", out_toc, eo)
                name = out_toc[eo + 0x1a : eo + 0x50].split(b"\x00", 1)[0].decode("cp932", errors="replace")
                full_path = f"{prefix}/{name}" if prefix else name
                if u0 == 0:
                    walk_rebuild(block_rel + sub_off + off, full_path)
                elif u0 == 1:
                    new_rel_off = cur_data_pos - blk_start
                    if full_path in replacements:
                        payload = replacements[full_path]
                        new_sz = len(payload)
                        out_f.write(payload)
                    else:
                        new_sz = sz
                        src_f.seek(src_base_off + data_off + orig_blk_data_off + off)
                        rem = sz
                        while rem > 0:
                            chunk = src_f.read(min(1024 * 1024, rem))
                            out_f.write(chunk)
                            rem -= len(chunk)
                    struct.pack_into("<QQ", out_toc, eo + 8, new_rel_off, new_sz)
                    padded = align_up(new_sz, align)
                    if padded > new_sz:
                        out_f.write(b"\x00" * (padded - new_sz))
                    cur_data_pos += padded
                else:
                    raise ValueError(f"Unknown KPD entry type {u0} for {full_path}")

            blk_len = cur_data_pos - blk_start
            struct.pack_into("<QQ", out_toc, block_rel + 0x20, blk_start, blk_len)
            return blk_start, blk_len

        walk_rebuild(0, "")

        new_data_size = cur_data_pos
        new_total_size = data_off + new_data_size
        struct.pack_into("<Q", out_hdr, 0x08, new_total_size)
        struct.pack_into("<Q", out_hdr, 0x30, new_data_size)

        out_f.seek(0)
        out_f.write(out_hdr)
        out_f.write(out_toc)
        return new_total_size
