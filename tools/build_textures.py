#!/usr/bin/env python3
"""
Generate localized EN and VI UI textures for PvZ Shenren Edition (v2026.10.30).
Outputs into:
  work/textures_en/<relpath>
  work/textures_vi/<relpath>
"""
import io
import os
import zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORKSPACE = r"d:\Torotic\PC\PVZ\pvz-shenren-workspace"
SOURCE_APK = os.path.join(WORKSPACE, "source", "PvZ-Shenren-2026.10.30-Official.apk")
OUT_EN = os.path.join(WORKSPACE, "work", "textures_en")
OUT_VI = os.path.join(WORKSPACE, "work", "textures_vi")

FONT_DIR = r"d:\Torotic\PC\PVZ\pvz-ultimate-workspace\work\vi_fonts"
FONT_TITLE = os.path.join(FONT_DIR, "vi_houseofterror.ttf")
FONT_DWARVEN = os.path.join(FONT_DIR, "vi_dwarventodcraft.ttf")
FONT_CARTOON = os.path.join(FONT_DIR, "vi_briannetod_title.ttf")
FONT_BODY = os.path.join(FONT_DIR, "vi_briannetod_body.ttf")


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def fit_font(path: str, text: str, max_w: int, max_size: int, min_size: int = 10) -> ImageFont.FreeTypeFont:
    for sz in range(max_size, min_size - 1, -1):
        f = load_font(path, sz)
        lines = text.split("\n")
        w = max(f.getlength(ln) for ln in lines)
        if w <= max_w:
            return f
    return load_font(path, min_size)


def draw_outlined_centered(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill,
    stroke_fill=(0, 0, 0, 255),
    stroke_width: int = 2,
    spacing: int = 4,
):
    draw.multiline_text(
        (cx, cy),
        text,
        font=font,
        fill=fill,
        anchor="mm",
        align="center",
        spacing=spacing,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )


def patch_rect_fill(img: Image.Image, box: tuple[int, int, int, int], sample_pt: tuple[int, int], feather: int = 4):
    """Fill a rectangular region with a smooth sampled color patch."""
    x0, y0, x1, y1 = box
    color = img.getpixel(sample_pt)
    overlay = Image.new(img.mode, img.size, (0, 0, 0, 0) if img.mode == "RGBA" else color)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle(box, fill=255)
    if feather > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    if img.mode == "RGBA":
        solid = Image.new("RGBA", img.size, color if len(color) == 4 else (*color[:3], 255))
        # Preserve original alpha channel so borders/silhouettes never bleed
        orig_a = img.split()[3]
        eff_mask = Image.composite(mask, Image.new("L", img.size, 0), orig_a)
        img.paste(solid, (0, 0), eff_mask)
    else:
        solid = Image.new(img.mode, img.size, color)
        img.paste(solid, (0, 0), mask)


