"""End-to-end English patch builder for Nendoroid Generation (PSP / ULJS-00441)."""
import json
import re
import struct
import sys
import time
from pathlib import Path
from typing import Dict, Set

ROOT = Path(__file__).resolve().parent.parent
SRC_ISO = ROOT / "Nendoroid Generation (Japan).iso"
DST_ISO = ROOT / "Nendoroid Generation (Japan) [EN].iso"
PATCH_DIR = ROOT / "en_patch"
TEXT_DIR = PATCH_DIR / "text"
BUILD_DIR = PATCH_DIR / "build"

sys.path.insert(0, str(PATCH_DIR / "tools"))
import iso_tool
import kpd_tool
import mwm_tool
import lbn_tool
import font_tool
import sfo_tool
import gim_tool
import eboot_tool
from PIL import Image

ASSETS_EN_DIR = PATCH_DIR / "assets_en"
TUT_EN_DIR = ASSETS_EN_DIR / "tutorials"
DECRYPTED_EBOOT = PATCH_DIR / "base" / "EBOOT_decrypted.BIN"

# Embedded @ANA GIM replacements: (kpd_path_or_None, ana_path, gim_index, png_filename)
ANA_GIM_PATCHES = [
    (None, "battle/ana/bt_moji.ana", 0, "bt_moji_gim0.png"),
    (None, "battle/ana/result.ana", 0, "result_gim0.png"),
    (None, "battle/ana/result.ana", 2, "result_gim2.png"),
    (None, "battle/ana/bt_main.ana", 0, "bt_main_gim0.png"),
    (None, "battle/ana/bt_main.ana", 5, "bt_main_gim5.png"),
    (None, "battle/ana/bt_st_text.ana", 9, "bt_st_text_gim9.png"),
    (None, "battle/ana/bt_st_text.ana", 11, "bt_st_text_gim11.png"),
    (None, "battle/ana/bt_game_over.ana", 0, "bt_game_over_gim0.png"),
    (None, "battle/ana/tu_battle.ana", 0, "tutorials/tu_battle00.gim.png"),
    (None, "battle/ana/tu_battle.ana", 1, "result_gim2.png"),
    (None, "im/im_command.ana", 1, "im_command_gim1.png"),
    (None, "mapdata/ana/anita_0000.ana", 0, "anita_0000_gim0.png"),
    (None, "mapdata/ana/anita_0000.ana", 1, "anita_0000_gim1.png"),
    (None, "dlc/ana/dlc.ana", 0, "menu_gim0.png"),
    (None, "install/mis.ana", 1, "install_mis_gim1.png"),
    ("pkdata/mapcommon.kpd", "ana/fd_menu.ana", 0, "fd_menu_gim0.png"),
    ("pkdata/mapcommon.kpd", "ana/mi_clear.ana", 0, "mi_clear_gim0.png"),
    ("pkdata/title.kpd", "ti_logo00.ana", 0, "ti_logo00_gim0.png"),
    ("pkdata/title.kpd", "ti_logo01.ana", 0, "ti_logo01_gim0.png"),
    ("pkdata/title.kpd", "ti_logo01.ana", 1, "ti_logo01_gim1.png"),
    ("pkdata/menu.kpd", "ana/menu.ana", 0, "menu_gim0.png"),
    ("pkdata/shop.kpd", "ana/shop.ana", 0, "menu_gim0.png"),
    ("pkdata/ndch.kpd", "2d/mg.ana", 1, "ndch_mg_gim1.png"),
    ("pkdata/ndch.kpd", "2d/amh.ana", 0, "ndch_amh_gim0.png"),
    ("pkdata/ndch.kpd", "2d/amh.ana", 1, "ndch_amh_gim1.png"),
    ("pkdata/ndch.kpd", "2d/amh.ana", 2, "ndch_amh_gim2.png"),
    ("pkdata/ndch.kpd", "2d/amh.ana", 3, "ndch_amh_gim3.png"),
    ("pkdata/ndch.kpd", "2d/hja.ana", 0, "ndch_hja_gim0.png"),
    ("pkdata/ndch.kpd", "2d/hja.ana", 1, "ndch_hja_gim1.png"),
    ("pkdata/ndch.kpd", "2d/htag.ana", 4, "ndch_htag_gim4.png"),
    ("pkdata/ndch.kpd", "2d/nendotti.ana", 3, "ndch_nendotti_gim3.png"),
]


