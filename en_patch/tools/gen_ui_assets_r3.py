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


def gen_battle_extra_sprites() -> None:
    """Localize 4 additional in-battle @ANA GIMs: bt_st_text (9, 11), bt_main (5), result (2)."""
    audit_root = ROOT / "en_patch" / "assets_audit"

    # 1. battle/ana/bt_st_text.ana GIM 9 (128x128): In-battle buff/debuff stat popups
    c9 = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d9 = ImageDraw.Draw(c9)
    grn = (18, 145, 55, 255)
    f9 = get_font(15, FONT_ARIAL)
    f9_sm = get_font(14, FONT_ARIAL)
    stat_items = [
        ((33, 16), "ATK", f9),
        ((96, 16), "DEF", f9),
        ((33, 48), "SPD", f9),
        ((96, 48), "EVA", f9),
        ((28, 80), "MND", f9_sm),
        ((64, 80), "CHM", f9_sm),
        ((100, 80), "LCK", f9_sm),
        ((33, 112), "HIT", f9),
        ((96, 112), "CRIT", f9),
    ]
    for xy, txt, fnt in stat_items:
        draw_outlined_text(d9, xy, txt, fnt, fill=grn, stroke_fill=W, stroke_width=2, anchor="mm")
    c9.save(OUT_DIR / "bt_st_text_gim9.png")

    # 2. battle/ana/bt_st_text.ana GIM 11 (128x128): In-battle status ailment popups
    c11 = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    f11 = get_font(18, FONT_ARIAL)
    f11_sm = get_font(15, FONT_ARIAL)
    ailments = [
        ((64, 14), "CHARM", f11, (255, 160, 240), (235, 65, 210)),
        ((32, 38), "TIMID", f11_sm, (140, 225, 255), (45, 110, 235)),
        ((92, 38), "RAGE", f11, (255, 235, 60), (235, 70, 25)),
        ((28, 62), "CRY", f11, (130, 245, 245), (30, 155, 200)),
        ((92, 62), "DIZZY", f11_sm, (195, 105, 255), (145, 30, 225)),
        ((42, 86), "HYPER", f11_sm, (235, 255, 70), (75, 200, 65)),
        ((102, 86), "SLEEP", f11_sm, (150, 205, 225), (45, 95, 130)),
        ((64, 112), "SHOCK", f11, (235, 110, 235), (65, 110, 240)),
    ]
    for xy, txt, fnt, top_c, bot_c in ailments:
        draw_gradient_text(
            c11, xy, txt, fnt,
            top_rgb=top_c, bot_rgb=bot_c,
            stroke_rgba=(20, 20, 35, 255), stroke_width=2, anchor="mm",
        )
    c11.save(OUT_DIR / "bt_st_text_gim11.png")

    # 3. battle/ana/bt_main.ana GIM 5 (256x128): Costume drop popup (コスチューム -> COSTUME)
    orig5 = Image.open(audit_root / "bt_main_gim5.png").convert("RGBA")
    arr5 = np.array(orig5)
    arr5[0:38, 0:100, :] = 0
    c5 = Image.fromarray(arr5, "RGBA")
    d5 = ImageDraw.Draw(c5)
    draw_outlined_text(d5, (50, 19), "COSTUME", get_font(16, FONT_ARIAL), fill=(65, 65, 75, 255), stroke_fill=W, stroke_width=3, anchor="mm")
    c5.save(OUT_DIR / "bt_main_gim5.png")

    # 4. battle/ana/result.ana GIM 2 (64x64): Battle Results buttons (終了 -> Done, つぎへ -> Next)
    orig2 = Image.open(audit_root / "result_gim2.png").convert("RGBA")
    arr2 = np.array(orig2)
    arr2[0:22, 24:64, :] = 0   # clear 終了 (keep ○ at x=0..22, y=0..22)
    arr2[22:42, 0:58, :] = 0   # clear つぎへ (keep bottom ○ and arrow at y=42..64)
    c2 = Image.fromarray(arr2, "RGBA")
    d2 = ImageDraw.Draw(c2)
    draw_outlined_text(d2, (44, 11), "Done", get_font(13, FONT_ARIAL), fill=W, stroke_fill=(45, 45, 55, 255), stroke_width=2, anchor="mm")
    draw_outlined_text(d2, (26, 32), "Next", get_font(14, FONT_ARIAL), fill=W, stroke_fill=(45, 45, 55, 255), stroke_width=2, anchor="mm")
    c2.save(OUT_DIR / "result_gim2.png")