def build_play_notice(orig: Image.Image, lang: str) -> Image.Image:
    """Localize images/ShenrenPlayNotice.png (1672x941) while preserving clickable 灵风-_-."""
    img = orig.copy().convert("RGB")
    # 1. Cover top wooden title text (游玩前提醒) using clean wood color
    patch_rect_fill(img, (570, 52, 1105, 165), (535, 108), feather=6)
    # 2. Cover top parchment line (本游戏作者为B站)
    patch_rect_fill(img, (620, 200, 1055, 255), (420, 230), feather=5)
    # 3. KEEP 灵风-_- badge intact (y=256..385)!
    # 4. Cover line below 灵风-_- + all body warning lines (y=368..748)
    patch_rect_fill(img, (440, 368, 1235, 748), (400, 500), feather=5)
    # 5. Cover bottom stone button text (确认)
    patch_rect_fill(img, (735, 778, 940, 868), (690, 825), feather=6)

    draw = ImageDraw.Draw(img)
    if lang == "en":
        hdr = "BEFORE YOU PLAY"
        by_txt = "Original Mod Creator (Bilibili):"
        tap_txt = "Tap creator name to visit Bilibili"
        free_txt = "100% FREE FOREVER"
        warn_txt = "Any paid copy is a scam — beware of\nfraud and bundled malware!"
        ban_txt = "DO NOT RESELL!"
        btn_txt = "CONFIRM"
    else:
        hdr = "LƯU Ý TRƯỚC KHI CHƠI"
        by_txt = "Tác giả gốc bản mod (Bilibili):"
        tap_txt = "Chạm tên tác giả để vào trang Bilibili"
        free_txt = "BẢN MOD MIỄN PHÍ VĨNH VIỄN"
        warn_txt = "Mọi bản thu phí đều là lừa đảo —\ncảnh giác phần mềm độc hại!"
        ban_txt = "CẤM BUÔN BÁN TÀI NGUYÊN!"
        btn_txt = "XÁC NHẬN"

    draw_outlined_centered(draw, 836, 108, hdr, fit_font(FONT_CARTOON, hdr, 520, 62), (255, 224, 110), (70, 35, 10), 5)
    draw_outlined_centered(draw, 836, 228, by_txt, fit_font(FONT_BODY, by_txt, 620, 32), (65, 36, 15), (240, 220, 175), 1)
    draw_outlined_centered(draw, 836, 408, tap_txt, fit_font(FONT_BODY, tap_txt, 680, 26), (95, 62, 28), (240, 220, 175), 1)
    draw_outlined_centered(draw, 836, 480, free_txt, fit_font(FONT_CARTOON, free_txt, 740, 54), (35, 130, 32), (25, 60, 18), 3)
    draw_outlined_centered(draw, 836, 582, warn_txt, fit_font(FONT_BODY, warn_txt, 760, 36), (62, 34, 14), (240, 220, 175), 1, spacing=10)
    draw_outlined_centered(draw, 836, 692, ban_txt, fit_font(FONT_CARTOON, ban_txt, 760, 64), (195, 28, 22), (80, 10, 10), 4)
    draw_outlined_centered(draw, 836, 822, btn_txt, fit_font(FONT_CARTOON, btn_txt, 240, 48), (255, 232, 140), (62, 42, 18), 4)
    return img


