"""FTLO (fontlayout_00.flo) glyph metric reader and tag-aware pixel word-wrapper."""
import re
import struct
from typing import Dict, Tuple

TAG_RE = re.compile(r"(\[[^\]]+\])")
CELL_WIDTH = 16  # Standard 16px glyph cell in fonttexture0_00.gim


def parse_flo(data: bytes) -> Dict[int, Tuple[int, int, int]]:
    """Return {utf16_codepoint: (glyph_idx, left_trim, right_trim)}."""
    magic, ver, hdr_sz, count, entry_sz, tex_cnt = struct.unpack_from("<4sIIIII", data, 0)
    if magic != b"FTLO":
        raise ValueError(f"Invalid FTLO magic: {magic!r}")
    glyphs: Dict[int, Tuple[int, int, int]] = {}
    for i in range(count):
        idx, _pad, cp, b1, b2 = struct.unpack_from("<IIHBB", data, hdr_sz + i * entry_sz)
        glyphs[cp] = (idx, b1, b2)
    return glyphs


def char_advance_px(ch: str, glyphs: Dict[int, Tuple[int, int, int]]) -> int:
    """Estimate rendered advance width in pixels for a single character."""
    cp = ord(ch)
    if ch == " ":
        return 6
    if ch == "\n":
        return 0
    if cp in glyphs:
        _idx, left_trim, right_trim = glyphs[cp]
        # ASCII/proportional glyphs deduct trim from 16px cell; floor at 5px
        return max(5, CELL_WIDTH - left_trim - right_trim)
    return 10 if cp < 0x80 else CELL_WIDTH


def measure_line_px(line: str, glyphs: Dict[int, Tuple[int, int, int]]) -> int:
    """Measure visible pixel width of a line, ignoring [TAG ...] control codes."""
    visible = TAG_RE.sub("", line)
    return sum(char_advance_px(ch, glyphs) for ch in visible)


def wrap_line_px(text: str, max_px: int, glyphs: Dict[int, Tuple[int, int, int]]) -> str:
    """Wrap a paragraph (preserving [TAG ...] control codes and existing [PAGE] breaks)."""
    # Preserve leading [TALK ...] tag on the first line
    leading = ""
    m = re.match(r"^(\[TALK(?:_[LR])?\s+[^\]]*\])", text)
    body = text
    if m:
        leading = m.group(1)
        body = text[m.end():]

    # Split on explicit [PAGE] markers so pages stay intact
    pages = body.split("[PAGE]")
    wrapped_pages = []
    for pi, page in enumerate(pages):
        # Flatten existing soft newlines into spaces for English re-flow
        flat = re.sub(r"\s*\n\s*", " ", page).strip()
        if not flat:
            wrapped_pages.append("")
            continue
        # Tokenize without ever splitting inside [TAG ...] control codes
        tokens = re.findall(r"(?:\[[^\]]+\]|[^\s\[])+", flat)
        lines = []
        cur = ""
        cur_px = 0
        space_px = char_advance_px(" ", glyphs)
        for tok in tokens:
            if not tok:
                continue
            tpx = measure_line_px(tok, glyphs)
            if not cur:
                cur = tok
                cur_px = tpx
            elif cur_px + space_px + tpx <= max_px:
                cur += " " + tok
                cur_px += space_px + tpx
            else:
                lines.append(cur)
                cur = tok
                cur_px = tpx
        if cur:
            lines.append(cur)
        wrapped_pages.append("\n".join(lines))

    return leading + "[PAGE]".join(wrapped_pages)
