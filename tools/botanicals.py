"""Botanical line drawings for The Soothing Mug, generated as SVG.

Every stroke carries two numbers: --s (the moment it starts, 0 to 1) and --w (how long it
takes). The page sets one value, --p, on the drawing as the reader scrolls, and the
stylesheet works out from those three numbers how much of each stroke to show.

Classes used on the paths:
  i   an ink line
  f   a finer, lighter ink line (veins, creases)
  o   an outlined shape that also hides whatever was drawn behind it
  t-* the colour wash a shape takes once the drawing is nearly finished
"""
import bisect
import math
import random


def f(v):
    s = '%.1f' % v
    if s.endswith('.0'):
        s = s[:-2]
    return '0' if s == '-0' else s


def n2(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return s or '0'


def pl(pts, close=False):
    return 'M' + 'L'.join('%s %s' % (f(x), f(y)) for x, y in pts) + ('Z' if close else '')


def sm(pts, close=False, move=True):
    """A smooth curve through the points (Catmull-Rom, written as cubic Beziers)."""
    n = len(pts)
    if n < 3:
        return pl(pts)

    def at(i):
        return pts[i % n] if close else pts[max(0, min(n - 1, i))]

    d = 'M%s %s' % (f(pts[0][0]), f(pts[0][1])) if move else ''
    for i in range(n if close else n - 1):
        p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += 'C%s %s %s %s %s %s' % (
            f(p1[0] + (p2[0] - p0[0]) / 6), f(p1[1] + (p2[1] - p0[1]) / 6),
            f(p2[0] - (p3[0] - p1[0]) / 6), f(p2[1] - (p3[1] - p1[1]) / 6),
            f(p2[0]), f(p2[1]))
    return d + ('Z' if close else '')


def lens(a, b):
    """Two smooth sides meeting in a point at each end (a leaf, a bud)."""
    return sm(a) + sm(b, move=False) + 'Z'


class Curve:
    """A smooth line you can ask for a point and a direction anywhere along."""

    def __init__(self, pts, n=20):
        m = len(pts)
        at = lambda i: pts[max(0, min(m - 1, i))]
        s = []
        for i in range(m - 1):
            p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
            for j in range(n):
                t = j / n
                s.append(tuple(
                    0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t
                           + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                           + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3)
                    for k in (0, 1)))
        s.append(tuple(pts[-1]))
        self.s = s
        self.run = [0.0]
        for a, b in zip(s, s[1:]):
            self.run.append(self.run[-1] + math.dist(a, b))
        self.length = self.run[-1]

    def at(self, t):
        want = max(0.0, min(1.0, t)) * self.length
        i = min(len(self.s) - 2, max(0, bisect.bisect_right(self.run, want) - 1))
        a, b = self.s[i], self.s[i + 1]
        u = (want - self.run[i]) / ((self.run[i + 1] - self.run[i]) or 1)
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), math.atan2(b[1] - a[1], b[0] - a[0])

    def path(self, t0=0.0, t1=1.0, steps=10):
        return sm([self.at(t0 + (t1 - t0) * i / steps)[0] for i in range(steps + 1)])


def stem(sk, curve, w0, w1, s, dur=0.4, shade=-1, cls='i'):
    """A stem with two sides, tapering from w0 to w1, shaded with short ticks on one side."""
    ticks = ''
    for sign, start in ((1, 0.0), (-1, 0.015)):
        edge = []
        for i in range(25):
            (x, y), a = curve.at(i / 24)
            wide = w0 + (w1 - w0) * i / 24
            edge.append((x - math.sin(a) * wide * sign, y + math.cos(a) * wide * sign))
        sk.line(sm(edge), s + start, dur, cls)
    n = int(curve.length / 4.5)
    for i in range(n):
        t = (i + 0.5) / n
        (x, y), a = curve.at(t)
        wide = w0 + (w1 - w0) * t
        ln = min(wide * 1.5, 4.5) * (0.7 + sk.r.random() * 0.6)
        nx, ny = -math.sin(a) * shade, math.cos(a) * shade
        p0 = (x + nx * wide * 0.95, y + ny * wide * 0.95)
        p1 = (p0[0] - nx * ln + math.cos(a) * ln * 0.8, p0[1] - ny * ln + math.sin(a) * ln * 0.8)
        ticks += 'M%s %sL%s %s' % (f(p0[0]), f(p0[1]), f(p1[0]), f(p1[1]))
    sk.line(ticks, s + 0.04, dur, 'h')


