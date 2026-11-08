import math as m
import random as r
from pathlib import Path
import sys
import tkinter as tk
import turtle as t
import tkinter.font as tkf

OY = 56
TICK = 16
GAP = 7
SIZES = (9, 10, 11, 12)
FONT_FAMILY = "Arial"
BG = "#060208"

FONT = {
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "#####"),
    "8": (" ### ", "#   #", " ### ", "#   #", " ### "),
    "A": (" ### ", "#   #", "#####", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#### ", "#   #", "#### "),
    "D": ("#### ", "#   #", "#   #", "#   #", "#### "),
    "H": ("#   #", "#   #", "#####", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "#####"),
    "P": ("#### ", "#   #", "#### ", "#    ", "#    "),
    "R": ("#### ", "#   #", "#### ", "#  # ", "#   #"),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  "),
    "Y": ("#   #", " # # ", "  #  ", "  #  ", "  #  "),
    "!": ("  #  ", "  #  ", "  #  ", "     ", "  #  "),
}

INTRO = 120
BLOW_GAP = 40
BLOW_N = 26
BITE_GAP = 46
EAT_TARGET = 1.0

s = t.Screen()
s.setup(800, 800)
s.bgcolor(BG)
s.title("Happy Birthday")
s.tracer(0)

cv = s.getcanvas()
rng = r.Random(11)

PHRASES = [
    "Happy 18th Birthday",
    "Keep shining bright",
    "Never stop worshipping",
    "God bless you",
    "Love your faith",
    "Loved your letters",
    "May all your prayers be answered",
    "Who loves pink",
    "Sweet like lychees",
    "Best gaming partner",
    "Clutching in Valo",
    "Roblox sessions together",
    "Never leaves me hanging",
    "Always so caring",
    "Giving true effort",
    "Special :)",
    "You make me laugh",
    "So goofy always",
    "Always so thoughtful",
    "Exceptionally my fine-looking suitor",
    "Captivating smile",
    "Appreciate you truly",
    "Captured my heart",
    "Falling for you - 1975",
    "Cheers to 18",
]

PARTS = [
    ("plate", 350, -302, -262, 18, 18),
    ("base", 300, -262, -110, 22, 10),
    ("mid", 225, -110, -5, 22, 0),
    ("top", 150, -5, 85, 20, 0),
]
TOPS = {p[0]: p[3] for p in PARTS}
BOTS = {p[0]: p[2] for p in PARTS}
CANDLE_X = [-100, -50, 0, 50, 100]
CANDLE_Y0, CANDLE_Y1 = 96, 166
FLAME_Y = 170

_fonts = {}


def font_for(size):
    if size not in _fonts:
        _fonts[size] = tkf.Font(
            root=cv, family=FONT_FAMILY, size=size, weight="bold"
        )
    return _fonts[size]


def hx(c):
    return "#%02x%02x%02x" % tuple(int(max(0, min(1, v)) * 255) for v in c)


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def dim(c, k):
    return tuple(v * k for v in c)


def clamp(v):
    return max(0.0, min(1.0, v))


def cy(y):
    return -(y + OY)


def heading_rows():
    rows = []
    for word in ("HAPPY", "18TH", "BIRTHDAY"):
        for row_number in range(5):
            rows.append("  ".join(FONT[letter][row_number] for letter in word))
    return rows


YMAX = max(p[3] for p in PARTS)
YMIN = min(p[2] for p in PARTS)


def half_w(part, y):
    _, W, y1, y2, Rt, Rb = part
    w = W
    if Rt and y > y2 - Rt:
        d = y - (y2 - Rt)
        w = W - Rt + m.sqrt(max(0.0, Rt * Rt - d * d))
    elif Rb and y < y1 + Rb:
        d = (y1 + Rb) - y
        w = W - Rb + m.sqrt(max(0.0, Rb * Rb - d * d))
    return w


def spans(y):
    for part in PARTS:
        if part[2] <= y < part[3]:
            w = half_w(part, y)
            return [(-w, w)] if w > 0 else []
    return []


def intersect(A, B):
    out = []
    for a in A:
        for b in B:
            lo, hi = max(a[0], b[0]), min(a[1], b[1])
            if hi - lo > 14:
                out.append((lo, hi))
    return out


def part_of(y):
    for p in PARTS:
        if p[2] <= y < p[3]:
            return p[0]
    return "base"


def phrase_cycle():
    while True:
        order = PHRASES[:]
        rng.shuffle(order)
        yield from order


