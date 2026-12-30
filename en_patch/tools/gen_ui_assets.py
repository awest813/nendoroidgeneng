"""Generate localized English visual assets (15 tutorial cards + high-visibility UI sprites)."""
from pathlib import Path
from typing import List, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
AUDIT_DIR = ROOT / "en_patch" / "assets_audit"
TUT_IN = AUDIT_DIR / "tutorials"
OUT_DIR = ROOT / "en_patch" / "assets_en"
TUT_OUT = OUT_DIR / "tutorials"

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_ARIAL = r"C:\Windows\Fonts\arialbd.ttf"

_FALLBACK_FONTS = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]


def get_font(size: int, path: str = FONT_BOLD) -> ImageFont.FreeTypeFont:
    for candidate in (path, *_FALLBACK_FONTS):
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size)


def draw_outlined_text(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill=(255, 255, 255, 255),
    stroke_fill=(35, 35, 45, 255),
    stroke_width: int = 2,
    anchor: str = "la",
) -> None:
    draw.text(xy, text, font=font, fill=fill, stroke_fill=stroke_fill, stroke_width=stroke_width, anchor=anchor)


def draw_gradient_text(
    canvas: Image.Image,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    top_rgb: Tuple[int, int, int],
    bot_rgb: Tuple[int, int, int],
    stroke_rgba: Tuple[int, int, int, int],
    stroke_width: int = 3,
    outer_stroke_rgba=None,
    outer_stroke_width: int = 0,
    anchor: str = "la",
) -> None:
    # Draw outer stroke if requested
    if outer_stroke_rgba and outer_stroke_width > 0:
        d = ImageDraw.Draw(canvas)
        d.text(xy, text, font=font, fill=outer_stroke_rgba, stroke_fill=outer_stroke_rgba, stroke_width=outer_stroke_width, anchor=anchor)
    # Draw inner stroke
    d = ImageDraw.Draw(canvas)
    d.text(xy, text, font=font, fill=stroke_rgba, stroke_fill=stroke_rgba, stroke_width=stroke_width, anchor=anchor)
    # Create alpha mask for fill
    mask = Image.new("L", canvas.size, 0)
    md = ImageDraw.Draw(mask)
    md.text(xy, text, font=font, fill=255, anchor=anchor)
    bbox = mask.getbbox()
    if not bbox:
        return
    x0, y0, x1, y1 = bbox
    h = max(1, y1 - y0)
    grad = Image.new("RGBA", (x1 - x0, h))
    garr = np.zeros((h, x1 - x0, 4), dtype=np.uint8)
    for r in range(h):
        t = r / max(1, h - 1)
        garr[r, :, 0] = int(top_rgb[0] * (1 - t) + bot_rgb[0] * t)
        garr[r, :, 1] = int(top_rgb[1] * (1 - t) + bot_rgb[1] * t)
        garr[r, :, 2] = int(top_rgb[2] * (1 - t) + bot_rgb[2] * t)
        garr[r, :, 3] = 255
    grad = Image.fromarray(garr, "RGBA")
    sub_mask = mask.crop((x0, y0, x1, y1))
    canvas.paste(grad, (x0, y0), sub_mask)


def clean_rainbow_header(img: Image.Image) -> None:
    """Restore clean horizontal rainbow banner at x=120..390, y=22..47 by sampling clean column x=80."""
    arr = np.array(img)
    col = arr[22:48, 80:81, :]
    arr[22:48, 115:395, :] = col
    img.paste(Image.fromarray(arr, "RGBA"))


def clean_card_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, sample_x: int = 72) -> None:
    """Restore clean vertical cyan-blue gradient inside rectangle from a clean column."""
    arr = np.array(img)
    col = arr[y0:y1, sample_x : sample_x + 1, :]
    arr[y0:y1, x0:x1, :] = col
    img.paste(Image.fromarray(arr, "RGBA"))


