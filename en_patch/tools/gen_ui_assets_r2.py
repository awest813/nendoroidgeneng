"""Round 2 localized English UI visual assets (Title Menu, Boot Notice, Map Labels, Menu/Shop Sprites)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
AUDIT_DIR = ROOT / "en_patch" / "assets_audit"
R2_AUDIT = AUDIT_DIR / "round2"
OUT_DIR = ROOT / "en_patch" / "assets_en"

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_ARIAL = r"C:\Windows\Fonts\arialbd.ttf"

import sys
sys.path.insert(0, str(ROOT / "en_patch" / "tools"))
from gen_ui_assets import draw_outlined_text, draw_gradient_text, get_font

W = (255, 255, 255, 255)


def gen_title_menu() -> None:
    """pkdata/title.kpd::ti_logo01.ana GIM 0 (256x256): Title screen menu items."""
    orig = Image.open(AUDIT_DIR / "ti_logo01_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Preserve top PRESS START / BUTTON + arrows (y=0..92). Clear y=92..224 where the 5 JP menu items live.
    arr[92:224, :, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(canvas)
    f = get_font(17, FONT_ARIAL)
    # Exact vertical centers matching the 5 original rows:
    # Row 1 (y~108): ダウンロードコンテンツ
    # Row 2 (y~132): データインストール
    # Row 3 (y~156): オプション
    # Row 4 (y~180): つづきから
    # Row 5 (y~204): はじめから
    rows = [
        (108, "Download Content"),
        (132, "Data Install (JP)"),
        (156, "Options"),
        (180, "Continue"),
        (204, "New Game"),
    ]
    for cy, label in rows:
        draw_outlined_text(d, (8, cy), label, f, fill=W, stroke_fill=(45, 30, 25, 255), stroke_width=3, anchor="lm")
    canvas.save(OUT_DIR / "ti_logo01_gim0.png")


def gen_boot_notice() -> None:
    """pkdata/title.kpd::ti_logo00.ana GIM 0 (512x256): Boot-up copyright/piracy notice card."""
    orig = Image.open(AUDIT_DIR / "ti_logo00_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Clean white interior of the notice box (x=92..392, y=28..240)
    # Keep top-right Gumako figure (x>368, y<112) and bottom-left Gumako (x<110, y>160) untouched!
    white = np.array([255, 255, 255, 255], dtype=np.uint8)
    arr[28:56, 120:366] = white
    arr[56:96, 94:368] = white
    arr[96:162, 94:394] = white
    arr[162:212, 94:394] = white
    arr[212:242, 114:394] = white
    canvas = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(canvas)

    f_hdr = get_font(17, FONT_BOLD)
    f_body = get_font(13, FONT_BOLD)
    f_foot = get_font(18, FONT_ARIAL)
    dark = (60, 60, 65, 255)
    red = (215, 25, 25, 255)

    d.text((240, 42), "NOTICE", font=f_hdr, fill=red, anchor="mm")
    lines = [
        ("Distributing or sharing game software", dark),
        ("online without permission from the", dark),
        ("copyright holder is illegal under", red),
        ("Article 113(1) of the Copyright Act.", red),
        ("Downloading illegally uploaded software", dark),
        ("is also unlawful, even for personal use.", dark),
        ("Thank you for your understanding.", dark),
    ]
    cy = 68
    for txt, col in lines:
        d.text((100, cy), txt, font=f_body, fill=col, anchor="la")
        cy += 20
    d.text((245, 226), "No illegal copying, guma!!!", font=f_foot, fill=red, anchor="mm")
    canvas.save(OUT_DIR / "ti_logo00_gim0.png")


def gen_im_map_labels() -> None:
    """im/im_command.ana GIM 1 (256x256): Intermission World Map Area Name Labels."""
    orig = Image.open(R2_AUDIT / "im_command_gim1.png").convert("RGBA")
    arr = np.array(orig)
    # Preserve the small blue gradient bar at y=126..136, x=126..234
    bar = arr[126:136, 126:234].copy()
    arr[:, :, :] = 0
    arr[126:136, 126:234] = bar
    canvas = Image.fromarray(arr, "RGBA")

    f = get_font(13, FONT_ARIAL)
    f_sm = get_font(12, FONT_ARIAL)
    gold = ((255, 240, 90), (255, 145, 20), (65, 35, 10, 255))
    mag = ((255, 130, 255), (185, 50, 215), (65, 20, 65, 255))
    lav = ((180, 190, 255), (105, 115, 215), (45, 35, 75, 255))
    purp = ((255, 120, 255), (175, 45, 225), (65, 20, 75, 255))

    labels = [
        ((64, 16), "Nendoro Academy", f_sm, gold),
        ((192, 16), "Nendoro Forest", f, gold),
        ((64, 48), "Nendoro Cave", f, gold),
        ((192, 80), "Nendoro Temple", f_sm, gold),
        ((64, 112), "Real Forest", f, mag),
        ((66, 176), "Mystery Cavern", f, lav),
        ((66, 208), "Negacrai Castle", f, purp),
        ((66, 240), "Negacrai Labyrinth", f_sm, purp),
    ]
    for xy, txt, font, (c1, c2, st) in labels:
        draw_gradient_text(
            canvas, xy, txt, font,
            top_rgb=c1, bot_rgb=c2, stroke_rgba=st, stroke_width=2,
            outer_stroke_rgba=(255, 255, 255, 255), outer_stroke_width=4, anchor="mm",
        )
    canvas.save(OUT_DIR / "im_command_gim1.png")


def gen_menu_sprites() -> None:
    """pkdata/menu.kpd::ana/menu.ana GIM 0 & pkdata/shop.kpd::ana/shop.ana GIM 0 (256x256)."""
    orig = Image.open(AUDIT_DIR / "menu_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Clear ONLY the exact Japanese text bounding boxes (preserving all icons/buttons/NENDOROID watermark):
    # ぱーてぃー: x=112..166, y=24..40
    # みっしょん: x=206..256, y=24..40
    # さぶ: x=30..56, y=114..130
    # あたっかー: x=116..176, y=184..200
    # ぱふぉーまー: x=116..174, y=200..216
    # めいん: x=116..146, y=216..232
    boxes = [
        (112, 24, 166, 40, "PARTY", 11),
        (206, 24, 256, 40, "MISSION", 10),
        (30, 114, 56, 130, "SUB", 11),
        (116, 184, 176, 200, "ATTACKER", 10),
        (116, 200, 174, 216, "PERFORMER", 9),
        (116, 216, 130, 232, "MA", 10),
    ]
    for x0, y0, x1, y1, _, _ in boxes:
        arr[y0:y1, x0:x1, :] = 0
    # Clear the split 'いん' fragments at (4..28, 24..32) [top half] and (4..32, 80..88) [bottom half] + leftover 'ん' at (130..146, 216..232)
    arr[24:32, 4:28, :] = 0
    arr[80:88, 4:32, :] = 0
    arr[216:232, 130:146, :] = 0
    # Also clear pure-white JP tabs & mission stamps (能力/装備/技, 受注/断念)
    white_boxes = [
        (130, 48, 173, 70, "Stats", 13),
        (175, 48, 213, 70, "Equip", 12),
        (215, 48, 237, 70, "Skill", 9),
        (54, 126, 114, 155, "ACTIVE", 13),
        (54, 155, 114, 185, "FAILED", 13),
    ]
    for x0, y0, x1, y1, _, _ in white_boxes:
        arr[y0:y1, x0:x1, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(canvas)
    for x0, y0, x1, y1, txt, sz in boxes:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        draw_outlined_text(d, (cx, cy), txt, get_font(sz, FONT_ARIAL), fill=W, stroke_fill=(45, 45, 50, 255), stroke_width=2, anchor="mm")
    for x0, y0, x1, y1, txt, sz in white_boxes:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        d.text((cx, cy), txt, font=get_font(sz, FONT_ARIAL), fill=W, anchor="mm")
    # Render 'IN' (24x16) and split its top/bottom halves into (4..28, 24..32) and (4..28, 80..88) so 'MA'+'IN' stitches cleanly!
    in_tmp = Image.new("RGBA", (24, 16), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(in_tmp)
    draw_outlined_text(idraw, (8, 8), "IN", get_font(10, FONT_ARIAL), fill=W, stroke_fill=(45, 45, 50, 255), stroke_width=2, anchor="mm")
    canvas.paste(in_tmp.crop((0, 0, 24, 8)), (4, 24))
    canvas.paste(in_tmp.crop((0, 8, 24, 16)), (4, 80))
    canvas.save(OUT_DIR / "menu_gim0.png")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_title_menu()
    gen_boot_notice()
    gen_im_map_labels()
    gen_menu_sprites()
    print("Generated all 4 Round 2 localized UI visual assets!")