def patch_ana_gim(ana_bytes: bytes, gim_idx: int, png_path: Path) -> bytes:
    spans = gim_tool.find_embedded_gims(ana_bytes)
    st, ln = spans[gim_idx]
    orig_gim = ana_bytes[st : st + ln]
    new_gim = gim_tool.encode_gim_like(orig_gim, Image.open(png_path))
    assert len(new_gim) == len(orig_gim), f"GIM size mismatch on {png_path.name}"
    out = bytearray(ana_bytes)
    out[st : st + ln] = new_gim
    return bytes(out)


def patch_bt_game_over_uvs(ana_bytes: bytes) -> bytes:
    """Update all 154 (22 frames x 7 slots) @ANT UV & pivot records in bt_game_over.ana for 'GAME OVER'."""
    out = bytearray(ana_bytes)
    # 7 slots along the symmetrical +30..-30 deg arc: GA, M, E, [space], O, V, ER
    # Fine-tuned pivot_x offsets balance letter spacing across the rainbow arc!
    slot_uvs = [
        (0.0, 0.0, 52.0, 42.0, 22.0, 21.0),      # slot 0: GA (nudge slightly left)
        (52.0, 0.0, 96.0, 42.0, 19.0, 21.0),     # slot 1: M
        (0.0, 42.0, 44.0, 84.0, 28.0, 21.0),     # slot 2: E (nudge slightly left toward M)
        (100.0, 124.0, 102.0, 126.0, 1.0, 1.0),  # slot 3: transparent space
        (44.0, 42.0, 88.0, 84.0, 16.0, 21.0),    # slot 4: O (nudge slightly right toward V)
        (0.0, 84.0, 44.0, 126.0, 25.0, 21.0),    # slot 5: V
        (44.0, 84.0, 96.0, 126.0, 30.0, 21.0),   # slot 6: ER (nudge slightly right)
    ]
    base = 0x4EA0
    assert out[0x4E80:0x4E84] == b"@ANT", "Unexpected @ANT offset in bt_game_over.ana"
    for i in range(154):
        u0, v0, u1, v1, px, py = slot_uvs[i % 7]
        off = base + i * 0x60
        struct.pack_into("<4f", out, off + 0x10, u0, v0, u1, v1)
        struct.pack_into("<2f", out, off + 0x30, px, py)
    return bytes(out)

UNICODE_FALLBACKS = {
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2014": "--",
    "\u2013": "-",
    "\u2026": "...",
    "\u2212": "-",
    "\u3000": " ",
    "\u00a0": " ",
    "\u00e9": "e",
    "\u00e8": "e",
    "\u00ea": "e",
    "\u00e0": "a",
    "\u00e1": "a",
    "\u00e2": "a",
    "\u00fc": "u",
    "\u00f6": "o",
    "\u00e4": "a",
    "\u00ef": "i",
    "\u00d7": "x",
    "\u266a": "~",
    "\u2665": "<3",
    "\u2606": "*",
    "\u2605": "*",  # will keep ★ if in font
}


def sanitize_for_font(text: str, valid_cps: Set[int]) -> str:
    out = []
    for ch in text:
        cp = ord(ch)
        if ch in ("\n", "\r", " ", "\t") or cp in valid_cps:
            out.append(ch)
        elif ch in UNICODE_FALLBACKS:
            out.append(UNICODE_FALLBACKS[ch])
        else:
            # fallback to ASCII approximation or ?
            out.append("?" if cp >= 0x80 else ch)
    return "".join(out)