def gen_bt_game_over() -> None:
    """battle/ana/bt_game_over.ana GIM 0 (128x128): Stylized icy-blue 'GAME OVER' tiles for 7-slot @ANT arc.
    Preserves sparkle/drop particles in x=104..128, y=0..56!
    Slot layout (7 slots along +30..-30 deg arc):
      0: 'GA' (0..52, 0..42)     1: 'M' (52..96, 0..42)      2: 'E' (0..44, 42..84)
      3: blank space (100..102, 124..126)
      4: 'O' (44..88, 42..84)    5: 'V' (0..44, 84..126)     6: 'ER' (44..96, 84..126)
    """
    audit_root = ROOT / "en_patch" / "assets_audit"
    orig = Image.open(audit_root / "bt_game_over_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Preserve ONLY the sparkle/drop particles at x=104..128, y=0..56
    particles = arr[0:56, 104:128].copy()
    arr[:, :, :] = 0
    arr[0:56, 104:128] = particles
    canvas = Image.fromarray(arr, "RGBA")

    f_pair = get_font(28, FONT_ARIAL)
    f_single = get_font(31, FONT_ARIAL)
    tiles = [
        ((26, 21), "GA", f_pair),
        ((74, 21), "M", f_single),
        ((22, 63), "E", f_single),
        ((66, 63), "O", f_single),
        ((22, 105), "V", f_single),
        ((70, 105), "ER", f_pair),
    ]
    for xy, txt, fnt in tiles:
        draw_gradient_text(
            canvas, xy, txt, fnt,
            top_rgb=(175, 250, 255), bot_rgb=(55, 145, 245),
            stroke_rgba=(40, 75, 140, 255), stroke_width=2,
            outer_stroke_rgba=W, outer_stroke_width=4, anchor="mm",
        )
    canvas.save(OUT_DIR / "bt_game_over_gim0.png")


def gen_ndch_amh_callouts() -> None:
    """pkdata/ndch.kpd::2d/amh.ana GIM 1 (256x256) & GIM 2 (128x64): Look That Way / RPS callout words."""
    # GIM 1 exact @ANT UV boxes:
    # (0..226, 0..64): ROCK PAPER    (226..256, 0..64): !
    # (0..106, 64..128): SHOOT       (112..252, 66..128): LOOK
    # (0..198, 128..190): TIE! TRY   (226..256, 130..194): !
    # (0..152, 190..256): THAT       (152..256, 192..256): WAY
    c1 = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    ora = ((255, 240, 60), (245, 95, 10))
    grn = ((245, 255, 90), (50, 225, 65))
    items1 = [
        ((113, 32), "ROCK PAPER", 28, ora),
        ((241, 32), "!", 40, ora),
        ((53, 96), "SHOOT", 25, ora),
        ((182, 97), "LOOK", 34, grn),
        ((99, 159), "TIE! TRY", 32, ora),
        ((241, 162), "!", 40, grn),
        ((76, 223), "THAT", 34, grn),
        ((204, 224), "WAY", 32, grn),
    ]
    for xy, txt, sz, (top_c, bot_c) in items1:
        draw_gradient_text(
            c1, xy, txt, get_font(sz, FONT_ARIAL),
            top_rgb=top_c, bot_rgb=bot_c,
            stroke_rgba=BLK, stroke_width=3,
            outer_stroke_rgba=W, outer_stroke_width=5, anchor="mm",
        )
    c1.save(OUT_DIR / "ndch_amh_gim1.png")

    # GIM 2 (128x64): (0..92, 0..64): AGAIN
    c2 = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    draw_gradient_text(
        c2, (46, 32), "AGAIN", get_font(24, FONT_ARIAL),
        top_rgb=ora[0], bot_rgb=ora[1],
        stroke_rgba=BLK, stroke_width=3,
        outer_stroke_rgba=W, outer_stroke_width=5, anchor="mm",
    )
    c2.save(OUT_DIR / "ndch_amh_gim2.png")


def gen_chapter_titles_and_mood() -> None:
    """Localize mapdata/ana/anita_0000.ana GIM 0 & 1 (all 5 Chapter Title Cards) and ndch nendotti.ana GIM 3 (MOOD)."""
    # 1. anita_0000.ana GIM 0 (256x256): Exact @ANT UV boxes:
    # (0..256, 0..64): School Rumors      (0..256, 64..128): Game Tournament
    # (0..192, 128..192): Treasure Hunt   (192..256, 128..192): Arc
    # (0..256, 192..256): Cake Making
    c0 = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    gold = ((255, 235, 95), (245, 140, 20))
    items0 = [
        ((128, 32), "School Rumors", 28),
        ((128, 96), "Game Tournament", 24),
        ((96, 160), "Treasure Hunt", 22),
        ((224, 160), "Arc", 24),
        ((128, 224), "Cake Making", 30),
    ]
    for xy, txt, sz in items0:
        draw_gradient_text(
            c0, xy, txt, get_font(sz, FONT_ARIAL),
            top_rgb=gold[0], bot_rgb=gold[1],
            stroke_rgba=BLK, stroke_width=3,
            outer_stroke_rgba=W, outer_stroke_width=5, anchor="mm",
        )
    c0.save(OUT_DIR / "anita_0000_gim0.png")

    # 2. anita_0000.ana GIM 1 (512x64): (0..448, 0..64): Nendoro World, (448..512, 0..64): Arc
    c1 = Image.new("RGBA", (512, 64), (0, 0, 0, 0))
    flame = ((255, 195, 70), (245, 65, 35))
    draw_gradient_text(
        c1, (224, 32), "Nendoro World", get_font(44, FONT_ARIAL),
        top_rgb=flame[0], bot_rgb=flame[1],
        stroke_rgba=BLK, stroke_width=3,
        outer_stroke_rgba=W, outer_stroke_width=5, anchor="mm",
    )
    draw_gradient_text(
        c1, (480, 32), "Arc", get_font(26, FONT_ARIAL),
        top_rgb=flame[0], bot_rgb=flame[1],
        stroke_rgba=BLK, stroke_width=3,
        outer_stroke_rgba=W, outer_stroke_width=5, anchor="mm",
    )
    c1.save(OUT_DIR / "anita_0000_gim1.png")

    # 3. pkdata/ndch.kpd::2d/nendotti.ana GIM 3 (256x256): Replace ゴキゲン (x=80..158, y=193..221) -> MOOD
    orig3 = Image.open(AUDIT_NDCH / "nendotti_gim3.png").convert("RGBA")
    arr3 = np.array(orig3)
    arr3[193:221, 80:158, :] = 0
    c3 = Image.fromarray(arr3, "RGBA")
    draw_gradient_text(
        c3, (119, 207), "MOOD", get_font(18, FONT_ARIAL),
        top_rgb=(255, 240, 80), bot_rgb=(245, 130, 15),
        stroke_rgba=BLK, stroke_width=2,
        outer_stroke_rgba=W, outer_stroke_width=4, anchor="mm",
    )
    c3.save(OUT_DIR / "ndch_nendotti_gim3.png")


def generate_r3_assets() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_ndch_mg_gim1()
    gen_ndch_amh_gim0()
    gen_ndch_amh_callouts()
    gen_ndch_hja_gim0()
    gen_ndch_rule_cards()
    gen_install_mis_gim1()
    gen_battle_extra_sprites()
    gen_bt_game_over()
    gen_chapter_titles_and_mood()


if __name__ == "__main__":
    generate_r3_assets()
    print("Generated all Round 3 localized UI/battle/chapter/minigame assets!")