def clean_speech_bubble(img: Image.Image) -> None:
    """Restore spotless 16x16 checkerboard inside the Gumako speech bubble interior."""
    arr = np.array(img)
    # Exact two checkerboard colors sampled from clean bubble tiles
    c_light = np.array([232, 245, 252, 255], dtype=np.uint8)
    c_dark = np.array([208, 232, 247, 255], dtype=np.uint8)
    for y in range(66, 214):
        for x in range(82, 282):
            if ((x // 16) + (y // 16)) % 2 == 0:
                arr[y, x] = c_light
            else:
                arr[y, x] = c_dark
    img.paste(Image.fromarray(arr, "RGBA"))


def draw_subtitle(draw: ImageDraw.ImageDraw, x: int, y: int, text: str) -> None:
    f = get_font(16)
    draw_outlined_text(draw, (x, y), text, f, fill=(255, 190, 40, 255), stroke_fill=(65, 35, 10, 255), stroke_width=2)
    bbox = draw.textbbox((x, y), text, font=f)
    uy = bbox[3] + 2
    draw.rectangle([x, uy, bbox[2] + 4, uy + 2], fill=(255, 165, 20, 255), outline=(65, 35, 10, 255))


def draw_lines(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    lines: List[Tuple[str, Tuple[int, int, int, int]]],
    font_size: int = 14,
    line_h: int = 20,
) -> None:
    f = get_font(font_size)
    cy = y
    for txt, col in lines:
        if txt:
            draw_outlined_text(draw, (x, cy), txt, f, fill=col, stroke_fill=(30, 30, 42, 255), stroke_width=2)
        cy += line_h


W = (255, 255, 255, 255)
RED = (255, 65, 95, 255)


def generate_tutorials() -> None:
    TUT_OUT.mkdir(parents=True, exist_ok=True)
    hdr_font = get_font(17)

    # 1. tu_battle00 (Gumako speech bubble)
    img = Image.open(TUT_IN / "tu_battle00.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_speech_bubble(img)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Battle Basics", hdr_font, anchor="mm")
    draw_lines(d, 86, 82, [
        ("Whoa! They look like", W),
        ("they're about to attack,", W),
        ("guma...", W),
        ("", W),
        ("We can't just stand here!", W),
        ("Let's fight back, guma!", W),
    ], font_size=14, line_h=19)
    img.save(TUT_OUT / "tu_battle00.gim.png")

    # 2. tu_battle01 (Victory & Defeat)
    img = Image.open(TUT_IN / "tu_battle01.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 54, 290, 210, sample_x=72)
    clean_card_rect(img, 290, 118, 378, 178, sample_x=438)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Battle Basics", hdr_font, anchor="mm")
    draw_subtitle(d, 82, 58, "Victory & Defeat")
    draw_lines(d, 86, 98, [
        ("Defeat all enemies to win.", W),
        ("", W),
        ("If every party member's", W),
        ("HP (Health) drops to 0,", W),
        ("you will be defeated.", W),
    ], font_size=14, line_h=20)
    img.save(TUT_OUT / "tu_battle01.gim.png")

    # 3. tu_battle02 (Party Commands — has dark translucent band y=121..224 + D-pad icon at x=92..113, y=88..112)
    img = Image.open(TUT_IN / "tu_battle02.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 54, 240, 86, sample_x=72)
    clean_card_rect(img, 114, 86, 330, 116, sample_x=438)
    # Fill dark band left of screenshot cleanly using exact solid dark teal sampled from top of band
    arr = np.array(img)
    band_color = arr[125, 332, :].copy()
    arr[123:221, 76:340, :] = band_color
    arr[192:221, 340:405, :] = band_color
    img = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Battle Basics", hdr_font, anchor="mm")
    draw_subtitle(d, 76, 58, "Party Commands")
    draw_lines(d, 118, 92, [("Use D-Pad to pick a command.", W)], font_size=14)
    draw_lines(d, 82, 130, [
        ("Fight    ... Battle the enemies", W),
        ("Run      ... Flee from battle", W),
        ("             (May fail!)", W),
        ("All-Out  ... Attackers focus fire", W),
    ], font_size=13, line_h=21)
    img.save(TUT_OUT / "tu_battle02.gim.png")

    # 4. tu_battle03 (All-Out Attack)
    img = Image.open(TUT_IN / "tu_battle03.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 304, 155, sample_x=72)
    clean_card_rect(img, 304, 118, 385, 155, sample_x=438)
    clean_card_rect(img, 74, 184, 410, 228, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "All-Out Attack", hdr_font, anchor="mm")
    draw_lines(d, 82, 60, [
        ("All Attackers focus fire", W),
        ("on a single enemy.", W),
        ("", W),
        ("Deals heavy damage and gives", W),
        ("a chance to win Costume items!", W),
    ], font_size=14, line_h=19)
    draw_lines(d, 82, 188, [
        ("* Requires enough Tension to activate.", W),
        ("  (Builds up as you land attacks.)", W),
    ], font_size=13, line_h=18)
    img.save(TUT_OUT / "tu_battle03.gim.png")

    # 5. tu_battle04 (Just Hit Input)
    img = Image.open(TUT_IN / "tu_battle04.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 258, 225, sample_x=72)
    clean_card_rect(img, 258, 180, 298, 225, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "All-Out Attack", hdr_font, anchor="mm")
    draw_subtitle(d, 78, 60, "Just Hit Timing")
    draw_lines(d, 82, 100, [
        ("Press the shown button", W),
        ("right before each hit lands!", W),
        ("", W),
        ("Success boosts damage", W),
        ("and Costume drop rate!", W),
    ], font_size=14, line_h=20)
    img.save(TUT_OUT / "tu_battle04.gim.png")

    # 6. tu_battle05 (Costume GET!)
    img = Image.open(TUT_IN / "tu_battle05.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 268, 155, sample_x=72)
    clean_card_rect(img, 74, 155, 438, 225, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "All-Out Attack", hdr_font, anchor="mm")
    draw_subtitle(d, 78, 60, "Costume GET!")
    draw_lines(d, 82, 100, [
        ("Collect won costumes on", W),
        ("the Battle Results screen.", W),
        ("", W),
        ("Whether it's a top or a skirt,", W),
        ("you'll find out after the battle!", W),
    ], font_size=14, line_h=20)
    img.save(TUT_OUT / "tu_battle05.gim.png")

    # 7. tu_battle06 (Gumako speech bubble)
    img = Image.open(TUT_IN / "tu_battle06.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_speech_bubble(img)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Battle Basics", hdr_font, anchor="mm")
    draw_lines(d, 86, 82, [
        ("Mix and match different", W),
        ("commands to win battles,", W),
        ("guma!", W),
        ("", W),
        ("Whenever you're ready,", W),
        ("let's jump into the real", W),
        ("fight, guma!", W),
    ], font_size=14, line_h=18)
    img.save(TUT_OUT / "tu_battle06.gim.png")

    # 8. tu_performer00 (Gumako speech bubble)
    img = Image.open(TUT_IN / "tu_performer00.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_speech_bubble(img)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Performer Role", hdr_font, anchor="mm")
    draw_lines(d, 86, 82, [
        ("Haruhi has joined as a", W),
        ("new Performer, guma!", W),
        ("", W),
        ("Her support skills are", W),
        ("super powerful, guma!", W),
    ], font_size=14, line_h=20)
    img.save(TUT_OUT / "tu_performer00.gim.png")

    # 9. tu_performer01 (Performer)
    img = Image.open(TUT_IN / "tu_performer01.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 288, 154, sample_x=72)
    clean_card_rect(img, 74, 154, 430, 224, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Performer Role", hdr_font, anchor="mm")
    draw_subtitle(d, 82, 58, "Performer")
    draw_lines(d, 88, 98, [
        ("Characters like Haruhi", W),
        ("who don't fight directly", W),
        ("can use Performances to", W),
        ("support their allies in battle!", W),
    ], font_size=14, line_h=21)
    img.save(TUT_OUT / "tu_performer01.gim.png")

    # 10. tu_performer02 (Crystals)
    img = Image.open(TUT_IN / "tu_performer02.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 315, 92, sample_x=72)
    clean_card_rect(img, 74, 92, 442, 226, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Performer Role", hdr_font, anchor="mm")
    draw_subtitle(d, 78, 58, "Crystals")
    draw_lines(d, 80, 94, [
        ("Some Performances add or remove", W),
        ("Crystals on allies and enemies.", W),
        ("", W),
        ("Crystals power skills & Performances.", W),
        ("More Crystals boost your stats,", RED),
        ("while fewer Crystals lower them!", RED),
    ], font_size=13, line_h=19)
    img.save(TUT_OUT / "tu_performer02.gim.png")

    # 11. tu_performer03 (Crystal recovery & Charge)
    img = Image.open(TUT_IN / "tu_performer03.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 438, 158, sample_x=72)
    clean_card_rect(img, 74, 158, 332, 228, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Performer Role", hdr_font, anchor="mm")
    draw_lines(d, 82, 62, [
        ("At turn's end, Crystals automatically", W),
        ("shift back toward the base amount (3).", W),
        ("The rate depends on your Mood.", W),
        ("", W),
        ("A Performer's Charge command", W),
        ("increases Crystal recovery at", W),
        ("turn's end. (*Only if below base.)", W),
    ], font_size=13, line_h=20)
    img.save(TUT_OUT / "tu_performer03.gim.png")

    # 12. tu_performer04 (Full Power & Crash)
    img = Image.open(TUT_IN / "tu_performer04.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 310, 92, sample_x=72)
    clean_card_rect(img, 74, 92, 435, 134, sample_x=72)
    clean_card_rect(img, 74, 134, 310, 168, sample_x=72)
    clean_card_rect(img, 74, 168, 438, 228, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Performer Role", hdr_font, anchor="mm")
    draw_subtitle(d, 82, 58, "Full Power!")
    draw_lines(d, 90, 92, [
        ("At MAX Crystals, your Crystals", W),
        ("won't decrease for a set time!", W),
    ], font_size=13, line_h=18)
    draw_subtitle(d, 82, 136, "Crash!")
    draw_lines(d, 90, 170, [
        ("Taking a Mental attack at 0 Crystals", W),
        ("leaves you unable to act, and any", RED),
        ("single hit will knock you out!", W),
    ], font_size=13, line_h=18)
    img.save(TUT_OUT / "tu_performer04.gim.png")

    # 13. tu_union00 (Union Skills)
    img = Image.open(TUT_IN / "tu_union00.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 256, 225, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Union Skills", hdr_font, anchor="mm")
    draw_lines(d, 84, 78, [
        ("Union Skills are powerful", W),
        ("team attacks unleashed", W),
        ("by two or more allies", W),
        ("working together!", W),
        ("", W),
        ("They are your strongest", W),
        ("trump card in battle!", W),
    ], font_size=14, line_h=19)
    img.save(TUT_OUT / "tu_union00.gim.png")

    # 14. tu_union01 (Tension)
    img = Image.open(TUT_IN / "tu_union01.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 290, 96, sample_x=72)
    clean_card_rect(img, 74, 96, 438, 224, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Union Skills", hdr_font, anchor="mm")
    draw_subtitle(d, 82, 60, "Tension")
    draw_lines(d, 88, 102, [
        ("To unleash a Union Skill,", W),
        ("you must fill Tension to MAX!", RED),
        ("", W),
        ("* Deciding whether to spend Tension", W),
        ("  on All-Out Attacks or Union Skills", W),
        ("  is the key to victory!", W),
    ], font_size=13, line_h=19)
    img.save(TUT_OUT / "tu_union01.gim.png")

    # 15. tu_union02 (Tension Reset)
    img = Image.open(TUT_IN / "tu_union02.gim.png").convert("RGBA")
    clean_rainbow_header(img)
    clean_card_rect(img, 74, 56, 270, 225, sample_x=72)
    d = ImageDraw.Draw(img)
    draw_outlined_text(d, (256, 35), "Union Skills", hdr_font, anchor="mm")
    draw_lines(d, 84, 78, [
        ("Using a Union Skill resets", W),
        ("your Tension back to 0.", W),
        ("", W),
        ("Save it for the most", W),
        ("decisive moment in", W),
        ("battle!", W),
    ], font_size=14, line_h=20)
    img.save(TUT_OUT / "tu_union02.gim.png")
    print("Generated all 15 English tutorial cards!")


def generate_ui_sprites() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. bt_moji_gim0.png (AMBUSH! / FIRST STRIKE!)
    orig = Image.open(AUDIT_DIR / "bt_moji_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Clear Japanese text area x=0..440 (preserve small blue bar on far right x=480..512)
    arr[:, :450, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    f_big = get_font(44, FONT_ARIAL)
    draw_gradient_text(
        canvas, (220, 32), "AMBUSH!", f_big,
        top_rgb=(255, 190, 90), bot_rgb=(135, 95, 220),
        stroke_rgba=(75, 20, 55, 255), stroke_width=4, anchor="mm",
    )
    draw_gradient_text(
        canvas, (220, 95), "FIRST STRIKE!", f_big,
        top_rgb=(245, 255, 110), bot_rgb=(20, 205, 255),
        stroke_rgba=(10, 65, 145, 255), stroke_width=4, anchor="mm",
    )
    canvas.save(OUT_DIR / "bt_moji_gim0.png")

    # 2. result_gim0.png (EXP / COSTUMES / ITEMS)
    orig = Image.open(AUDIT_DIR / "result_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Clear Japanese labels: EXP (x=70..128, y=46..72), COSTUMES (x=0..76, y=72..98), ITEMS (x=0..108, y=98..128)
    arr[46:72, 70:128, :] = 0
    arr[72:98, 0:76, :] = 0
    arr[98:128, 0:112, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    f_res = get_font(16, FONT_ARIAL)
    f_res_sm = get_font(14, FONT_ARIAL)
    draw_gradient_text(
        canvas, (99, 59), "EXP", f_res,
        top_rgb=(150, 255, 190), bot_rgb=(20, 215, 115),
        stroke_rgba=(30, 45, 35, 255), stroke_width=2, anchor="mm",
    )
    draw_gradient_text(
        canvas, (38, 85), "OUTFITS", f_res_sm,
        top_rgb=(255, 245, 120), bot_rgb=(245, 180, 25),
        stroke_rgba=(55, 45, 20, 255), stroke_width=2, anchor="mm",
    )
    draw_gradient_text(
        canvas, (52, 112), "ITEMS", f_res,
        top_rgb=(255, 205, 100), bot_rgb=(245, 120, 40),
        stroke_rgba=(55, 35, 20, 255), stroke_width=2, anchor="mm",
    )
    canvas.save(OUT_DIR / "result_gim0.png")

    # 3. mi_clear_gim0.png (MISSION CLEAR! + glow copy)
    orig = Image.open(AUDIT_DIR / "mi_clear_gim0.png").convert("RGBA")
    canvas = Image.new("RGBA", orig.size, (0, 0, 0, 0))
    f_mc = get_font(44, FONT_ARIAL)
    draw_gradient_text(
        canvas, (128, 34), "MISSION", f_mc,
        top_rgb=(255, 240, 40), bot_rgb=(255, 130, 0),
        stroke_rgba=(50, 25, 10, 255), stroke_width=4,
        outer_stroke_rgba=(255, 255, 255, 255), outer_stroke_width=7, anchor="mm",
    )
    draw_gradient_text(
        canvas, (128, 92), "CLEAR!", f_mc,
        top_rgb=(255, 240, 40), bot_rgb=(255, 130, 0),
        stroke_rgba=(50, 25, 10, 255), stroke_width=4,
        outer_stroke_rgba=(255, 255, 255, 255), outer_stroke_width=7, anchor="mm",
    )
    # Lower half glow mask (soft warm yellow)
    d = ImageDraw.Draw(canvas)
    d.text((128, 162), "MISSION", font=f_mc, fill=(255, 255, 220, 210), anchor="mm")
    d.text((128, 220), "CLEAR!", font=f_mc, fill=(255, 255, 220, 210), anchor="mm")
    canvas.save(OUT_DIR / "mi_clear_gim0.png")

    # 4. fd_menu_gim0.png (Field HUD: Check / Menu / Climb / Down)
    orig = Image.open(AUDIT_DIR / "fd_menu_gim0.png").convert("RGBA")
    arr = np.array(orig)
    # Clear text region y=12..44, x=0..92 (preserve top color bar y=0..11, bottom gradient y=45..64, buttons x=104..128)
    arr[12:45, 0:92, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(canvas)
    f_fd = get_font(12, FONT_ARIAL)
    draw_outlined_text(d, (26, 20), "Check", f_fd, fill=W, stroke_fill=(20, 20, 25, 255), stroke_width=2, anchor="mm")
    draw_outlined_text(d, (72, 20), "Up", f_fd, fill=W, stroke_fill=(20, 20, 25, 255), stroke_width=2, anchor="mm")
    draw_outlined_text(d, (26, 36), "Menu", f_fd, fill=W, stroke_fill=(20, 20, 25, 255), stroke_width=2, anchor="mm")
    draw_outlined_text(d, (72, 36), "Down", f_fd, fill=W, stroke_fill=(20, 20, 25, 255), stroke_width=2, anchor="mm")
    canvas.save(OUT_DIR / "fd_menu_gim0.png")

    # 5. bt_main_gim0.png (技Lv. -> SkLv.)
    orig = Image.open(AUDIT_DIR / "bt_main_gim0.png").convert("RGBA")
    arr = np.array(orig)
    arr[96:118, 76:122, :] = 0
    canvas = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(canvas)
    draw_outlined_text(d, (99, 108), "SkLv.", get_font(14, FONT_ARIAL), fill=W, stroke_fill=(20, 20, 25, 255), stroke_width=2, anchor="mm")
    canvas.save(OUT_DIR / "bt_main_gim0.png")

    print("Generated all 5 localized UI sprite sheets!")


if __name__ == "__main__":
    generate_tutorials()
    generate_ui_sprites()
