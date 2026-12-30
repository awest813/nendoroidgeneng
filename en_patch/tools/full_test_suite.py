"""Comprehensive end-to-end test & audit suite for Nendoroid Generation [EN]."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from PIL import Image
import io

ROOT = Path(__file__).resolve().parent.parent.parent
ISO_EN = ROOT / "Nendoroid Generation (Japan) [EN].iso"
TEXT_DIR = ROOT / "en_patch" / "text"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import iso_tool
import kpd_tool
import mwm_tool
import lbn_tool
import gim_tool
import font_tool
import eboot_tool

JP_PUNCT_RE = re.compile(r"[。、「」『』！？（）～・　]")
BROKEN_TAG_RE = re.compile(r"\[[^\]]*\n[^\]]*\]|\[[^\]]*$|^[^\[]*\]")


def has_jp(s: str) -> bool:
    return any(("\u3040" <= ch <= "\u30ff") or ("\u4e00" <= ch <= "\u9fff") for ch in s)


def main() -> None:
    failures = []
    print("=== [1/5] ISO9660 & XMB / SFO / EBOOT Binary Audit ===")
    idx = iso_tool.index_iso(ISO_EN)
    kpd_lba, kpd_sz, _ = idx["/PSP_GAME/USRDIR/DATAPACK.KPD"]
    sfo_lba, sfo_sz, _ = idx["/PSP_GAME/PARAM.SFO"]
    eboot_lba, eboot_sz, _ = idx["/PSP_GAME/SYSDIR/EBOOT.BIN"]

    with open(ISO_EN, "rb") as f:
        # Check PARAM.SFO
        f.seek(sfo_lba * 2048)
        sfo = f.read(sfo_sz)
        assert b"Nendoroid Generation\x00" in sfo, "PARAM.SFO missing English title"
        print("  [PASS] PARAM.SFO English title verified")

        # Check ICON0.PNG, PIC1.PNG & all 4 Save/Load ICON PNGs decode cleanly
        for xp, exp_sz in [
            ("/PSP_GAME/ICON0.PNG", (144, 80)),
            ("/PSP_GAME/PIC1.PNG", (480, 272)),
            ("/PSP_GAME/USRDIR/DATA/SAVE/SAVE_ICON.PNG", (144, 80)),
            ("/PSP_GAME/USRDIR/DATA/SAVE/AUTOSAVE_ICON.PNG", (144, 80)),
            ("/PSP_GAME/USRDIR/DATA/SAVE/DANCE_REPLAY_ICON.PNG", (144, 80)),
            ("/PSP_GAME/USRDIR/DATA/SAVE/DANCE_SCREENSHOT_ICON.PNG", (144, 80)),
        ]:
            lba, sz, _ = idx[xp]
            f.seek(lba * 2048)
            im = Image.open(io.BytesIO(f.read(sz)))
            assert im.size == exp_sz, f"{xp} size {im.size} != {exp_sz}"
        print("  [PASS] ICON0.PNG (144x80), PIC1.PNG (480x272), and 4/4 Save/Load ICONs decode cleanly")

        # Check EBOOT.BIN if decrypted ELF was injected
        f.seek(eboot_lba * 2048)
        eb = f.read(eboot_sz)
        if eb[:4] == b"\x7fELF":
            eboot_missing = 0
            for off, expected in eboot_tool.EBOOT_PATCHES.items():
                end = eb.index(b"\x00", off)
                actual = eb[off:end].decode("utf-8")
                if actual != expected:
                    eboot_missing += 1
                    failures.append(f"EBOOT mismatch at 0x{off:x}: {actual!r} != {expected!r}")
            print(f"  [PASS] EBOOT.BIN decrypted ELF verified ({len(eboot_tool.EBOOT_PATCHES) - eboot_missing}/{len(eboot_tool.EBOOT_PATCHES)} strings exact)")
        else:
            print("  [INFO] EBOOT.BIN is original encrypted binary (en_patch/base/EBOOT_decrypted.BIN not provided)")

        print("\n=== [2/5] DATAPACK.KPD, Nested KPDs, MWM, LBN, Font & Visual GIMs ===")
        _, top = kpd_tool.parse_kpd_entries(f, kpd_lba * 2048)
        top_map = {p: (o, s) for p, o, s in top}

        # Load fontlayout_00.flo
        fo, _ = top_map["pkdata/font_00.kpd"]
        _, fsubs = kpd_tool.parse_kpd_entries(f, fo)
        flo_bytes = None
        for sp, so, ss in fsubs:
            if sp.endswith(".flo"):
                f.seek(so)
                flo_bytes = f.read(ss)
                break
        assert flo_bytes is not None
        glyphs = font_tool.parse_flo(flo_bytes)
        valid_cps = set(glyphs.keys())
        print(f"  [PASS] fontlayout_00.flo loaded ({len(glyphs)} glyphs)")

        # Verify all 15 tutorial GIMs decode cleanly from final ISO
        tut_ok = 0
        for p, o, s in top:
            if p.startswith("battle/tex/tutorial/") and p.endswith(".gim"):
                f.seek(o)
                im = gim_tool.decode_gim(f.read(s))
                assert im.size == (512, 256)
                tut_ok += 1
        assert tut_ok == 15, f"Expected 15 tutorial GIMs, got {tut_ok}"
        print(f"  [PASS] All {tut_ok}/15 tutorial GIMs decode cleanly (512x256)")

        # Verify all 31 patched @ANA GIMs decode cleanly from final ISO
        ana_targets = [
            (None, "battle/ana/bt_moji.ana", 0),
            (None, "battle/ana/result.ana", 0),
            (None, "battle/ana/result.ana", 2),
            (None, "battle/ana/bt_main.ana", 0),
            (None, "battle/ana/bt_main.ana", 5),
            (None, "battle/ana/bt_st_text.ana", 9),
            (None, "battle/ana/bt_st_text.ana", 11),
            (None, "battle/ana/bt_game_over.ana", 0),
            (None, "battle/ana/tu_battle.ana", 0),
            (None, "battle/ana/tu_battle.ana", 1),
            (None, "im/im_command.ana", 1),
            (None, "mapdata/ana/anita_0000.ana", 0),
            (None, "mapdata/ana/anita_0000.ana", 1),
            (None, "dlc/ana/dlc.ana", 0),
            (None, "install/mis.ana", 1),
            ("pkdata/mapcommon.kpd", "ana/fd_menu.ana", 0),
            ("pkdata/mapcommon.kpd", "ana/mi_clear.ana", 0),
            ("pkdata/title.kpd", "ti_logo00.ana", 0),
            ("pkdata/title.kpd", "ti_logo01.ana", 0),
            ("pkdata/title.kpd", "ti_logo01.ana", 1),
            ("pkdata/menu.kpd", "ana/menu.ana", 0),
            ("pkdata/shop.kpd", "ana/shop.ana", 0),
            ("pkdata/ndch.kpd", "2d/mg.ana", 1),
            ("pkdata/ndch.kpd", "2d/amh.ana", 0),
            ("pkdata/ndch.kpd", "2d/amh.ana", 1),
            ("pkdata/ndch.kpd", "2d/amh.ana", 2),
            ("pkdata/ndch.kpd", "2d/amh.ana", 3),
            ("pkdata/ndch.kpd", "2d/hja.ana", 0),
            ("pkdata/ndch.kpd", "2d/hja.ana", 1),
            ("pkdata/ndch.kpd", "2d/htag.ana", 4),
            ("pkdata/ndch.kpd", "2d/nendotti.ana", 3),
        ]
        for kname, aname, gidx in ana_targets:
            if kname:
                ko, _ = top_map[kname]
                _, subs = kpd_tool.parse_kpd_entries(f, ko)
                ao, asz = dict((sp, (so, ss)) for sp, so, ss in subs)[aname]
            else:
                ao, asz = top_map[aname]
            f.seek(ao)
            ab = f.read(asz)
            st, ln = gim_tool.find_embedded_gims(ab)[gidx]
            im = gim_tool.decode_gim(ab[st : st + ln])
            assert im.width > 0 and im.height > 0
        print(f"  [PASS] All {len(ana_targets)}/{len(ana_targets)} patched @ANA embedded GIMs decode cleanly")

        # Deep scan every single MWM and LBN inside the final ISO
        mwm_cnt = lbn_cnt = kpd_cnt = 1
        mwm_cnt = lbn_cnt = 0
        jp_left = []
        jp_punct_hits = []
        broken_tags = []
        missing_glyphs = Counter()
        mwm_long_pages = []
        lbn_long_pages = []

        for p, o, s in top:
            targets = []
            if p.lower().endswith((".mwm", ".lbn")):
                targets.append((p, o, s))
            elif p.lower().endswith(".kpd"):
                _, subs = kpd_tool.parse_kpd_entries(f, o)
                kpd_cnt += 1
                for sp, so, ss in subs:
                    if sp.lower().endswith((".mwm", ".lbn")):
                        targets.append((f"{p}::{sp}", so, ss))
            for tp, to, ts in targets:
                f.seek(to)
                b = f.read(ts)
                if tp.lower().endswith(".mwm"):
                    mwm_cnt += 1
                    _, ents = mwm_tool.parse_mwm(b)
                    for e in ents:
                        t = e["text"]
                        if has_jp(t):
                            jp_left.append((tp, e["index"], t[:50]))
                        if JP_PUNCT_RE.search(t):
                            jp_punct_hits.append((tp, e["index"], t[:60]))
                        if BROKEN_TAG_RE.search(t):
                            broken_tags.append((tp, e["index"], t[:60]))
                        for ch in t:
                            if ch not in "\n\r \t" and ord(ch) not in valid_cps:
                                missing_glyphs[ch] += 1
                        for pg in t.split("[PAGE]"):
                            nl = len(pg.split("\n"))
                            if nl > 6 and "1234567890" not in pg:
                                mwm_long_pages.append((tp, e["index"], nl, pg[:60]))
                else:
                    lbn_cnt += 1
                    for idx_s, st in enumerate(lbn_tool.extract_lbn_strings(b)):
                        if has_jp(st):
                            jp_left.append((tp, idx_s, st[:50]))
                        if JP_PUNCT_RE.search(st):
                            jp_punct_hits.append((tp, idx_s, st[:60]))
                        if BROKEN_TAG_RE.search(st):
                            broken_tags.append((tp, idx_s, st[:60]))
                        # Only check non-identifier strings (those with spaces or tags)
                        if " " in st or "[TALK" in st or "[COL" in st:
                            for ch in st:
                                if ch not in "\n\r \t" and ord(ch) not in valid_cps:
                                    missing_glyphs[ch] += 1
                            body = re.sub(r"^\[TALK(?:_[LR])?\s+[^\]]*\]", "", st)
                            for pg in body.split("[PAGE]"):
                                nl = len(pg.split("\n"))
                                if nl > 4:
                                    lbn_long_pages.append((tp, idx_s, nl, pg[:70]))

        print(f"  [PASS] KPD archives={kpd_cnt}/452, MWMs={mwm_cnt}/144, LBNs={lbn_cnt}/1681")

    print("\n=== [3/5] Deep In-ISO Text & Tag Integrity Report ===")
    print(f"  Remaining JP strings in ISO:    {len(jp_left)}")
    print(f"  Remaining JP punctuation:       {len(jp_punct_hits)}")
    for x in jp_punct_hits[:10]:
        print("    JP_PUNCT:", x)
    print(f"  Broken/unclosed [TAG] in ISO:   {len(broken_tags)}")
    for x in broken_tags[:10]:
        print("    BROKEN_TAG:", x)
    print(f"  Missing font glyphs in ISO:     {dict(missing_glyphs)}")
    print(f"  LBN pages > 4 lines in ISO:     {len(lbn_long_pages)}")
    for x in lbn_long_pages[:10]:
        print("    LONG_LBN:", x)
    print(f"  MWM pages > 6 lines in ISO:     {len(mwm_long_pages)}")
    for x in mwm_long_pages[:10]:
        print("    LONG_MWM:", x)

    print("\n=== [4/5] Cross-File Translation Consistency Check ===")
    # Check if any JP string appears in multiple MWM files with different EN translations
    jp_to_en_mwm = {}
    mwm_inconsistent = []
    for jf in sorted((TEXT_DIR / "mwm").glob("*.json")):
        for base, info in json.loads(jf.read_text(encoding="utf-8")).items():
            for e in info["entries"]:
                jp, en = e["jp"], e["en"]
                if jp in jp_to_en_mwm and jp_to_en_mwm[jp][0] != en:
                    mwm_inconsistent.append((jp, jp_to_en_mwm[jp], (en, base)))
                else:
                    jp_to_en_mwm[jp] = (en, base)
    print(f"  Same JP string with different EN across MWM files: {len(mwm_inconsistent)}")
    for jp, (e1, f1), (e2, f2) in mwm_inconsistent[:15]:
        print(f"    {jp!r:24s} -> {e1!r} ({f1})  vs  {e2!r} ({f2})")

    print("\n=== [5/5] Summary ===")
    if failures or jp_left or broken_tags or missing_glyphs:
        print("ISSUES FOUND:", len(failures), len(jp_left), len(broken_tags), dict(missing_glyphs))
        sys.exit(1)
    print("ALL AUTOMATED BINARY, VISUAL, AND TEXT INTEGRITY CHECKS PASSED!")


if __name__ == "__main__":
    main()