class Sketch:
    def __init__(self, seed, w=480, h=640, timed=True):
        self.r = random.Random(seed)
        self.w, self.h, self.timed = w, h, timed
        self.e = []

    def jit(self, a):
        return (self.r.random() * 2 - 1) * a

    def _add(self, cls, d, s, w):
        if self.timed:
            self.e.append('<path class="%s" pathLength="1" style="--s:%s;--w:%s" d="%s"/>' % (cls, n2(s), n2(w), d))
        else:
            self.e.append('<path class="%s" d="%s"/>' % (cls, d))

    def line(self, d, s=0, w=0.16, cls='i'):
        self._add(cls, d, s, w)

    def shape(self, d, s=0, w=0.16, tint=''):
        self._add('o ' + tint if tint else 'o', d, s, w)

    def dots(self, pts, s=0):
        marks = ''.join('<circle cx="%s" cy="%s" r="%s"/>' % (f(x), f(y), f(r)) for x, y, r in pts)
        style = ' style="--s:%s"' % n2(s) if self.timed else ''
        self.e.append('<g class="dots"%s>%s</g>' % (style, marks))

    def body(self):
        return ''.join(self.e)

    def svg(self, name, label):
        return ('<svg class="sketch sketch--%s" viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>'
                % (name, self.w, self.h, label, self.body()))


# ---------- Shared parts ----------

def leaf(sk, base, ang, L, W, s, bend=0.0, teeth=True, nv=6, pet=9.0, tint='t-leaf', hatch=True, dur=0.16, shade=-1):
    """A leaf growing from `base` in direction `ang`: blade, midrib, veins and engraved shading."""
    ca, sa = math.cos(ang), math.sin(ang)
    B = L - pet

    def wp(u, v):
        vb = v + bend * L * (max(u, 0.0) / L) ** 2
        return (base[0] + ca * u - sa * vb, base[1] + sa * u + ca * vb)

    def hw(u):
        t = (u - pet) / B
        if t <= 0 or t >= 1:
            return 0.0
        return W * (math.sin(math.pi * t ** 0.9) ** 0.8) * (1 - 0.1 * t)

    def side(sign):
        pts = []
        if teeth:
            count = max(5, int(B / 11))
            for k in range(count):
                u0 = pet + B * (0.05 + 0.9 * k / count)
                u1 = u0 + B * 0.9 / count * 0.62
                tooth = min(2.3, W * 0.075) * (0.5 if k == 0 else 1)
                pts += [wp(u0, sign * hw(u0)), wp(u1, sign * (hw(u1) + tooth))]
        else:
            for t in (0.07, 0.2, 0.36, 0.52, 0.68, 0.83, 0.94):
                u = pet + B * t
                pts.append(wp(u, sign * hw(u)))
        return pts

    a, b = side(-1), side(1)
    if teeth:
        d = pl([wp(pet, 0)] + a + [wp(L, 0)] + b[::-1], True)
    else:
        d = lens([wp(pet, 0)] + a + [wp(L, 0)], [wp(L, 0)] + b[::-1] + [wp(pet, 0)])
    sk.shape(d, s + 0.03, dur, tint)
    sk.line(sm([wp(0, 0), wp(L * 0.3, 0), wp(L * 0.65, 0), wp(L, 0)]), s, dur * 0.8)
    if W > 9:   # the midrib has two sides
        sk.line(sm([wp(pet + B * 0.05, 1.1), wp(L * 0.5, 0.9), wp(L * 0.9, 0.3)]), s + 0.02, dur * 0.7, 'f')

    q = lambda p0, p1, p2: 'M%s %sQ%s %s %s %s' % (f(p0[0]), f(p0[1]), f(p1[0]), f(p1[1]), f(p2[0]), f(p2[1]))
    if nv:
        veins = ''
        gap = 0.72 / (nv + 1)
        for j in range(1, nv + 1):
            for sign in (-1, 1):
                t0 = 0.05 + gap * j + (0.025 if sign > 0 else 0)
                u0, u1, u2 = pet + B * t0, pet + B * (t0 + 0.07), pet + B * (t0 + 0.17)
                veins += q(wp(u0, 0), wp(u1, sign * hw(u1) * 0.62), wp(u2, sign * hw(u2) * 0.86))
        sk.line(veins, s + 0.10, dur * 0.7, 'f')

    if hatch:
        # Engraved shading: lines run from the midrib towards the edge, long and dense on the
        # shaded side, short on the lit side, with a second set crossing them near the edge.
        fine = ''
        cross = ''
        step = 3.6 if W > 20 else 3.0
        u = pet + B * 0.06
        while u < L - B * 0.05:
            h = hw(u)
            for sign in (-1, 1):
                shaded = sign == shade
                ln = h * (0.86 if shaded else 0.34) * (1 + sk.jit(0.08))
                if ln < 1.5:
                    continue
                fine += q(wp(u + B * 0.012, sign * h * 0.07), wp(u + B * 0.055, sign * ln * 0.55), wp(u + B * 0.095, sign * ln))
                if shaded and h > 8:
                    e0, e1 = wp(u + B * 0.03, sign * h * 0.96), wp(u + B * 0.07, sign * h * 0.62)
                    cross += 'M%s %sL%s %s' % (f(e0[0]), f(e0[1]), f(e1[0]), f(e1[1]))
            u += step
        sk.line(fine, s + 0.14, dur * 0.6, 'h')
        if cross:
            sk.line(cross, s + 0.2, dur * 0.5, 'h h--light')


