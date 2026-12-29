"""Verify structural integrity and translation coverage of the patched ISO."""
import sys
from pathlib import Path

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
PATCHED_ISO = ROOT / "Nendoroid Generation (Japan) [EN].iso"
sys.path.insert(0, str(ROOT / "en_patch" / "tools"))

import iso_tool
import kpd_tool
import mwm_tool
import lbn_tool


def has_jp(s: str) -> bool:
    return any(("\u3040" <= ch <= "\u30ff") or ("\u4e00" <= ch <= "\u9fff") for ch in s)


def main() -> None:
    idx = iso_tool.index_iso(PATCHED_ISO)
    kpd_lba, kpd_sz, _ = idx["/PSP_GAME/USRDIR/DATAPACK.KPD"]
    sfo_lba, sfo_sz, _ = idx["/PSP_GAME/PARAM.SFO"]
    print(f"ISO OK: {len(idx)} files, DATAPACK.KPD @ LBA {kpd_lba} ({kpd_sz:,} bytes)")

    kpd_ok = mwm_ok = lbn_ok = 0
    mwm_jp_left = 0
    lbn_jp_left = 0
    sample_mwm = []
    sample_lbn = []

    with open(PATCHED_ISO, "rb") as f:
        f.seek(sfo_lba * 2048)
        sfo = f.read(sfo_sz)
        assert b"Nendoroid Generation\x00" in sfo, "PARAM.SFO title not patched!"
        print("PARAM.SFO OK: English title verified")

        _, top = kpd_tool.parse_kpd_entries(f, kpd_lba * 2048)
        kpd_ok += 1
        for p, o, s in top:
            targets = []
            if p.lower().endswith((".mwm", ".lbn")):
                targets.append((p, o, s))
            elif p.lower().endswith(".kpd"):
                _, subs = kpd_tool.parse_kpd_entries(f, o)
                kpd_ok += 1
                for sp, so, ss in subs:
                    if sp.lower().endswith((".mwm", ".lbn")):
                        targets.append((f"{p}::{sp}", so, ss))
            for tp, to, ts in targets:
                f.seek(to)
                b = f.read(ts)
                if tp.lower().endswith(".mwm"):
                    _, ents = mwm_tool.parse_mwm(b)
                    mwm_ok += 1
                    for e in ents:
                        if has_jp(e["text"]):
                            mwm_jp_left += 1
                        elif len(sample_mwm) < 5 and e["text"].strip():
                            sample_mwm.append((tp, e["text"][:60]))
                elif tp.lower().endswith(".lbn"):
                    strs = lbn_tool.extract_lbn_strings(b)
                    lbn_ok += 1
                    for st in strs:
                        if has_jp(st):
                            lbn_jp_left += 1
                        elif len(sample_lbn) < 5 and "[TALK" in st:
                            sample_lbn.append((tp, st[:75]))

    print(f"KPD archives verified: {kpd_ok} (1 outer + {kpd_ok - 1} nested)")
    print(f"MWM files verified:    {mwm_ok} (remaining JP entries: {mwm_jp_left})")
    print(f"LBN files verified:    {lbn_ok} (remaining JP strings: {lbn_jp_left})")
    print("\nSample patched MWM strings:")
    for tp, txt in sample_mwm:
        print(f"  [{tp}] {txt!r}")
    print("\nSample patched LBN strings:")
    for tp, txt in sample_lbn:
        print(f"  [{tp}] {txt!r}")

    assert kpd_ok == 452, f"Expected 452 KPDs, got {kpd_ok}"
    assert mwm_ok == 144, f"Expected 144 MWMs, got {mwm_ok}"
    assert lbn_ok == 1681, f"Expected 1681 LBNs, got {lbn_ok}"
    assert mwm_jp_left == 0 and lbn_jp_left == 0, "Untranslated Japanese strings remain!"
    print("\nALL ISO VERIFICATION CHECKS PASSED 100%!")


if __name__ == "__main__":
    main()
