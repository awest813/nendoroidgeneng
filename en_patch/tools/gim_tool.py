"""PSP GIM (MIG.00.1PSP) decoder/encoder and @ANA embedded GIM extractor/patcher."""
import struct
from pathlib import Path
from typing import List, Tuple, Optional
import numpy as np
from PIL import Image


def psp_unswizzle(data: bytes, row_bytes: int, height: int) -> bytes:
    """Unswizzle PSP 16-byte x 8-row tile layout."""
    out = bytearray(row_bytes * height)
    blocks_x = row_bytes // 16
    blocks_y = height // 8
    src = 0
    for by in range(blocks_y):
        for bx in range(blocks_x):
            for r in range(8):
                dst = (by * 8 + r) * row_bytes + bx * 16
                out[dst : dst + 16] = data[src : src + 16]
                src += 16
    return bytes(out)


def psp_swizzle(data: bytes, row_bytes: int, height: int) -> bytes:
    """Swizzle linear buffer into PSP 16-byte x 8-row tile layout."""
    out = bytearray(row_bytes * height)
    blocks_x = row_bytes // 16
    blocks_y = height // 8
    dst = 0
    for by in range(blocks_y):
        for bx in range(blocks_x):
            for r in range(8):
                src = (by * 8 + r) * row_bytes + bx * 16
                out[dst : dst + 16] = data[src : src + 16]
                dst += 16
    return bytes(out)


def _find_gim_chunks(buf: bytes):
    """Locate IMAGE (0x04) and PALETTE (0x05) chunks inside a GIM buffer."""
    if not buf.startswith(b"MIG.00.1PSP"):
        raise ValueError("Not a PSP GIM buffer")
    pos = 16
    img_chunk = None
    pal_chunk = None
    root_end = len(buf)
    while pos + 16 <= root_end:
        ctype, _u, next_off, child_off, data_off = struct.unpack_from("<HHIII", buf, pos)
        if ctype == 0x02:
            root_end = min(len(buf), pos + next_off)
            pos += child_off
        elif ctype == 0x03:
            pos += child_off
        else:
            if ctype == 0x04:
                img_chunk = (pos, pos + data_off, pos + next_off)
            elif ctype == 0x05:
                pal_chunk = (pos, pos + data_off, pos + next_off)
            if next_off == 0:
                break
            pos += next_off
    return img_chunk, pal_chunk, root_end


def _parse_pixel_block(buf: bytes, data_start: int):
    hdr_sz, _ref, fmt, order, w, h, bpp, pitch_align, h_align, _dim_cnt = struct.unpack_from(
        "<HHHHHHHHHH", buf, data_start
    )
    off_tbl_off = struct.unpack_from("<I", buf, data_start + 0x18)[0]
    rel_pix_off = struct.unpack_from("<I", buf, data_start + off_tbl_off)[0]
    pix_start = data_start + rel_pix_off
    return {
        "fmt": fmt,
        "order": order,
        "w": w,
        "h": h,
        "bpp": bpp,
        "pitch_align": pitch_align,
        "h_align": h_align,
        "pix_start": pix_start,
    }