def feather(sk, base, ang, L, s, pairs=6, bend=0.08):
    """A chamomile leaf: a thin stalk with thread-like side branches."""
    ca, sa = math.cos(ang), math.sin(ang)

    def wp(u, v):
        vb = v + bend * L * (u / L) ** 2
        return (base[0] + ca * u - sa * vb, base[1] + sa * u + ca * vb)

    d = sm([wp(0, 0), wp(L * 0.5, 0), wp(L, 0)])
    for k in range(1, pairs + 1):
        u = L * (0.14 + 0.78 * k / pairs)
        ln = L * 0.27 * (1 - 0.55 * k / pairs) * (0.85 + sk.r.random() * 0.3)
        for sign in (-1, 1):
            a2 = sign * math.radians(40 + sk.r.random() * 16)
            end = (u + ln * math.cos(a2), ln * math.sin(a2))
            mid = (u + ln * 0.5 * math.cos(a2), ln * 0.5 * math.sin(a2))
            a3 = a2 - sign * 0.7
            barb = (mid[0] + ln * 0.42 * math.cos(a3), mid[1] + ln * 0.42 * math.sin(a3))
            d += pl([wp(u, 0), wp(*end)]) + pl([wp(*mid), wp(*barb)])
    sk.line(d, s, 0.14, 'i i--thin')


PETAL = [(0.0, 0.40), (0.25, 0.74), (0.55, 1.0), (0.82, 0.95), (0.95, 0.62)]


def petal(L, half):
    left = [(L * t, -half * k) for t, k in PETAL]
    right = [(L * t, half * k) for t, k in PETAL]
    return left + [(L, -half * 0.2), (L, half * 0.2)] + right[::-1]


def petal_marks(to_world, L, half):
    """The engraved lines on one petal: a centre ridge, two side ridges and ticks at the base."""
    d = pl([to_world(L * 0.1, 0), to_world(L * 0.72, 0)])
    for sign in (-1, 1):
        d += sm([to_world(L * 0.14, sign * half * 0.22), to_world(L * 0.45, sign * half * 0.5), to_world(L * 0.8, sign * half * 0.42)])
    for k in range(4):
        v = (k - 1.5) * half * 0.38
        d += pl([to_world(L * 0.04, v), to_world(L * 0.2 + abs(v) * 0.3, v * 1.25)])
    return d


def disc_hatch(place, rx, cy, ry, s, sk):
    """A cross-hatched dome: two families of curved lines clipped to the ellipse, and a scaled rim."""
    grid = ''
    for k in [-0.86 + 1.72 * i / 9 for i in range(10)]:
        half = rx * math.sqrt(max(0.0, 1 - k * k))
        y = cy + ry * k
        p0, p1, p2 = place(-half, y), place(0, y - ry * 0.16), place(half, y)
        grid += 'M%s %sQ%s %s %s %s' % (f(p0[0]), f(p0[1]), f(p1[0]), f(p1[1]), f(p2[0]), f(p2[1]))
    for k in [-0.86 + 1.72 * i / 9 for i in range(10)]:
        x = rx * k
        half = ry * math.sqrt(max(0.0, 1 - k * k))
        p0, p1, p2 = place(x, cy - half), place(x + rx * 0.1, cy), place(x, cy + half)
        grid += 'M%s %sQ%s %s %s %s' % (f(p0[0]), f(p0[1]), f(p1[0]), f(p1[1]), f(p2[0]), f(p2[1]))
    sk.line(grid, s, 0.08, 'h')
    rim = ''
    for i in range(22):
        a0 = 2 * math.pi * i / 22
        a1 = a0 + 2 * math.pi / 44
        p0, p1, p2 = place(rx * math.cos(a0), cy + ry * math.sin(a0)), place(rx * 1.07 * math.cos(a1), cy + ry * 1.09 * math.sin(a1)), place(rx * math.cos(a1 + 2 * math.pi / 44), cy + ry * math.sin(a1 + 2 * math.pi / 44))
        rim += 'M%s %sQ%s %s %s %s' % (f(p0[0]), f(p0[1]), f(p1[0]), f(p1[1]), f(p2[0]), f(p2[1]))
    sk.line(rim, s + 0.02, 0.06, 'f')