def build_pvz_logo(lang: str) -> tuple[Image.Image, Image.Image]:
    """Build images/PvZ_Logo.jpg (700x116 RGB) and images/PvZ_Logo_.png (700x116 RGBA alpha mask)."""
    w, h = 700, 116
    rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(rgba)

    main_txt = "PLANTS vs. ZOMBIES"
    sub_txt = "SHENREN EDITION" if lang == "en" else "BẢN THẦN NHÂN"

    f_main = fit_font(FONT_TITLE, main_txt, 650, 64)
    f_sub = fit_font(FONT_CARTOON, sub_txt, 420, 26)

    # Drop shadow
    draw.text((w // 2 + 3, 44 + 3), main_txt, font=f_main, fill=(0, 0, 0, 210), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 210))
    # Bright PvZ green fill with dark outline
    draw.text((w // 2, 44), main_txt, font=f_main, fill=(112, 235, 62, 255), anchor="mm", stroke_width=5, stroke_fill=(22, 55, 16, 255))
    # Subtitle badge
    draw.text((w // 2 + 2, 92 + 2), sub_txt, font=f_sub, fill=(0, 0, 0, 210), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 210))
    draw.text((w // 2, 92), sub_txt, font=f_sub, fill=(255, 218, 72, 255), anchor="mm", stroke_width=3, stroke_fill=(65, 30, 8, 255))

    rgb = Image.new("RGB", (w, h), (0, 0, 0))
    rgb.paste(rgba, (0, 0), rgba)
    # Alpha mask image: white silhouette on black with alpha
    alpha = rgba.split()[3]
    mask_rgba = Image.merge("RGBA", (alpha, alpha, alpha, alpha))
    return rgb, mask_rgba


def build_store_sign(orig: Image.Image, lang: str) -> Image.Image:
    """Localize images/Store_Sign.png (508x124 RGBA)."""
    img = orig.copy().convert("RGBA")
    patch_rect_fill(img, (72, 6, 462, 112), (42, 62), feather=3)
    draw = ImageDraw.Draw(img)
    if lang == "en":
        l1, l2 = "CRAZY DAVE'S", "TWIDDYDINKIES"
    else:
        l1, l2 = "TẠP HÓA ĐIÊN CUỒNG", "CỦA DAVE"
    draw_outlined_centered(draw, 254, 42, l1, fit_font(FONT_CARTOON, l1, 340, 34), (246, 245, 185), (55, 32, 12), 3)
    draw_outlined_centered(draw, 254, 86, l2, fit_font(FONT_CARTOON, l2, 340, 32), (255, 212, 48), (65, 32, 8), 3)
    return img


def build_almanac_index_back(orig: Image.Image, lang: str) -> Image.Image:
    """Localize images/Almanac_IndexBack.jpg (800x600 RGB) bottom legend."""
    img = orig.copy().convert("RGB")
    patch_rect_fill(img, (20, 442, 780, 586), (760, 445), feather=4)
    draw = ImageDraw.Draw(img)
    if lang == "en":
        title = "Zombie Almanac Guide:"
        body = (
            "Zombie HP is shown as Armor + Body (or Body only if unarmored).\n"
            "When critical, zombies lose their head and drain 60 HP/s while still blocking shots.\n"
            "Armor Type I: Blocks all non-explosive attacks until destroyed.\n"
            "Armor Type II: Bypassed by spikes, splash, piercing, and rear-lane attacks."
        )
    else:
        title = "Hướng dẫn Từ Điển Thây Ma:"
        body = (
            "Máu thây ma hiển thị dạng Giáp + Cơ thể (hoặc chỉ Cơ thể nếu không có giáp).\n"
            "Khi sắp gục, thây ma rụng đầu và tụt 60 HP/giây nhưng vẫn chặn đạn phía trước.\n"
            "Giáp loại I: Chặn mọi sát thương (trừ nổ) cho tới khi bị phá hủy.\n"
            "Giáp loại II: Bị xuyên qua bởi gai, sát thương lan, xuyên thấu và đạn bắn sau lưng."
        )
    draw.text((28, 448), title, font=load_font(FONT_BODY, 17), fill=(155, 24, 18))
    draw.multiline_text((28, 474), body, font=load_font(FONT_BODY, 14), fill=(52, 34, 18), spacing=6)
    return img


def build_flag_progress(orig: Image.Image, lang: str) -> Image.Image:
    """Localize images/FlagMeterLevelProgress.png (86x11 RGBA)."""
    img = orig.copy().convert("RGBA")
    patch_rect_fill(img, (4, 1, 82, 10), (16, 5), feather=0)
    draw = ImageDraw.Draw(img)
    txt = "PROGRESS" if lang == "en" else "TIẾN ĐỘ"
    f = fit_font(FONT_BODY, txt, 76, 9, min_size=7)
    draw.text((43, 5), txt, font=f, fill=(24, 28, 72, 255), anchor="mm")
    return img


def build_zombie_note(size: tuple[int, int], text: str) -> tuple[Image.Image, Image.Image]:
    """Build white-on-black RGB alpha-mask note and solid-black P-mode ink image."""
    w, h = size
    img = Image.new("RGB", (w, h), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    f = fit_font(FONT_CARTOON, text, w - 44, 34, min_size=16)
    draw.multiline_text((w // 2, h // 2), text, font=f, fill=(255, 255, 255), anchor="mm", align="center", spacing=10)
    # In PopCap PvZ, *Black.png is solid black (0) ink, masked by the white-on-black note!
    black = Image.new("L", (w, h), 0).convert("P")
    return img, black


def build_options_menuback(orig: Image.Image, lang: str) -> Image.Image:
    """Localize images/options_menuback.jpg (423x498 RGB) top carved title ('菜單')."""
    img = orig.copy().convert("RGB")
    patch_rect_fill(img, (140, 50, 282, 95), (125, 72), feather=4)
    draw = ImageDraw.Draw(img)
    txt = "OPTIONS" if lang == "en" else "CÀI ĐẶT"
    draw_outlined_centered(draw, 211, 72, txt, fit_font(FONT_TITLE, txt, 150, 30), (42, 42, 52), (145, 148, 168), 1)
    return img


def clean_houseofterror28(orig: Image.Image) -> Image.Image:
    """
    Remove opaque black rectangular boxes baked around the ASCII row (y=0..56)
    of data/HouseofTerror28.png while keeping the white letters and a crisp 2px dark outline.
    """
    img = orig.copy().convert("RGBA")
    px = img.load()
    w, h = img.size
    # In y=0..56, pixels with R,G,B < 15 that are NOT within 2px of a bright pixel (R>120) are background box!
    # Build bright mask on top band y=0..58
    band_h = min(58, h)
    bright = Image.new("L", (w, band_h), 0)
    bpx = bright.load()
    for y in range(band_h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0 and max(r, g, b) > 80:
                bpx[x, y] = 255
    # Dilate bright mask by 2px (5x5 MaxFilter) to preserve clean black outline around letters
    keep_outline = bright.filter(ImageFilter.MaxFilter(5))
    kpx = keep_outline.load()
    for y in range(band_h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0 and max(r, g, b) < 35 and kpx[x, y] == 0:
                px[x, y] = (0, 0, 0, 0)
    return img


def build_banner_red(size: tuple[int, int], text: str) -> Image.Image:
    """Build StartReady / StartSet / StartPlant / FinalWave red outlined PNG."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f = fit_font(FONT_TITLE, text, w - 24, int(h * 0.65), min_size=24)
    draw_outlined_centered(draw, w // 2, h // 2, text, f, (238, 36, 26, 255), (0, 0, 0, 255), stroke_width=6)
    return img


def build_zombies_won(size: tuple[int, int], lang: str) -> Image.Image:
    """Build reanim/ZombiesWon.jpg (564x468 RGB) slimy green horror text on black."""
    w, h = size
    img = Image.new("RGB", (w, h), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    txt = "THE ZOMBIES\nATE YOUR\nBRAINS!" if lang == "en" else "THÂY MA ĐÃ\nĂN NÃO\nCỦA BẠN!"
    f = fit_font(FONT_TITLE, txt, w - 48, 86, min_size=40)
    # Soft green outer glow
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.multiline_text((w // 2, h // 2), txt, font=f, fill=(75, 220, 25), anchor="mm", align="center", spacing=16)
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    img.paste(glow, (0, 0))
    draw = ImageDraw.Draw(img)
    draw.multiline_text((w // 2, h // 2), txt, font=f, fill=(175, 255, 42), anchor="mm", align="center", spacing=16, stroke_width=3, stroke_fill=(38, 120, 12))
    return img


def build_rotated_label(
    orig: Image.Image,
    cover_box: tuple[int, int, int, int],
    sample_pt: tuple[int, int],
    text: str,
    center: tuple[float, float],
    max_w: int,
    max_sz: int,
    fill,
    stroke_fill,
    stroke_w: int = 2,
    angle: float = 0.0,
    font_path: str = FONT_TITLE,
    feather: int = 4,
) -> Image.Image:
    img = orig.copy().convert("RGBA")
    patch_rect_fill(img, cover_box, sample_pt, feather=feather)
    f = fit_font(font_path, text, max_w, max_sz, min_size=10)
    # Render text onto temp transparent layer, rotate, and alpha-composite
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_outlined_centered(d, center[0], center[1], text, f, fill, stroke_fill, stroke_w)
    if angle != 0.0:
        layer = layer.rotate(angle, resample=Image.BICUBIC, center=center)
    img.alpha_composite(layer)
    return img


def build_vase_text(size: tuple[int, int], text: str, highlight: bool) -> Image.Image:
    """Build Options/Help/Quit transparent text overlays (Options1/2, Help1/2, Quit1/2)."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f = fit_font(FONT_CARTOON, text, w - 4, h - 4, min_size=9)
    fill = (255, 232, 72, 255) if highlight else (22, 22, 22, 255)
    stroke = (40, 28, 8, 255) if highlight else (230, 235, 210, 180)
    draw_outlined_centered(draw, w / 2, h / 2, text, f, fill, stroke, 1)
    return img


def build_all(lang: str):
    out_root = OUT_EN if lang == "en" else OUT_VI
    os.makedirs(out_root, exist_ok=True)
    saved = 0

    def save_img(relpath: str, im: Image.Image):
        nonlocal saved
        dst = os.path.join(out_root, relpath.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if relpath.lower().endswith(".jpg"):
            im.convert("RGB").save(dst, format="JPEG", quality=92)
        else:
            im.save(dst, format="PNG")
        saved += 1

    with zipfile.ZipFile(SOURCE_APK) as z:
        gr = zipfile.ZipFile(io.BytesIO(z.read("assets/game-resources.zip")))

        def load(relpath: str) -> Image.Image:
            return Image.open(io.BytesIO(gr.read(relpath)))

        # 1. Play Notice
        save_img("images/ShenrenPlayNotice.png", build_play_notice(load("images/ShenrenPlayNotice.png"), lang))

        # 2. PvZ Logo + Alpha
        logo_rgb, logo_mask = build_pvz_logo(lang)
        save_img("images/PvZ_Logo.jpg", logo_rgb)
        save_img("images/PvZ_Logo_.png", logo_mask)

        # 3. Store Sign
        save_img("images/Store_Sign.png", build_store_sign(load("images/Store_Sign.png"), lang))

        # 4. Almanac Index Back
        save_img("images/Almanac_IndexBack.jpg", build_almanac_index_back(load("images/Almanac_IndexBack.jpg"), lang))

        # 5. Flag Meter Level Progress
        save_img("images/FlagMeterLevelProgress.png", build_flag_progress(load("images/FlagMeterLevelProgress.png"), lang))

        # 6. Zombie Notes (7 notes + 7 Black masks)
        notes = {
            ("images/ZombieNote1.png", "images/ZombieNoteBlack1.png"): (
                "Hello,\nWe are about to launch\nan all-out attack\non your house.\n\nSincerely,\nthe Zombies"
                if lang == "en"
                else "Xin chào,\nChúng tôi sắp tổng tấn công\nvào ngôi nhà của bạn.\n\nTrân trọng,\nBầy Thây Ma"
            ),
            ("images/ZombieNote2.png", "images/ZombieNoteBlack2.png"): (
                "Hello,\nWe are coming to\nyour house tonight\nfor a midnight snack.\n\nSincerely,\nthe Zombies"
                if lang == "en"
                else "Xin chào,\nTối nay chúng tôi sẽ\nghé nhà bạn ăn khuya.\n\nTrân trọng,\nBầy Thây Ma"
            ),
            ("images/ZombieNote3.png", "images/ZombieNoteBlack3.png"): (
                "Hello,\nWe heard you were\nhaving a pool party.\nWe'll be right over!\n\nSincerely,\nthe Zombies"
                if lang == "en"
                else "Xin chào,\nNghe nói bạn mở tiệc\nhồ bơi. Chúng tôi\nsẽ ghé ngay đây!\n\nTrân trọng,\nBầy Thây Ma"
            ),
            ("images/ZombieNote4.png", "images/ZombieNoteBlack4.png"): (
                "Hello,\nWe are going to\ncome over tonight\nin the fog.\n\nSincerely,\nthe Zombies"
                if lang == "en"
                else "Xin chào,\nTối nay chúng tôi sẽ\nđến trong màn sương mù.\n\nTrân trọng,\nBầy Thây Ma"
            ),
            ("images/Zombiefinalnote.png", "images/ZombieFinalNoteBlack.png"): (
                "Hello,\nWe're coming to eat\nyour brains on the roof!\nPrepare to meet Dr. Zomboss!\n\nSincerely,\nthe Zombies"
                if lang == "en"
                else "Xin chào,\nChúng tôi lên mái nhà\năn não bạn đây!\nHãy gặp Tiến sĩ Zomboss!\n\nTrân trọng,\nBầy Thây Ma"
            ),
            ("images/ZombieNoteHelp.png", "images/ZombieNoteHelpBlack.png"): (
                "PvZ GAME HELP\nWhen the zombies show up,\njust sit back and do nothing.\nWhen they walk into your house,\nyou win!\n- This help brought to you\nby the Zombies"
                if lang == "en"
                else "HƯỚNG DẪN CHƠI PvZ\nKhi thây ma xuất hiện,\ncứ ngồi yên đừng làm gì cả.\nKhi chúng bước vào nhà bạn,\nbạn sẽ thắng!\n- Hướng dẫn này do\nThây Ma tài trợ"
            ),
            ("images/Credits_ZombieNote.png", "images/Credits_ZombieNoteBlack.png"): (
                "Thank you for playing\nPvZ: Shenren Edition!\nOriginal mod by Lingfeng-_-\n(Bilibili).\nEN/VI Localization by Heagon.\n\nSincerely,\nthe Zombies"
                if lang == "en"
                else "Cảm ơn bạn đã chơi\nPvZ: Bản Thần Nhân!\nMod gốc bởi Lingfeng-_-\n(Bilibili).\nViệt hóa & Anh hóa: Heagon.\n\nTrân trọng,\nBầy Thây Ma"
            ),
        }
        for (p_note, p_black), txt in notes.items():
            sz = load(p_note).size
            im_note, im_black = build_zombie_note(sz, txt)
            save_img(p_note, im_note)
            save_img(p_black, im_black)

        # 7. Battle banners
        save_img("reanim/StartReady.png", build_banner_red(load("reanim/StartReady.png").size, "READY..." if lang == "en" else "CHUẨN BỊ..."))
        save_img("reanim/StartSet.png", build_banner_red(load("reanim/StartSet.png").size, "SET..." if lang == "en" else "SẴN SÀNG..."))
        save_img("reanim/StartPlant.png", build_banner_red(load("reanim/StartPlant.png").size, "PLANT!" if lang == "en" else "TRỒNG!"))
        save_img("reanim/FinalWave.png", build_banner_red(load("reanim/FinalWave.png").size, "FINAL WAVE!" if lang == "en" else "ĐỢT CUỐI!"))
        save_img("reanim/ZombiesWon.jpg", build_zombies_won(load("reanim/ZombiesWon.jpg").size, lang))

        # 8. SelectorScreen Wood Signs
        ws1 = build_rotated_label(
            load("reanim/SelectorScreen_WoodSign1.png"),
            (55, 68, 250, 96), (38, 82),
            "Welcome back, friend!" if lang == "en" else "Chào mừng trở lại!",
            (150, 82), 200, 18, (118, 238, 42, 255), (28, 52, 12, 255), 2, 0.0, FONT_CARTOON, feather=3
        )
        save_img("reanim/SelectorScreen_WoodSign1.png", ws1)

        for p_ws2, pressed in [("reanim/SelectorScreen_WoodSign2.png", False), ("reanim/SelectorScreen_WoodSign2_press.png", True)]:
            ws2 = build_rotated_label(
                load(p_ws2),
                (16, 4, 276, 58), (22, 36),
                "Not you? Tap here!" if lang == "en" else "Đổi hồ sơ? Chạm đây!",
                (148, 34), 210, 18,
                (255, 232, 140, 255) if pressed else (238, 232, 210, 255),
                (45, 28, 12, 255), 2, 0.0, FONT_CARTOON, feather=3
            )
            save_img(p_ws2, ws2)

        # 9. SelectorScreen Gravestone Mode Buttons (normal + highlight)
        # Note PopCap's classic filename swap:
        #   Survival_button     = Slot 2 (Mini-Games / 玩玩小游戏)
        #   Challenges_button   = Slot 3 (Puzzle / 解谜模式)
        #   Vasebreaker_button  = Slot 4 (Survival / 生存模式)
        stone_defs = [
            ("reanim/SelectorScreen_Adventure_button.png", "reanim/SelectorScreen_Adventure_highlight.png",
             (20, 10, 314, 92), (16, 48), "ADVENTURE" if lang == "en" else "PHIÊU LƯU", (166, 48), 265, 42, -3.5, True),
            ("reanim/SelectorScreen_StartAdventure_Button1.png", "reanim/SelectorScreen_StartAdventure_Highlight.png",
             (22, 22, 312, 118), (16, 65), "START\nADVENTURE" if lang == "en" else "BẮT ĐẦU\nPHIÊU LƯU", (166, 70), 265, 36, -3.5, False),
            ("reanim/SelectorScreen_Survival_button.png", "reanim/SelectorScreen_Survival_highlight.png",
             (18, 16, 298, 112), (16, 60), "MINI-GAMES" if lang == "en" else "MINI-GAME", (158, 64), 245, 40, -7.0, False),
            ("reanim/SelectorScreen_Challenges_button.png", "reanim/SelectorScreen_Challenges_highlight.png",
             (18, 14, 270, 102), (16, 55), "PUZZLE" if lang == "en" else "GIẢI ĐỐ", (144, 58), 225, 38, -5.0, False),
            ("reanim/SelectorScreen_Vasebreaker_button.png", "reanim/SelectorScreen_vasebreaker_highlight.png",
             (18, 14, 252, 102), (16, 55), "SURVIVAL" if lang == "en" else "SINH TỒN", (135, 58), 210, 40, -6.0, False),
        ]
        for p_norm, p_hi, cbox, spt, label, ctr, mw, msz, ang, has_lvl in stone_defs:
            for p_btn, is_hi in [(p_norm, False), (p_hi, True)]:
                orig_btn = load(p_btn).convert("RGBA")
                fill = (160, 255, 110, 255) if is_hi else (24, 24, 30, 255)
                stroke = (20, 60, 16, 255) if is_hi else (130, 134, 152, 200)
                out_btn = build_rotated_label(orig_btn, cbox, spt, label, ctr, mw, msz, fill, stroke, 2, ang, FONT_TITLE, feather=5)
                if has_lvl:
                    # Also localize "关卡" inside the small black level plaque at bottom
                    patch_rect_fill(out_btn, (108, 86, 146, 106), (150, 96), feather=1)
                    d2 = ImageDraw.Draw(out_btn)
                    lvl_lbl = "LVL" if lang == "en" else "MÀN"
                    d2.text((126, 96), lvl_lbl, font=load_font(FONT_BODY, 11), fill=(245, 245, 245, 255), anchor="mm")
                save_img(p_btn, out_btn)

        # 10. SelectorScreen_BG_Right.jpg ("汉化第二版" carved stone at x=328..442, y=368..418)
        bg_r = load("reanim/SelectorScreen_BG_Right.jpg").convert("RGB")
        patch_rect_fill(bg_r, (328, 368, 444, 418), (336, 360), feather=4)
        save_img("reanim/SelectorScreen_BG_Right.jpg", bg_r)

        # 11. Bottom Main Menu Icons (ZenGarden, Almanac, Store, Options, Help, Quit)
        for p_zg, is_hi in [("images/SelectorScreen_ZenGarden.png", False), ("images/SelectorScreen_ZenGardenHighlight.png", True)]:
            im = build_rotated_label(
                load(p_zg), (44, 72, 122, 126), (52, 66),
                "ZEN\nGARDEN" if lang == "en" else "VƯỜN\nTHIỀN",
                (83, 99), 74, 17,
                (255, 240, 120, 255) if is_hi else (245, 250, 245, 255),
                (10, 45, 38, 255), 2, 0.0, FONT_CARTOON, feather=3
            )
            save_img(p_zg, im)

        for p_al, is_hi in [("images/SelectorScreen_Almanac.png", False), ("images/SelectorScreen_AlmanacHighlight.png", True)]:
            im = build_rotated_label(
                load(p_al), (22, 22, 82, 72), (50, 18),
                "ALMANAC" if lang == "en" else "TỪ ĐIỂN",
                (52, 46), 58, 14,
                (255, 220, 72, 255) if is_hi else (110, 32, 18, 255),
                (235, 215, 175, 220), 1, -12.0, FONT_CARTOON, feather=3
            )
            save_img(p_al, im)

        for p_st, is_hi in [("images/SelectorScreen_Store.png", False), ("images/SelectorScreen_StoreHighlight.png", True)]:
            im = build_rotated_label(
                load(p_st), (62, 18, 122, 68), (92, 14),
                "SHOP" if lang == "en" else "TIỆM",
                (92, 42), 54, 18,
                (255, 220, 60, 255) if is_hi else (45, 32, 24, 255),
                (240, 232, 210, 220), 1, 8.0, FONT_CARTOON, feather=2
            )
            save_img(p_st, im)

        save_img("images/SelectorScreen_Options1.png", build_vase_text(load("images/SelectorScreen_Options1.png").size, "OPTIONS" if lang == "en" else "CÀI ĐẶT", False))
        save_img("images/SelectorScreen_Options2.png", build_vase_text(load("images/SelectorScreen_Options2.png").size, "OPTIONS" if lang == "en" else "CÀI ĐẶT", True))
        save_img("images/SelectorScreen_Help1.png", build_vase_text(load("images/SelectorScreen_Help1.png").size, "HELP" if lang == "en" else "TRỢ GIÚP", False))
        save_img("images/SelectorScreen_Help2.png", build_vase_text(load("images/SelectorScreen_Help2.png").size, "HELP" if lang == "en" else "TRỢ GIÚP", True))
        save_img("images/SelectorScreen_Quit1.png", build_vase_text(load("images/SelectorScreen_Quit1.png").size, "QUIT" if lang == "en" else "THOÁT", False))
        save_img("images/SelectorScreen_Quit2.png", build_vase_text(load("images/SelectorScreen_Quit2.png").size, "QUIT" if lang == "en" else "THOÁT", True))

        # 12. Options Menu Background ("菜單" -> OPTIONS / CÀI ĐẶT)
        save_img("images/options_menuback.jpg", build_options_menuback(load("images/options_menuback.jpg"), lang))

        # 13. Clean opaque black boxes around ASCII row in data/HouseofTerror28.png
        save_img("data/HouseofTerror28.png", clean_houseofterror28(load("data/HouseofTerror28.png")))

        # 14. Zen Garden Shop Key Button (109x57 RGBA)
        for p_zsb, is_hi in [("images/zenshopbutton.png", False), ("images/zenshopbutton_highlight.png", True)]:
            im = build_rotated_label(
                load(p_zsb), (46, 6, 102, 46), (52, 10),
                "SHOP" if lang == "en" else "TIỆM",
                (75, 25), 52, 18,
                (255, 220, 60, 255) if is_hi else (40, 28, 22, 255),
                (240, 232, 210, 220), 1, 0.0, FONT_CARTOON, feather=2
            )
            save_img(p_zsb, im)

        # 15. Crazy Dave's Shop Prev/Next Tail-Light Buttons (96x75 & 136x83 RGBA)
        for p_btn, label, cbox, spt, ctr, mw, is_hi, is_dis in [
            ("images/Store_PrevButton.png", "PREV" if lang == "en" else "TRƯỚC", (8, 4, 88, 34), (48, 38), (48, 20), 76, False, False),
            ("images/Store_PrevButtonHighlight.png", "PREV" if lang == "en" else "TRƯỚC", (8, 4, 88, 34), (48, 38), (48, 20), 76, True, False),
            ("images/Store_PrevButtonDisabled.png", "PREV" if lang == "en" else "TRƯỚC", (8, 4, 88, 34), (48, 38), (48, 20), 76, False, True),
            ("images/Store_NextButton.png", "NEXT" if lang == "en" else "SAU", (20, 6, 118, 38), (68, 42), (68, 22), 92, False, False),
            ("images/Store_NextButtonHighlight.png", "NEXT" if lang == "en" else "SAU", (20, 6, 118, 38), (68, 42), (68, 22), 92, True, False),
            ("images/Store_NextButtonDisabled.png", "NEXT" if lang == "en" else "SAU", (20, 6, 118, 38), (68, 42), (68, 22), 92, False, True),
        ]:
            fill = (165, 130, 120, 220) if is_dis else ((255, 245, 150, 255) if is_hi else (245, 200, 145, 255))
            stroke = (80, 12, 10, 255)
            im = build_rotated_label(load(p_btn), cbox, spt, label, ctr, mw, 20, fill, stroke, 2, 0.0, FONT_CARTOON, feather=2)
            save_img(p_btn, im)

    print(f"build_textures[{lang}]: generated {saved} localized textures in {out_root}")
    assert saved == 61, f"Expected 61 textures, got {saved}"


if __name__ == "__main__":
    build_all("en")
    build_all("vi")
