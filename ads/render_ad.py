"""Render iklan vertikal Kyodeks 1080x1920 30fps 30 detik."""
import os, sys, math, subprocess, argparse
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
REN = os.path.join(BASE, "render")
W, H = 1080, 1920
FPS = 30
DUR = 30.0
FRAMES = int(DUR * FPS)

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

LAKE = (74, 108, 247)
LAKE2 = (123, 92, 255)
WHITE = (245, 247, 255, 255)
ACCENT = (132, 168, 255, 255)
ACCENT2 = (166, 190, 255, 255)
MUTED = (200, 208, 240, 245)
MUTED2 = (172, 184, 224, 230)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(a, b, x):
    if a == b:
        return 1.0 if x >= b else 0.0
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def ease_out_cubic(p):
    p = clamp(p)
    return 1 - (1 - p) ** 3


def ease_out_back(p, s=1.5):
    p = clamp(p)
    p -= 1
    return 1 + p * p * ((s + 1) * p + s)


def alpha_curve(t, t_in, t_out, fi=0.3, fo=0.3):
    if t < t_in or t > t_out:
        return 0.0
    a = 1.0
    if fi > 0 and t < t_in + fi:
        a = min(a, (t - t_in) / fi)
    if fo > 0 and t > t_out - fo:
        a = min(a, (t_out - t) / fo)
    return clamp(a)