def daisy(sk, c, R, k, rot, n, s, spread=0.2, phase=0.0):
    """A chamomile flower seen at a tilt. k is how flat the tilt makes it (1 = face on)."""
    rd = R * 0.27
    cr, sr = math.cos(rot), math.sin(rot)
    place = lambda X, Y: (c[0] + cr * X - sr * Y, c[1] + sr * X + cr * Y)
    dome_y, dome_rx, dome_ry = -rd * (1 - k) * 0.35, rd, rd * min(1.0, k + 0.24)
    inside = lambda X, Y: (X / (dome_rx * 1.05)) ** 2 + ((Y - dome_y) / (dome_ry * 1.05)) ** 2 < 1

    angles = [2 * math.pi * i / n + phase + sk.jit(0.06) for i in range(n)]
    for order, th in enumerate(sorted(angles, key=math.sin)):          # far petals first
        ct, st = math.cos(th), math.sin(th)
        reach = R * (0.95 + sk.jit(0.06))
        r0 = rd * 0.8
        while inside(r0 * ct, r0 * st * k) and r0 < reach * 0.8:
            r0 += 1.0
        half = R * 0.09 * (1 + sk.jit(0.12))
        to_world = lambda u, v: place(r0 * ct + u * ct - v * st, (r0 * st + u * st + v * ct) * k)
        start = s + spread * order / n
        sk.shape(sm([to_world(u, v) for u, v in petal(reach - r0, half)], True), start, 0.1, 't-petal')
        sk.line(petal_marks(to_world, reach - r0, half), start + 0.05, 0.06, 'f')

    rim = [place(dome_rx * math.cos(a), dome_y + dome_ry * math.sin(a)) for a in [2 * math.pi * i / 14 for i in range(14)]]
    sk.shape(sm(rim, True), s + spread, 0.1, 't-disc')
    disc_hatch(place, dome_rx * 0.97, dome_y, dome_ry * 0.97, s + spread + 0.04, sk)
    marks = []
    while len(marks) < int(10 + R * 0.28):
        x, y = sk.jit(1), sk.jit(1)
        if x * x + y * y < 0.82 and sk.r.random() < 0.3 + 0.7 * (y + 1) / 2:
            marks.append(place(dome_rx * x, dome_y + dome_ry * y) + (0.6 + sk.r.random() * 0.5,))
    sk.dots(marks, s + spread + 0.08)


def daisy_side(sk, c, R, rot, s, n=11):
    """A chamomile flower seen from the side: a tall cone with the petals folded back."""
    rd = R * 0.3
    cr, sr = math.cos(rot), math.sin(rot)
    place = lambda X, Y: (c[0] + cr * X - sr * Y, c[1] + sr * X + cr * Y)
    mid = (n - 1) / 2
    for order, i in enumerate(sorted(range(n), key=lambda i: -abs(i - mid))):   # outer petals first
        rim = math.radians(90 + (i - mid) * 150 / (n - 1))
        th = math.radians(90 + (i - mid) * 150 / (n - 1) * 0.66) + sk.jit(0.05)
        bx, by = rd * 0.92 * math.cos(rim), rd * 0.26 * math.sin(rim)
        ct, st = math.cos(th), math.sin(th)
        reach = R * (0.80 + sk.jit(0.07)) * (0.86 + 0.14 * abs(math.cos(th)))
        half = R * 0.085 * (1 + sk.jit(0.12))
        to_world = lambda u, v: place(bx + u * ct - v * st, by + u * st + v * ct)
        start = s + 0.14 * order / n
        sk.shape(sm([to_world(u, v) for u, v in petal(reach, half)], True), start, 0.1, 't-petal')
        sk.line(petal_marks(to_world, reach, half), start + 0.05, 0.06, 'f')
    q = lambda X, Y: '%s %s' % tuple(f(v) for v in place(X, Y))
    cone = ('M' + q(-rd, 0) + 'C' + q(-rd, -rd * 0.8) + ' ' + q(-rd * 0.6, -rd * 1.3) + ' ' + q(0, -rd * 1.3)
            + 'C' + q(rd * 0.6, -rd * 1.3) + ' ' + q(rd, -rd * 0.8) + ' ' + q(rd, 0)
            + 'Q' + q(0, rd * 0.5) + ' ' + q(-rd, 0) + 'Z')
    sk.shape(cone, s + 0.14, 0.1, 't-disc')
    disc_hatch(lambda X, Y: place(X, Y - rd * 0.55), rd * 0.92, 0, rd * 0.72, s + 0.17, sk)
    marks = []
    while len(marks) < 16:
        x, y = sk.jit(0.8), -sk.r.random() * 1.1
        if abs(x) < 0.85 * math.sqrt(max(0.0, 1 - (y / 1.25) ** 2)) and sk.r.random() < 0.35 + 0.65 * (x + 1) / 2:
            marks.append(place(rd * x, rd * y) + (0.6 + sk.r.random() * 0.4,))
    sk.dots(marks, s + 0.22)


