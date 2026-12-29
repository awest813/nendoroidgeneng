"""Round 3 localized English UI visual assets (Nendoroid Channel minigame sprites & rule cards)."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
AUDIT_NDCH = ROOT / "en_patch" / "assets_audit" / "ndch"
OUT_DIR = ROOT / "en_patch" / "assets_en"

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_ARIAL = r"C:\Windows\Fonts\arialbd.ttf"

sys.path.insert(0, str(ROOT / "en_patch" / "tools"))
from gen_ui_assets import draw_outlined_text, draw_gradient_text, get_font

W = (255, 255, 255, 255)
BLK = (25, 25, 35, 255)


def gen_ndch_mg_gim1() -> None:
    """pkdata/ndch.kpd::2d/mg.ana GIM 1 (256x256): FINISH!, READY, START!"""
    canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    rows = [
        ((96, 30), "FINISH!", 32),
        ((76, 94), "READY", 32),
        ((82, 158), "START!", 32),
    ]
    for xy, txt, sz in rows:
        draw_gradient_text(
            canvas, xy, txt, get_font(sz, FONT_ARIAL),
            top_rgb=(255, 245, 80), bot_rgb=(30, 215, 255),
            stroke_rgba=(30, 35, 45, 255), stroke_width=3,
            outer_stroke_rgba=W, outer_stroke_width=5, anchor="mm",
        )
    canvas.save(OUT_DIR / "ndch_mg_gim1.png")


def gen_ndch_amh_gim0() -> None:
    """pkdata/ndch.kpd::2d/amh.ana GIM 0 (256x256): Replace ざんねん… -> TOO BAD..."""
    orig = Image.open(AUDIT_NDCH / "amh_gim0.png").convert("RGBA")
    arr = np.array(orig)
    arr[92:136, 0:146, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    draw_gradient_text(
        canvas, (72, 114), "TOO BAD...", get_font(22, FONT_ARIAL),
        top_rgb=(80, 210, 240), bot_rgb=(35, 110, 160),
        stroke_rgba=(20, 45, 65, 255), stroke_width=2,
        outer_stroke_rgba=W, outer_stroke_width=4, anchor="mm",
    )
    canvas.save(OUT_DIR / "ndch_amh_gim0.png")


def gen_ndch_hja_gim0() -> None:
    """pkdata/ndch.kpd::2d/hja.ana GIM 0 (128x128): Replace 喜/怒/哀/楽 -> JOY/MAD/SAD/FUN."""
    orig = Image.open(AUDIT_NDCH / "hja_gim0.png").convert("RGBA")
    canvas = orig.copy()
    d = ImageDraw.Draw(canvas)
    items = [
        ((61, 22), "JOY", (255, 225, 95, 255), (255, 210, 50, 255)),
        ((21, 61), "MAD", (255, 130, 130, 255), (255, 90, 60, 255)),
        ((101, 61), "SAD", (140, 200, 255, 255), (70, 170, 255, 255)),
        ((61, 101), "FUN", (130, 250, 130, 255), (120, 230, 50, 255)),
    ]
    for (cx, cy), label, col, ring in items:
        # Clean full circle + crisp colored ring so zero original kanji corners remain
        d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=W, outline=ring, width=2)
        draw_outlined_text(d, (cx, cy), label, get_font(10, FONT_ARIAL), fill=col, stroke_fill=BLK, stroke_width=2, anchor="mm")
    canvas.save(OUT_DIR / "ndch_hja_gim0.png")


def _clean_rule_card(orig_path: Path, keep_boxes: list, blue_y1: int, teal_y0: int, teal_y1: int, teal_sample_x: int = 100) -> Image.Image:
    """Clean text areas of a 512x256 minigame rule card while preserving frame, rainbow bar, and button icons."""
    orig = Image.open(orig_path).convert("RGBA")
    arr = np.array(orig)
    saved = [(x0, y0, x1, y1, arr[y0:y1, x0:x1].copy()) for (x0, y0, x1, y1) in keep_boxes]

    # Sample rainbow header strip from clean left side (x=80) across header text (x=196..316)
    for x in range(196, 316):
        arr[22:47, x] = arr[22:47, 80]

    # Clean upper blue area using clean right-side vertical gradient at x=438
    for x in range(72, 438):
        arr[52:blue_y1, x] = arr[52:blue_y1, 438]

    # Clean lower teal controls area using clean dark-teal interior column
    if teal_sample_x is None:
        # Solid dark teal sampled from clean corner (105, 200)
        teal_col = arr[200, 105].copy()
        arr[teal_y0:teal_y1, 88:424] = teal_col
    else:
        for x in range(88, 424):
            arr[teal_y0:teal_y1, x] = arr[teal_y0:teal_y1, teal_sample_x]

    # Restore preserved button icons
    for x0, y0, x1, y1, patch in saved:
        arr[y0:y1, x0:x1] = patch

    return Image.fromarray(arr, "RGBA")


def gen_ndch_rule_cards() -> None:
    """Localize the 3 Nendoroid Channel 512x256 minigame Basic Rules cards."""
    f_hdr = get_font(17, FONT_ARIAL)
    f_title = get_font(17, FONT_ARIAL)
    f_body = get_font(14, FONT_BOLD)
    f_ctrl = get_font(13, FONT_BOLD)
    gold = (255, 215, 45, 255)

    # 1. hja_gim1: Expression Match (表情当てゲーム)
    c1 = _clean_rule_card(
        AUDIT_NDCH / "hja_gim1.png",
        keep_boxes=[
            (138, 160, 158, 182),
            (204, 160, 224, 182),
            (264, 160, 284, 182),
            (328, 160, 348, 182),
            (224, 192, 258, 214),
        ],
        blue_y1=146, teal_y0=154, teal_y1=220, teal_sample_x=105,
    )
    d1 = ImageDraw.Draw(c1)
    draw_outlined_text(d1, (256, 35), "Basic Rules", f_hdr, fill=W, stroke_fill=BLK, stroke_width=2, anchor="mm")
    draw_outlined_text(d1, (78, 66), "Expression Match", f_title, fill=gold, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (86, 94), "Don't be fooled by body movements!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (86, 114), "Read the character's expression!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (86, 134), "Watch out -- some don't match any!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (162, 171), ": Joy", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (228, 171), ": Mad", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (288, 171), ": Sad", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (352, 171), ": Fun", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d1, (262, 203), ": Exit Minigame", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    c1.save(OUT_DIR / "ndch_hja_gim1.png")

    # 2. amh_gim3: Look That Way (あっちむいてホイ)
    # Teal box spans y=138..224! Clean all text cleanly, preserving the exact icons:
    # Row1 (y=139..156): D-Left(178..198), D-Up(256..276), D-Right(346..366)
    # Row2 (y=158..176): D-Left(220..240), D-Up(325..345)
    # Row3 (y=181..199): D-Right(220..240), D-Down(325..345)
    # Row4 (y=203..221): START(264..298)
    c2 = _clean_rule_card(
        AUDIT_NDCH / "amh_gim3.png",
        keep_boxes=[
            (178, 139, 198, 157),
            (256, 139, 276, 157),
            (346, 139, 366, 157),
            (220, 158, 240, 176),
            (325, 158, 345, 176),
            (220, 181, 240, 199),
            (325, 181, 345, 199),
            (264, 203, 298, 221),
        ],
        blue_y1=133, teal_y0=138, teal_y1=223, teal_sample_x=None,
    )
    d2 = ImageDraw.Draw(c2)
    draw_outlined_text(d2, (256, 35), "Basic Rules", f_hdr, fill=W, stroke_fill=BLK, stroke_width=2, anchor="mm")
    draw_outlined_text(d2, (78, 66), "Look That Way", f_title, fill=gold, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (86, 95), "Play Look That Way with a Nendoroid!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (86, 117), "Win rounds to boost their Mood!!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    pink = (255, 95, 160, 255)
    f_sm = get_font(12, FONT_BOLD)
    draw_outlined_text(d2, (92, 148), "RPS:", f_sm, fill=pink, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (200, 148), "Rock", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (278, 148), "Scissors", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (368, 148), "Paper", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (92, 167), "Look That Way:", f_sm, fill=pink, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (242, 167), "Look Left", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (347, 167), "Look Up", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (242, 190), "Look Right", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (347, 190), "Look Down", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d2, (300, 212), ": Exit Minigame", f_sm, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    c2.save(OUT_DIR / "ndch_amh_gim3.png")

    # 3. htag_gim4: Flag Raising (はたあげ)
    c3 = _clean_rule_card(
        AUDIT_NDCH / "htag_gim4.png",
        keep_boxes=[
            (96, 158, 116, 178),
            (96, 180, 116, 200),
            (260, 158, 280, 178),
            (260, 180, 280, 200),
            (254, 200, 288, 220),
        ],
        blue_y1=146, teal_y0=154, teal_y1=220, teal_sample_x=418,
    )
    d3 = ImageDraw.Draw(c3)
    draw_outlined_text(d3, (256, 35), "Basic Rules", f_hdr, fill=W, stroke_fill=BLK, stroke_width=2, anchor="mm")
    draw_outlined_text(d3, (78, 66), "Flag Raising", f_title, fill=gold, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (86, 94), "Move the flags quickly as instructed!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (86, 114), "The higher your score,", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (86, 134), "the more their Mood goes UP!!", f_body, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (120, 168), ": Raise White", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (120, 190), ": Lower White", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (284, 168), ": Raise Red", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (284, 190), ": Lower Red", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d3, (292, 210), ": Exit Minigame", f_ctrl, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    c3.save(OUT_DIR / "ndch_htag_gim4.png")


def gen_install_mis_gim1() -> None:
    """install/mis.ana GIM 1 (256x256): Localize Data Install screen labels while preserving DATA INSTALL & Gumako icon."""
    orig = Image.open(AUDIT_NDCH / "mis_gim1.png").convert("RGBA")
    arr = np.array(orig)
    # Clear つぎへ (next to ○ at top-middle: x=152..200, y=0..24)
    arr[0:24, 152:200, :] = 0
    # Clear キャンセル (next to × at bottom-right: x=196..256, y=234..256)
    arr[234:256, 196:256, :] = 0
    # Clear vertical JP saving notices without touching the final 'L' of DATA INSTALL (which ends at x=200, y=90)
    arr[0:24, 200:256, :] = 0
    arr[24:92, 202:256, :] = 0
    arr[92:234, 170:256, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(canvas)
    f_btn = get_font(12, FONT_ARIAL)
    draw_outlined_text(d, (156, 12), "Next", f_btn, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    draw_outlined_text(d, (198, 245), "Cancel", f_btn, fill=W, stroke_fill=BLK, stroke_width=2, anchor="lm")
    # Render vertical rotated notices matching the 3 vertical JP columns (Saving..., Do not remove media., Save complete.)
    f_v = get_font(11, FONT_BOLD)
    cols = [
        (236, 118, "Saving data..."),
        (213, 118, "Do not remove storage media."),
        (182, 160, "Save complete."),
    ]
    for cx, cy, txt in cols:
        tmp = Image.new("RGBA", (220, 24), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        draw_outlined_text(td, (110, 12), txt, f_v, fill=W, stroke_fill=BLK, stroke_width=2, anchor="mm")
        rot = tmp.rotate(-90, expand=True)
        canvas.alpha_composite(rot, (cx - rot.width // 2, cy - rot.height // 2))
    canvas.save(OUT_DIR / "install_mis_gim1.png")


def generate_r3_assets() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_ndch_mg_gim1()
    gen_ndch_amh_gim0()
    gen_ndch_hja_gim0()
    gen_ndch_rule_cards()
    gen_install_mis_gim1()


if __name__ == "__main__":
    generate_r3_assets()
    print("Generated all 6 Round 3 Nendoroid Channel localized UI assets!")