def _decode_rgba_pixels(raw: bytes, fmt: int, count: int) -> np.ndarray:
    """Decode RGBA pixels to (count, 4) uint8 array."""
    if fmt == 3:  # RGBA8888
        return np.frombuffer(raw[: count * 4], dtype=np.uint8).reshape((count, 4)).copy()
    elif fmt == 2:  # RGBA4444
        u16 = np.frombuffer(raw[: count * 2], dtype=np.uint16)
        r = ((u16 & 0x000F) * 17).astype(np.uint8)
        g = (((u16 >> 4) & 0x000F) * 17).astype(np.uint8)
        b = (((u16 >> 8) & 0x000F) * 17).astype(np.uint8)
        a = (((u16 >> 12) & 0x000F) * 17).astype(np.uint8)
        return np.stack([r, g, b, a], axis=-1)
    elif fmt == 1:  # RGBA5551
        u16 = np.frombuffer(raw[: count * 2], dtype=np.uint16)
        r = (((u16 & 0x001F) * 255) // 31).astype(np.uint8)
        g = ((((u16 >> 5) & 0x001F) * 255) // 31).astype(np.uint8)
        b = ((((u16 >> 10) & 0x001F) * 255) // 31).astype(np.uint8)
        a = (((u16 >> 15) & 1) * 255).astype(np.uint8)
        return np.stack([r, g, b, a], axis=-1)
    elif fmt == 0:  # RGB565
        u16 = np.frombuffer(raw[: count * 2], dtype=np.uint16)
        r = (((u16 & 0x001F) * 255) // 31).astype(np.uint8)
        g = ((((u16 >> 5) & 0x003F) * 255) // 63).astype(np.uint8)
        b = ((((u16 >> 11) & 0x001F) * 255) // 31).astype(np.uint8)
        a = np.full(count, 255, dtype=np.uint8)
        return np.stack([r, g, b, a], axis=-1)
    raise ValueError(f"Unsupported GIM color fmt={fmt}")


def _encode_rgba_pixels(rgba: np.ndarray, fmt: int) -> bytes:
    """Encode (count, 4) uint8 RGBA array to GIM color format."""
    if fmt == 3:
        return rgba.astype(np.uint8).tobytes()
    elif fmt == 2:
        r = (rgba[:, 0].astype(np.uint16) >> 4)
        g = (rgba[:, 1].astype(np.uint16) >> 4) << 4
        b = (rgba[:, 2].astype(np.uint16) >> 4) << 8
        a = (rgba[:, 3].astype(np.uint16) >> 4) << 12
        return (r | g | b | a).astype(np.uint16).tobytes()
    elif fmt == 1:
        r = (rgba[:, 0].astype(np.uint16) >> 3)
        g = (rgba[:, 1].astype(np.uint16) >> 3) << 5
        b = (rgba[:, 2].astype(np.uint16) >> 3) << 10
        a = (rgba[:, 3].astype(np.uint16) >> 7) << 15
        return (r | g | b | a).astype(np.uint16).tobytes()
    elif fmt == 0:
        r = (rgba[:, 0].astype(np.uint16) >> 3)
        g = (rgba[:, 1].astype(np.uint16) >> 2) << 5
        b = (rgba[:, 2].astype(np.uint16) >> 3) << 11
        return (r | g | b).astype(np.uint16).tobytes()
    raise ValueError(f"Unsupported GIM color fmt={fmt}")


def decode_gim(buf: bytes) -> Image.Image:
    """Decode a PSP GIM buffer to a PIL RGBA Image."""
    img_chunk, pal_chunk, _ = _find_gim_chunks(buf)
    if img_chunk is None:
        raise ValueError("GIM has no IMAGE chunk")
    im = _parse_pixel_block(buf, img_chunk[1])
    w, h, fmt, order, bpp = im["w"], im["h"], im["fmt"], im["order"], im["bpp"]
    row_bytes = (w * bpp) // 8
    raw = buf[im["pix_start"] : im["pix_start"] + row_bytes * h]
    if order == 1:
        raw = psp_unswizzle(raw, row_bytes, h)

    if fmt in (0, 1, 2, 3):
        rgba = _decode_rgba_pixels(raw, fmt, w * h).reshape((h, w, 4))
        return Image.fromarray(rgba, mode="RGBA")

    assert pal_chunk is not None, f"Indexed GIM (fmt={fmt}) missing palette"
    pm = _parse_pixel_block(buf, pal_chunk[1])
    pal_cnt = pm["w"] * pm["h"]
    pal_raw = buf[pm["pix_start"] : pm["pix_start"] + (pal_cnt * pm["bpp"]) // 8]
    pal_rgba = _decode_rgba_pixels(pal_raw, pm["fmt"], pal_cnt)

    if fmt == 5:  # INDEX8
        idx = np.frombuffer(raw, dtype=np.uint8).reshape((h, w))
    elif fmt == 4:  # INDEX4 (low nibble first)
        b_arr = np.frombuffer(raw, dtype=np.uint8)
        lo = b_arr & 0x0F
        hi = (b_arr >> 4) & 0x0F
        idx = np.empty(w * h, dtype=np.uint8)
        idx[0::2] = lo
        idx[1::2] = hi
        idx = idx.reshape((h, w))
    else:
        raise ValueError(f"Unsupported GIM pixel fmt={fmt}")

    rgba = pal_rgba[idx]
    return Image.fromarray(rgba, mode="RGBA")


def encode_gim_like(orig_buf: bytes, img: Image.Image) -> bytes:
    """Re-encode a PIL Image into the exact format, dimensions, and chunk layout of orig_buf."""
    img_chunk, pal_chunk, _ = _find_gim_chunks(orig_buf)
    if img_chunk is None:
        raise ValueError("GIM has no IMAGE chunk")
    im = _parse_pixel_block(orig_buf, img_chunk[1])
    w, h, fmt, order, bpp = im["w"], im["h"], im["fmt"], im["order"], im["bpp"]
    rgba_img = img.convert("RGBA")
    if rgba_img.size != (w, h):
        raise ValueError(f"Image size {rgba_img.size} != GIM size {(w, h)}")

    out = bytearray(orig_buf)
    row_bytes = (w * bpp) // 8

    if fmt in (0, 1, 2, 3):
        arr = np.array(rgba_img, dtype=np.uint8).reshape((w * h, 4))
        lin = _encode_rgba_pixels(arr, fmt)
        pix = psp_swizzle(lin, row_bytes, h) if order == 1 else lin
        out[im["pix_start"] : im["pix_start"] + len(pix)] = pix
        return bytes(out)

    assert pal_chunk is not None
    pm = _parse_pixel_block(orig_buf, pal_chunk[1])
    pal_cnt = pm["w"] * pm["h"]
    # Quantize RGBA image with FastOctree (handles alpha cleanly!)
    q_img = rgba_img.quantize(colors=pal_cnt, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    # Build RGBA palette from quantized image
    pal_bytes = q_img.getpalette(rawmode="RGBA")
    pal_arr = np.zeros((pal_cnt, 4), dtype=np.uint8)
    n_entries = min(pal_cnt, len(pal_bytes) // 4)
    pal_arr[:n_entries] = np.frombuffer(bytes(pal_bytes[: n_entries * 4]), dtype=np.uint8).reshape((n_entries, 4))
    idx = np.array(q_img, dtype=np.uint8)

    if fmt == 5:
        lin = idx.tobytes()
    elif fmt == 4:
        flat = idx.reshape(-1)
        packed = (flat[0::2] & 0x0F) | ((flat[1::2] & 0x0F) << 4)
        lin = packed.astype(np.uint8).tobytes()
    else:
        raise ValueError(f"Unsupported GIM pixel fmt={fmt}")

    pix = psp_swizzle(lin, row_bytes, h) if order == 1 else lin
    pal_enc = _encode_rgba_pixels(pal_arr, pm["fmt"])

    out[im["pix_start"] : im["pix_start"] + len(pix)] = pix
    out[pm["pix_start"] : pm["pix_start"] + len(pal_enc)] = pal_enc
    return bytes(out)


def find_embedded_gims(ana_buf: bytes) -> List[Tuple[int, int]]:
    """Return list of (start_offset, byte_length) for all MIG.00.1PSP GIMs inside an @ANA file."""
    spans = []
    pos = 0
    while True:
        idx = ana_buf.find(b"MIG.00.1PSP", pos)
        if idx == -1:
            break
        # Root chunk 0x02 is at idx + 16; its next_off gives total GIM length after 16-byte header
        if idx + 32 <= len(ana_buf):
            ctype, _u, next_off, _c, _d = struct.unpack_from("<HHIII", ana_buf, idx + 16)
            if ctype == 0x02 and next_off > 0:
                gim_len = 16 + next_off
                spans.append((idx, gim_len))
                pos = idx + gim_len
                continue
        pos = idx + 11
    return spans
