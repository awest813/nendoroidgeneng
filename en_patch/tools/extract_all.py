"""Extract all MWM message tables and deduplicated Lua 5.1 (.lbn) strings into JSON batches."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
ISO_PATH = ROOT / "Nendoroid Generation (Japan).iso"
OUT_DIR = ROOT / "en_patch" / "text"
sys.path.insert(0, str(ROOT / "en_patch" / "tools"))

import iso_tool
import kpd_tool
import mwm_tool
import lbn_tool

TAG_RE = re.compile(r"\[[^\]]+\]")


def has_jp(s: str) -> bool:
    return any(
        ("\u3040" <= ch <= "\u30ff") or ("\u4e00" <= ch <= "\u9fff") or ("\uff01" <= ch <= "\uff60")
        for ch in s
    )


def classify_mwm(basename: str) -> str:
    b = basename.lower()
    if any(k in b for k in ["mainmenu", "missionmenu", "optionmenu", "shopmenu", "systemmessage", "talent", "bgm", "mapstage", "dlc", "staffroll"]):
        return "mwm_01_system_menus"
    if any(k in b for k in ["character", "npc", "enemy", "battlechara"]):
        return "mwm_02_characters_enemies"
    if "mission_00" in b:
        return "mwm_03_missions"
    if "skill" in b:
        return "mwm_04_skills"
    if any(k in b for k in ["item", "gun", "sword", "rod", "pole", "martialarts"]):
        return "mwm_05_items_weapons"
    if any(k in b for k in ["accessory", "body", "leg", "hair"]):
        return "mwm_06_equipment_parts"
    return "mwm_07_other"


def main() -> None:
    (OUT_DIR / "mwm").mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "lbn").mkdir(parents=True, exist_ok=True)

    idx = iso_tool.index_iso(ISO_PATH)
    kpd_lba = idx["/PSP_GAME/USRDIR/DATAPACK.KPD"][0]

    unique_mwm = {}  # basename -> {"sources": [...], "bytes": b}
    lbn_unique = {}  # jp_str -> {"files": [...], "tags": [...]}
    lbn_order = []

    with open(ISO_PATH, "rb") as f:
        _, top = kpd_tool.parse_kpd_entries(f, kpd_lba * 2048)
        for p, o, s in top:
            if p.lower().endswith(".mwm"):
                f.seek(o)
                b = f.read(s)
                base = p.rsplit("/", 1)[-1]
                if base not in unique_mwm:
                    unique_mwm[base] = {"sources": [p], "bytes": b}
                else:
                    unique_mwm[base]["sources"].append(p)
            elif p.lower().endswith(".lbn"):
                f.seek(o)
                b = f.read(s)
                for txt in lbn_tool.extract_lbn_strings(b):
                    if has_jp(txt):
                        if txt not in lbn_unique:
                            lbn_unique[txt] = {"files": [p], "tags": TAG_RE.findall(txt)}
                            lbn_order.append(txt)
                        elif len(lbn_unique[txt]["files"]) < 3:
                            lbn_unique[txt]["files"].append(p)
            elif p.lower().endswith(".kpd"):
                _, subs = kpd_tool.parse_kpd_entries(f, o)
                for sp, so, ss in subs:
                    full_ref = f"{p}::{sp}"
                    if sp.lower().endswith(".mwm"):
                        f.seek(so)
                        b = f.read(ss)
                        base = sp.rsplit("/", 1)[-1]
                        if base not in unique_mwm:
                            unique_mwm[base] = {"sources": [full_ref], "bytes": b}
                        else:
                            unique_mwm[base]["sources"].append(full_ref)
                    elif sp.lower().endswith(".lbn"):
                        f.seek(so)
                        b = f.read(ss)
                        for txt in lbn_tool.extract_lbn_strings(b):
                            if has_jp(txt):
                                if txt not in lbn_unique:
                                    lbn_unique[txt] = {"files": [full_ref], "tags": TAG_RE.findall(txt)}
                                    lbn_order.append(txt)
                                elif len(lbn_unique[txt]["files"]) < 3:
                                    lbn_unique[txt]["files"].append(full_ref)

    # Write MWM grouped JSONs
    mwm_groups = defaultdict(dict)
    total_mwm_entries = 0
    for base in sorted(unique_mwm):
        info = unique_mwm[base]
        _, entries = mwm_tool.parse_mwm(info["bytes"])
        grp = classify_mwm(base)
        file_entries = []
        for ent in entries:
            if ent["text"] != "":
                file_entries.append({
                    "index": ent["index"],
                    "id": ent["id"],
                    "jp": ent["text"],
                    "en": "",
                })
                total_mwm_entries += 1
        mwm_groups[grp][base] = {
            "sources": info["sources"],
            "entries": file_entries,
        }

    print("=== MWM Batches ===")
    for grp in sorted(mwm_groups):
        out_path = OUT_DIR / "mwm" / f"{grp}.json"
        cnt = sum(len(v["entries"]) for v in mwm_groups[grp].values())
        chars = sum(len(e["jp"]) for v in mwm_groups[grp].values() for e in v["entries"])
        out_path.write_text(json.dumps(mwm_groups[grp], ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {grp}.json: {len(mwm_groups[grp]):3d} files, {cnt:4d} strings, {chars:6,d} chars")

    # Write LBN batches (200 unique strings per batch)
    BATCH_SIZE = 200
    print("\n=== LBN Batches ===")
    for bidx in range(0, len(lbn_order), BATCH_SIZE):
        chunk = lbn_order[bidx : bidx + BATCH_SIZE]
        batch_num = bidx // BATCH_SIZE
        items = []
        for i, jp in enumerate(chunk):
            meta = lbn_unique[jp]
            items.append({
                "id": bidx + i,
                "jp": jp,
                "en": "",
                "files": meta["files"],
            })
        out_path = OUT_DIR / "lbn" / f"lbn_{batch_num:02d}.json"
        chars = sum(len(x["jp"]) for x in items)
        out_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  lbn_{batch_num:02d}.json: {len(items):3d} strings, {chars:6,d} chars")

    # Dump character names + NPC names + TALK names to help build glossary
    char_names = [e["jp"] for e in mwm_groups["mwm_02_characters_enemies"].get("msg_character_00.mwm", {}).get("entries", [])]
    npc_names = [e["jp"] for e in mwm_groups["mwm_02_characters_enemies"].get("msg_npc_00.mwm", {}).get("entries", [])]
    talk_set = sorted({
        m for jp in lbn_order for m in re.findall(r"\[TALK(?:_[LR])?\s+([^\]]+)\]", jp)
    })
    glossary_seed = {
        "characters": char_names,
        "npcs": npc_names,
        "talk_speakers": talk_set,
    }
    (OUT_DIR / "glossary_seed.json").write_text(json.dumps(glossary_seed, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nTotal extracted: {total_mwm_entries:,} MWM strings + {len(lbn_order):,} unique LBN strings = {total_mwm_entries + len(lbn_order):,} strings.")


if __name__ == "__main__":
    main()
