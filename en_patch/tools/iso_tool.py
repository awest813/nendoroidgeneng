"""ISO9660 reader and surgical file patcher for PSP UMD ISOs."""
import os
import shutil
import struct
from pathlib import Path
from typing import Dict, Tuple, Union

SECTOR_SIZE = 2048


def index_iso(iso_path: Path) -> Dict[str, Tuple[int, int, int]]:
    """Return {upper_path: (lba, size, dir_record_abs_offset)}."""
    entries: Dict[str, Tuple[int, int, int]] = {}
    with open(iso_path, "rb") as f:
        f.seek(16 * SECTOR_SIZE)
        pvd = f.read(SECTOR_SIZE)
        assert pvd[1:6] == b"CD001", "Not a valid ISO9660 image"
        root_rec = pvd[156 : 156 + 34]
        root_lba = struct.unpack_from("<I", root_rec, 2)[0]
        root_size = struct.unpack_from("<I", root_rec, 10)[0]

        def walk(lba: int, size: int, prefix: str) -> None:
            f.seek(lba * SECTOR_SIZE)
            data = f.read(size)
            pos = 0
            while pos < size:
                rec_len = data[pos]
                if rec_len == 0:
                    next_sec = ((pos // SECTOR_SIZE) + 1) * SECTOR_SIZE
                    if next_sec >= size:
                        break
                    pos = next_sec
                    continue
                rec = data[pos : pos + rec_len]
                rec_abs = lba * SECTOR_SIZE + pos
                elba = struct.unpack_from("<I", rec, 2)[0]
                esize = struct.unpack_from("<I", rec, 10)[0]
                flags = rec[25]
                nlen = rec[32]
                raw_name = rec[33 : 33 + nlen]
                pos += rec_len
                if raw_name in (b"\x00", b"\x01"):
                    continue
                name = raw_name.decode("ascii", errors="replace").split(";")[0]
                full = f"{prefix}/{name}" if prefix else f"/{name}"
                if flags & 0x02:
                    walk(elba, esize, full)
                else:
                    entries[full.upper()] = (elba, esize, rec_abs)

        walk(root_lba, root_size, "")
    return entries


def patch_iso(
    src_iso: Path,
    dst_iso: Path,
    replacements: Dict[str, Union[bytes, Path]],
) -> None:
    """Copy src_iso to dst_iso atomically and replace specified ISO paths (in-place or appended)."""
    if src_iso.resolve() == dst_iso.resolve():
        raise ValueError("Source and destination ISO paths must be different.")
    dst_iso.parent.mkdir(parents=True, exist_ok=True)
    tmp_iso = dst_iso.with_suffix(dst_iso.suffix + ".tmp")
    try:
        shutil.copy2(src_iso, tmp_iso)

        index = index_iso(tmp_iso)
        with open(tmp_iso, "r+b") as f:
            f.seek(0, 2)
            cur_iso_size = f.tell()
            assert cur_iso_size % SECTOR_SIZE == 0, "ISO size not sector-aligned"
            cur_sectors = cur_iso_size // SECTOR_SIZE

            for iso_path, content in replacements.items():
                key = iso_path.upper()
                if key not in index:
                    raise KeyError(f"Path not found in ISO: {iso_path}")
                orig_lba, orig_size, rec_abs = index[key]
                orig_sectors = (orig_size + SECTOR_SIZE - 1) // SECTOR_SIZE

                if isinstance(content, Path):
                    new_size = content.stat().st_size
                    read_from_path = content
                    raw_bytes = None
                else:
                    new_size = len(content)
                    read_from_path = None
                    raw_bytes = content

                new_sectors = (new_size + SECTOR_SIZE - 1) // SECTOR_SIZE

                if new_sectors <= orig_sectors:
                    target_lba = orig_lba
                else:
                    target_lba = cur_sectors
                    cur_sectors += new_sectors

                f.seek(target_lba * SECTOR_SIZE)
                if read_from_path is not None:
                    with open(read_from_path, "rb") as rf:
                        while True:
                            chunk = rf.read(4 * 1024 * 1024)
                            if not chunk:
                                break
                            f.write(chunk)
                else:
                    f.write(raw_bytes)

                rem = (new_sectors * SECTOR_SIZE) - new_size
                if rem > 0:
                    f.write(b"\x00" * rem)

                # Update both-endian LBA (offset +2) and Size (offset +10) in ISO9660 dir record
                f.seek(rec_abs + 2)
                f.write(struct.pack("<I", target_lba) + struct.pack(">I", target_lba))
                f.seek(rec_abs + 10)
                f.write(struct.pack("<I", new_size) + struct.pack(">I", new_size))

            # Update PVD volume space size (both-endian at sector 16 + 80)
            f.seek(16 * SECTOR_SIZE + 80)
            f.write(struct.pack("<I", cur_sectors) + struct.pack(">I", cur_sectors))
        os.replace(tmp_iso, dst_iso)
    except Exception:
        if tmp_iso.exists():
            tmp_iso.unlink()
        raise
