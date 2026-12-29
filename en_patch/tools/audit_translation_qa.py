"""Deep localization QA auditor for all 8,113 MWM and Lua translations."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
TEXT_DIR = ROOT / "en_patch" / "text"
GLOSSARY = json.loads((TEXT_DIR / "glossary.json").read_text(encoding="utf-8"))

TALK_RE = re.compile(r"\[TALK(?:_[LR])?\s+([^\]]*)\]")
DUP_WORD_RE = re.compile(r"\b([A-Za-z]+)\s+\1\b", re.IGNORECASE)
MISSING_SPACE_PUNCT_RE = re.compile(r"[a-z][.!?,;:][A-Za-z]")
# Space missing around [COL ...] tags when flanked by alphanumerics (e.g. "the[COL SYS_NAM]Sword")
TAG_NO_SPACE_LEFT = re.compile(r"[A-Za-z0-9]\[COL [^\]]+\][A-Za-z0-9]")
TAG_NO_SPACE_RIGHT = re.compile(r"[A-Za-z0-9]\[COL SYS_DEF\][A-Za-z0-9]")


def load_all():
    mwm_rows = []
    for jf in sorted((TEXT_DIR / "mwm").glob("*.json")):
        data = json.loads(jf.read_text(encoding="utf-8"))
        for base, info in data.items():
            for e in info["entries"]:
                mwm_rows.append((jf.name, base, e["index"], e["jp"], e["en"]))
    lbn_rows = []
    for jf in sorted((TEXT_DIR / "lbn").glob("*.json")):
        for item in json.loads(jf.read_text(encoding="utf-8")):
            lbn_rows.append((jf.name, item["id"], item["jp"], item["en"]))
    return mwm_rows, lbn_rows


def main():
    mwm_rows, lbn_rows = load_all()

    # 1. Speaker name mapping consistency (JP speaker -> set of EN speakers)
    speaker_map = defaultdict(Counter)
    for jf, iid, jp, en in lbn_rows:
        jt = TALK_RE.findall(jp)
        et = TALK_RE.findall(en)
        for jn, en_n in zip(jt, et):
            speaker_map[jn][en_n] += 1

    print("=== 1. TALK Speaker Name Consistency ===")
    inconsistent_speakers = {k: dict(v) for k, v in speaker_map.items() if len(v) > 1}
    print(f"Total unique JP speakers: {len(speaker_map)}, Inconsistent: {len(inconsistent_speakers)}")
    for k, v in sorted(inconsistent_speakers.items()):
        print(f"  {k!r:20s} -> {v}")

    # Check speaker names against glossary
    all_gloss = {}
    all_gloss.update(GLOSSARY["characters"])
    all_gloss.update(GLOSSARY["speakers_and_npcs"])
    gloss_mismatch = []
    for jp_spk, en_cnts in sorted(speaker_map.items()):
        if jp_spk in all_gloss:
            expected = all_gloss[jp_spk]
            for actual, c in en_cnts.items():
                if actual != expected:
                    gloss_mismatch.append((jp_spk, expected, actual, c))
    print(f"Speaker mismatches vs glossary.json: {len(gloss_mismatch)}")
    for m in gloss_mismatch:
        print(f"  JP={m[0]!r} expected={m[1]!r} actual={m[2]!r} (x{m[3]})")

    # 2. Common character/villain name spelling drift across ALL strings
    print("\n=== 2. Name Spelling Drift Check ===")
    drift_patterns = [
        ("Black Rock Shooter (missing ★)", r"Black Rock Shooter"),
        ("Milhi / Milhiore (single l)", r"\bMilhi(?:ore)?\b"),
        ("Negacry", r"\bNegacry\b"),
        ("Guma-ko / Gumacco", r"\bGuma-ko\b|\bGumacco\b"),
        ("Manne-king / Manne-kaiser", r"\bManne-(?:king|kaiser)\b"),
        ("Nendoroido", r"\bNendoroido\b"),
        ("Rizu / Ruise", r"\bRuise\b"),
        ("Toosaka", r"\bToosaka\b"),
        ("Makise Kurisu vs Kurisu Makise check", r"Makise Kurisu"),
        ("Suzumiya Haruhi vs Haruhi Suzumiya check", r"Suzumiya Haruhi"),
        ("Hakurei Reimu", r"Hakurei Reimu"),
        ("Kirisame Marisa", r"Kirisame Marisa"),
        ("Takamachi Nanoha", r"Takamachi Nanoha"),
        ("Kaname Madoka", r"Kaname Madoka"),
        ("Matou Sakura", r"Matou Sakura"),
        ("Asahina Mikuru", r"Asahina Mikuru"),
        ("Nagato Yuki", r"Nagato Yuki"),
        ("Shiina Mayuri", r"Shiina Mayuri"),
    ]
    all_en = [(f"mwm:{r[1]}[{r[2]}]", r[3], r[4]) for r in mwm_rows] + [(f"lbn:{r[0]}#{r[1]}", r[2], r[3]) for r in lbn_rows]
    for label, pat in drift_patterns:
        rx = re.compile(pat)
        hits = [ref for ref, _, en in all_en if rx.search(en)]
        if hits:
            print(f"  {label:42s}: {len(hits):4d} hits  e.g. {hits[:3]}")

    # 3. Mechanical text quality checks (double words, double spaces, missing space around tags, unmatched quotes)
    print("\n=== 3. Mechanical Text Quality Checks ===")
    dup_words = []
    double_spaces = []
    tag_glued = []
    unmatched_quotes = []
    ratio_outliers = []
    for ref, jp, en in all_en:
        if "  " in en and "1234567890" not in en:
            double_spaces.append((ref, en[:80]))
        m = DUP_WORD_RE.search(en)
        if m and m.group(1).lower() not in ("ha", "he", "ho", "na", "la", "oh", "no", "so", "yes", "go", "bye", "wah", "nya", "guma", "ora", "muda", "doki", "pika", "fuwa", "mofu", "kura", "puni", "koro", "pata", "chuu", "wan", "nyan", "peko", "bata", "yura", "gata", "zaku", "piko", "biku", "hihi", "fufu", "kuku", "keke", "hehe", "haha", "hoho", "uh", "um", "ah", "eh", "hm", "hmm", "hey", "wait", "stop", "run", "more", "very", "really", "that", "had"):
            dup_words.append((ref, m.group(0), en[:80]))
        if TAG_NO_SPACE_LEFT.search(en) or TAG_NO_SPACE_RIGHT.search(en):
            # exclude cases like [COL SYS_NAM]item[COL SYS_DEF]'s or [COL SYS_NAM]X[COL SYS_DEF]s
            cleaned = re.sub(r"\[COL SYS_DEF\](?:s|'s|ed|ing|er|ly)\b", "", en)
            if TAG_NO_SPACE_LEFT.search(cleaned) or TAG_NO_SPACE_RIGHT.search(cleaned):
                tag_glued.append((ref, en[:90]))
        if en.count('"') % 2 != 0:
            unmatched_quotes.append((ref, en[:90]))
        # Extreme length ratio check (ignoring short strings <= 6 chars)
        if len(jp) >= 12 and (len(en) < len(jp) * 0.4 or len(en) > len(jp) * 4.5):
            ratio_outliers.append((ref, len(jp), len(en), jp[:40], en[:50]))

    print(f"  Double spaces:           {len(double_spaces)}")
    for x in double_spaces[:8]: print("    ", x)
    print(f"  Repeated words:          {len(dup_words)}")
    for x in dup_words[:10]: print("    ", x)
    print(f"  Glued [COL] tags:        {len(tag_glued)}")
    for x in tag_glued[:15]: print("    ", x)
    print(f"  Unmatched double quotes: {len(unmatched_quotes)}")
    for x in unmatched_quotes[:10]: print("    ", x)
    print(f"  Length ratio outliers:   {len(ratio_outliers)}")
    for x in ratio_outliers[:10]: print("    ", x)

    # 4. MWM UI slot length audit (names of items, weapons, armor, skills, enemies, menus)
    print("\n=== 4. MWM Short UI Name Length Audit (top longest names) ===")
    name_files = [
        "msg_mainmenu_00.mwm", "msg_item_00.mwm", "msg_enemy_00.mwm",
        "msg_accessory_00.mwm", "msg_body_00.mwm", "msg_leg_00.mwm", "msg_hair_00.mwm",
        "msg_sword_00.mwm", "msg_gun_00.mwm", "msg_rod_00.mwm", "msg_pole_00.mwm", "msg_martialarts_00.mwm",
    ]
    for nf in name_files:
        rows = [r for r in mwm_rows if r[1] == nf]
        if not rows: continue
        longest = sorted(rows, key=lambda r: len(r[4]), reverse=True)[:3]
        print(f"  {nf:24s} max={len(longest[0][4]):2d}  top: {[(r[4], len(r[4])) for r in longest]}")


if __name__ == "__main__":
    main()
