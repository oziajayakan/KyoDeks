"""Membuat aset grafis untuk iklan Kyodeks (UI mockup, kartu fitur, ikon)."""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
OUT = os.path.join(BASE, "render")
os.makedirs(OUT, exist_ok=True)

WALL_DIR = r"C:\Users\mifta\OneDrive\Gambar\walpaper\mp4"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_LIGHT = r"C:\Windows\Fonts\segoeuil.ttf"

LAKE = (74, 108, 247)
LAKE2 = (123, 92, 255)
NAVY = (14, 16, 34)
TEXT = (242, 244, 255)
MUTED = (196, 201, 232)

WALLS = {
    "c": (os.path.join(WALL_DIR, "c.mp4"), 4.0, "Neon Train"),
    "monochrome": (os.path.join(WALL_DIR, "monochrome-midnight-horizon-stars-moewalls-com.mp4"), 3.0, "Monochrome Midnight"),
    "assassin": (os.path.join(WALL_DIR, "assassin-anime-girl-moewalls-com.mp4"), 2.0, "Scarlet Blade"),
    "electro": (os.path.join(WALL_DIR, "electro-dragon-tenshukaku-genshin-impact-moewalls-com.mp4"), 1.5, "Electric Dragon"),
    "minecraft": (os.path.join(WALL_DIR, "minecraft-night-sky-moewalls-com.mp4"), 3.0, "Night Shore"),
    "a": (os.path.join(WALL_DIR, "a.mp4"), 3.0, "Blue Horizon"),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def cover_crop(im, w, h, focus_x=0.5, focus_y=0.5):
    im = im.convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = int((nw - w) * focus_x)
    top = int((nh - h) * focus_y)
    return im.crop((left, top, left + w, top + h))


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def paste_rounded(dst, src, box, radius):
    x, y, w, h = box
    im = cover_crop(src, w, h) if src.size[0] / src.size[1] != w / h else src.convert("RGBA")
    if im.mode == "RGB":
        im = im.convert("RGBA")
    mask = rounded_mask((w, h), radius)
    dst.paste(im, (x, y), mask)


def frame_rgba(path, t, w, h, focus_x=0.5, focus_y=0.5):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return Image.new("RGB", (w, h), (20, 24, 60))
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    return cover_crop(Image.fromarray(rgb), w, h, focus_x, focus_y)


def vertical_gradient(w, h, c1, c2):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    c1 = np.array(c1, dtype=np.float32)[None, None, :]
    c2 = np.array(c2, dtype=np.float32)[None, None, :]
    arr = c1 * (1 - t) + c2 * t
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def draw_centered(d, cx, cy, text, fnt, fill):
    box = d.textbbox((0, 0), text, font=fnt)
    d.text((cx - (box[2] - box[0]) / 2 - box[0], cy - (box[3] - box[1]) / 2 - box[1]), text, font=fnt, fill=fill)


def draw_shadow_text(img, xy, text, fnt, fill, shadow=(0, 0, 0, 180), blur=6, offset=(0, 3)):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((xy[0] + offset[0], xy[1] + offset[1]), text, font=fnt, fill=shadow)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)
    ImageDraw.Draw(img).text(xy, text, font=fnt, fill=fill)


def load_logo(size):
    im = Image.open(os.path.join(BASE, "logo.png")).convert("RGBA").resize((size, size), Image.LANCZOS)
    mask = rounded_mask((size, size), int(size * 0.22))
    im.putalpha(mask)
    return im


def make_logo_asset():
    logo = load_logo(512)
    # tepi tipis kebiruan
    edge = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(edge)
    d.rounded_rectangle((2, 2, 509, 509), radius=112, outline=(170, 185, 255, 150), width=4)
    edge = edge.filter(ImageFilter.GaussianBlur(1.2))
    logo = Image.alpha_composite(logo, edge)
    logo.save(os.path.join(OUT, "logo_round.png"))