def maybe_wrap(text: str, max_px: int, glyphs: dict, is_dialogue: bool = False) -> str:
    """Only wrap if any visible line exceeds max_px."""
    # Check each line (excluding leading [TALK ...])
    body = re.sub(r"^\[TALK(?:_[LR])?\s+[^\]]*\]", "", text)
    needs_wrap = False
    for page in body.split("[PAGE]"):
        for line in page.split("\n"):
            if font_tool.measure_line_px(line, glyphs) > max_px:
                needs_wrap = True
                break
        if needs_wrap:
            break
    if not needs_wrap:
        return text
    if is_dialogue or "\n" in text or "[PAGE]" in text or len(body) > 35:
        wrapped = font_tool.wrap_line_px(text, max_px, glyphs)
        # Assert tag parity after wrap
        assert len(re.findall(r"\[[^\]]+\]", text)) == len(re.findall(r"\[[^\]]+\]", wrapped)), (
            f"Wrap broke tag in: {text[:80]!r}"
        )
        return wrapped
    return text


def ensure_visual_assets(src_iso: Path) -> None:
    """Auto-extract base PNGs from src_iso and generate all 28 localized English visual assets if missing."""
    required = [
        TUT_EN_DIR / "tu_union02.gim.png",
        ASSETS_EN_DIR / "ti_logo01_gim1.png",
        ASSETS_EN_DIR / "ndch_htag_gim4.png",
        ASSETS_EN_DIR / "install_mis_gim1.png",
        ASSETS_EN_DIR / "bt_st_text_gim11.png",
        ASSETS_EN_DIR / "bt_game_over_gim0.png",
        ASSETS_EN_DIR / "ndch_amh_gim2.png",
        ASSETS_EN_DIR / "anita_0000_gim1.png",
        ASSETS_EN_DIR / "ndch_nendotti_gim3.png",
        ASSETS_EN_DIR / "SAVE_ICON.PNG",
        ASSETS_EN_DIR / "ICON0.PNG",
        ASSETS_EN_DIR / "PIC1.PNG",
    ]
    if all(p.exists() for p in required):
        return
    print("[0/5] Bootstrapping localized English visual assets from source ISO...")
    import extract_ui_base
    import gen_ui_assets
    import gen_ui_assets_r2
    import gen_ui_assets_r3
    import gen_title_logo
    import gen_xmb_assets

    extract_ui_base.extract_base_assets(src_iso, PATCH_DIR / "assets_audit")
    gen_ui_assets.generate_tutorials()
    gen_ui_assets.generate_ui_sprites()
    gen_ui_assets_r2.gen_title_menu()
    gen_ui_assets_r2.gen_boot_notice()
    gen_ui_assets_r2.gen_im_map_labels()
    gen_ui_assets_r2.gen_menu_sprites()
    gen_ui_assets_r3.generate_r3_assets()
    gen_title_logo.gen_title_logo()
    gen_xmb_assets.main()