def bud(sk, c, r, rot, s):
    """A chamomile bud that has not opened yet."""
    cr, sr = math.cos(rot), math.sin(rot)
    place = lambda X, Y: (c[0] + cr * X - sr * Y, c[1] + sr * X + cr * Y)
    ring = [place(r * math.cos(a), r * 1.1 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(10)]]
    sk.shape(sm(ring, True), s, 0.08, 't-sepal')
    d = ''
    for x in (-0.55, 0.0, 0.55):
        d += sm([place(x * r * 0.9, r * 0.95), place(x * r * 0.75, 0), place(x * r * 0.3, -r * 1.02)])
    sk.line(d, s + 0.04, 0.08, 'f')


def floret(sk, base, ang, L, W, s, open_=False):
    """One lavender bud; with open_, the little flower at its tip has opened."""
    ca, sa = math.cos(ang), math.sin(ang)
    pt = lambda u, v: (base[0] + ca * u - sa * v, base[1] + sa * u + ca * v)
    q = lambda u, v: '%s %s' % tuple(f(x) for x in pt(u, v))
    d = ('M' + q(0, 0) + 'C' + q(L * 0.25, W) + ' ' + q(L * 0.8, W * 0.95) + ' ' + q(L, 0)
         + 'C' + q(L * 0.8, -W * 0.95) + ' ' + q(L * 0.25, -W) + ' ' + q(0, 0) + 'Z')
    sk.shape(d, s, 0.07, 't-bud')
    if open_:
        r = L * 0.2
        ring = [pt(L + r * 0.55 + r * math.cos(a), r * 0.85 * math.sin(a)) for a in [2 * math.pi * i / 6 for i in range(6)]]
        sk.shape(sm(ring, True), s + 0.03, 0.05, 't-bloom')
    return ('M' + q(L * 0.16, 0) + 'L' + q(L * 0.62, 0) + 'M' + q(L * 0.2, W * 0.45) + 'Q' + q(L * 0.5, W * 0.62) + ' ' + q(L * 0.78, W * 0.28)
            + 'M' + q(L * 0.2, -W * 0.45) + 'Q' + q(L * 0.5, -W * 0.62) + ' ' + q(L * 0.78, -W * 0.28))


def spike(sk, stem, t0, s, whorls=8, scale=1.0, lean=1):
    """The flowering top of a lavender stem, from t0 on the stem to its tip."""
    for j in range(whorls):
        t = t0 + (1 - t0) * (1 - (1 - j / whorls) ** 1.55) * 0.97
        (x, y), a = stem.at(t)
        size = scale * (1 - 0.42 * j / whorls)
        ribs = ''
        fan = [(72, 10.5), (50, 13.5), (30, 15)]
        for spread, ln in fan:
            for sign in (-lean, lean):
                ang = a + sign * math.radians(spread + sk.jit(6))
                off = sign * 1.2
                base = (x - math.sin(a) * off, y + math.cos(a) * off)
                ribs += floret(sk, base, ang, ln * size * (1 + sk.jit(0.08)), 3.5 * size, s + 0.5 * j / whorls,
                               open_=sk.r.random() < 0.3 and j < whorls - 2)
        ribs += floret(sk, (x, y), a + sk.jit(0.12), 13 * size, 3.4 * size, s + 0.5 * j / whorls + 0.02)
        sk.line(ribs, s + 0.5 * j / whorls + 0.04, 0.06, 'f')
    (x, y), a = stem.at(1.0)
    ribs = floret(sk, (x, y), a - 0.2, 10 * scale * 0.6, 2.4 * scale * 0.7, s + 0.52)
    ribs += floret(sk, (x, y), a + 0.25, 9 * scale * 0.6, 2.2 * scale * 0.7, s + 0.53)
    sk.line(ribs, s + 0.55, 0.05, 'f')