def draw_icon_glyph(d, kind, cx, cy, size, color):
    """Ikon garis sederhana untuk desktop mockup."""
    s = size / 2
    lw = max(2, int(size * 0.09))
    if kind == "folder":
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.45, cx + s * 0.5, cy - s * 0.18), radius=3, fill=color)
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.32, cx + s * 0.85, cy + s * 0.65), radius=6, outline=color, width=lw)
    elif kind == "browser":
        d.ellipse((cx - s * 0.72, cy - s * 0.72, cx + s * 0.72, cy + s * 0.72), outline=color, width=lw)
        d.ellipse((cx - s * 0.32, cy - s * 0.72, cx + s * 0.32, cy + s * 0.72), outline=color, width=lw)
        d.line((cx - s * 0.7, cy, cx + s * 0.7, cy), fill=color, width=lw)
    elif kind == "music":
        d.ellipse((cx - s * 0.7, cy + s * 0.15, cx - s * 0.15, cy + s * 0.65), outline=color, width=lw)
        d.ellipse((cx + s * 0.05, cy - s * 0.05, cx + s * 0.6, cy + s * 0.45), outline=color, width=lw)
        d.line((cx - s * 0.2, cy + s * 0.35, cx - s * 0.2, cy - s * 0.55), fill=color, width=lw)
        d.line((cx + s * 0.55, cy + s * 0.2, cx + s * 0.55, cy - s * 0.7), fill=color, width=lw)
        d.line((cx - s * 0.2, cy - s * 0.55, cx + s * 0.55, cy - s * 0.7), fill=color, width=lw)
    elif kind == "video":
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.62, cx + s * 0.8, cy + s * 0.62), radius=8, outline=color, width=lw)
        d.polygon([(cx - s * 0.18, cy - s * 0.3), (cx - s * 0.18, cy + s * 0.3), (cx + s * 0.35, cy)], fill=color)
    elif kind == "photo":
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.65, cx + s * 0.8, cy + s * 0.65), radius=8, outline=color, width=lw)
        d.ellipse((cx - s * 0.5, cy - s * 0.4, cx - s * 0.2, cy - s * 0.1), fill=color)
        d.line((cx - s * 0.65, cy + s * 0.45, cx - s * 0.1, cy - s * 0.1, cx + s * 0.25, cy + s * 0.25, cx + s * 0.5, cy + s * 0.05, cx + s * 0.75, cy + s * 0.45), fill=color, width=lw)
    elif kind == "notes":
        d.rounded_rectangle((cx - s * 0.62, cy - s * 0.78, cx + s * 0.62, cy + s * 0.78), radius=7, outline=color, width=lw)
        for k in (-0.35, 0.0, 0.35):
            d.line((cx - s * 0.33, cy + s * k, cx + s * 0.35, cy + s * k), fill=color, width=max(2, lw - 1))
    elif kind == "pc":
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.62, cx + s * 0.8, cy + s * 0.35), radius=6, outline=color, width=lw)
        d.line((cx, cy + s * 0.35, cx, cy + s * 0.65), fill=color, width=lw)
        d.line((cx - s * 0.45, cy + s * 0.68, cx + s * 0.45, cy + s * 0.68), fill=color, width=lw)
    else:  # trash
        d.line((cx - s * 0.6, cy - s * 0.45, cx + s * 0.6, cy - s * 0.45), fill=color, width=lw)
        d.line((cx - s * 0.2, cy - s * 0.65, cx + s * 0.2, cy - s * 0.65), fill=color, width=lw)
        d.line((cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy - s * 0.45), fill=color, width=lw)
        d.polygon([(cx - s * 0.5, cy - s * 0.35), (cx + s * 0.5, cy - s * 0.35), (cx + s * 0.38, cy + s * 0.7), (cx - s * 0.38, cy + s * 0.7)], outline=color, width=lw)
        d.line((cx - s * 0.15, cy, cx - s * 0.15, cy + s * 0.45), fill=color, width=lw)
        d.line((cx + s * 0.15, cy, cx + s * 0.15, cy + s * 0.45), fill=color, width=lw)


