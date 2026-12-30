"""Extract base UI/tutorial/XMB PNGs from the user's Japanese ISO for English asset generation."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import iso_tool
import kpd_tool
import gim_tool


def extract_base_assets(iso_path: Path, audit_dir: Path) -> None:
    tut_dir = audit_dir / "tutorials"
    r2_dir = audit_dir / "round2"
    ndch_dir = audit_dir / "ndch"
    tut_dir.mkdir(parents=True, exist_ok=True)
    r2_dir.mkdir(parents=True, exist_ok=True)
    ndch_dir.mkdir(parents=True, exist_ok=True)

    idx = iso_tool.index_iso(iso_path)
    kpd_lba = idx["/PSP_GAME/USRDIR/DATAPACK.KPD"][0]

    with open(iso_path, "rb") as f:
        # 1. XMB ICON0.PNG, PIC1.PNG & PSP Save/Load ICON PNGs
        for p in (
            "/PSP_GAME/ICON0.PNG",
            "/PSP_GAME/PIC1.PNG",
            "/PSP_GAME/USRDIR/DATA/SAVE/SAVE_ICON.PNG",
            "/PSP_GAME/USRDIR/DATA/SAVE/AUTOSAVE_ICON.PNG",
            "/PSP_GAME/USRDIR/DATA/SAVE/DANCE_REPLAY_ICON.PNG",
            "/PSP_GAME/USRDIR/DATA/SAVE/DANCE_SCREENSHOT_ICON.PNG",
        ):
            lba, sz, _ = idx[p]
            f.seek(lba * 2048)
            (audit_dir / p.split("/")[-1]).write_bytes(f.read(sz))

        _, top = kpd_tool.parse_kpd_entries(f, kpd_lba * 2048)
        top_map = {p: (o, s) for p, o, s in top}

        # 2. All 15 Battle Tutorial GIMs
        for p, o, s in top:
            if p.startswith("battle/tex/tutorial/") and p.endswith(".gim"):
                f.seek(o)
                gim_tool.decode_gim(f.read(s)).save(tut_dir / (p.split("/")[-1] + ".png"))

        # 3. Required @ANA embedded GIMs
        ana_specs = [
            ("pkdata/title.kpd", "ti_logo00.ana", [0], audit_dir),
            ("pkdata/title.kpd", "ti_logo01.ana", [0, 1], audit_dir),
            ("pkdata/menu.kpd", "ana/menu.ana", [0], audit_dir),
            ("pkdata/mapcommon.kpd", "ana/fd_menu.ana", [0], audit_dir),
            ("pkdata/mapcommon.kpd", "ana/mi_clear.ana", [0], audit_dir),
            (None, "battle/ana/bt_moji.ana", [0], audit_dir),
            (None, "battle/ana/result.ana", [0, 2], audit_dir),
            (None, "battle/ana/bt_main.ana", [0, 5], audit_dir),
            (None, "battle/ana/bt_st_text.ana", [9, 11], audit_dir),
            (None, "battle/ana/bt_game_over.ana", [0], audit_dir),
            (None, "im/im_command.ana", [1], r2_dir),
            (None, "mapdata/ana/anita_0000.ana", [0, 1], audit_dir),
            (None, "install/mis.ana", [1], ndch_dir),
            ("pkdata/ndch.kpd", "2d/mg.ana", [1], ndch_dir),
            ("pkdata/ndch.kpd", "2d/amh.ana", [0, 1, 2, 3], ndch_dir),
            ("pkdata/ndch.kpd", "2d/hja.ana", [0, 1], ndch_dir),
            ("pkdata/ndch.kpd", "2d/htag.ana", [4], ndch_dir),
            ("pkdata/ndch.kpd", "2d/nendotti.ana", [3], ndch_dir),
        ]
        for kname, aname, gidxs, out_sub in ana_specs:
            if kname:
                ko, _ = top_map[kname]
                _, subs = kpd_tool.parse_kpd_entries(f, ko)
                ao, asz = dict((sp, (so, ss)) for sp, so, ss in subs)[aname]
            else:
                ao, asz = top_map[aname]
            f.seek(ao)
            ab = f.read(asz)
            spans = gim_tool.find_embedded_gims(ab)
            base = aname.split("/")[-1].replace(".ana", "")
            for gi in gidxs:
                st, ln = spans[gi]
                gim_tool.decode_gim(ab[st : st + ln]).save(out_sub / f"{base}_gim{gi}.png")


if __name__ == "__main__":
    iso = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Nendoroid Generation (Japan).iso"
    extract_base_assets(iso, ROOT / "en_patch" / "assets_audit")
    print("Extracted all base UI/tutorial/XMB PNGs from ISO.")