# ---------- The three plates ----------

def tea():
    sk = Sketch(7)
    trunk = Curve([(268, 640), (257, 560), (241, 470), (236, 380), (243, 290), (250, 205), (247, 128)])
    stem(sk, trunk, 3.6, 0.8, 0.0, 0.44)
    stem_ = trunk

    #        where, side, length, half-width, spread, droop
    leaves = [(0.13, -1, 200, 45, 64, 0.10), (0.25, 1, 192, 43, 60, 0.09), (0.39, -1, 176, 40, 57, 0.07),
              (0.52, 1, 158, 36, 54, 0.06), (0.64, -1, 134, 31, 50, 0.04), (0.75, 1, 112, 26, 46, 0.03),
              (0.87, -1, 86, 18, 38, 0.0), (0.93, 1, 72, 15, 33, 0.0)]
    for t, side, L, W, spread, droop in leaves:
        (x, y), a = stem_.at(t)
        nv = 7 if L > 150 else 6 if L > 100 else 4
        leaf(sk, (x, y), a + side * math.radians(spread), L, W, 0.05 + t * 0.52, bend=side * droop, nv=nv,
             pet=10 if L > 100 else 6, hatch=L > 60, shade=-side)
    (x, y), a = stem_.at(1.0)
    leaf(sk, (x, y), a - 0.06, 62, 7.5, 0.6, teeth=False, nv=0, pet=2, tint='t-leaf')
    return sk


def chamomile():
    sk = Sketch(11)
    main = Curve([(232, 640), (230, 560), (236, 470), (246, 380), (254, 290), (262, 215), (266, 186)])
    left = Curve([(236, 468), (212, 418), (170, 366), (136, 322), (121, 296)])
    right = Curve([(249, 352), (290, 338), (338, 312), (368, 288), (378, 276)])
    low_l = Curve([(231, 548), (212, 520), (192, 498), (182, 484)])
    low_r = Curve([(237, 452), (276, 452), (308, 446), (326, 440)])
    stem(sk, main, 2.4, 1.0, 0.0, 0.4)
    sk.line(left.path(steps=6), 0.2, 0.22)
    sk.line(right.path(steps=6), 0.26, 0.2)
    sk.line(low_l.path(steps=4), 0.12, 0.12)
    sk.line(low_r.path(steps=4), 0.2, 0.12)

    feather(sk, (230, 596), math.radians(-152), 92, 0.08, pairs=6, bend=-0.1)
    feather(sk, (231, 606), math.radians(-24), 100, 0.1, pairs=6, bend=0.1)
    feather(sk, (233, 512), math.radians(-30), 78, 0.16, pairs=5, bend=0.08)
    feather(sk, (198, 400), math.radians(-178), 62, 0.26, pairs=5, bend=-0.1)
    feather(sk, (250, 320), math.radians(-160), 60, 0.3, pairs=4, bend=-0.06)
    feather(sk, (306, 330), math.radians(-78), 50, 0.34, pairs=4, bend=0.1)

    bud(sk, (179, 474), 9.5, math.radians(-28), 0.24)
    bud(sk, (336, 437), 8.5, math.radians(62), 0.32)
    daisy_side(sk, (117, 278), 54, math.radians(-16), 0.42)
    daisy(sk, (384, 250), 50, 0.56, math.radians(24), 15, 0.46, phase=0.3)
    daisy(sk, (268, 140), 76, 0.74, math.radians(-8), 18, 0.5, spread=0.24, phase=0.1)
    return sk