def main() -> None:
    t0 = time.time()
    src_iso = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC_ISO
    dst_iso = Path(sys.argv[2]) if len(sys.argv) > 2 else DST_ISO
    if not src_iso.exists():
        raise FileNotFoundError(f"Source ISO not found: {src_iso}")
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    ensure_visual_assets(src_iso)

    idx = iso_tool.index_iso(src_iso)
    kpd_lba, _, _ = idx["/PSP_GAME/USRDIR/DATAPACK.KPD"]
    sfo_lba, sfo_sz, _ = idx["/PSP_GAME/PARAM.SFO"]

    # 1. Load font metrics from pkdata/font_00.kpd
    with open(src_iso, "rb") as f:
        _, top_files = kpd_tool.parse_kpd_entries(f, kpd_lba * 2048)
        top_map = {p: (o, s) for p, o, s in top_files}
        fo, _ = top_map["pkdata/font_00.kpd"]
        _, fsubs = kpd_tool.parse_kpd_entries(f, fo)
        flo_bytes = None
        for sp, so, ss in fsubs:
            if sp.endswith(".flo"):
                f.seek(so)
                flo_bytes = f.read(ss)
                break
    assert flo_bytes is not None, "fontlayout_00.flo not found"
    glyphs = font_tool.parse_flo(flo_bytes)
    valid_cps = set(glyphs.keys())
    print(f"[1/5] Loaded fontlayout_00.flo ({len(glyphs)} glyphs)")

    # 2. Load MWM translations
    mwm_trans: Dict[str, Dict[int, str]] = {}
    mwm_count = 0
    for jf in sorted((TEXT_DIR / "mwm").glob("*.json")):
        data = json.loads(jf.read_text(encoding="utf-8"))
        for basename, info in data.items():
            is_desc = ("_exp_" in basename) or ("mission" in basename) or ("systemmessage" in basename)
            tmap = {}
            for ent in info["entries"]:
                en = ent.get("en", "")
                if en:
                    en = sanitize_for_font(en, valid_cps)
                    # Only auto-wrap MWM descriptions if the original Japanese was multi-line
                    # (single-line scrolling marquee tickers strip '\n' without adding a space!).
                    # Exception: msg_mission_00.mwm 'Details' boxes are multi-line (~195 px wide).
                    if basename == "msg_mission_00.mwm":
                        if "\n" in ent.get("jp", ""):
                            en = maybe_wrap(en, 330, glyphs, is_dialogue=True)
                        elif font_tool.measure_line_px(en, glyphs) > 195 and len(en) > 20:
                            en = maybe_wrap(en, 195, glyphs, is_dialogue=True)
                    elif is_desc and ("\n" in ent.get("jp", "")):
                        en = maybe_wrap(en, 330, glyphs, is_dialogue=False)
                    tmap[ent["index"]] = en
                    mwm_count += 1
            mwm_trans[basename] = tmap
    print(f"[2/5] Loaded {mwm_count:,} MWM translations across {len(mwm_trans)} unique .mwm files")

    # 3. Load LBN translations
    lbn_trans: Dict[str, str] = {}
    for jf in sorted((TEXT_DIR / "lbn").glob("*.json")):
        items = json.loads(jf.read_text(encoding="utf-8"))
        for item in items:
            en = item.get("en", "")
            if en:
                en = sanitize_for_font(en, valid_cps)
                en = maybe_wrap(en, 330, glyphs, is_dialogue=True)
                lbn_trans[item["jp"]] = en
    print(f"[3/5] Loaded {len(lbn_trans):,} unique Lua (.lbn) translations")

    # 4. Patch all top-level and nested files & rebuild DATAPACK.KPD
    top_replacements: Dict[str, bytes] = {}
    patched_mwm_files = 0
    patched_lbn_files = 0
    patched_gfx_files = 0
    rebuilt_nested_kpds = 0

    top_ana_map: Dict[str, list] = {}
    nested_ana_map: Dict[str, list] = {}
    for kpd, ana, gidx, png in ANA_GIM_PATCHES:
        if kpd is None:
            top_ana_map.setdefault(ana, []).append((gidx, ASSETS_EN_DIR / png))
        else:
            nested_ana_map.setdefault(kpd, []).append((ana, gidx, ASSETS_EN_DIR / png))

    with open(src_iso, "rb") as f:
        for p, o, s in top_files:
            pl = p.lower()
            if pl.endswith(".mwm"):
                base = p.rsplit("/", 1)[-1]
                if base in mwm_trans and mwm_trans[base]:
                    f.seek(o)
                    orig = f.read(s)
                    new_b = mwm_tool.build_mwm(orig, mwm_trans[base])
                    if new_b != orig:
                        top_replacements[p] = new_b
                        patched_mwm_files += 1
            elif pl.endswith(".lbn"):
                f.seek(o)
                orig = f.read(s)
                new_b = lbn_tool.patch_lbn(orig, lbn_trans)
                if new_b != orig:
                    top_replacements[p] = new_b
                    patched_lbn_files += 1
            elif pl.startswith("battle/tex/tutorial/") and pl.endswith(".gim"):
                png_path = TUT_EN_DIR / (p.rsplit("/", 1)[-1] + ".png")
                if png_path.exists():
                    f.seek(o)
                    orig = f.read(s)
                    top_replacements[p] = gim_tool.encode_gim_like(orig, Image.open(png_path))
                    patched_gfx_files += 1
            elif p in top_ana_map:
                f.seek(o)
                cur = f.read(s)
                for gidx, png_path in top_ana_map[p]:
                    if png_path.exists():
                        cur = patch_ana_gim(cur, gidx, png_path)
                        patched_gfx_files += 1
                if p == "battle/ana/bt_game_over.ana":
                    cur = patch_bt_game_over_uvs(cur)
                top_replacements[p] = cur
            elif pl.endswith(".kpd"):
                _, subs = kpd_tool.parse_kpd_entries(f, o)
                sub_reps: Dict[str, bytes] = {}
                ana_list = nested_ana_map.get(p, [])
                ana_by_path: Dict[str, list] = {}
                for a, g, pp in ana_list:
                    ana_by_path.setdefault(a, []).append((g, pp))
                for sp, so, ss in subs:
                    spl = sp.lower()
                    if spl.endswith(".mwm"):
                        base = sp.rsplit("/", 1)[-1]
                        if base in mwm_trans and mwm_trans[base]:
                            f.seek(so)
                            orig = f.read(ss)
                            new_b = mwm_tool.build_mwm(orig, mwm_trans[base])
                            if new_b != orig:
                                sub_reps[sp] = new_b
                                patched_mwm_files += 1
                    elif spl.endswith(".lbn"):
                        f.seek(so)
                        orig = f.read(ss)
                        new_b = lbn_tool.patch_lbn(orig, lbn_trans)
                        if new_b != orig:
                            sub_reps[sp] = new_b
                            patched_lbn_files += 1
                    elif sp in ana_by_path:
                        f.seek(so)
                        cur_ana = f.read(ss)
                        modified_ana = False
                        for gidx, png_path in ana_by_path[sp]:
                            if png_path.exists():
                                cur_ana = patch_ana_gim(cur_ana, gidx, png_path)
                                patched_gfx_files += 1
                                modified_ana = True
                        if modified_ana:
                            sub_reps[sp] = cur_ana
                if sub_reps:
                    f.seek(o)
                    orig_kpd = f.read(s)
                    top_replacements[p] = kpd_tool.rebuild_kpd_to_bytes(orig_kpd, sub_reps)
                    rebuilt_nested_kpds += 1

        print(
            f"[4/5] Patched {patched_mwm_files} .mwm files, {patched_lbn_files} .lbn files, "
            f"{patched_gfx_files} visual GIM/ANA assets, and rebuilt {rebuilt_nested_kpds} nested .kpd archives"
        )
        out_kpd = BUILD_DIR / "DATAPACK.KPD"
        new_kpd_sz = kpd_tool.rebuild_kpd_streaming(f, kpd_lba * 2048, out_kpd, top_replacements)
        print(f"      Rebuilt DATAPACK.KPD: {new_kpd_sz:,} bytes")

        f.seek(sfo_lba * 2048)
        patched_sfo = sfo_tool.patch_sfo_title(f.read(sfo_sz), "Nendoroid Generation")

    # 5. Patch ISO (including decrypted patched EBOOT.BIN and XMB PNGs if present)
    iso_reps = {
        "/PSP_GAME/USRDIR/DATAPACK.KPD": out_kpd,
        "/PSP_GAME/PARAM.SFO": patched_sfo,
    }
    for xmb_name in ("ICON0.PNG", "PIC1.PNG"):
        xp = ASSETS_EN_DIR / xmb_name
        if xp.exists():
            iso_reps[f"/PSP_GAME/{xmb_name}"] = xp
    for save_icon in ("SAVE_ICON.PNG", "AUTOSAVE_ICON.PNG", "DANCE_REPLAY_ICON.PNG", "DANCE_SCREENSHOT_ICON.PNG"):
        sp = ASSETS_EN_DIR / save_icon
        if sp.exists():
            iso_reps[f"/PSP_GAME/USRDIR/DATA/SAVE/{save_icon}"] = sp
    if DECRYPTED_EBOOT.exists():
        patched_eboot = eboot_tool.patch_eboot(DECRYPTED_EBOOT.read_bytes())
        iso_reps["/PSP_GAME/SYSDIR/EBOOT.BIN"] = patched_eboot
        print(f"      Patched decrypted EBOOT.BIN ({len(eboot_tool.EBOOT_PATCHES)} hardcoded strings)")

    print(f"[5/5] Writing patched ISO -> {dst_iso.name} ...")
    iso_tool.patch_iso(src_iso, dst_iso, iso_reps)
    print(f"Done in {time.time() - t0:.1f}s! Output: {dst_iso} ({dst_iso.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
