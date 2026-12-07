"""GEE GYM kinetic-type overlay renderer (brand/BRAND-GUIDE.md §3, §4, §6, §7).

Renders a transparent 1080x1920 RGBA overlay, frame by frame, from a timeline
of pop-ups and an end lockup. build_reel.py pipes these frames into ffmpeg.

Motion (30 fps):
  entrance  per-letter spring 0.6 -> 1.08 -> 1.0 over 9 frames, 1-frame stagger
  exit      copper mask wipe left -> right over 6 frames
  impact    2-frame copper channel split on hook / price landings
"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "brand" / "fonts"
W, H, FPS = 1080, 1920, 30

# Brand colours (BRAND-GUIDE.md §2)
BG = (14, 12, 19)            # #0E0C13
BG_DEEP = (7, 6, 10)         # #07060A
COPPER = (173, 118, 77)      # #AD764D
COPPER_LIGHT = (214, 157, 111)  # #D69D6F
TEXT = (246, 241, 247)       # #F6F1F7

DISPLAY = FONTS / "Unbounded-800.ttf"
SECONDARY = FONTS / "Inter-700.ttf"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"

SAFE_X0, SAFE_X1 = 64, 940     # text-safe box (§1)
SAFE_Y0, SAFE_Y1 = 250, 1500
PLATE_PAD = 24
PLATE_ALPHA = int(255 * 0.85)
LINE_H = 0.95                  # display line height (§3)
LINE_GAP = 14                  # gap between stacked plates

ENTER_F, OVER_F, STAGGER_F, EXIT_F = 6, 3, 1, 6


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(str(path), size)


def ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 3 * x * x - 2 * x * x * x


def spring_scale(f):
    """Scale for a letter f frames after its own start (None = not yet visible)."""
    if f < 0:
        return None
    if f < ENTER_F:
        return 0.6 + (1.08 - 0.6) * ease_out_cubic(f / ENTER_F)
    if f < ENTER_F + OVER_F:
        return 1.08 + (1.0 - 1.08) * ease_in_out((f - ENTER_F) / OVER_F)
    return 1.0


def fit_size(lines, path, max_size, min_size, width):
    size = max_size
    while size > min_size and max(font(path, size).getlength(l) for l in lines) > width:
        size -= 1
    return size


@lru_cache(maxsize=None)
def glyph(ch, size, color, path=str(DISPLAY)):
    f = font(path, size)
    l, t, r, b = f.getbbox(ch)
    im = Image.new("RGBA", (max(1, r - l + 8), max(1, b - t + 8)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), ch, font=f, fill=color + (255,))
    return im, l - 4, t - 4


def draw_word_line(canvas, text, x, y, size, frame_in_line, color=TEXT, path=DISPLAY):
    """Draw one line with per-letter spring. (x, y) = top-left of the text origin."""
    f = font(path, size)
    cursor = x
    for i, ch in enumerate(text):
        adv = f.getlength(ch)
        s = spring_scale(frame_in_line - i * STAGGER_F)
        if ch != " " and s is not None:
            im, ox, oy = glyph(ch, size, color, str(path))
            if abs(s - 1.0) > 1e-3:
                im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
            gw, gh = glyph(ch, size, color, str(path))[0].size
            cx = cursor + ox + gw / 2
            cy = y + oy + gh / 2
            canvas.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
        cursor += adv
    return cursor


class Popup:
    """A stacked display pop-up with optional mono label, on dark plates."""

    def __init__(self, lines, start, end, align="left", anchor_y=None, center_y=None,
                 max_size=160, min_size=96, label=None, impact=False):
        self.lines, self.start, self.end = lines, start, end
        self.align, self.label, self.impact = align, label, impact
        width = SAFE_X1 - SAFE_X0
        self.size = fit_size(lines, DISPLAY, max_size, min_size, width)
        f = font(DISPLAY, self.size)
        asc, desc = f.getmetrics()
        self.cap_h = f.getbbox("H")[3] - f.getbbox("H")[1]
        self.line_step = round(self.size * LINE_H) + 2 * PLATE_PAD + LINE_GAP - round(self.size * LINE_H - self.cap_h)
        block_h = len(lines) * self.line_step - LINE_GAP
        self.label_size = 34
        label_h = (self.label_size + 40) if label else 28  # copper rule even without label
        if center_y is not None:
            top = center_y - (block_h + label_h) / 2
        else:
            top = anchor_y - block_h - label_h
        assert top >= SAFE_Y0 - 1, f"{lines} breaks the top safe zone ({top:.0f})"
        assert top + label_h + block_h <= SAFE_Y1 + 1, f"{lines} breaks the bottom safe zone"
        self.label_top = round(top)
        self.block_top = round(top + label_h)

    def line_x(self, text):
        w = font(DISPLAY, self.size).getlength(text)
        if self.align == "center":
            return round((W - w) / 2), w
        return SAFE_X0 + PLATE_PAD, w

    def render(self, canvas, t):
        f0 = round(self.start * FPS)
        f1 = round(self.end * FPS)
        fr = round(t * FPS)
        if fr < f0 or fr >= f1:
            return
        local = fr - f0
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        dfont = font(DISPLAY, self.size)
        top_off = dfont.getbbox("H")[1]

        # label or copper rule (mono level, §3)
        lx = SAFE_X0 + PLATE_PAD if self.align == "left" else None
        if self.label:
            mf = font(MONO, self.label_size)
            lw = mf.getlength(self.label) + len(self.label) * 4
            if lx is None:
                lx = round((W - lw) / 2)
            shown = sum(1 for i in range(len(self.label)) if local - i * 0.5 >= 0)
            if shown:
                pw = sum(mf.getlength(c) + 4 for c in self.label[:shown])
                d.rectangle([lx - 12, self.label_top - 8, lx + pw + 8, self.label_top + self.label_size + 6],
                            fill=BG + (PLATE_ALPHA,))
            if local >= 0:
                cx = lx
                for i, ch in enumerate(self.label):
                    if local - i * 0.5 >= 0:
                        d.text((cx, self.label_top), ch, font=mf, fill=COPPER_LIGHT + (255,))
                    cx += mf.getlength(ch) + 4
        else:
            rule_w = min(140, 140 * (local + 1) / 4)
            rx = lx if lx is not None else round(W / 2 - 70)
            d.rectangle([rx, self.label_top + 6, rx + rule_w, self.label_top + 12], fill=COPPER + (255,))

        # display lines on plates
        for li, text in enumerate(self.lines):
            x, w = self.line_x(text)
            y_plate = self.block_top + li * self.line_step
            line_local = local - li * 2  # small stagger between lines
            if line_local < 0:
                continue
            reveal = min(1.0, (line_local + 1) / 4)
            px0, px1 = x - PLATE_PAD, x - PLATE_PAD + (w + 2 * PLATE_PAD) * ease_out_cubic(reveal)
            d.rectangle([px0, y_plate, px1, y_plate + self.cap_h + 2 * PLATE_PAD], fill=BG + (PLATE_ALPHA,))
            ty = y_plate + PLATE_PAD - top_off
            if self.impact and line_local in (ENTER_F, ENTER_F + 1):
                draw_word_line(layer, text, x + 6, ty + 3, self.size, line_local, color=COPPER)
            draw_word_line(layer, text, x, ty, self.size, line_local)

        # exit: copper mask wipe left -> right through the letterforms
        exit_local = fr - (f1 - EXIT_F)
        if exit_local >= 0:
            p = ease_in_out((exit_local + 1) / EXIT_F)
            x_cut = round(SAFE_X0 + (SAFE_X1 + 60 - SAFE_X0) * p) if self.align == "left" else round(W * p)
            clear = Image.new("RGBA", (max(1, x_cut), H), (0, 0, 0, 0))
            layer.paste(clear, (0, 0))
            band_top = self.label_top
            band_bot = self.block_top + len(self.lines) * self.line_step
            ImageDraw.Draw(layer).rectangle([x_cut, band_top, x_cut + 28, band_bot], fill=COPPER + (255,))
        canvas.alpha_composite(layer)


class Lockup:
    """End lockup (§6, §7): logo mask-wipe in, then location and CTA lines."""

    def __init__(self, start, end, logo_path):
        self.start, self.end = start, end
        logo = Image.open(logo_path).convert("RGBA")
        lw = round(W * 0.60)
        lh = round(logo.height * lw / logo.width)   # aspect locked, never stretched
        self.logo = logo.resize((lw, lh), Image.LANCZOS)
        self.logo_xy = (round((W - lw) / 2), round(860 - lh / 2))

    def render(self, canvas, t):
        fr = round(t * FPS)
        f0 = round(self.start * FPS)
        if fr < f0:
            return
        local = fr - f0
        p = min(1.0, (local + 1) / EXIT_F)
        lw, lh = self.logo.size
        cut = round(lw * ease_in_out(p))
        if cut > 0:
            canvas.alpha_composite(self.logo.crop((0, 0, cut, lh)), self.logo_xy)
            if p < 1:
                x = self.logo_xy[0] + cut
                ImageDraw.Draw(canvas).rectangle([x, self.logo_xy[1], x + 20, self.logo_xy[1] + lh], fill=COPPER + (255,))
        d = ImageDraw.Draw(canvas)
        loc = "GEE GYM — HALLANDALE BEACH"
        mf = font(MONO, 34)
        tracked = [mf.getlength(c) + 4 for c in loc]
        x = round((W - sum(tracked)) / 2)
        for i, ch in enumerate(loc):
            if local - 8 - i * 0.5 >= 0:
                d.text((x, 1230), ch, font=mf, fill=COPPER_LIGHT + (255,))
            x += tracked[i]
        if local >= 15:
            cta = "Link in bio"
            sf = font(SECONDARY, 44)
            s = spring_scale(local - 15)
            im = Image.new("RGBA", (round(sf.getlength(cta)) + 10, 70), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((5, 5), cta, font=sf, fill=TEXT + (255,))
            if s != 1.0:
                im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            canvas.alpha_composite(im, (round((W - im.width) / 2), round(1310 + 30 - im.height / 2)))


def render_frame(elements, t):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for el in elements:
        el.render(canvas, t)
    return canvas