def make_desktop_overlay():
    w, h = 980, 551
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    f_label = font(FONT_SEMI, 12)
    glyphs = ["pc", "folder", "browser", "music", "video", "photo", "notes", "trash"]
    labels = ["PC", "Folder", "Browser", "Musik", "Video", "Foto", "Catatan", "Sampah"]
    for i, kind in enumerate(glyphs):
        col = i // 4
        row = i % 4
        cx = 38 + col * 86
        cy = 46 + row * 104
        d.rounded_rectangle((cx - 25, cy - 25, cx + 25, cy + 25), radius=12, fill=(10, 14, 36, 80), outline=(255, 255, 255, 70), width=1)
        draw_icon_glyph(d, kind, cx, cy, 27, (244, 247, 255, 235))
        box = d.textbbox((0, 0), labels[i], font=f_label)
        tw = box[2] - box[0]
        draw_shadow_text(img, (cx - tw / 2, cy + 31), labels[i], f_label, (255, 255, 255, 235), shadow=(0, 0, 0, 200), blur=3, offset=(0, 1))
    # taskbar
    bar = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar, "RGBA")
    bd.rounded_rectangle((10, h - 50, w - 10, h - 8), radius=18, fill=(8, 10, 26, 190), outline=(180, 195, 255, 45), width=1)
    # start buttons (4 squares)
    for dx, dy in [(0, 0), (9, 0), (0, 9), (9, 9)]:
        bd.rounded_rectangle((32 + dx, h - 37 + dy, 40 + dx, h - 29 + dy), radius=2, fill=(90, 150, 255, 240))
    # search pill
    bd.rounded_rectangle((64, h - 41, 250, h - 17), radius=12, fill=(255, 255, 255, 22), outline=(255, 255, 255, 45), width=1)
    bd.ellipse((76, h - 35, 88, h - 23), outline=(220, 228, 255, 210), width=2)
    bd.line((86, h - 25, 91, h - 20), fill=(220, 228, 255, 210), width=2)
    f_small = font(FONT_REG, 12)
    bd.text((98, h - 35), "Cari", font=f_small, fill=(220, 228, 255, 190))
    # app dots
    for i, col in enumerate([(74, 108, 247), (236, 120, 160), (90, 200, 190), (247, 180, 80)]):
        x = 286 + i * 38
        bd.rounded_rectangle((x, h - 37, x + 18, h - 19), radius=5, fill=(*col, 220))
        bd.line((x + 4, h - 11, x + 14, h - 11), fill=(*col, 200), width=2)
    # tray
    f_time = font(FONT_SEMI, 13)
    tb = bd.textbbox((0, 0), "21:45", font=f_time)
    bd.text((w - 34 - (tb[2] - tb[0]), h - 36), "21:45", font=f_time, fill=(242, 244, 255, 230))
    bd.ellipse((w - 78, h - 32, w - 68, h - 22), outline=(220, 228, 255, 200), width=2)
    bd.rounded_rectangle((w - 108, h - 33, w - 92, h - 21), radius=3, outline=(220, 228, 255, 200), width=2)
    bd.rounded_rectangle((w - 90, h - 29, w - 88, h - 25), radius=1, fill=(220, 228, 255, 200))
    img = Image.alpha_composite(img, bar)
    img.save(os.path.join(OUT, "desktop_overlay.png"))


