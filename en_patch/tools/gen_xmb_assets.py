"""Generate localized English PSP XMB ICON0.PNG (144x80) and PIC1.PNG (480x272)."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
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
    print("Generated localized ICON0.PNG and PIC1.PNG!")


if __name__ == "__main__":
    main()