def font(path, size):
    return ImageFont.truetype(path, size)


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def make_text(text, size, path=FONT_BOLD, color=WHITE, spacing=0):
    f = font(path, size)
    dummy = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    if spacing == 0:
        box = dummy.textbbox((0, 0), text, font=f)
        w = box[2] - box[0]
        h = box[3] - box[1]
        img = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((4 - box[0], 4 - box[1]), text, font=f, fill=color)
        return img
    widths = [f.getlength(ch) for ch in text]
    box = dummy.textbbox((0, 0), text, font=f)
    total = sum(widths) + spacing * (len(text) - 1)
    w = int(total + 16)
    h = box[3] - box[1]
    img = Image.new("RGBA", (w, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 8.0
    for ch, cw in zip(text, widths):
        d.text((x, 6 - box[1]), ch, font=f, fill=color)
        x += cw + spacing
    return img


def add_shadow(img, blur=10, opacity=160, offset=(0, 5), margin=None):
    if margin is None:
        margin = int(blur * 2.5) + max(abs(offset[0]), abs(offset[1])) + 4
    w, h = img.size
    canvas = Image.new("RGBA", (w + margin * 2, h + margin * 2), (0, 0, 0, 0))
    alpha = img.getchannel("A")
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh.putalpha(alpha.point(lambda p: int(p * opacity / 255)))
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.alpha_composite(sh, (margin + offset[0], margin + offset[1]))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    canvas = Image.alpha_composite(canvas, layer)
    canvas.alpha_composite(img, (margin, margin))
    return canvas, margin


def make_lines(lines, size, path=FONT_BOLD, colors=None, gap=8, shadow=True, spacing=0):
    if colors is None:
        colors = [WHITE] * len(lines)
    imgs = [make_text(line, size, path, colors[i] if i < len(colors) else WHITE, spacing=spacing) for i, line in enumerate(lines)]
    maxw = max(im.size[0] for im in imgs)
    totalh = sum(im.size[1] for im in imgs) + gap * (len(imgs) - 1)
    canvas = Image.new("RGBA", (maxw, totalh), (0, 0, 0, 0))
    y = 0
    for im in imgs:
        canvas.alpha_composite(im, ((maxw - im.size[0]) // 2, y))
        y += im.size[1] + gap
    if shadow:
        canvas, _ = add_shadow(canvas, blur=10, opacity=170, offset=(0, 5))
    return canvas


def draw_centered_text(img, cx, cy, text, fnt, fill):
    d = ImageDraw.Draw(img)
    box = d.textbbox((0, 0), text, font=fnt)
    d.text((cx - (box[2] - box[0]) / 2 - box[0], cy - (box[3] - box[1]) / 2 - box[1]), text, font=fnt, fill=fill)


def make_pill(text, size=30, bg=(12, 15, 40, 190), border=(160, 178, 255, 90), fg=ACCENT2,
              dot=True, padx=28, pady=13, path=FONT_BOLD, spacing=2):
    f = font(path, size)
    txt = make_text(text, size, path, fg, spacing=spacing)
    dummy = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    tb = dummy.textbbox((0, 0), text, font=f)
    tw = int(sum(f.getlength(ch) for ch in text) + spacing * max(0, len(text) - 1)) if spacing else (tb[2] - tb[0])
    th = tb[3] - tb[1]
    dotw = 24 if dot else 0
    w = padx * 2 + dotw + tw + 4
    h = pady * 2 + th + 10
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg, outline=border, width=2)
    if dot:
        cy = h // 2
        d.ellipse((padx, cy - 6, padx + 12, cy + 6), fill=(118, 162, 255, 255))
    img.alpha_composite(txt, (padx + dotw + 2, (h - txt.size[1]) // 2))
    return img


def make_chips(labels, size=28, dot_colors=None):
    chips = []
    for i, lab in enumerate(labels):
        col = dot_colors[i] if dot_colors else (118, 162, 255, 255)
        chips.append(make_pill(lab, size=size, bg=(12, 16, 42, 180), border=(155, 175, 255, 80),
                               fg=(240, 244, 255, 255), dot=True, padx=24, pady=11, path=FONT_SEMI))
    gap = 16
    w = sum(c.size[0] for c in chips) + gap * (len(chips) - 1)
    h = max(c.size[1] for c in chips)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for c in chips:
        img.alpha_composite(c, (x, (h - c.size[1]) // 2))
        x += c.size[0] + gap
    return img


def make_button(text, size=52):
    txt = make_text(text, size, FONT_BOLD, (255, 255, 255, 255))
    w = txt.size[0] + 110
    h = 138
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # gradien biru -> ungu
    grad = Image.new("RGBA", (w, h))
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    arr[..., 0] = (74 * (1 - xx) + 123 * xx).astype(np.uint8)
    arr[..., 1] = (108 * (1 - xx) + 92 * xx).astype(np.uint8)
    arr[..., 2] = (247 * (1 - xx) + 255 * xx).astype(np.uint8)
    arr[..., 3] = 255
    grad = Image.fromarray(arr, "RGBA")
    grad.putalpha(rounded_mask((w, h), h // 2))
    img.alpha_composite(grad)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=h // 2, outline=(210, 222, 255, 150), width=3)
    d.rounded_rectangle((14, 8, w - 15, h // 2), radius=h // 4, fill=(255, 255, 255, 28))
    img.alpha_composite(txt, ((w - txt.size[0]) // 2, (h - txt.size[1]) // 2))
    glow_src = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0))
    gm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gm.putalpha(rounded_mask((w, h), h // 2).point(lambda p: int(p * 0.8)))
    gm2 = Image.new("RGBA", (w, h), (86, 120, 255, 255))
    gm2.putalpha(gm.getchannel("A"))
    glow_src.alpha_composite(gm2, (60, 60))
    glow = glow_src.filter(ImageFilter.GaussianBlur(28))
    # gabungkan glow di belakang tombol
    out = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0))
    out.alpha_composite(glow)
    out.alpha_composite(img, (60, 60))
    return out, img  # img ditempel relatif ke (60,60) di dalam out


def paste_alpha(dst, src, x, y, alpha=1.0):
    if alpha <= 0.003:
        return
    x = int(round(x))
    y = int(round(y))
    if alpha >= 0.997:
        dst.alpha_composite(src, (x, y))
        return
    a = src.getchannel("A").point(lambda p: int(p * alpha))
    tmp = src.copy()
    tmp.putalpha(a)
    dst.alpha_composite(tmp, (x, y))


def paste_centered(dst, src, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.003:
        return
    if abs(scale - 1.0) > 0.001:
        nw, nh = max(1, int(src.size[0] * scale)), max(1, int(src.size[1] * scale))
        src = src.resize((nw, nh), Image.LANCZOS)
    paste_alpha(dst, src, cx - src.size[0] / 2, cy - src.size[1] / 2, alpha)


def paste_within_width(dst, src, cx, cy, maxw, alpha=1.0):
    if src.size[0] > maxw:
        k = maxw / src.size[0]
        src = src.resize((int(src.size[0] * k), int(src.size[1] * k)), Image.LANCZOS)
    paste_centered(dst, src, cx, cy, alpha)


def soft_glow(size, radius, color, blur=40, alpha=0.75):
    w, h = size
    layer = Image.new("RGBA", (w + blur * 4, h + blur * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((blur * 2, blur * 2, blur * 2 + w, blur * 2 + h), radius=radius, fill=(*color, int(255 * alpha)))
    return layer.filter(ImageFilter.GaussianBlur(blur))


class Renderer:
    def __init__(self):
        self.logo = Image.open(os.path.join(REN, "logo_round.png")).convert("RGBA")
        self.desktop = Image.open(os.path.join(REN, "desktop_overlay.png")).convert("RGBA")
        self.ui_a = Image.open(os.path.join(REN, "ui_a.png")).convert("RGBA")
        self.ui_b = Image.open(os.path.join(REN, "ui_b.png")).convert("RGBA")
        for im in (self.ui_a, self.ui_b):
            im.putalpha(rounded_mask(im.size, 24))
        self.features = [Image.open(os.path.join(REN, f"feature{i}.png")).convert("RGBA") for i in (1, 2, 3)]
        self.cursor = Image.open(os.path.join(REN, "cursor.png")).convert("RGBA").resize((54, 54), Image.LANCZOS)
        self.cursor_tip = (8, 5)

        # layar & mask kartu
        self.card_w, self.card_h = 980, 551
        self.card_mask = rounded_mask((self.card_w, self.card_h), 34)
        self.card_glow = soft_glow((self.card_w, self.card_h), 34, (64, 104, 255), blur=44, alpha=0.75)
        border = Image.new("RGBA", (self.card_w, self.card_h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(border, "RGBA")
        bd.rounded_rectangle((1, 1, self.card_w - 2, self.card_h - 2), radius=34, outline=(205, 220, 255, 125), width=3)
        bd.arc((28, 2, self.card_w - 28, 90), 200, 340, fill=(255, 255, 255, 90), width=2)
        self.card_border = border

        # UI glow
        self.ui_w, self.ui_h = 960, 600
        self.ui_glow = soft_glow((self.ui_w, self.ui_h), 26, (60, 100, 255), blur=40, alpha=0.7)

        # shade atas/bawah
        yy = np.arange(H, dtype=np.float32)
        a = np.zeros(H, dtype=np.float32)
        top = np.clip((220 - yy) / 220, 0, 1) ** 1.5 * 150
        bot = np.clip((yy - 1180) / 620, 0, 1) ** 1.2 * 185
        a = np.clip(top + bot + 28, 0, 235)
        shade = np.zeros((H, W, 4), dtype=np.uint8)
        shade[..., 0:3] = (4, 6, 18)
        shade[..., 3] = a[:, None].astype(np.uint8)
        self.shade = Image.fromarray(shade, "RGBA")

        # brand watermark
        mark = Image.new("RGBA", (360, 70), (0, 0, 0, 0))
        lg = self.logo.resize((54, 54), Image.LANCZOS)
        mark.alpha_composite(lg, (4, 8))
        t = make_text("Kyodeks", 34, FONT_BOLD, (245, 247, 255, 245))
        mark.alpha_composite(t, (70, 14))
        self.brand_mark, _ = add_shadow(mark, blur=6, opacity=130, offset=(0, 3))

        # ===== teks scene 1 =====
        self.s1_title_a = make_lines(["Desktopmu", "gitu-gitu aja?"], 92, FONT_BOLD, [WHITE, (198, 210, 255, 255)], gap=4)
        self.s1_title_b = make_lines(["Hidupkan", "suasananya!"], 104, FONT_BOLD, [WHITE, (130, 168, 255, 255)], gap=2)
        self.s1_sub = make_text("Satu klik, desktop langsung hidup.", 40, FONT_SEMI, (220, 228, 255, 245))
        self.s1_sub, _ = add_shadow(self.s1_sub, blur=8, opacity=150, offset=(0, 4))

        # ===== teks scene 2 =====
        self.s2_logo = self.logo.resize((122, 122), Image.LANCZOS)
        self.s2_brand = make_text("KYODEKS", 116, FONT_BOLD, WHITE, spacing=10)
        self.s2_brand, _ = add_shadow(self.s2_brand, blur=14, opacity=160, offset=(0, 6))
        self.s2_kicker = make_pill("WALLPAPER HIDUP UNTUK WINDOWS", size=29, dot=False, fg=ACCENT2)
        self.s2_a = make_lines(["Video favoritmu,", "jadi wallpaper bergerak."], 64, FONT_BOLD, [WHITE, (158, 184, 255, 255)], gap=4)
        self.s2_a_sub = make_text("Pakai file MP4, MOV, M4V, atau WMV milikmu.", 31, FONT_REG, MUTED)
        self.s2_a_sub, _ = add_shadow(self.s2_a_sub, blur=7, opacity=130, offset=(0, 3))
        self.s2_b = make_lines(["Mulus. Tanpa jeda.", "Tanpa iklan."], 80, FONT_BOLD, [WHITE, (130, 168, 255, 255)], gap=2)
        self.s2_chips = make_chips(["4K", "60 FPS", "Ringan"])

        # ===== teks scene 3 =====
        self.s3_kicker = make_pill("KOLEKSI PRIBADIMU", size=29)
        self.s3_a = make_lines(["Ganti wallpaper", "kapan saja."], 76, FONT_BOLD, [WHITE, (130, 168, 255, 255)], gap=2)
        self.s3_a_sub = make_text("Klik sekali, wallpaper langsung berganti.", 36, FONT_SEMI, (205, 214, 245, 245))
        self.s3_a_sub, _ = add_shadow(self.s3_a_sub, blur=7, opacity=130, offset=(0, 3))
        self.s3_b = make_lines(["Ringan & tetap asyik", "saat kerja atau main game."], 60, FONT_BOLD, [WHITE, (158, 184, 255, 255)], gap=2)
        self.s3_b_sub = make_text("Tetap mulus di belakang layar.", 36, FONT_SEMI, (205, 214, 245, 245))
        self.s3_b_sub, _ = add_shadow(self.s3_b_sub, blur=7, opacity=130, offset=(0, 3))
        self.s3_chips = make_chips(["Ringan", "Lokal", "Mulus"])

        # ===== teks scene 4 =====
        self.s4_kicker = make_pill("PINTAR & HEMAT", size=29)
        self.s4_title = make_lines(["Otomatis,", "tanpa mengganggu."], 74, FONT_BOLD, [WHITE, (188, 204, 255, 255)], gap=2)
        self.s4_foot = make_text("Wallpaper tetap senyap, kamu tetap fokus.", 34, FONT_SEMI, (205, 214, 245, 240))
        self.s4_foot, _ = add_shadow(self.s4_foot, blur=7, opacity=130, offset=(0, 3))

        # ===== teks scene 5 =====
        self.s5_logo = self.logo.resize((250, 250), Image.LANCZOS)
        self.s5_logo_glow = soft_glow((250, 250), 56, (74, 112, 255), blur=48, alpha=0.75)
        self.s5_brand = make_text("KYODEKS", 146, FONT_BOLD, (250, 251, 255, 255), spacing=12)
        self.s5_tagline = make_text("Hidupkan desktopmu.", 60, FONT_SEMI, (208, 220, 255, 250))
        self.s5_chips = make_chips(["Mulus", "Ringan", "Tanpa iklan"], size=29)
        self.s5_button_out, _ = make_button("Coba sekarang  →", 50)
        self.s5_sub = make_text("Wallpaper video untuk Windows", 33, FONT_REG, (176, 190, 230, 230))
        self.s5_brand, _ = add_shadow(self.s5_brand, blur=14, opacity=100, offset=(0, 6))

        # background CTA
        self.cta_base = self._make_cta_bg()
        self.particles = self._make_particles()

    def _make_cta_bg(self):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        yn = yy / H
        xn = xx / W
        top = np.array([4, 7, 28], dtype=np.float32)
        mid = np.array([9, 14, 62], dtype=np.float32)
        bot = np.array([22, 10, 64], dtype=np.float32)
        t1 = np.clip(yn / 0.55, 0, 1)[..., None]
        t2 = np.clip((yn - 0.55) / 0.45, 0, 1)[..., None]
        arr = top * (1 - t1) + mid * t1
        arr = arr * (1 - t2) + bot * t2

        def add_glow(cx, cy, sx, sy, color, power):
            nonlocal arr
            g = np.exp(-(((xn - cx) ** 2) / (2 * sx * sx) + ((yn - cy) ** 2) / (2 * sy * sy)))
            arr += g[..., None] * np.array(color, dtype=np.float32) * power

        add_glow(0.50, 0.30, 0.42, 0.26, (74, 108, 247), 0.55)
        add_glow(0.18, 0.78, 0.36, 0.28, (118, 64, 236), 0.32)
        add_glow(0.88, 0.12, 0.25, 0.16, (40, 160, 255), 0.16)
        add_glow(0.78, 0.62, 0.25, 0.20, (60, 80, 230), 0.18)
        # vignette
        vx = (xn - 0.5) * 2
        vy = (yn - 0.5) * 2
        vig = np.clip(1 - 0.28 * (vx * vx + vy * vy), 0.55, 1)[..., None]
        arr *= vig
        # grain halus
        arr += rng_noise((H, W, 1), 2.0)
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        return Image.fromarray(arr, "RGB")

    def _make_particles(self):
        rng = np.random.default_rng(11)
        parts = []
        colors = [(120, 160, 255), (170, 140, 255), (90, 200, 255), (255, 255, 255), (130, 110, 250)]
        for i in range(32):
            r = float(rng.uniform(4, 18))
            s = int(r * 5) | 1
            yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
            c = (s - 1) / 2
            d2 = ((xx - c) ** 2 + (yy - c) ** 2) / (r * r)
            a = np.exp(-d2 * 1.4) * 255
            mask = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")
            col = colors[int(rng.integers(0, len(colors)))]
            rgb = Image.new("RGB", (s, s), col)
            parts.append({
                "rgb": rgb, "mask": mask, "s": s, "r": r,
                "x": float(rng.uniform(-30, W + 30)),
                "y": float(rng.uniform(-40, H + 40)),
                "sp": float(rng.uniform(14, 46)),
                "amp": float(rng.uniform(8, 34)),
                "ph": float(rng.uniform(0, 6.28)),
                "freq": float(rng.uniform(0.35, 0.9)),
                "alpha": float(rng.uniform(0.25, 0.7)),
            })
        return parts

    def cta_frame(self, t):
        img = self.cta_base.copy()
        # kilau lembut bergerak
        for p in self.particles:
            y = (p["y"] - p["sp"] * (t - 25.0)) % (H + 120) - 60
            x = p["x"] + math.sin(t * p["freq"] + p["ph"]) * p["amp"]
            m = p["mask"].point(lambda a, al=p["alpha"]: int(a * al))
            img.paste(p["rgb"], (int(x - p["s"] / 2), int(y - p["s"] / 2)), m)
        return img.convert("RGBA")

    def card(self, frame, scr_rgb, x, y, gray=0.0, bright=1.0, alpha=1.0, overlay_alpha=0.85, glow_alpha=0.7, border_alpha=1.0):
        arr = np.asarray(scr_rgb, dtype=np.float32)
        if gray > 0.001:
            g = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
            arr = arr * (1 - gray) + g[..., None] * gray
        if bright != 1.0:
            arr = arr * bright
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        card = Image.fromarray(arr, "RGB").resize((self.card_w, self.card_h), Image.LANCZOS).convert("RGBA")
        card.putalpha(self.card_mask)
        paste_alpha(frame, self.card_glow, x - 88, y - 88, glow_alpha * alpha)
        paste_alpha(frame, card, x, y, alpha)
        paste_alpha(frame, self.card_border, x, y, alpha * border_alpha)
        if overlay_alpha > 0.01:
            paste_alpha(frame, self.desktop, x, y, overlay_alpha * alpha)

    def ui_card(self, frame, t):
        # muncul dengan slide-up & fade
        appear = smoothstep(12.95, 13.45, t)
        out = 1 - smoothstep(19.22, 19.5, t)
        alpha = appear * out
        if alpha <= 0.003:
            return
        y = 572 + int((1 - ease_out_cubic(appear)) * 46)
        x = 60
        paste_alpha(frame, self.ui_glow, x - 80, y - 80, 0.65 * alpha)
        # ganti UI saat klik
        switch = smoothstep(16.40, 16.52, t)
        if switch < 0.999:
            paste_alpha(frame, self.ui_a, x, y, alpha)
        if switch > 0.001:
            paste_alpha(frame, self.ui_b, x, y, alpha * switch)
        # kursor
        if 15.05 <= t <= 17.5:
            ca = alpha_curve(t, 15.05, 17.5, 0.25, 0.35)
            start = (792, 1112)
            target = (623, 915)
            p = ease_out_cubic((t - 15.25) / 1.02)
            px = start[0] + (target[0] - start[0]) * p
            py = start[1] + (target[1] - start[1]) * p
            # sedikit melengkung
            py -= math.sin(p * math.pi) * 16
            # klik pulse
            if 16.34 <= t <= 16.82:
                rp = (t - 16.34) / 0.48
                ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                rd = ImageDraw.Draw(ring, "RGBA")
                rad = 16 + 54 * ease_out_cubic(rp)
                al = int(215 * (1 - rp) * alpha)
                rd.ellipse((target[0] - rad, target[1] - rad, target[0] + rad, target[1] + rad), outline=(140, 180, 255, al), width=6)
                frame.alpha_composite(ring)
            paste_alpha(frame, self.cursor, px - self.cursor_tip[0], py - self.cursor_tip[1], ca)

    def render_scene1(self, f, t, base, scr_rgb):
        # reveal pada 1.72s
        reveal = smoothstep(1.62, 1.78, t)
        gray_bg = (1 - reveal) * 0.9
        if gray_bg > 0.003:
            arr = np.asarray(base, dtype=np.float32)[..., :3]
            g = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
            arr = arr * (1 - gray_bg) + g[..., None] * gray_bg
            arr *= 1 - 0.32 * (1 - reveal)
            base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        frame = base
        frame.alpha_composite(self.shade)

        # kartu desktop
        k = (1 - reveal)
        self.card(frame, scr_rgb, 50, 620, gray=k * 0.86, bright=1 - 0.28 * k, alpha=1.0,
                  overlay_alpha=0.92 - 0.12 * reveal, glow_alpha=0.42 + 0.4 * reveal)

        # teks hook
        a1 = alpha_curve(t, 0.12, 1.72, 0.35, 0.25)
        if a1 > 0:
            dy = (1 - ease_out_cubic(clamp((t - 0.12) / 0.5))) * 26
            paste_within_width(frame, self.s1_title_a, 540, 335 + dy, 980, a1)
        a2 = alpha_curve(t, 1.82, 4.42, 0.32, 0.25)
        if a2 > 0:
            dy = (1 - ease_out_cubic(clamp((t - 1.82) / 0.45))) * 30
            paste_within_width(frame, self.s1_title_b, 540, 330 + dy, 980, a2)
        a3 = alpha_curve(t, 2.15, 4.40, 0.35, 0.25)
        if a3 > 0:
            paste_within_width(frame, self.s1_sub, 540, 1320, 960, a3)

        # flash & gelombang reveal
        if 1.70 <= t <= 2.55:
            dt = t - 1.70
            # kilat
            fa = max(0.0, 0.62 * math.exp(-dt * 11))
            if fa > 0.01:
                flash = Image.new("RGBA", (W, H), (175, 208, 255, int(255 * fa)))
                frame.alpha_composite(flash)
            # 2 cincin
            for k2, delay in enumerate((0.0, 0.14)):
                pp = (dt - delay) / 0.82
                if 0 < pp < 1:
                    rad = 120 + 720 * ease_out_cubic(pp)
                    al = int(175 * (1 - pp) ** 1.4)
                    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    rd = ImageDraw.Draw(ring, "RGBA")
                    rd.ellipse((540 - rad, 895 - rad * 0.82, 540 + rad, 895 + rad * 0.82),
                               outline=(135, 175, 255, al), width=7 if k2 == 0 else 4)
                    frame.alpha_composite(ring)
        return frame

    def render_scene2(self, f, t, base, scr_rgb):
        frame = base
        frame.alpha_composite(self.shade)
        self.card(frame, scr_rgb, 50, 620, alpha=1.0, overlay_alpha=0.45, glow_alpha=0.7)

        # header brand
        app = ease_out_cubic(clamp((t - 4.5) / 0.55))
        a_logo = alpha_curve(t, 4.5, 12.98, 0.3, 0.3)
        if a_logo > 0:
            paste_centered(frame, self.s2_logo, 540, 165 - (1 - app) * 20, a_logo, scale=0.82 + 0.18 * ease_out_back(clamp((t - 4.5) / 0.55)))
            paste_within_width(frame, self.s2_brand, 540, 292 - (1 - app) * 16, 960, a_logo)
            paste_within_width(frame, self.s2_kicker, 540, 410, 900, a_logo)
        # fase A
        aA = alpha_curve(t, 5.05, 8.25, 0.32, 0.25)
        if aA > 0:
            dy = (1 - ease_out_cubic(clamp((t - 5.05) / 0.45))) * 28
            paste_within_width(frame, self.s2_a, 540, 1305 + dy, 990, aA)
            paste_within_width(frame, self.s2_a_sub, 540, 1468 + dy, 960, aA)
        # fase B
        aB = alpha_curve(t, 8.5, 12.9, 0.3, 0.25)
        if aB > 0:
            dy = (1 - ease_out_cubic(clamp((t - 8.5) / 0.45))) * 28
            paste_within_width(frame, self.s2_b, 540, 1300 + dy, 990, aB)
            paste_within_width(frame, self.s2_chips, 540, 1488 + dy, 900, aB)
        return frame

    def render_scene3(self, f, t, base, scr_rgb):
        frame = base
        frame.alpha_composite(self.shade)
        # UI
        self.ui_card(frame, t)

        # header: kicker tampil 13.1..19.2
        a_head = alpha_curve(t, 13.08, 19.22, 0.32, 0.25)
        if a_head > 0:
            paste_within_width(frame, self.s3_kicker, 540, 176, 800, a_head)
        # fase A heading
        aA = alpha_curve(t, 13.12, 16.38, 0.32, 0.25)
        if aA > 0:
            dy = (1 - ease_out_cubic(clamp((t - 13.12) / 0.45))) * 24
            paste_within_width(frame, self.s3_a, 540, 320 + dy, 980, aA)
            paste_within_width(frame, self.s3_a_sub, 540, 1262 + dy * 0.6, 960, aA)
            paste_within_width(frame, self.s3_chips, 540, 1385, 900, aA)
        # fase B
        aB = alpha_curve(t, 16.55, 19.2, 0.32, 0.25)
        if aB > 0:
            dy = (1 - ease_out_cubic(clamp((t - 16.55) / 0.45))) * 24
            paste_within_width(frame, self.s3_b, 540, 312 + dy, 1000, aB)
            paste_within_width(frame, self.s3_b_sub, 540, 1252 + dy * 0.6, 960, aB)
            paste_within_width(frame, self.s3_chips, 540, 1375, 900, aB)
        return frame

    def render_scene4(self, f, t, base, scr_rgb):
        frame = base
        frame.alpha_composite(self.shade)
        a_head = alpha_curve(t, 19.45, 25.65, 0.34, 0.22)
        if a_head > 0:
            paste_within_width(frame, self.s4_kicker, 540, 176, 800, a_head)
            dy = (1 - ease_out_cubic(clamp((t - 19.45) / 0.5))) * 26
            paste_within_width(frame, self.s4_title, 540, 320 + dy, 980, a_head)
        # kartu fitur berurutan
        times = [(19.62, 20.85), (21.28, 22.55), (23.52, 24.75)]
        ys = [520, 798, 1076]
        for i, (im, (tin, tout), y) in enumerate(zip(self.features, times, ys)):
            a = alpha_curve(t, tin, 25.6, 0.38, 0.25)
            if a > 0:
                p = ease_out_cubic(clamp((t - tin) / 0.5))
                dy = (1 - p) * 46
                dx = (1 - p) * (-24 if i % 2 == 0 else 24)
                paste_alpha(frame, im, 80 + dx, y + dy, a)
        a_foot = alpha_curve(t, 24.55, 25.62, 0.35, 0.22)
        if a_foot > 0:
            paste_within_width(frame, self.s4_foot, 540, 1468, 960, a_foot)
        return frame

    def render_scene5(self, f, t, base_bg):
        cta = self.cta_frame(t)
        blend = smoothstep(25.68, 26.18, t)
        if blend < 1:
            frame = base_bg
            frame.alpha_composite(self.shade)
            frame = Image.blend(frame, cta, blend)
        else:
            frame = cta
        t0 = 25.82
        ap = ease_out_cubic(clamp((t - t0) / 0.55))
        a_logo = alpha_curve(t, t0, 30.1, 0.35, 0.0)
        if a_logo > 0:
            cy = 452 - (1 - ap) * 26
            # glow logo
            paste_centered(frame, self.s5_logo_glow, 540, cy, 0.8 * a_logo)
            scale = 0.78 + 0.22 * ease_out_back(clamp((t - t0) / 0.55))
            paste_centered(frame, self.s5_logo, 540, cy, a_logo, scale=scale)
        a_brand = alpha_curve(t, 26.05, 30.1, 0.35, 0.0)
        if a_brand > 0:
            dy = (1 - ease_out_cubic(clamp((t - 26.05) / 0.5))) * 22
            paste_within_width(frame, self.s5_brand, 540, 700 + dy, 1000, a_brand)
        a_tag = alpha_curve(t, 26.22, 30.1, 0.35, 0.0)
        if a_tag > 0:
            dy = (1 - ease_out_cubic(clamp((t - 26.22) / 0.5))) * 18
            paste_within_width(frame, self.s5_tagline, 540, 862 + dy, 1000, a_tag)
        a_chips = alpha_curve(t, 26.55, 30.1, 0.35, 0.0)
        if a_chips > 0:
            paste_within_width(frame, self.s5_chips, 540, 1008, 980, a_chips)
        a_btn = alpha_curve(t, 26.78, 30.1, 0.35, 0.0)
        if a_btn > 0:
            pulse = 1.0 + 0.012 * math.sin((t - 27.0) * 2.6) if t > 27.0 else 1.0
            scale = (0.86 + 0.14 * ease_out_back(clamp((t - 26.78) / 0.55))) * pulse
            paste_centered(frame, self.s5_button_out, 540, 1206, a_btn, scale=scale)
        a_sub = alpha_curve(t, 27.05, 30.1, 0.35, 0.0)
        if a_sub > 0:
            paste_within_width(frame, self.s5_sub, 540, 1378, 960, a_sub)
        return frame

    def render(self, f, bg_rgb, scr_rgb):
        t = f / FPS
        bg_rgba = bg_rgb.convert("RGBA")
        if t < 4.5:
            frame = self.render_scene1(f, t, bg_rgba, scr_rgb)
        elif t < 13.0:
            frame = self.render_scene2(f, t, bg_rgba, scr_rgb)
        elif t < 19.4:
            frame = self.render_scene3(f, t, bg_rgba, scr_rgb)
        elif t < 25.7:
            frame = self.render_scene4(f, t, bg_rgba, scr_rgb)
        else:
            frame = self.render_scene5(f, t, bg_rgba)

        # brand watermark timbul di scene 1 (setelah reveal) dan scene 3-4
        wm = alpha_curve(t, 2.05, 4.42, 0.3, 0.25) + alpha_curve(t, 13.0, 25.55, 0.3, 0.25)
        if wm > 0:
            paste_alpha(frame, self.brand_mark, 56, 52, min(1.0, wm) * 0.9)

        # kilatan transisi antar-scene
        for bt in (4.5, 13.0, 19.4, 25.7):
            dt = t - bt
            if 0 <= dt <= 0.45:
                fa = 0.58 * math.exp(-dt * 10.5)
                if fa > 0.01:
                    flash = Image.new("RGBA", (W, H), (168, 200, 255, int(255 * fa)))
                    frame.alpha_composite(flash)
        return frame.convert("RGB")


def rng_noise(shape, amp):
    return np.random.default_rng(5).normal(0, amp, size=shape).astype(np.float32)


def preview(times):
    r = Renderer()
    cap_bg = cv2.VideoCapture(os.path.join(REN, "bg_blur.mp4"))
    cap_scr = cv2.VideoCapture(os.path.join(REN, "screen.mp4"))
    pdir = os.path.join(REN, "preview")
    os.makedirs(pdir, exist_ok=True)
    for t in times:
        f = int(round(t * FPS))
        cap_bg.set(cv2.CAP_PROP_POS_FRAMES, f)
        cap_scr.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok1, bgr = cap_bg.read()
        ok2, scr = cap_scr.read()
        if not ok1 or not ok2:
            print("read fail", t)
            continue
        bg_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        scr_rgb = Image.fromarray(cv2.cvtColor(scr, cv2.COLOR_BGR2RGB))
        out = r.render(f, bg_rgb, scr_rgb)
        path = os.path.join(pdir, f"t_{t:05.2f}.jpg")
        out.save(path, quality=93)
        print("saved", path)


def render_full(out_path):
    r = Renderer()
    cap_bg = cv2.VideoCapture(os.path.join(REN, "bg_blur.mp4"))
    cap_scr = cv2.VideoCapture(os.path.join(REN, "screen.mp4"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", os.path.join(REN, "audio.wav"),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(FRAMES):
        ok1, bgr = cap_bg.read()
        ok2, scr = cap_scr.read()
        if not ok1 or not ok2:
            print("frame habis di", f, ok1, ok2)
            break
        bg_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        scr_rgb = Image.fromarray(cv2.cvtColor(scr, cv2.COLOR_BGR2RGB))
        out = r.render(f, bg_rgb, scr_rgb)
        proc.stdin.write(out.tobytes())
        if f % 60 == 0:
            print(f"frame {f}/{FRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("selesai", out_path, "code", proc.returncode)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", nargs="*", type=float)
    ap.add_argument("--out", default=os.path.join(BASE, "kyodeks-iklan-9x16.mp4"))
    args = ap.parse_args()
    if args.preview is not None:
        preview(args.preview or [0.8, 2.3, 5.8, 9.2, 14.5, 17.2, 20.8, 24.4, 27.6, 29.0])
    else:
        render_full(args.out)