PAL = {
    "plate": (0.94, 0.48, 0.78),
    "base": (0.96, 0.30, 0.66),
    "mid": (0.82, 0.42, 0.96),
    "top": (1.00, 0.52, 0.80),
}
CREAM = (1.0, 0.76, 0.91)
FILL = (0.82, 0.58, 1.0)
FLASH = (1.0, 0.72, 0.92)
PHASE = {"base": 0.0, "mid": 1.7, "top": 3.1}


def drip(part, x):
    ph = PHASE[part]
    a = 0.5 + 0.5 * m.sin(x / 15.0 + ph)
    b = 0.5 + 0.5 * m.sin(x / 38.0 + ph * 2)
    return 22 + 26 * a * b


def color_for(p):
    part = part_of(p["y"])
    base = PAL[part]
    y, x = p["y"], p["x"]
    if part == "plate":
        base = mix(base, (1, 1, 1), rng.uniform(0.0, 0.35))
    else:
        top = TOPS[part]
        bot = BOTS[part]
        if y > top - drip(part, x):
            base = mix(CREAM, base, rng.uniform(0.0, 0.18))
        elif part != "base" and y < bot + 16:
            base = mix(FILL, base, rng.uniform(0.0, 0.25))
        else:
            base = mix(base, (1, 1, 1), rng.uniform(0.0, 0.18) + (0.15 if p["edge"] else 0))
    return tuple(min(1, v) for v in base)


def build():
    cycle = phrase_cycle()
    row_h = max(font_for(z).metrics("linespace") for z in SIZES) + 4
    half = row_h / 2
    placed = []

    y = YMAX - half
    while y > YMIN + half:
        row = intersect(spans(y + half), spans(y - half))

        for lo, hi in row:
            lo += 4
            hi -= 4
            cur = lo + rng.uniform(0, 8)
            line = []

            while True:
                fit = None
                for _ in range(12):
                    text = next(cycle)
                    size = rng.choice(SIZES)
                    w = font_for(size).measure(text)
                    if cur + w <= hi:
                        fit = (text, size, w)
                        break
                if not fit:
                    break
                text, size, w = fit
                line.append([cur + w / 2, text, size, w])
                cur += w + GAP

            if not line:
                continue

            if len(line) > 1:
                left = hi - (line[-1][0] + line[-1][3] / 2)
                for i, it in enumerate(line):
                    it[0] += left * i / (len(line) - 1)
            else:
                line[0][0] = (lo + hi) / 2

            for i, (x, text, size, w) in enumerate(line):
                edge = i == 0 or i == len(line) - 1
                placed.append(dict(x=x, y=y, text=text, size=size, edge=edge))

        y -= row_h

    for p in placed:
        p["color"] = color_for(p)
        p["kind"] = "plate" if part_of(p["y"]) == "plate" else "body"

    extras = []
    for cx in (-75, -25, 25, 75):
        extras.append(dict(x=cx, y=TOPS["top"] - 2, text="●", size=13, edge=False,
                           color=(1.0, 0.30, 0.72), kind="cherry"))

    candles = []
    for ci, cx in enumerate(CANDLE_X):
        k = 0
        yy = CANDLE_Y0
        while yy <= CANDLE_Y1:
            col = (1.0, 0.72, 0.88) if k % 2 == 0 else (0.78, 0.58, 1.0)
            candles.append(dict(x=cx, y=yy, text="|", size=12, edge=False,
                                color=col, kind="candle", ci=ci))
            yy += 13
            k += 1
    return placed + extras + candles


BGC = tuple(int(BG[i:i + 2], 16) / 255 for i in (1, 3, 5))

ITEMS = build()


def make(p):
    x, y = p["x"], cy(p["y"])
    size, text, c = p["size"], p["text"], p["color"]
    font = (FONT_FAMILY, size, "bold")
    big = (FONT_FAMILY, size + 1, "bold")
    p["px"], p["py"] = x, y
    p["shadow"] = cv.create_text(x + 2, y + 3, text=text, font=font, fill=hx(dim(c, 0.30)))
    p["halo"] = cv.create_text(x, y, text=text, font=big, fill=hx(dim(c, 0.20)))
    p["main"] = cv.create_text(x, y, text=text, font=font, fill=hx(c))
    p["alive"] = True