def make_ui(active_key, filename):
    W, H = 1920, 1200
    keys = ["c", "monochrome", "assassin", "electro", "minecraft", "a"]
    active_idx = keys.index(active_key)
    active_path, active_t, active_title = WALLS[active_key]
    # background wallpaper dalam window
    bg = frame_rgba(active_path, active_t, W, H)
    bg = bg.filter(ImageFilter.GaussianBlur(22))
    img = bg.convert("RGBA")
    img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (7, 9, 24, 212)))

    def layer():
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # side panel
    l = layer()
    d = ImageDraw.Draw(l, "RGBA")
    d.rounded_rectangle((28, 28, 376, 1172), radius=34, fill=(12, 14, 32, 180), outline=(160, 175, 255, 48), width=2)
    img = Image.alpha_composite(img, l)

    # logo + brand
    logo = load_logo(94)
    img.alpha_composite(logo, (58, 58))
    d = ImageDraw.Draw(img, "RGBA")
    d.text((170, 68), "Kyodeks", font=font(FONT_BOLD, 46), fill=(245, 247, 255, 255))
    d.text((172, 124), "Wallpaper hidup", font=font(FONT_REG, 23), fill=(196, 201, 232, 220))

    # nav
    nav_items = [("Beranda", "home"), ("Library", "grid"), ("Tambah", "plus"), ("Pengaturan", "sliders")]
    y = 218
    for label, kind in nav_items:
        active = label == "Beranda"
        l = layer()
        d = ImageDraw.Draw(l, "RGBA")
        fill = (74, 108, 247, 95) if active else (255, 255, 255, 10)
        outline = (120, 150, 255, 130) if active else (255, 255, 255, 24)
        d.rounded_rectangle((52, y, 352, y + 78), radius=22, fill=fill, outline=outline, width=2)
        ic = (235, 240, 255, 255) if active else (196, 201, 232, 220)
        cx, cy = 92, y + 39
        if kind == "home":
            d.polygon([(cx, cy - 16), (cx - 20, cy + 1), (cx - 15, cy + 1), (cx - 15, cy + 17), (cx - 4, cy + 17), (cx - 4, cy + 5), (cx + 4, cy + 5), (cx + 4, cy + 17), (cx + 15, cy + 17), (cx + 15, cy + 1), (cx + 20, cy + 1)], fill=ic)
        elif kind == "grid":
            for gx in (cx - 18, cx + 3):
                for gy in (cy - 18, cy + 3):
                    d.rounded_rectangle((gx, gy, gx + 15, gy + 15), radius=4, outline=ic, width=3)
        elif kind == "plus":
            d.line((cx - 15, cy, cx + 15, cy), fill=ic, width=4)
            d.line((cx, cy - 15, cx, cy + 15), fill=ic, width=4)
        else:
            for k, off in enumerate((-12, 0, 12)):
                d.line((cx - 18, cy + off, cx + 18, cy + off), fill=ic, width=3)
                kx = cx - 8 if k != 1 else cx + 7
                d.ellipse((kx - 5, cy + off - 5, kx + 5, cy + off + 5), fill=(14, 16, 34, 255), outline=ic, width=3)
        img = Image.alpha_composite(img, l)
        d = ImageDraw.Draw(img, "RGBA")
        d.text((132, y + 22), label, font=font(FONT_SEMI, 30), fill=(245, 247, 255, 255) if active else (196, 201, 232, 230))
        y += 92

    # kartu status bawah sidebar
    l = layer()
    d = ImageDraw.Draw(l, "RGBA")
    d.rounded_rectangle((52, 986, 352, 1144), radius=26, fill=(255, 255, 255, 12), outline=(160, 175, 255, 46), width=2)
    img = Image.alpha_composite(img, l)
    thumb = frame_rgba(active_path, active_t, 112, 78)
    paste_rounded(img, thumb, (70, 1012, 112, 78), 14)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((204, 1022, 218, 1036), fill=(82, 224, 160, 255))
    d.text((228, 1015), "Aktif", font=font(FONT_SEMI, 26), fill=(235, 245, 255, 255))
    d.text((204, 1058), active_title if len(active_title) < 17 else active_title[:16] + "…", font=font(FONT_REG, 21), fill=(196, 201, 232, 225))
    d.text((204, 1090), "Tanpa suara", font=font(FONT_REG, 20), fill=(150, 160, 200, 220))

    # hero
    hx, hy, hw, hh = 404, 30, 1486, 432
    hero = frame_rgba(active_path, active_t, hw, hh)
    l = layer()
    d = ImageDraw.Draw(l, "RGBA")
    # gradient bawah hero
    grad = np.zeros((hh, hw, 4), dtype=np.uint8)
    alpha = (np.linspace(0, 210, 220) ** 1.2).astype(np.uint8)
    grad[hh - 220 :, :, 3] = alpha[:, None]
    grad[hh - 220 :, :, 0:3] = 2
    hero_rgba = hero.convert("RGBA")
    hero_rgba.alpha_composite(Image.fromarray(grad, "RGBA"))
    mask = rounded_mask((hw, hh), 34)
    img.paste(hero_rgba, (hx, hy), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((hx, hy, hx + hw - 1, hy + hh - 1), radius=34, outline=(210, 220, 255, 55), width=3)
    # badge aktif
    l = layer()
    d = ImageDraw.Draw(l, "RGBA")
    d.rounded_rectangle((hx + 28, hy + 28, hx + 228, hy + 82), radius=27, fill=(74, 108, 247, 225))
    img = Image.alpha_composite(img, l)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((hx + 48, hy + 49, hx + 64, hy + 65), fill=(255, 255, 255, 255))
    d.text((hx + 76, hy + 40), "SEDANG TAMPIL", font=font(FONT_BOLD, 21), fill=(255, 255, 255, 255))
    # badge kanan
    l = layer()
    d = ImageDraw.Draw(l, "RGBA")
    d.rounded_rectangle((hx + hw - 216, hy + 28, hx + hw - 28, hy + 82), radius=27, fill=(8, 10, 26, 150), outline=(255, 255, 255, 60), width=2)
    img = Image.alpha_composite(img, l)
    d = ImageDraw.Draw(img, "RGBA")
    draw_centered(d, hx + hw - 122, hy + 55, "4K • 60 FPS", font(FONT_SEMI, 23), (240, 244, 255, 245))
    draw_shadow_text(img, (hx + 34, hy + hh - 128), active_title, font(FONT_BOLD, 54), (255, 255, 255, 255), shadow=(0, 0, 0, 220), blur=7, offset=(0, 3))
    d = ImageDraw.Draw(img, "RGBA")
    d.text((hx + 38, hy + hh - 62), "Sedang terpasang di desktop", font=font(FONT_REG, 27), fill=(235, 240, 255, 225))

    # header grid + search
    d = ImageDraw.Draw(img, "RGBA")
    d.text((410, 500), "Koleksi wallpaper", font=font(FONT_BOLD, 36), fill=(245, 247, 255, 255))
    l = layer()
    d = ImageDraw.Draw(l, "RGBA")
    d.rounded_rectangle((1500, 488, 1888, 552), radius=28, fill=(255, 255, 255, 16), outline=(160, 175, 255, 55), width=2)
    d.ellipse((1527, 508, 1547, 528), outline=(196, 201, 232, 220), width=3)
    d.line((1544, 525, 1553, 534), fill=(196, 201, 232, 220), width=3)
    img = Image.alpha_composite(img, l)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((1568, 508), "Cari wallpaper...", font=font(FONT_REG, 24), fill=(170, 180, 220, 220))

    # grid
    gw, gh, gap = 460, 246, 28
    for i, key in enumerate(keys):
        row, col = divmod(i, 3)
        x = 408 + col * (gw + gap)
        y = 566 + row * 306
        path, tt, title = WALLS[key]
        thumb = frame_rgba(path, tt, gw, gh)
        paste_rounded(img, thumb, (x, y, gw, gh), 22)
        d = ImageDraw.Draw(img, "RGBA")
        active = i == active_idx
        if active:
            d.rounded_rectangle((x - 2, y - 2, x + gw + 1, y + gh + 1), radius=24, outline=(74, 108, 247, 255), width=7)
            l = layer()
            dd = ImageDraw.Draw(l, "RGBA")
            dd.rounded_rectangle((x + 16, y + 16, x + 122, y + 58), radius=21, fill=(74, 108, 247, 240))
            img = Image.alpha_composite(img, l)
            d = ImageDraw.Draw(img, "RGBA")
            draw_centered(d, x + 69, y + 37, "AKTIF", font(FONT_BOLD, 19), (255, 255, 255, 255))
        else:
            d.rounded_rectangle((x, y, x + gw - 1, y + gh - 1), radius=22, outline=(200, 215, 255, 50), width=2)
        d.text((x + 2, y + gh + 12), title, font=font(FONT_SEMI, 25), fill=(122, 150, 255, 255) if active else (242, 244, 255, 245))
    # frame keseluruhan
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((1, 1, W - 2, H - 2), radius=40, outline=(190, 205, 255, 70), width=3)
    img = img.resize((960, 600), Image.LANCZOS)
    img.save(os.path.join(OUT, filename))


def make_feature_cards():
    logos = [
        ("01", "Hemat Baterai", ["Otomatis berhenti saat", "baterai lemah."], "battery"),
        ("02", "Mode Layar Penuh", ["Jeda saat kamu main game", "atau sedang menonton."], "screen"),
        ("03", "Mulai Otomatis", ["Langsung aktif saat", "Windows menyala."], "power"),
    ]
    w, h = 920, 250
    for idx, (num, title, lines, kind) in enumerate(logos, 1):
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        # subtle glass card
        d.rounded_rectangle((1, 1, w - 2, h - 2), radius=40, fill=(12, 15, 38, 205), outline=(160, 178, 255, 72), width=2)
        # top highlight line
        d.arc((30, 1, w - 30, 80), 200, 340, fill=(255, 255, 255, 45), width=2)
        # nomor samar
        d.text((w - 48, 22), num, font=font(FONT_BOLD, 66), fill=(170, 185, 255, 26), anchor="ra")
        # ikon lingkaran gradien
        cs = 148
        cx, cy = 138, h // 2
        grad = Image.new("RGBA", (cs, cs))
        arr = np.zeros((cs, cs, 4), dtype=np.uint8)
        yy, xx = np.mgrid[0:cs, 0:cs].astype(np.float32) / (cs - 1)
        t = (xx * 0.45 + yy * 0.55)
        arr[..., 0] = (74 * (1 - t) + 123 * t).astype(np.uint8)
        arr[..., 1] = (108 * (1 - t) + 92 * t).astype(np.uint8)
        arr[..., 2] = (247 * (1 - t) + 255 * t).astype(np.uint8)
        arr[..., 3] = 255
        grad = Image.fromarray(arr, "RGBA")
        grad.putalpha(rounded_mask((cs, cs), cs // 2))
        # glow
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse((cx - 84, cy - 84, cx + 84, cy + 84), fill=(74, 108, 247, 120))
        glow = glow.filter(ImageFilter.GaussianBlur(26))
        img = Image.alpha_composite(img, glow)
        img.alpha_composite(grad, (cx - cs // 2, cy - cs // 2))
        d = ImageDraw.Draw(img, "RGBA")
        col = (255, 255, 255, 255)
        lw = 7
        if kind == "battery":
            d.rounded_rectangle((cx - 40, cy - 25, cx + 31, cy + 25), radius=8, outline=col, width=lw)
            d.rounded_rectangle((cx + 37, cy - 10, cx + 45, cy + 10), radius=4, fill=col)
            for k in range(3):
                d.rounded_rectangle((cx - 26 + k * 18, cy - 12, cx - 14 + k * 18, cy + 12), radius=5, fill=col)
        elif kind == "screen":
            d.rounded_rectangle((cx - 42, cy - 31, cx + 42, cy + 25), radius=7, outline=col, width=lw)
            d.line((cx, cy + 27, cx, cy + 39), fill=col, width=lw)
            d.line((cx - 21, cy + 41, cx + 21, cy + 41), fill=col, width=lw)
            # panah keluar (mode layar penuh)
            d.line((cx - 19, cy - 13, cx + 19, cy - 13), fill=col, width=5)
            d.line((cx - 19, cy + 8, cx + 19, cy + 8), fill=col, width=5)
            d.line((cx - 30, cy - 5, cx + 30, cy - 5), fill=col, width=5)
        else:
            r = 37
            d.arc((cx - r, cy - r, cx + r, cy + r), 305, 235, fill=col, width=lw)
            d.line((cx, cy - r - 2, cx, cy - 3), fill=col, width=lw)
            d.ellipse((cx - 5, cy - 6, cx + 5, cy + 4), fill=col)
        # teks
        d.text((222, 44), title, font=font(FONT_BOLD, 46), fill=(245, 247, 255, 255))
        for j, line in enumerate(lines):
            d.text((224, 118 + j * 41), line, font=font(FONT_REG, 30), fill=(196, 201, 232, 240))
        img.save(os.path.join(OUT, f"feature{idx}.png"))


def make_cursor():
    w, h = 64, 64
    # gambar kursor skala besar lalu kecilkan supaya halus
    S = 4
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(10, 6), (10, 44), (20, 35), (27, 52), (36, 48), (29, 32), (43, 32)]
    pts = [(x * S, y * S) for x, y in pts]
    d.polygon([(x + 3 * S, y + 4 * S) for x, y in pts], fill=(0, 0, 0, 130))
    d.polygon(pts, fill=(255, 255, 255, 255))
    d.line(pts + [pts[0]], fill=(20, 22, 42, 255), width=3 * S)
    img = img.resize((w, h), Image.LANCZOS)
    img.save(os.path.join(OUT, "cursor.png"))


if __name__ == "__main__":
    make_logo_asset()
    make_desktop_overlay()
    make_ui("c", "ui_a.png")
    make_ui("monochrome", "ui_b.png")
    make_feature_cards()
    make_cursor()
    print("assets ok")
