#!/usr/bin/env python3
"""Draw one picture of the world's news of Friday 4 December 2026.

A newspaper front page: navy masthead, six story panels with small drawn icons,
and a footer of other headlines. Everything is drawn at 3x and downsampled, so
edges and type come out clean at 1024x1024.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
S = 3  # supersampling factor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

PAPER = (247, 242, 231)
NAVY = (22, 40, 63)
WHITE = (255, 255, 255)
INK = (34, 38, 45)
GREY = (61, 58, 51)
BORDER = (125, 118, 106)

BARS = [
    (179, 53, 44),    # UKRAINE
    (31, 111, 139),   # STRAIT OF HORMUZ
    (91, 74, 138),    # RUSSIA
    (46, 125, 79),    # FRANCE - RUSSIA
    (192, 122, 30),   # VENEZUELA
    (56, 97, 140),    # GAZA
]


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, max(1, int(round(size * S))))


def tw(d, txt, f):
    return d.textlength(txt, font=f) / S


def wrap(d, txt, f, maxw):
    lines, cur = [], ""
    for word in txt.split(" "):
        trial = (cur + " " + word).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(d, txt, bold, size, maxw, maxlines, min_size=12):
    """Shrink until the wrapped text fits maxlines lines inside maxw."""
    while size > min_size:
        f = font(size, bold)
        lines = wrap(d, txt, f, maxw)
        if len(lines) <= maxlines and all(tw(d, ln, f) <= maxw for ln in lines):
            return f, lines
        size -= 0.5
    f = font(min_size, bold)
    return f, wrap(d, txt, f, maxw)[:maxlines]


def text(d, x, y, s, f, fill, anchor="lt"):
    d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)


def spaced(d, x, y, s, f, fill, tracking=3.0):
    """Draw letter-spaced text, returns its width."""
    cx = x
    for ch in s:
        d.text((cx * S, y * S), ch, font=f, fill=fill, anchor="lt")
        cx += tw(d, ch, f) + tracking
    return cx - x


def rrect(d, box, r, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = [v * S for v in box]
    d.rounded_rectangle([x0, y0, x1, y1], radius=r * S, fill=fill,
                        outline=outline, width=max(1, int(round(width * S))))


# ---------------------------------------------------------------- icons


def icon_missiles(d, bx, by, bw, bh):
    """Dark rooftops under a diving missile with a red exhaust."""
    ground = by + bh - 8
    roofs = [(4, 30, 14), (36, 24, 24), (62, 34, 10), (98, 18, 20)]
    for ox, rw, rh in roofs:
        x0 = bx + ox
        top = ground - 30 - rh
        d.rectangle([x0 * S, top * S, (x0 + rw) * S, ground * S], fill=(31, 33, 39))
        d.polygon([(x0 * S, top * S), ((x0 + rw / 2) * S, (top - 10) * S),
                   ((x0 + rw) * S, top * S)], fill=(31, 33, 39))

    cx, cy = bx + 82, by + 110
    ang = math.radians(214)  # nose points down-left

    def pt(lx, ly):
        ca, sa = math.cos(ang), math.sin(ang)
        return ((cx + lx * ca - ly * sa) * S, (cy + lx * sa + ly * ca) * S)

    body = (60, 63, 69)
    d.polygon([pt(0, 0), pt(12, -7), pt(56, -7), pt(62, 0), pt(56, 7), pt(12, 7)], fill=body)
    d.polygon([pt(38, -7), pt(48, -17), pt(56, -7)], fill=(110, 30, 29))
    d.polygon([pt(38, 7), pt(48, 17), pt(56, 7)], fill=(110, 30, 29))
    d.polygon([pt(62, -7), pt(70, -12), pt(70, 0)], fill=(110, 30, 29))
    d.polygon([pt(62, 7), pt(70, 12), pt(70, 0)], fill=(110, 30, 29))
    d.polygon([pt(68, -5), pt(88, 0), pt(68, 5)], fill=(196, 46, 34))
    d.polygon([pt(68, -2.5), pt(81, 0), pt(68, 2.5)], fill=(240, 166, 52))
    d.polygon([pt(68, -1.2), pt(76, 0), pt(68, 1.2)], fill=(255, 230, 150))


def icon_tanker(d, bx, by, bw, bh):
    """A tanker on a blue sea, a burst beside it."""
    sea = by + 150
    hull = (38, 52, 68)
    x0 = bx + 6
    d.polygon([((x0 + 6) * S, (sea - 22) * S), ((x0 + 92) * S, (sea - 22) * S),
               ((x0 + 102) * S, (sea - 10) * S), ((x0 + 96) * S, (sea + 4) * S),
               ((x0 + 10) * S, (sea + 4) * S)], fill=hull)
    d.rectangle([(x0 + 12) * S, (sea - 26) * S, (x0 + 94) * S, (sea - 22) * S], fill=(70, 88, 104))

    # deck gear and containers
    for dx, dw, dh in ((52, 12, 8), (66, 10, 12), (78, 12, 6)):
        d.rectangle([(x0 + dx) * S, (sea - 22 - dh) * S, (x0 + dx + dw) * S, (sea - 22) * S],
                    fill=(88, 106, 122))
    # superstructure, bridge windows and funnel
    d.rectangle([(x0 + 18) * S, (sea - 50) * S, (x0 + 42) * S, (sea - 22) * S], fill=(226, 231, 235))
    d.rectangle([(x0 + 21) * S, (sea - 45) * S, (x0 + 39) * S, (sea - 38) * S], fill=(52, 74, 94))
    d.rectangle([(x0 + 25) * S, (sea - 60) * S, (x0 + 35) * S, (sea - 50) * S], fill=(58, 66, 78))
    d.rectangle([(x0 + 25) * S, (sea - 57) * S, (x0 + 35) * S, (sea - 53) * S], fill=(179, 53, 44))

    for k, yy in enumerate((14, 24, 34)):
        off = 0 if k % 2 == 0 else 8
        yy = sea + yy
        pts = []
        for i in range(0, 100, 4):
            pts.append(((x0 + i) * S, (yy + (2 if (i // 4 + off) % 2 else -1)) * S))
        d.line(pts, fill=(31, 111, 139), width=max(1, int(2.4 * S)), joint="curve")

    sx, sy = bx + 96, by + 38
    star = []
    for i in range(16):
        a = math.pi / 8 * i - math.pi / 2
        r = 18 if i % 2 == 0 else 6
        star.append(((sx + r * math.cos(a)) * S, (sy + r * math.sin(a)) * S))
    d.polygon(star, fill=(240, 168, 48))
    d.ellipse([(sx - 5) * S, (sy - 5) * S, (sx + 5) * S, (sy + 5) * S], fill=(214, 74, 40))


def icon_trefoil(d, bx, by, bw, bh):
    """Black and yellow radiation trefoil."""
    cx, cy = bx + bw / 2, by + bh / 2 - 4
    r = 54
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=(242, 196, 42))
    for start in (-90, 30, 150):
        d.pieslice([(cx - 46) * S, (cy - 46) * S, (cx + 46) * S, (cy + 46) * S],
                   start=start, end=start + 60, fill=(24, 24, 24))
    d.ellipse([(cx - 17) * S, (cy - 17) * S, (cx + 17) * S, (cy + 17) * S], fill=(242, 196, 42))
    d.ellipse([(cx - 13) * S, (cy - 13) * S, (cx + 13) * S, (cy + 13) * S], fill=(24, 24, 24))


def icon_bubbles(d, bx, by, bw, bh):
    """Two facing speech bubbles, one '?' one '!'."""
    rrect(d, (bx + 4, by + 46, bx + 62, by + 92), 10, fill=WHITE, outline=NAVY, width=2.5)
    d.polygon([((bx + 44) * S, (by + 90) * S), ((bx + 38) * S, (by + 106) * S),
               ((bx + 30) * S, (by + 90) * S)], fill=NAVY)
    d.polygon([((bx + 44) * S, (by + 87) * S), ((bx + 39) * S, (by + 99) * S),
               ((bx + 34) * S, (by + 87) * S)], fill=WHITE)
    f = font(30, True)
    d.text(((bx + 33) * S, (by + 53) * S), "?", font=f, fill=NAVY, anchor="mt")

    rrect(d, (bx + 52, by + 30, bx + 110, by + 74), 10, fill=NAVY)
    d.polygon([((bx + 60) * S, (by + 30) * S), ((bx + 68) * S, (by + 16) * S),
               ((bx + 76) * S, (by + 30) * S)], fill=NAVY)
    d.text(((bx + 81) * S, (by + 36) * S), "!", font=f, fill=WHITE, anchor="mt")


def icon_plane(d, bx, by, bw, bh):
    """An airliner in side view."""
    c = (38, 42, 51)
    d.ellipse([(bx + 12) * S, (by + 58) * S, (bx + 104) * S, (by + 82) * S], fill=c)
    d.polygon([((bx + 96) * S, (by + 60) * S), ((bx + 120) * S, (by + 69) * S),
               ((bx + 96) * S, (by + 80) * S)], fill=c)
    d.polygon([((bx + 20) * S, (by + 62) * S), ((bx + 6) * S, (by + 34) * S),
               ((bx + 14) * S, (by + 33) * S), ((bx + 34) * S, (by + 63) * S)], fill=c)
    d.polygon([((bx + 18) * S, (by + 68) * S), ((bx - 2) * S, (by + 60) * S),
               ((bx + 2) * S, (by + 72) * S), ((bx + 26) * S, (by + 76) * S)], fill=c)
    d.polygon([((bx + 60) * S, (by + 72) * S), ((bx + 34) * S, (by + 122) * S),
               ((bx + 50) * S, (by + 122) * S), ((bx + 78) * S, (by + 74) * S)], fill=c)
    d.ellipse([(bx + 62) * S, (by + 84) * S, (bx + 82) * S, (by + 96) * S], fill=(63, 68, 79))
    for i in range(7):
        d.ellipse([(bx + (44 + i * 7)) * S, (by + 64) * S, (bx + (48 + i * 7)) * S, (by + 68) * S],
                  fill=(224, 232, 238))


def icon_storm(d, bx, by, bw, bh):
    """A rain cloud over a tent."""
    cloud = (86, 92, 100)
    for cx, cy, r in ((bx + 38, by + 54, 24), (bx + 62, by + 42, 30),
                      (bx + 88, by + 54, 22), (bx + 62, by + 60, 26)):
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=cloud)
    d.rectangle([(bx + 30) * S, (by + 54) * S, (bx + 96) * S, (by + 74) * S], fill=cloud)

    rain = (63, 127, 166)
    for i, x in enumerate(range(bx + 34, bx + 100, 12)):
        top = by + 82 + (i % 3)
        d.line([(x * S, top * S), ((x - 7) * S, (top + 24) * S)], fill=rain,
               width=max(1, int(2.6 * S)))

    apex = (bx + 64, by + 122)
    d.polygon([(apex[0] * S, apex[1] * S), ((bx + 30) * S, (by + 174) * S),
               ((bx + 98) * S, (by + 174) * S)], fill=(150, 110, 60))
    d.polygon([((bx + 56) * S, (by + 174) * S), ((bx + 64) * S, (by + 142) * S),
               ((bx + 72) * S, (by + 174) * S)], fill=(66, 48, 32))
    d.line([(apex[0] * S, apex[1] * S), ((bx + 64) * S, (by + 113) * S)], fill=(92, 66, 38),
           width=max(1, int(2 * S)))


# ---------------------------------------------------------------- page

def panel(d, x, y, w, h, bar, label, title, detail, icon):
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=WHITE,
                outline=BORDER, width=max(1, int(1.2 * S)))
    d.rectangle([x * S, y * S, (x + w) * S, (y + 36) * S], fill=bar)
    labelled = font(19, True)
    text(d, x + 13, y + 6, label, labelled, WHITE)

    icon(d, x + 10, y + 40, 118, h - 46)

    tx = x + 138
    maxw = w - 138 - 12
    tf, tlines = fit(d, title, True, 29, maxw, 2)
    ty = y + 48
    for ln in tlines:
        text(d, tx, ty, ln, tf, NAVY)
        ty += 34

    df, dlines = fit(d, detail, False, 20.5, maxw, 3)
    dy = max(ty + 6, y + 112)
    for ln in dlines:
        text(d, tx, dy, ln, df, GREY)
        dy += 26


def main():
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W * S, 150 * S], fill=NAVY)
    f_small = font(17, True)
    spaced(d, 40, 16, "THE WORLD IN ONE DAY", f_small, (206, 216, 229), 3.6)

    f_head, head = fit(d, "FRIDAY, 4 DECEMBER 2026", True, 66, 944, 1, 44)
    hw = tw(d, head[0], f_head)
    text(d, (W - hw) / 2, 36, head[0], f_head, WHITE)

    f_sub, sub = fit(d, "The day's world news in a single picture — as reported on 4 December 2026",
                     False, 17, 944, 1, 12)
    sw = tw(d, sub[0], f_sub)
    text(d, (W - sw) / 2, 122, sub[0], f_sub, (198, 209, 223))
    d.line([40 * S, 150 * S, (W - 40) * S, 150 * S], fill=(70, 86, 108), width=max(1, S))

    stories = [
        ("UKRAINE", "Ballistic missiles strike Kyiv homes",
         "Friday-evening attack kills at least one person and injures others, children "
         "feared trapped under rubble. EU frees €1.79bn for air defence.", icon_missiles),
        ("STRAIT OF HORMUZ", "US destroys Iran mine-laying drone boat",
         "Second such strike, says CENTCOM. Tehran claims tankers struck mines; a tanker "
         "burns off Fujairah.", icon_tanker),
        ("RUSSIA", "Explosion at Sarov nuclear centre kills five",
         "Ammunition workshop blast at Russia's main nuclear weapons research site. "
         "Radiation levels reported normal.", icon_trefoil),
        ("FRANCE – RUSSIA", "Paris summons Russian envoy over 'fake' call",
         "France calls the leaked Macron call transcript a crude forgery. Moscow insists "
         "it is genuine.", icon_bubbles),
        ("VENEZUELA", "Exiled opposition leader returns home",
         "Edmundo González lands after two years of exile in Spain. Crowds chant "
         "'elections now'.", icon_plane),
        ("GAZA", "Storm floods 2,800 shelters for displaced",
         "UN: heavy rain and wind batter the camps. An international force may deploy "
         "within 30–60 days.", icon_storm),
    ]

    x0, y0 = 14, 166
    pw, ph, gap = 491, 250, 14
    for i, (label, title, detail, icon) in enumerate(stories):
        col, row = i % 2, i // 2
        x = x0 + col * (pw + gap)
        y = y0 + row * (ph + gap)
        panel(d, x, y, pw, ph, BARS[i], label, title, detail, icon)

    # footer
    d.rectangle([0, 946 * S, W * S, H * S], fill=NAVY)
    f1 = font(19, True)
    text(d, 20, 953, "ALSO ON 4 DECEMBER:", f1, WHITE)

    f2, also = fit(d, "Nvidia chief tells US Senate its chips were smuggled to China • "
                      "OECD lifts 2026 world growth forecast to 3.2% • Brent crude about "
                      "$92 a barrel", False, 17, W - 56, 1, 10)
    text(d, 20, 979, also[0], f2, (222, 229, 240))

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