def draw_lily(center_x, center_y, size):
    """Draw a small pink lily accent using layered canvas petals."""
    petal_colors = ("#ff8fc9", "#f873b8", "#d99bff")
    for petal in range(6):
        angle = petal * m.pi / 3
        dx, dy = m.cos(angle), m.sin(angle)
        px, py = -dy, dx
        length = size * (0.86 if petal % 2 else 1.0)
        width = size * 0.24
        points = (
            (center_x + dx * 2, center_y + dy * 2),
            (center_x + dx * length * 0.58 + px * width,
             center_y + dy * length * 0.58 + py * width),
            (center_x + dx * length, center_y + dy * length),
            (center_x + dx * length * 0.58 - px * width,
             center_y + dy * length * 0.58 - py * width),
        )
        coordinates = [value for point in points for value in point]
        cv.create_polygon(
            *coordinates,
            fill=petal_colors[petal % len(petal_colors)],
            outline="#ffc3e5",
            width=1,
        )

    cv.create_oval(
        center_x - size * 0.13,
        center_y - size * 0.13,
        center_x + size * 0.13,
        center_y + size * 0.13,
        fill="#ffe5a8",
        outline="",
    )
    for stamen in range(5):
        angle = stamen * 2 * m.pi / 5
        dx, dy = m.cos(angle), m.sin(angle)
        end_x = center_x + dx * size * 0.36
        end_y = center_y + dy * size * 0.36
        cv.create_line(center_x, center_y, end_x, end_y, fill="#ffe5a8", width=1)
        cv.create_oval(
            end_x - 1.5, end_y - 1.5, end_x + 1.5, end_y + 1.5,
            fill="#fff0bd", outline="",
        )


def make_butterfly(size, phase):
    """Create purple wings and glitter accents for one flying butterfly."""
    left = cv.create_polygon(
        0, 0, 0, 0, 0, 0,
        fill="#c77dff", outline="#f2d5ff", width=1,
    )
    right = cv.create_polygon(
        0, 0, 0, 0, 0, 0,
        fill="#9b5de5", outline="#e6c2ff", width=1,
    )
    body = cv.create_oval(0, 0, 0, 0, fill="#f3d9ff", outline="")
    antennae = cv.create_line(0, 0, 0, 0, 0, 0, fill="#edc7ff", width=1)
    glitter = [
        cv.create_text(0, 0, text="✦", font=("Arial", 8, "bold"), fill="#fff0ff")
        for _ in range(2)
    ]
    return {
        "left": left,
        "right": right,
        "body": body,
        "antennae": antennae,
        "glitter": glitter,
        "size": size,
        "phase": phase,
    }