def lavender():
    sk = Sketch(5)
    #          foot, shoulder, tip, where the flowers start, size
    stems = [((226, 640), (150, 420), (92, 170), 0.60, 0.92),
             ((254, 640), (330, 430), (392, 186), 0.61, 0.92),
             ((234, 640), (200, 380), (172, 84), 0.63, 1.0),
             ((248, 640), (292, 390), (322, 100), 0.63, 1.0),
             ((240, 640), (242, 360), (248, 44), 0.66, 1.08)]
    curves = []
    for k, (foot, mid, tip, t0, size) in enumerate(stems):
        bow = (mid[0] + (mid[0] - 240) * 0.08, mid[1])
        curve = Curve([foot, ((foot[0] + bow[0]) / 2 + (bow[0] - 240) * 0.1, (foot[1] + bow[1]) / 2), bow,
                       ((bow[0] + tip[0]) / 2, (bow[1] + tip[1]) / 2), tip])
        curves.append((curve, t0, size))
        stem(sk, curve, 1.6, 0.7, 0.02 * k, 0.4)

    # A tuft of narrow leaves at the foot, then pairs up each stem.
    for i, (deg, ln) in enumerate([(-158, 120), (-136, 150), (-112, 120), (-66, 126), (-44, 152), (-22, 118)]):
        leaf(sk, (240 + (i - 2.5) * 4, 640), math.radians(deg), ln, 6.2, 0.06 + 0.012 * i, bend=0.04 * (1 if deg > -90 else -1),
             teeth=False, nv=0, pet=1, tint='t-blade', dur=0.14, hatch=True)
    for k, (curve, t0, size) in enumerate(curves):
        for node in (0.2, 0.36) if k < 4 else (0.28,):
            (x, y), a = curve.at(node)
            for sign in (-1, 1):
                leaf(sk, (x, y), a + sign * math.radians(24 + sk.jit(5)), (78 - 26 * node) * size, 5.2, 0.14 + node * 0.3 + 0.01 * k,
                     bend=sign * 0.05, teeth=False, nv=0, pet=1, tint='t-blade', dur=0.12, hatch=True, shade=sign)
    for k, (curve, t0, size) in enumerate(curves):
        spike(sk, curve, t0, 0.28 + 0.02 * k, whorls=8 if size < 1.05 else 9, scale=size)
    return sk


# ---------- Loose pieces that fall as the reader scrolls ----------

def bits():
    """Small symbols, each drawn once and reused wherever a piece falls."""
    out = []

    def symbol(name, box, sk):
        out.append('<symbol id="bit-%s" viewBox="%s">%s</symbol>' % (name, box, sk.body()))

    sk = Sketch(1, timed=False)
    leaf(sk, (2, 20), 0.0, 76, 15, 0, bend=0.06, teeth=False, nv=4, pet=5, hatch=False)
    symbol('leaf', '0 0 80 40', sk)

    sk = Sketch(2, timed=False)
    sk.shape(sm([(4 + u, 8 + v) for u, v in petal(34, 5.5)], True), tint='t-petal')
    sk.line(pl([(8, 8), (27, 8)]), cls='f')
    symbol('petal', '0 0 42 16', sk)

    sk = Sketch(3, timed=False)
    daisy(sk, (24, 24), 21, 1.0, 0.0, 13, 0)
    symbol('daisy', '0 0 48 48', sk)

    sk = Sketch(4, timed=False)
    rib = floret(sk, (3, 9), 0.0, 26, 6.5, 0, open_=True)
    sk.line(rib, cls='f')
    symbol('floret', '0 0 40 18', sk)

    sk = Sketch(6, timed=False)
    stem = Curve([(4, 22), (30, 20), (60, 22), (84, 20)])
    sk.line(stem.path(steps=5))
    spike(sk, stem, 0.3, 0, whorls=4, scale=0.62)
    symbol('sprig', '0 0 96 44', sk)

    import re
    fills = {'t-petal': '#FBF8F3', 't-disc': '#E7BE68', 't-bud': '#C7B3D3', 't-bloom': '#E9E0EE', 't-leaf': '#D6DEC8'}
    body = ''.join(out)
    body = body.replace('<path class="i"', '<path style="fill:none;stroke:currentColor;stroke-width:0.9;stroke-linecap:round;stroke-linejoin:round"')
    body = body.replace('<path class="f"', '<path style="fill:none;stroke:currentColor;stroke-width:0.8;stroke-linecap:round;opacity:.75"')
    body = body.replace('<path class="h"', '<path style="fill:none;stroke:currentColor;stroke-width:0.6;opacity:.5"')
    body = body.replace('<path class="i i--thin"', '<path style="fill:none;stroke:currentColor;stroke-width:0.9;stroke-linecap:round"')
    body = re.sub(r'<path class="o ?([\w-]*)"', lambda m: '<path style="fill:%s;stroke:currentColor;stroke-width:0.7;stroke-linejoin:round"' % fills.get(m.group(1), '#FBF8F3'), body)
    body = body.replace('<g class="dots">', '<g style="fill:currentColor;opacity:.7">')
    return '<svg class="bits" aria-hidden="true" focusable="false" width="0" height="0" style="position:absolute">%s</svg>' % body


