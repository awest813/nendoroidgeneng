"""Generate bold localized English Title Screen Logo for pkdata/title.kpd::ti_logo01.ana GIM 1."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)")
AUDIT_DIR = ROOT / "en_patch" / "assets_audit"
OUT_DIR = ROOT / "en_patch" / "assets_en"
sys.path.insert(0, str(ROOT / "en_patch" / "tools"))
from gen_ui_assets import draw_gradient_text, get_font

FONT_ARIAL = r"C:\Windows\Fonts\arialbd.ttf"


def draw_star(draw: ImageDraw.ImageDraw, cx: int, cy: int, r_out: int, r_in: int, fill, outline, width: int = 3):
    import math
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    # Draw thick outline by polygon
    draw.polygon(pts, fill=fill, outline=outline)


def gen_title_logo() -> None:
    orig = Image.open(AUDIT_DIR / "ti_logo01_gim1.png").convert("RGBA")
    arr = np.array(orig)
    # Preserve:
    # - Bottom orange ribbon + stars + ©2012 NBGI: y=210..256
    # - Right-side yellow stars & orange checkerboard tile: x=346..512, y=0..210
    # Clear ONLY the Japanese title logo area: x=0..346, y=0..208
    arr[0:208, 0:346, :] = 0
    canvas = Image.fromarray(arr, "RGBA")

    # Render playful, chunky, slightly arched/dynamic English logo matching the yellow-gold + thick dark-brown outline style
    f_top = get_font(51, FONT_ARIAL)
    f_bot = get_font(46, FONT_ARIAL)

    # Top line: "NENDOROID"
    draw_gradient_text(
        canvas, (172, 68), "NENDOROID", f_top,
        top_rgb=(255, 245, 70), bot_rgb=(255, 190, 20),
        stroke_rgba=(42, 18, 8, 255), stroke_width=6, anchor="mm",
    )
    # Bottom line: "GENERATION"
    draw_gradient_text(
        canvas, (172, 152), "GENERATION", f_bot,
        top_rgb=(255, 225, 55), bot_rgb=(255, 150, 15),
        stroke_rgba=(42, 18, 8, 255), stroke_width=6, anchor="mm",
    )

    # Playful little burst lines top-left (game animates its own star above the logo!)
    d = ImageDraw.Draw(canvas)
    d.polygon([(8, 24), (24, 34), (18, 42), (4, 32)], fill=(255, 230, 50, 255), outline=(42, 18, 8, 255))
    d.polygon([(20, 12), (32, 26), (26, 30), (14, 18)], fill=(255, 230, 50, 255), outline=(42, 18, 8, 255))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_DIR / "ti_logo01_gim1.png")
    print("Generated English Title Screen Logo -> ti_logo01_gim1.png!")


if __name__ == "__main__":
    gen_title_logo()