def update_butterfly(butterfly, frame):
    """Flap a butterfly and fly it around the screen's outer edge."""
    size = butterfly["size"]
    progress = (frame * 0.004 + butterfly["phase"]) % 4
    side, fraction = int(progress), progress % 1
    if side == 0:
        x, y = -360 + 720 * fraction, -350
    elif side == 1:
        x, y = 360, -350 + 700 * fraction
    elif side == 2:
        x, y = 360 - 720 * fraction, 350
    else:
        x, y = -360, 350 - 700 * fraction

    flutter = m.sin(frame * 0.24 + butterfly["phase"] * 4)
    wing_height = size * (0.55 + 0.35 * abs(flutter))
    wing_width = size * 0.82
    cv.coords(
        butterfly["left"],
        x, y,
        x - wing_width * 0.65, y - wing_height * 0.45,
        x - wing_width, y - wing_height,
        x - wing_width * 0.92, y + wing_height * 0.18,
    )
    cv.coords(
        butterfly["right"],
        x, y,
        x + wing_width * 0.65, y - wing_height * 0.45,
        x + wing_width, y - wing_height,
        x + wing_width * 0.92, y + wing_height * 0.18,
    )
    cv.coords(butterfly["body"], x - 2, y - size * 0.4, x + 2, y + size * 0.45)
    cv.coords(
        butterfly["antennae"],
        x, y - size * 0.28,
        x - size * 0.22, y - size * 0.7,
        x + size * 0.22, y - size * 0.7,
    )
    for index, sparkle in enumerate(butterfly["glitter"]):
        side_sign = -1 if index == 0 else 1
        cv.coords(
            sparkle,
            x + side_sign * size * 0.56,
            y - wing_height * 0.54 + m.sin(frame * 0.16 + index) * 2,
        )
        cv.itemconfig(
            sparkle,
            fill="#fff0ff" if (frame // 8 + index) % 2 else "#e2aaff",
        )


for _p in ITEMS:
    make(_p)

for flower_x, flower_y, flower_size in (
    (-350, -330, 19),
    (350, -330, 19),
    (-370, -190, 16),
    (370, -190, 16),
    (-350, 330, 19),
    (350, 330, 19),
):
    draw_lily(flower_x, flower_y, flower_size)

image_files = [
    "1374959e-48fe-4928-9782-b14d21cc91bf",
    "73769d6f-b6b9-45e9-b216-3ee6d4cc04a3",
    "3e8e9288-9cd5-4869-a076-0025485ed1f5",
    "ec019582-7a86-480c-bd3d-48986270884f",
    "b63681d2-6348-4145-98f1-dd6b7cdd419d",
    "d4b6a88e-957e-4bde-b85d-74e25143ad81",
    "c9e3d626-1527-4e62-acb2-1dadf463434b",
    "92802132-6c0d-42e6-bec5-0a6dd91f17a6",
    "8cad5421-db0b-4a67-ba1d-896229ea08a3",
    "5e0855ac-49ed-4776-8724-13d14f9178e7",
    "41b81a78-d431-4e22-91eb-869198b76609",
    "42caf349-66d2-480a-8602-b13f587bab6b",
    "35929bc4-b071-4d7e-8544-98c22b4c49ef",
    "e6146f31-c766-4ac5-b268-f5213c874a6a",
    "6e874623-4a20-470d-9ba5-49d3f0f15746",
    "b82c0409-ece9-41e7-a251-3f7db2e79412",
    "9e38f6d4-961c-49f2-b130-9d54ef9aad27",
]

waterfall_stream = []
missing_images = 0
for name in image_files:
    img_path = Path(__file__).resolve().parent / "images" / f"{name}.png"
    if not img_path.is_file():
        missing_images += 1
        continue
    img_ref = tk.PhotoImage(file=str(img_path))
    wf_x = rng.randint(-350, 350)
    wf_y = rng.randint(-400, 400)
    img_id = cv.create_image(wf_x, wf_y, image=img_ref)
    cv.tag_lower(img_id)

    waterfall_stream.append(dict(
        id=img_id,
        x=wf_x,
        y=wf_y,
        speed=rng.uniform(1.0, 2.2),
        ref=img_ref,
    ))

if missing_images:
    print(
        f"Skipped {missing_images} waterfall image(s); "
        "check that their PNG files are in the images folder.",
        file=sys.stderr,
    )


confetti = []
for _ in range(45):
    cx = rng.randint(-380, 380)
    cy_pos = rng.randint(-380, 380)
    col = rng.choice(
        ["#ff70a6", "#ffd166", "#06d6a0", "#118ab2", "#ef476f", "#ffffff"]
    )
    shape_type = rng.choice(["circle", "sparkle"])
    size = rng.randint(4, 8)
    if shape_type == "circle":
        cid = cv.create_oval(
            cx, cy_pos, cx + size, cy_pos + size, fill=col, outline=""
        )
    else:
        cid = cv.create_text(
            cx, cy_pos, text="✦", font=("Arial", rng.randint(8, 14)), fill=col
        )
    confetti.append(dict(
        id=cid,
        x=cx,
        y=cy_pos,
        speed=rng.uniform(0.5, 1.8),
        drift=rng.uniform(-0.5, 0.5),
        shape=shape_type,
        size=size,
    ))

title_items = []
for row_number, row in enumerate(heading_rows()):
    y = cy(300) + row_number * 10
    title_items.append(cv.create_text(
        2, y + 2, text=row, font=("Courier New", 10, "bold"),
        fill="#200010",
    ))
    title_items.append(cv.create_text(
        0, y, text=row, font=("Courier New", 10, "bold"),
        fill="#c77dff" if row_number >= 5 else "#ff70b8",
    ))

butterflies = [
    make_butterfly(12, phase)
    for phase in (0.0, 1.0, 2.0, 3.0)
]


RED = (0.95, 0.10, 0.05)
ORANGE = (1.00, 0.55, 0.05)
YELLOW = (1.00, 0.80, 0.25)
EMBER = (0.30, 0.04, 0.02)
flames = []

for _cx in CANDLE_X:
    _by = cy(FLAME_Y)
    _glow = cv.create_oval(_cx - 26, _by - 36, _cx + 26, _by + 16,
                           fill=hx(dim(ORANGE, 0.15)), outline="")
    _outer = cv.create_oval(_cx - 8, _by - 24, _cx + 8, _by + 2, fill=hx(RED), outline="")
    _inner = cv.create_oval(_cx - 4, _by - 14, _cx + 4, _by + 1, fill=hx(YELLOW), outline="")
    cv.tag_lower(_glow)
    flames.append(dict(glow=_glow, outer=_outer, inner=_inner, x=_cx))


def flicker(f):
    by = cy(FLAME_Y)
    cx = f["x"]
    k = rng.random()
    h = rng.uniform(20, 29)
    w = rng.uniform(7, 10)
    sway = rng.uniform(-2.5, 2.5)
    cv.coords(f["outer"], cx - w + sway, by - h, cx + w + sway, by + 2)
    cv.itemconfig(f["outer"], fill=hx(mix(RED, ORANGE, k)))
    cv.coords(f["inner"], cx - w * 0.45 + sway * 0.6, by - h * 0.55,
              cx + w * 0.45 + sway * 0.6, by + 1)
    cv.itemconfig(f["inner"], fill=hx(mix(ORANGE, YELLOW, rng.uniform(0.3, 1))))
    g = rng.uniform(22, 30)
    cv.coords(f["glow"], cx - g, by - g - 10, cx + g, by + g - 14)
    cv.itemconfig(f["glow"], fill=hx(dim(mix(RED, ORANGE, k), rng.uniform(0.13, 0.22))))


def blow_step(f, u):
    by = cy(FLAME_Y)
    cx = f["x"]
    lean = 14 * (u ** 1.4) + rng.uniform(-1.5, 1.5) * (1 - u)
    h = 24 * ((1 - u) ** 1.2) + 2 + rng.uniform(0, 4) * (1 - u)
    w = 8 * (1 - 0.55 * u)
    cv.coords(f["outer"], cx - w + lean, by - h, cx + w + lean, by + 2)
    cv.itemconfig(f["outer"], fill=hx(mix(mix(RED, ORANGE, 0.4), EMBER, u)))
    cv.coords(f["inner"], cx - w * 0.45 + lean * 0.6, by - h * 0.55,
              cx + w * 0.45 + lean * 0.6, by + 1)
    cv.itemconfig(f["inner"], fill=hx(mix(YELLOW, RED, clamp(u * 1.6))))
    g = 28 * (1 - 0.75 * u)
    cv.coords(f["glow"], cx - g, by - g - 10, cx + g, by + g - 14)
    cv.itemconfig(f["glow"], fill=hx(dim(ORANGE, 0.17 * ((1 - u) ** 1.5))))


smoke = []
removals = []


def finish_blow(f):
    for k in ("glow", "outer", "inner"):
        cv.delete(f[k])
    by = cy(FLAME_Y)
    for _ in range(4):
        oid = cv.create_oval(0, 0, 0, 0, fill=BG, outline="")
        smoke.append(dict(id=oid, x=f["x"] + 8, y=by - 2, f=-rng.randint(0, 14),
                          N=rng.randint(55, 80), ph=rng.uniform(0, 6),
                          drift=rng.uniform(6, 16)))


def update_smoke(sm):
    sm["f"] += 1
    if sm["f"] <= 0:
        return True
    u = clamp(sm["f"] / sm["N"])
    x = sm["x"] + sm["drift"] * u + 5 * m.sin(u * 7 + sm["ph"])
    y = sm["y"] - 60 * u
    rad = 2 + 8 * u
    cv.coords(sm["id"], x - rad, y - rad, x + rad, y + rad)
    cv.itemconfig(sm["id"], fill=hx(mix(BGC, (0.62, 0.62, 0.68), 0.75 * ((1 - u) ** 1.3))))
    if u >= 1:
        cv.delete(sm["id"])
        return False
    return True


def schedule_removal(p, dx, dy, n, delay=0):
    p["alive"] = False
    removals.append(dict(p=p, f=-delay, N=n, dx=dx, dy=dy))


def update_removal(rm):
    rm["f"] += 1
    if rm["f"] <= 0:
        return True
    p = rm["p"]
    u = clamp(rm["f"] / rm["N"])
    c = p["color"]
    dy = rm["dy"]
    off = dy * (u * u) if dy > 0 else dy * (1 - (1 - u) ** 2)
    ox = rm["dx"] * u
    x, y = p["px"] + ox, p["py"] + off
    cv.coords(p["shadow"], x + 2, y + 3)
    cv.coords(p["halo"], x, y)
    cv.coords(p["main"], x, y)
    cv.itemconfig(p["shadow"], fill=hx(mix(BGC, dim(c, 0.30), 1 - u)))
    cv.itemconfig(p["halo"], fill=hx(mix(BGC, dim(c, 0.20), 1 - u)))
    cv.itemconfig(p["main"], fill=hx(mix(c, BGC, u)))
    if u >= 1:
        for k in ("shadow", "halo", "main"):
            cv.delete(p[k])
        return False
    return True


def lift_candle(ci):
    for p in ITEMS:
        if p["kind"] == "candle" and p["ci"] == ci and p["alive"]:
            schedule_removal(p, 0, -36, 24)


EATABLE = [p for p in ITEMS if p["kind"] in ("body", "cherry")]
TOTAL = len(EATABLE)
eat_done = False


def finish_eating():
    global eat_done
    eat_done = True
    for p in ITEMS:
        if p["kind"] == "plate" and p["alive"]:
            delay = int((p["x"] + 350) / 700 * 40)
            schedule_removal(p, rng.uniform(-6, 6), rng.uniform(20, 40),
                             rng.randint(20, 28), delay)


def bite():
    pool = [p for p in EATABLE if p["alive"]]

    if len(pool) <= 5:
        for p in pool:
            schedule_removal(p, rng.uniform(-8, 8), rng.uniform(16, 42),
                             rng.randint(18, 26), rng.randint(0, 10))
        finish_eating()
        return

    th = rng.uniform(0, 2 * m.pi)
    vx, vy = m.cos(th), m.sin(th)
    ext = max(pool, key=lambda p: p["x"] * vx + p["y"] * vy)
    bx, by = ext["x"], ext["y"]
    R = rng.uniform(85, 115)

    for p in pool:
        d = m.hypot((p["x"] - bx) / 1.6, (p["y"] - by) * 1.2)
        d += rng.uniform(-10, 10)
        if d <= R:
            schedule_removal(p, rng.uniform(-8, 8), rng.uniform(16, 42),
                             rng.randint(18, 26), rng.randint(0, 8))


def shimmer():
    alive = [p for p in ITEMS if p["alive"] and p["kind"] != "candle"]
    if not alive:
        return
    p = rng.choice(alive)
    c = p["color"]
    cv.itemconfig(p["main"], fill=hx(mix(c, FLASH, 0.6)))

    def back(p=p, c=c):
        if p["alive"]:
            cv.itemconfig(p["main"], fill=hx(c))
    cv.after(260, back)


def blow_t0(i):
    return INTRO + i * BLOW_GAP


EAT_START = blow_t0(len(CANDLE_X) - 1) + BLOW_N + 40
fr = 0


def tick():
    global fr
    fr += 1
    for butterfly in butterflies:
        update_butterfly(butterfly, fr)
    for item in waterfall_stream:
        item["y"] += item["speed"]
        if item["y"] > 450:
            item["y"] = -450
            item["x"] = rng.randint(-350, 350)
        cv.coords(item["id"], item["x"], item["y"])
    for c in confetti:
        c["y"] += c["speed"]
        c["x"] += c["drift"]
        if c["y"] > 400:
            c["y"] = -400
            c["x"] = rng.randint(-380, 380)
        if c["shape"] == "circle":
            cv.coords(
                c["id"],
                c["x"],
                c["y"],
                c["x"] + c["size"],
                c["y"] + c["size"],
            )
        else:
            cv.coords(c["id"], c["x"], c["y"])

    for i, f in enumerate(flames):
        t0 = blow_t0(i)
        if fr < t0:
            if fr % 5 == 0:
                flicker(f)
        elif fr < t0 + BLOW_N:
            blow_step(f, (fr - t0) / BLOW_N)
        elif fr == t0 + BLOW_N:
            finish_blow(f)
        if fr == t0 + BLOW_N + 6:
            lift_candle(i)

    smoke[:] = [sm for sm in smoke if update_smoke(sm)]

    if fr >= EAT_START and not eat_done and (fr - EAT_START) % BITE_GAP == 0:
        bite()

    removals[:] = [rm for rm in removals if update_removal(rm)]

    if fr % 16 == 0 and not eat_done:
        shimmer()

    if eat_done and not removals and not smoke:
        return
    cv.after(TICK, tick)


cv.after(300, tick)
t.done()