"""Validate translated JSON files for completeness, control tag parity, and character safety."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
TEXT_DIR = ROOT / "en_patch" / "text"

# Tags whose exact text must be preserved (everything except TALK speaker names)
STRICT_TAG_RE = re.compile(r"\[(?!TALK(?:_[LR])?\s)[^\]]+\]")
TALK_TAG_RE = re.compile(r"\[(TALK(?:_[LR])?)\s[^\]]*\]")


def has_jp(s: str) -> bool:
    return any(("\u3040" <= ch <= "\u30ff") or ("\u4e00" <= ch <= "\u9fff") for ch in s)


def validate_pair(jp: str, en: str, ref: str) -> list[str]:
    errs = []
    if not en or not en.strip():
        if jp.strip():
            errs.append(f"{ref}: EMPTY translation for {jp[:40]!r}")
        return errs
    # Check strict tags ([COL ...], [STR ...], [NUM ...], [PAGE], [CODE ...])
    jp_tags = Counter(STRICT_TAG_RE.findall(jp))
    en_tags = Counter(STRICT_TAG_RE.findall(en))
    if jp_tags != en_tags:
        errs.append(f"{ref}: TAG MISMATCH jp={dict(jp_tags)} en={dict(en_tags)}")
    # Check TALK tag kind parity ([TALK ...], [TALK_L ...], [TALK_R ...])
    jp_talk = TALK_TAG_RE.findall(jp)
    en_talk = TALK_TAG_RE.findall(en)
    if jp_talk != en_talk:
        errs.append(f"{ref}: TALK TAG MISMATCH jp={jp_talk} en={en_talk}")
    # Check leftover Japanese characters (allow ★ and ♪ and ° etc.)
    if has_jp(en):
        errs.append(f"{ref}: LEFTOVER JP in {en[:60]!r}")
    return errs


def validate_file(path: Path) -> tuple[int, int, list[str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    total = 0
    translated = 0
    errs = []
    if isinstance(data, dict):
        # MWM grouped file
        for fname, info in data.items():
            for ent in info["entries"]:
                total += 1
                en = ent.get("en", "")
                if en:
                    translated += 1
                errs.extend(validate_pair(ent["jp"], en, f"{path.name}:{fname}[{ent['index']}]"))
    elif isinstance(data, list):
        # LBN batch file
        for item in data:
            total += 1
            en = item.get("en", "")
            if en:
                translated += 1
            errs.extend(validate_pair(item["jp"], en, f"{path.name}:id={item['id']}"))
    return total, translated, errs


def main() -> None:
    targets = [Path(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else (
        sorted((TEXT_DIR / "mwm").glob("*.json")) + sorted((TEXT_DIR / "lbn").glob("*.json"))
    )
    grand_total = grand_done = 0
    all_errs = []
    for p in targets:
        t, d, e = validate_file(p)
        grand_total += t
        grand_done += d
        all_errs.extend(e)
        status = "OK" if not e else f"{len(e)} ERR"
        print(f"  {p.name:34s}  {d:4d}/{t:4d}  [{status}]")
    print(f"\nTOTAL: {grand_done}/{grand_total} translated, {len(all_errs)} errors.")
    for err in all_errs[:30]:
        print("  !", err)
    sys.exit(1 if all_errs else 0)


if __name__ == "__main__":
    main()
