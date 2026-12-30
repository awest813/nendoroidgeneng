"""Generate localized English PSP XMB ICON0.PNG (144x80) and PIC1.PNG (480x272)."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
AUDIT_DIR = ROOT / "en_patch" / "assets_audit"
OUT_DIR = ROOT / "en_patch" / "assets_en"


def main() -> None:
    logo_sheet = Image.open(OUT_DIR / "ti_logo01_gim1.png").convert("RGBA")
    # Crop our crisp English "NENDOROID GENERATION" logo (x=0..346, y=8..204)
    en_logo = logo_sheet.crop((0, 8, 346, 204))

    # 1. ICON0.PNG (144x80): clean yellow-white checkered background behind logo area (x=40..136, y=14..64)
    icon = Image.open(AUDIT_DIR / "ICON0.PNG").convert("RGBA")
    arr = np.array(icon)
    # Restore clean yellow/white checker tiles over logo area (x=42..134, y=14..64), keeping Gumako on left (x<42) & mascot top-right
    c1 = np.array([255, 255, 255, 255], dtype=np.uint8)
    c2 = np.array([255, 236, 155, 255], dtype=np.uint8)
    for y in range(18, 63):
        for x in range(42, 134):
            # Keep top-right mascot white body intact if y<32 and x>98
            if y < 32 and x > 100:
                continue
            arr[y, x] = c1 if ((x // 8) + (y // 8)) % 2 == 0 else c2
    icon_clean = Image.fromarray(arr, "RGBA")
    logo_sm = en_logo.resize((94, 52), Image.Resampling.LANCZOS)
    icon_clean.alpha_composite(logo_sm, (40, 14))
    icon_clean.save(OUT_DIR / "ICON0.PNG")

    # 2. PIC1.PNG (480x272): clean dark-warm backdrop under bottom-right logo (x=268..470, y=132..230)
    pic1 = Image.open(AUDIT_DIR / "PIC1.PNG").convert("RGBA")
    # Blend a subtle warm rounded glow over the Japanese logo area, then composite crisp English logo
    parr = np.array(pic1)
    # Sample clean tatami/floor colors just left of logo (x=240..265) to softly cover old JP logo
    for y in range(134, 224):
        src_col = parr[y, 255:256, :].copy()
        parr[y, 266:466, :] = src_col
    pic1_clean = Image.fromarray(parr, "RGBA")
    logo_md = en_logo.resize((196, 108), Image.Resampling.LANCZOS)
    pic1_clean.alpha_composite(logo_md, (268, 126))
    pic1_clean.save(OUT_DIR / "PIC1.PNG")

    # 3. PSP Save/Load ICON PNGs (144x80): replace JP hiragana logo while preserving orange frame, checker bg & bottom ribbons!
    save_specs = [
        ("SAVE_ICON.PNG", 74, (124, 66), (10, 7)),
        ("AUTOSAVE_ICON.PNG", 62, (112, 58), (16, 2)),
        ("DANCE_REPLAY_ICON.PNG", 62, (112, 58), (16, 2)),
        ("DANCE_SCREENSHOT_ICON.PNG", 62, (112, 58), (16, 2)),
    ]
    for fn, y_max, logo_sz, pos in save_specs:
        src_p = AUDIT_DIR / fn
        if not src_p.exists():
            continue
        im = Image.open(src_p).convert("RGBA")
        sarr = np.array(im)
        # Clean yellow/white 8x8 checker interior (x=8..136, y=3..y_max), preserving outer orange border & bottom label ribbon
        for y in range(3, y_max):
            for x in range(8, 136):
                sarr[y, x] = c1 if ((x // 8) + (y // 8)) % 2 == 0 else c2
        clean = Image.fromarray(sarr, "RGBA")
        clean.alpha_composite(en_logo.resize(logo_sz, Image.Resampling.LANCZOS), pos)
        clean.save(OUT_DIR / fn)

    print("Generated localized ICON0.PNG, PIC1.PNG, and all 4 Save/Load ICON PNGs!")


if __name__ == "__main__":
    main()
