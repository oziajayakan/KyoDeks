"""Render iklan lanskap Kyodeks 1920x1080 30fps 30 detik (siap untuk GitHub)."""
import os, sys, math, subprocess, argparse
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import render_ad as V

REN = os.path.join(BASE, "render")
W, H = 1920, 1080
FPS = 30
DUR = 30.0
FRAMES = int(DUR * FPS)

WHITE = V.WHITE
ACCENT2 = V.ACCENT2
MUTED = V.MUTED
FONT_BOLD = V.FONT_BOLD
FONT_SEMI = V.FONT_SEMI
FONT_REG = V.FONT_REG


class LandscapeRenderer:
    def __init__(self):
        # pakai aset & helper dari renderer vertikal
        self.base = V.Renderer()
        self.logo = self.base.logo
        self.desktop = self.base.desktop
        self.ui_a = self.base.ui_a
        self.ui_b = self.base.ui_b
        self.features = self.base.features
        self.cursor = self.base.cursor
        self.cursor_tip = self.base.cursor_tip
        self.card_w, self.card_h = self.base.card_w, self.base.card_h
        self.card_mask = self.base.card_mask
        self.card_glow = self.base.card_glow
        self.card_border = self.base.card_border
        self.ui_w, self.ui_h = self.base.ui_w, self.base.ui_h
        self.ui_glow = self.base.ui_glow
        self.brand_mark = self.base.brand_mark
        self.s5_logo = self.base.s5_logo
        self.s5_logo_glow = self.base.s5_logo_glow
        self.s5_button_out = self.base.s5_button_out

        # posisi elemen utama
        self.card_x, self.card_y = 860, 260
        self.ui_x, self.ui_y = 880, 260
        self.left_cx = 450  # tengah kolom kiri

        # ---------- overlay gelap agar teks terbaca ----------
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        xn = xx / W
        yn = yy / H
        left = np.clip((0.52 - xn) / 0.52, 0, 1) ** 0.9 * 148
        top = np.clip((0.13 - yn) / 0.13, 0, 1) ** 1.4 * 45
        bot = np.clip((yn - 0.76) / 0.24, 0, 1) ** 1.3 * 105
        right = np.clip((xn - 0.78) / 0.22, 0, 1) ** 1.2 * 55
        alpha = np.clip(left + top + bot + right + 20, 0, 215)
        shade = np.zeros((H, W, 4), dtype=np.uint8)
        shade[..., 0:3] = (4, 6, 18)
        shade[..., 3] = alpha.astype(np.uint8)
        self.shade = Image.fromarray(shade, "RGBA")

        # ---------- header lockup scene 2 ----------
        brand_small = V.make_text("KYODEKS", 80, FONT_BOLD, WHITE, spacing=7)
        brand_small, _ = V.add_shadow(brand_small, blur=8, opacity=140, offset=(0, 4))
        logo84 = self.logo.resize((84, 84), Image.LANCZOS)
        lh = max(84, brand_small.size[1])
        lock = Image.new("RGBA", (84 + 20 + brand_small.size[0], lh), (0, 0, 0, 0))
        lock.alpha_composite(logo84, (0, (lh - 84) // 2))
        lock.alpha_composite(brand_small, (104, (lh - brand_small.size[1]) // 2))
        self.s2_lock = lock

        # ---------- teks tambahan ----------
        self.s1_chips = V.make_chips(["Lokal", "Ringan", "Tanpa iklan"], size=28)
        self.s2_a_formats = V.make_chips(["MP4", "MOV", "M4V", "WMV"], size=26)
        self.s2_b_sub = V.make_text("Looping mulus tanpa jeda, ringan untuk kerja & main game.", 27, FONT_REG, MUTED)
        self.s2_b_sub, _ = V.add_shadow(self.s2_b_sub, blur=7, opacity=130, offset=(0, 3))
        self.s2_loop_pill = V.make_pill("Looping mulus", size=26)
        self.s2_noads_pill = V.make_pill("Tanpa iklan", size=26)
        self.s3_local_pill = V.make_pill("Koleksi lokal  ·  tanpa upload", size=25, dot=True)
        self.s4_chips = V.make_chips(["Senyap", "Otomatis", "Hemat"], size=28)

        # cache gambar teks yang sudah diskalakan agar muat di kolom kiri
        self._fit_cache = {}

        # ---------- background CTA lanskap ----------
        self.cta_base = self._make_cta_bg()
        self.particles = self._make_particles()

        # precompute ukuran/posisi teks kiri (biar rapi)
        self._log_widths()

    def _log_widths(self):
        items = {
            "s1_title_a": self.base.s1_title_a,
            "s1_title_b": self.base.s1_title_b,
            "s1_sub": self.base.s1_sub,
            "s1_chips": self.s1_chips,
            "s2_a": self.base.s2_a,
            "s2_a_sub": self.base.s2_a_sub,
            "s2_b": self.base.s2_b,
            "s2_b_sub": self.s2_b_sub,
            "s2_chips": self.base.s2_chips,
            "s3_a": self.base.s3_a,
            "s3_a_sub": self.base.s3_a_sub,
            "s3_b": self.base.s3_b,
            "s3_b_sub": self.base.s3_b_sub,
            "s3_chips": self.base.s3_chips,
            "s4_kicker": self.base.s4_kicker,
            "s4_title": self.base.s4_title,
            "s4_foot": self.base.s4_foot,
            "s4_chips": self.s4_chips,
            "s2_lock": self.s2_lock,
        }
        for k, im in items.items():
            print(f"{k}: {im.size[0]}x{im.size[1]}")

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

        add_glow(0.50, 0.30, 0.30, 0.34, (74, 108, 247), 0.55)
        add_glow(0.15, 0.78, 0.26, 0.36, (118, 64, 236), 0.34)
        add_glow(0.88, 0.16, 0.20, 0.24, (40, 160, 255), 0.18)
        add_glow(0.80, 0.68, 0.22, 0.30, (60, 80, 230), 0.18)
        vx = (xn - 0.5) * 2
        vy = (yn - 0.5) * 2
        vig = np.clip(1 - 0.25 * (vx * vx + vy * vy), 0.58, 1)[..., None]
        arr *= vig
        arr += np.random.default_rng(5).normal(0, 1.6, size=(H, W, 1)).astype(np.float32)
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        return Image.fromarray(arr, "RGB")

    def _make_particles(self):
        rng = np.random.default_rng(21)
        parts = []
        colors = [(120, 160, 255), (170, 140, 255), (90, 200, 255), (255, 255, 255), (130, 110, 250)]
        for i in range(46):
            r = float(rng.uniform(4, 15))
            s = int(r * 5) | 1
            yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
            c = (s - 1) / 2
            d2 = ((xx - c) ** 2 + (yy - c) ** 2) / (r * r)
            a = np.exp(-d2 * 1.4) * 255
            mask = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")
            col = colors[int(rng.integers(0, len(colors)))]
            rgb = Image.new("RGB", (s, s), col)
            parts.append({
                "rgb": rgb, "mask": mask, "s": s,
                "x": float(rng.uniform(-30, W + 30)),
                "y": float(rng.uniform(-40, H + 40)),
                "sp": float(rng.uniform(14, 42)),
                "amp": float(rng.uniform(8, 34)),
                "ph": float(rng.uniform(0, 6.28)),
                "freq": float(rng.uniform(0.35, 0.9)),
                "alpha": float(rng.uniform(0.22, 0.68)),
            })
        return parts

    def cta_frame(self, t):
        img = self.cta_base.copy()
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
        V.paste_alpha(frame, self.card_glow, x - 88, y - 88, glow_alpha * alpha)
        V.paste_alpha(frame, card, x, y, alpha)
        V.paste_alpha(frame, self.card_border, x, y, alpha * border_alpha)
        if overlay_alpha > 0.01:
            V.paste_alpha(frame, self.desktop, x, y, overlay_alpha * alpha)

    def left_text(self, frame, img, x, y, alpha, slide=0.0, maxw=770):
        """Tempel teks rata kiri dengan fade + slide vertikal."""
        if alpha <= 0.003:
            return
        if img.size[0] > maxw:
            key = (id(img), maxw)
            fitted = self._fit_cache.get(key)
            if fitted is None:
                k = maxw / img.size[0]
                fitted = img.resize((maxw, max(1, int(round(img.size[1] * k)))), Image.LANCZOS)
                self._fit_cache[key] = fitted
            img = fitted
        V.paste_alpha(frame, img, x, y + (1 - V.ease_out_cubic(V.clamp(slide))) * 26, alpha)

    # =========================================================
    # SCENE 1 - HOOK
    # =========================================================
    def render_scene1(self, t, base, scr_rgb):
        reveal = V.smoothstep(1.62, 1.78, t)
        gray_bg = (1 - reveal) * 0.9
        if gray_bg > 0.003:
            arr = np.asarray(base, dtype=np.float32)[..., :3]
            g = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
            arr = arr * (1 - gray_bg) + g[..., None] * gray_bg
            arr *= 1 - 0.30 * (1 - reveal)
            base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        frame = base
        frame.alpha_composite(self.shade)

        k = 1 - reveal
        self.card(frame, scr_rgb, self.card_x, self.card_y, gray=k * 0.86, bright=1 - 0.28 * k,
                  overlay_alpha=0.92 - 0.12 * reveal, glow_alpha=0.42 + 0.4 * reveal)

        cx = self.left_cx
        a1 = V.alpha_curve(t, 0.12, 1.72, 0.35, 0.25)
        if a1 > 0:
            dy = (1 - V.ease_out_cubic(V.clamp((t - 0.12) / 0.5))) * 26
            V.paste_centered(frame, self.base.s1_title_a, cx, 462 + dy, a1)
        a2 = V.alpha_curve(t, 1.82, 4.42, 0.32, 0.25)
        if a2 > 0:
            dy = (1 - V.ease_out_cubic(V.clamp((t - 1.82) / 0.45))) * 30
            V.paste_centered(frame, self.base.s1_title_b, cx, 462 + dy, a2)
        a3 = V.alpha_curve(t, 2.15, 4.40, 0.35, 0.25)
        if a3 > 0:
            V.paste_centered(frame, self.base.s1_sub, cx, 692, a3)
        a4 = V.alpha_curve(t, 2.48, 4.40, 0.35, 0.25)
        if a4 > 0:
            V.paste_centered(frame, self.s1_chips, cx, 790, a4)

        # flash + cincin reveal
        if 1.70 <= t <= 2.55:
            dt = t - 1.70
            fa = max(0.0, 0.55 * math.exp(-dt * 11))
            if fa > 0.01:
                flash = Image.new("RGBA", (W, H), (175, 208, 255, int(255 * fa)))
                frame.alpha_composite(flash)
            ccx, ccy = self.card_x + self.card_w / 2, self.card_y + self.card_h / 2
            for k2, delay in enumerate((0.0, 0.14)):
                pp = (dt - delay) / 0.86
                if 0 < pp < 1:
                    rad = 120 + 860 * V.ease_out_cubic(pp)
                    al = int(165 * (1 - pp) ** 1.4)
                    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    rd = ImageDraw.Draw(ring, "RGBA")
                    rd.ellipse((ccx - rad, ccy - rad * 0.72, ccx + rad, ccy + rad * 0.72),
                               outline=(135, 175, 255, al), width=7 if k2 == 0 else 4)
                    frame.alpha_composite(ring)

        wm = V.alpha_curve(t, 2.05, 4.42, 0.3, 0.25)
        if wm > 0:
            V.paste_alpha(frame, self.brand_mark, 60, 42, min(1.0, wm) * 0.9)
        return frame

    # =========================================================
    # SCENE 2 - PRODUK
    # =========================================================
    def render_scene2(self, t, base, scr_rgb):
        frame = base
        frame.alpha_composite(self.shade)
        self.card(frame, scr_rgb, self.card_x, self.card_y, overlay_alpha=0.45, glow_alpha=0.7)

        # header lockup kiri-atas
        a_head = V.alpha_curve(t, 4.5, 12.98, 0.3, 0.3)
        if a_head > 0:
            app = V.ease_out_cubic(V.clamp((t - 4.5) / 0.55))
            V.paste_alpha(frame, self.s2_lock, 72 - (1 - app) * 28, 122, a_head)
            V.paste_alpha(frame, self.base.s2_kicker, 78, 250, a_head)

        # fase A
        aA = V.alpha_curve(t, 5.05, 8.25, 0.32, 0.25)
        if aA > 0:
            sl = (t - 5.05) / 0.45
            self.left_text(frame, self.base.s2_a, 74, 338, aA, sl)
            self.left_text(frame, self.base.s2_a_sub, 78, 598, aA, sl)
            V.paste_alpha(frame, self.s2_a_formats, self.card_x + 8, 846, aA)
        # fase B
        aB = V.alpha_curve(t, 8.5, 12.9, 0.3, 0.25)
        if aB > 0:
            sl = (t - 8.5) / 0.45
            self.left_text(frame, self.base.s2_b, 74, 340, aB, sl)
            self.left_text(frame, self.s2_b_sub, 78, 590, aB, sl)
            V.paste_alpha(frame, self.base.s2_chips, 78, 666, aB)
            V.paste_alpha(frame, self.s2_loop_pill, self.card_x + 8, 844, aB)
            V.paste_alpha(frame, self.s2_noads_pill, self.card_x + 8 + self.s2_loop_pill.size[0] + 14, 844, aB)
        return frame

    # =========================================================
    # SCENE 3 - LIBRARY / UI
    # =========================================================
    def ui_card(self, frame, t):
        appear = V.smoothstep(12.95, 13.45, t)
        out = 1 - V.smoothstep(19.22, 19.5, t)
        alpha = appear * out
        if alpha <= 0.003:
            return
        y = self.ui_y + int((1 - V.ease_out_cubic(appear)) * 42)
        x = self.ui_x
        V.paste_alpha(frame, self.ui_glow, x - 80, y - 80, 0.65 * alpha)
        switch = V.smoothstep(16.40, 16.52, t)
        if switch < 0.999:
            V.paste_alpha(frame, self.ui_a, x, y, alpha)
        if switch > 0.001:
            V.paste_alpha(frame, self.ui_b, x, y, alpha * switch)

        # pill di bawah UI
        a_cap = V.alpha_curve(t, 13.2, 19.24, 0.35, 0.25)
        if a_cap > 0:
            V.paste_alpha(frame, self.s3_local_pill, x + 8, 884, a_cap)

        # kursor
        if 15.05 <= t <= 17.5:
            ca = V.alpha_curve(t, 15.05, 17.5, 0.25, 0.35)
            start = (x + 732, y + 540)
            target = (x + 563, y + 343)
            p = V.ease_out_cubic((t - 15.25) / 1.02)
            px = start[0] + (target[0] - start[0]) * p
            py = start[1] + (target[1] - start[1]) * p - math.sin(p * math.pi) * 18
            if 16.34 <= t <= 16.82:
                rp = (t - 16.34) / 0.48
                ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                rd = ImageDraw.Draw(ring, "RGBA")
                rad = 16 + 54 * V.ease_out_cubic(rp)
                al = int(215 * (1 - rp) * alpha)
                rd.ellipse((target[0] - rad, target[1] - rad, target[0] + rad, target[1] + rad),
                           outline=(140, 180, 255, al), width=6)
                frame.alpha_composite(ring)
            V.paste_alpha(frame, self.cursor, px - self.cursor_tip[0], py - self.cursor_tip[1], ca)

    def render_scene3(self, t, base, scr_rgb):
        frame = base
        frame.alpha_composite(self.shade)
        self.ui_card(frame, t)

        a_head = V.alpha_curve(t, 13.08, 19.22, 0.32, 0.25)
        if a_head > 0:
            V.paste_alpha(frame, self.base.s3_kicker, 78, 250, a_head)
        aA = V.alpha_curve(t, 13.12, 16.38, 0.32, 0.25)
        if aA > 0:
            sl = (t - 13.12) / 0.45
            self.left_text(frame, self.base.s3_a, 74, 348, aA, sl)
            self.left_text(frame, self.base.s3_a_sub, 78, 590, aA, sl)
            V.paste_alpha(frame, self.base.s3_chips, 78, 668, aA)
        aB = V.alpha_curve(t, 16.55, 19.2, 0.32, 0.25)
        if aB > 0:
            sl = (t - 16.55) / 0.45
            self.left_text(frame, self.base.s3_b, 74, 342, aB, sl)
            self.left_text(frame, self.base.s3_b_sub, 78, 574, aB, sl)
            V.paste_alpha(frame, self.base.s3_chips, 78, 652, aB)

        wm = V.alpha_curve(t, 13.0, 19.22, 0.3, 0.25)
        if wm > 0:
            V.paste_alpha(frame, self.brand_mark, 60, 42, min(1.0, wm) * 0.9)
        return frame

    # =========================================================
    # SCENE 4 - FITUR PINTAR
    # =========================================================
    def render_scene4(self, t, base, scr_rgb):
        frame = base
        frame.alpha_composite(self.shade)

        # kolom kiri
        a_head = V.alpha_curve(t, 19.45, 25.65, 0.34, 0.22)
        if a_head > 0:
            V.paste_alpha(frame, self.base.s4_kicker, 78, 302, a_head)
            sl = (t - 19.45) / 0.5
            self.left_text(frame, self.base.s4_title, 74, 392, a_head, sl)
            self.left_text(frame, self.base.s4_foot, 78, 658, a_head, sl)
        a_chips = V.alpha_curve(t, 20.1, 25.65, 0.35, 0.22)
        if a_chips > 0:
            V.paste_alpha(frame, self.s4_chips, 78, 744, a_chips)

        # kartu fitur di kanan
        times = [(19.62, 20.85), (21.28, 22.55), (23.52, 24.75)]
        ys = [149, 415, 681]
        for i, (im, (tin, tout), y) in enumerate(zip(self.features, times, ys)):
            a = V.alpha_curve(t, tin, 25.6, 0.38, 0.25)
            if a > 0:
                p = V.ease_out_cubic(V.clamp((t - tin) / 0.5))
                dx = (1 - p) * 54
                dy = (1 - p) * 14
                V.paste_alpha(frame, im, 920 + dx, y + dy, a)

        wm = V.alpha_curve(t, 19.4, 25.55, 0.3, 0.25)
        if wm > 0:
            V.paste_alpha(frame, self.brand_mark, 60, 42, min(1.0, wm) * 0.9)
        return frame

    # =========================================================
    # SCENE 5 - CTA
    # =========================================================
    def render_scene5(self, t, base):
        cta = self.cta_frame(t)
        blend = V.smoothstep(25.68, 26.18, t)
        if blend < 1:
            frame = base
            frame.alpha_composite(self.shade)
            frame = Image.blend(frame, cta, blend)
        else:
            frame = cta
        cx = W // 2
        t0 = 25.82
        ap = V.ease_out_cubic(V.clamp((t - t0) / 0.55))
        a_logo = V.alpha_curve(t, t0, 30.1, 0.35, 0.0)
        if a_logo > 0:
            cy = 232 - (1 - ap) * 26
            V.paste_centered(frame, self.s5_logo_glow, cx, cy, 0.8 * a_logo)
            scale = 0.78 + 0.22 * V.ease_out_back(V.clamp((t - t0) / 0.55))
            V.paste_centered(frame, self.s5_logo, cx, cy, a_logo, scale=scale)
        a_brand = V.alpha_curve(t, 26.05, 30.1, 0.35, 0.0)
        if a_brand > 0:
            dy = (1 - V.ease_out_cubic(V.clamp((t - 26.05) / 0.5))) * 24
            V.paste_within_width(frame, self.base.s5_brand, cx, 452 + dy, 1300, a_brand)
        a_tag = V.alpha_curve(t, 26.22, 30.1, 0.35, 0.0)
        if a_tag > 0:
            dy = (1 - V.ease_out_cubic(V.clamp((t - 26.22) / 0.5))) * 20
            V.paste_within_width(frame, self.base.s5_tagline, cx, 590 + dy, 1100, a_tag)
        a_chips = V.alpha_curve(t, 26.55, 30.1, 0.35, 0.0)
        if a_chips > 0:
            V.paste_within_width(frame, self.base.s5_chips, cx, 706, 1100, a_chips)
        a_btn = V.alpha_curve(t, 26.78, 30.1, 0.35, 0.0)
        if a_btn > 0:
            pulse = 1.0 + 0.012 * math.sin((t - 27.0) * 2.6) if t > 27.0 else 1.0
            scale = (0.86 + 0.14 * V.ease_out_back(V.clamp((t - 26.78) / 0.55))) * pulse
            V.paste_centered(frame, self.s5_button_out, cx, 852, a_btn, scale=scale)
        a_sub = V.alpha_curve(t, 27.05, 30.1, 0.35, 0.0)
        if a_sub > 0:
            V.paste_within_width(frame, self.base.s5_sub, cx, 1004, 1100, a_sub)
        return frame

    def render(self, f, bg_rgb, scr_rgb):
        t = f / FPS
        bg = bg_rgb.convert("RGBA")
        if t < 4.5:
            frame = self.render_scene1(t, bg, scr_rgb)
        elif t < 13.0:
            frame = self.render_scene2(t, bg, scr_rgb)
        elif t < 19.4:
            frame = self.render_scene3(t, bg, scr_rgb)
        elif t < 25.7:
            frame = self.render_scene4(t, bg, scr_rgb)
        else:
            frame = self.render_scene5(t, bg)

        # flash transisi antar-scene
        for bt in (4.5, 13.0, 19.4, 25.7):
            dt = t - bt
            if 0 <= dt <= 0.45:
                fa = 0.52 * math.exp(-dt * 10.5)
                if fa > 0.01:
                    flash = Image.new("RGBA", (W, H), (168, 200, 255, int(255 * fa)))
                    frame.alpha_composite(flash)
        return frame.convert("RGB")


def fake_scr(renderer, t):
    """Frame screen untuk preview scene CTA."""
    return Image.new("RGB", (1280, 720), (10, 12, 30))


def preview(times, outdir):
    r = LandscapeRenderer()
    cap_bg = cv2.VideoCapture(os.path.join(REN, "bg_land.mp4"))
    cap_scr = cv2.VideoCapture(os.path.join(REN, "screen.mp4"))
    os.makedirs(outdir, exist_ok=True)
    paths = []
    for t in times:
        f = int(round(t * FPS))
        cap_bg.set(cv2.CAP_PROP_POS_FRAMES, f)
        cap_scr.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok1, bgr = cap_bg.read()
        ok2, scr = cap_scr.read()
        if not ok1:
            print("bg read fail", t)
            continue
        bg_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        if not ok2:
            scr_rgb = fake_scr(r, t)
        else:
            scr_rgb = Image.fromarray(cv2.cvtColor(scr, cv2.COLOR_BGR2RGB))
        out = r.render(f, bg_rgb, scr_rgb)
        path = os.path.join(outdir, f"t_{t:05.2f}.jpg")
        out.save(path, quality=93)
        paths.append(path)
        print("saved", path)
    return paths


def render_full(out_path, crf=19, audio="audio_land.wav"):
    r = LandscapeRenderer()
    cap_bg = cv2.VideoCapture(os.path.join(REN, "bg_land.mp4"))
    cap_scr = cv2.VideoCapture(os.path.join(REN, "screen.mp4"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", os.path.join(REN, audio),
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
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
            # jika salah satu habis, pakai frame terakhir yang ada
            print("frame habis di", f, ok1, ok2, flush=True)
            if not ok1 and not ok2:
                break
            if not ok1:
                bgr = prev_bgr
            if not ok2:
                scr = prev_scr
        prev_bgr, prev_scr = bgr, scr
        bg_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        scr_rgb = Image.fromarray(cv2.cvtColor(scr, cv2.COLOR_BGR2RGB))
        out = r.render(f, bg_rgb, scr_rgb)
        proc.stdin.write(out.tobytes())
        if f % 90 == 0:
            print(f"frame {f}/{FRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("selesai", out_path, "code", proc.returncode)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", nargs="*", type=float)
    ap.add_argument("--out", default=os.path.join(BASE, "kyodeks-iklan-16x9.mp4"))
    ap.add_argument("--crf", type=int, default=19)
    ap.add_argument("--audio", default="audio_land.wav")
    args = ap.parse_args()
    if args.preview is not None:
        times = args.preview or [0.8, 2.3, 5.8, 9.2, 14.5, 17.2, 20.8, 24.4, 27.6, 29.2]
        preview(times, os.path.join(REN, "preview_land"))
    else:
        render_full(args.out, crf=args.crf, audio=args.audio)