PLATES = {
    'tea': (tea, 'A line drawing of a tea sprig: a stem with eight toothed, pointed leaves and a closed bud at the tip.'),
    'chamomile': (chamomile, 'A line drawing of chamomile: three daisy-like flowers with domed centres, two buds and feathery leaves.'),
    'lavender': (lavender, 'A line drawing of lavender: five thin stems, each ending in a spike of small buds, with narrow leaves below.'),
}


def plate(name):
    make, label = PLATES[name]
    return make().svg(name, label)


SKETCH_CSS = '''
.sketch { --p: 1; overflow: visible; }
:is(.sketch, .bits) path { fill: none; stroke: var(--ink, #22291F); stroke-width: 1.2; stroke-linecap: round; stroke-linejoin: round; }
:is(.sketch, .bits) .f { stroke-width: 0.75; opacity: 0.85; }
:is(.sketch, .bits) .h { stroke-width: 0.5; opacity: 0.8; }
:is(.sketch, .bits) .h--light { stroke-width: 0.42; opacity: 0.55; }
:is(.sketch, .bits) .i--thin { stroke-width: 0.9; }
:is(.sketch, .bits) .o { fill: var(--paper, #FBF8F3); }
:is(.sketch, .bits) .t-leaf { fill: color-mix(in oklab, #9BAA7C 20%, var(--paper, #FBF8F3)); }
:is(.sketch, .bits) .t-blade { fill: color-mix(in oklab, #9BAA7C 16%, var(--paper, #FBF8F3)); }
:is(.sketch, .bits) .t-sepal { fill: color-mix(in oklab, #9BAA7C 22%, var(--paper, #FBF8F3)); }
:is(.sketch, .bits) .t-disc { fill: color-mix(in oklab, #E0AE3F 48%, var(--paper, #FBF8F3)); }
:is(.sketch, .bits) .t-bud { fill: color-mix(in oklab, #A58BB8 36%, var(--paper, #FBF8F3)); }
:is(.sketch, .bits) .t-bloom { fill: color-mix(in oklab, #A58BB8 22%, var(--paper, #FBF8F3)); }
:is(.sketch, .bits) .dots circle { fill: var(--ink, #22291F); opacity: 0.8; }
'''

def static_svg(name):
    """A finished drawing as a stand-alone file, for an <img>."""
    import re as _re
    make, label = PLATES[name]
    sk = make()
    body = _re.sub(r' pathLength="1" style="--s:[^"]*"', '', sk.body())
    body = _re.sub(r' style="--s:[^"]*"', '', body)
    css = SKETCH_CSS.replace(':is(.sketch, .bits)', 'svg').replace('.sketch { --p: 1; overflow: visible; }', '')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s"><style>%s</style>%s</svg>'
            % (sk.w, sk.h, label, css, body))


def build(page):
    import re as _re
    html = open(page).read()
    for name in PLATES:
        html = _re.sub(r'(<!-- sketch:%s -->).*?(<!-- /sketch -->)' % name, lambda m: m.group(1) + plate(name) + m.group(2), html, flags=_re.S)
        open('assets/img/sketch-%s.svg' % name, 'w').write(static_svg(name))
    html = _re.sub(r'(<!-- bits -->).*?(<!-- /bits -->)', lambda m: m.group(1) + bits() + m.group(2), html, flags=_re.S)
    open(page, 'w').write(html)
    print('built', page, {n: len(plate(n)) for n in PLATES})


if __name__ == '__main__':
    import re
    import sys
    if sys.argv[1] == 'build':
        build(sys.argv[2])
        sys.exit()
    page = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#FBF8F3;display:flex;gap:24px;padding:24px}'
            'svg.sketch{width:400px;height:auto;background:#FBF8F3}.small{width:150px!important}%s</style>%s%s'
            '<div style="display:flex;flex-direction:column;gap:14px;color:#36422E">%s</div>'
            % (SKETCH_CSS, bits(), ''.join(plate(n) for n in PLATES),
               ''.join('<svg class="sketch" width="150" height="%d" viewBox="0 0 %s"><use href="#bit-%s"/></svg>' % (h, box, n)
                       for n, box, h in (('leaf', '80 40', 75), ('petal', '42 16', 57), ('daisy', '48 48', 150), ('floret', '40 18', 68), ('sprig', '96 44', 69)))))
    open(sys.argv[1], 'w').write(page)
    print({n: len(plate(n)) for n in PLATES}, len(bits()))
