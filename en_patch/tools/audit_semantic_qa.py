"""Semantic consistency & punctuation QA auditor across all 8,113 translations."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
TEXT_DIR = ROOT / "en_patch" / "text"


def main() -> None:
    all_rows = []
    for jf in sorted((TEXT_DIR / "mwm").glob("*.json")):
        for base, info in json.loads(jf.read_text(encoding="utf-8")).items():
            for e in info["entries"]:
                all_rows.append((f"mwm:{base}[{e['index']}]", e["jp"], e["en"]))
    for jf in sorted((TEXT_DIR / "lbn").glob("*.json")):
        for item in json.loads(jf.read_text(encoding="utf-8")):
            all_rows.append((f"lbn:{jf.name}#{item['id']}", item["jp"], item["en"]))

    print("=== 1. Area Name Consistency ===")
    area_checks = [
        ("ねんどろ学園", ["Nendoro Academy", "Nendoroid Academy", "Nendoro School"]),
        ("ねんどろの森", ["Nendoro Forest", "Nendoroid Forest", "Nendoro Woods"]),
        ("ねんどろ洞窟", ["Nendoro Cave", "Nendoroid Cave", "Nendoro Cavern"]),
        ("ねんどろ神殿", ["Nendoro Temple", "Nendoroid Temple", "Nendoro Shrine"]),
        ("りあるの森", ["Real Forest", "Real Woods"]),
        ("ナゾの地下空洞", ["Mystery Cavern", "Mysterious Cavern", "Mysterious Underground Cavern", "Mystery Underground"]),
        ("ネガクライ城", ["Negacrai Castle"]),
        ("ネガクライ迷宮", ["Negacrai Labyrinth", "Negacrai Maze"]),
    ]
    for jp_term, variants in area_checks:
        cnts = Counter()
        for ref, jp, en in all_rows:
            if jp_term in jp:
                matched = [v for v in variants if v.lower() in en.lower()]
                cnts[matched[0] if matched else "OTHER:" + en[:45]] += 1
        print(f"  {jp_term:12s} -> {dict(cnts)}")

    print("\n=== 2. Key RPG Term Consistency ===")
    term_checks = [
        ("笑顔の力", ["Power of Smiles", "Smile Power"]),
        ("憎しみの力", ["Power of Hatred", "Hatred Power", "Power of Hate"]),
        ("集中攻撃", ["All-Out Attack", "Focus Attack", "Concentrated Attack", "All-Out"]),
        ("合体技", ["Union Skill", "Combo Skill", "Combination Skill"]),
        ("ごきげん", ["Mood", "Cheer", "Happiness"]),
        ("ゴキゲン", ["Mood", "Cheer", "Happiness"]),
    ]
    for jp_term, variants in term_checks:
        cnts = Counter()
        for ref, jp, en in all_rows:
            if jp_term in jp:
                matched = [v for v in variants if v.lower() in en.lower()]
                cnts[matched[0] if matched else "OTHER"] += 1
        print(f"  {jp_term:10s} -> {dict(cnts)}")

    print("\n=== 3. Missing Space After Punctuation ===")
    rx_punct = re.compile(r"[a-z][.!?,;:][A-Za-z]")
    p_hits = []
    for ref, jp, en in all_rows:
        clean = re.sub(r"\[[^\]]+\]", "", en)
        for m in rx_punct.finditer(clean):
            snip = clean[max(0, m.start() - 12) : m.end() + 18]
            if not any(ok in snip for ok in ("e.g.", "i.e.", "U.S.", "a.m.", "p.m.", "Lv.", "St.", "Mr.", "Ms.", "Dr.", "No.", "vs.", "etc.")):
                p_hits.append((ref, m.group(0), snip))
    print(f"  Count: {len(p_hits)}")
    for x in p_hits[:20]:
        print("   ", x)

    print("\n=== 4. msg_mapstage_00.mwm ===")
    for ref, jp, en in all_rows:
        if "msg_mapstage_00.mwm" in ref:
            print(f"  {ref}: {jp!r} -> {en!r}")


if __name__ == "__main__":
    main()
