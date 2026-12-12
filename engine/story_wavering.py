"""Short: "The Wave Ring" (2026-12-wave-ring). Jace Harrick proposes to Zoey Mattinson at sunset (San Clemente, CA,
15 Nov 2026); she says yes, a wave comes in, he lifts her clear of the water and the ring is lost in the surf. Searchers
find nothing; the clip goes viral; LA jeweler Kyle Chan makes them a new ring for free in four days.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_wavering.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. No text, usernames, numbers or logos on the
phones, no shop signs or place names. The original ring is only ever a glint (no box, no open ring). The new ring:
rectangular (emerald-cut) stone on a white-gold band. Chan is not present when Jace puts the ring on Zoey's finger.
The wave rears and crashes BEHIND the couple; only foam washes round their feet.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person, gesture
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-wave-ring')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-wave-ring-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/64c7fb3f-2128-576e-ad6e-93b9a3b79eb4/scratchpad/wavering/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 42.368 s; speech runs re-measured in the wav (all within ~40 ms of timing.json).
# Tail 0.13 s -> 42.5 s = 51 beats at 72 BPM, so the loop restarts on a beat.
B = 10 / 3
TOTAL_TARGET = 51 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 42.368354)
TOTAL, NF = V.total, V.nf
for _cp in V.caps:
    _cp['end'] = min(_cp['end'], TOTAL - 0.05)
COLORS = {'NARR': '#ffffff', 'JACE': '#cfe6ff', 'ZOEY': '#ffd6e2', 'CHAN': '#d8f5c8'}

# ------------------------------------------------------------------ cast (plain clothes, no lettering)
JACE = dict(name='jace', skin='#e9bf98', hair='short', hair_col='#6a4a32', top='cardigan', top_col='#2f4f73',
            inner_col='#eef0f2', pants='#cbbf9f', shoes=None, seed=51, full_sleeve=True, stubble=True)
ZOEY = dict(name='zoey', skin='#f1cfae', hair='long', hair_col='#b07d42', top='dress', top_col='#f3ece0', plain=True,
            pants='#f3ece0', shoes=None, seed=52)
CHAN = dict(name='chan', skin='#e2b088', hair='short', hair_col='#17110d', top='cardigan', top_col='#3d4a3f',
            inner_col='#e8e2d4', pants='#2f3138', shoes='#22252b', seed=53, full_sleeve=True)
SEARCHERS = [
    dict(name='s1', skin='#c99470', hair='short', hair_col='#2a1f19', top='cardigan', top_col='#7a5a3c', inner_col='#d9d0bc',
         pants='#3a3f4a', shoes='#2a2a2a', seed=61, full_sleeve=True, cap='#4a5a6a'),
    dict(name='s2', skin='#f0cfae', hair='bun', hair_col='#6a4a30', top='cardigan', top_col='#8a4a5a', inner_col='#efe6d4',
         pants='#3a3a4a', shoes='#2a2a2a', seed=62, full_sleeve=True),
    dict(name='s3', skin='#8a5a3c', hair='short', hair_col='#1c1410', top='cardigan', top_col='#4a6a5a', inner_col='#d9d0bc',
         pants='#2f3440', shoes='#2a2a2a', seed=63, full_sleeve=True, beard=True),
    dict(name='s4', skin='#e2b088', hair='pony', hair_col='#3a2a1e', top='cardigan', top_col='#b07a3a', inner_col='#efe6d4',
         pants='#3a3f4a', shoes='#2a2a2a', seed=64, full_sleeve=True),
]
for _s in [JACE, ZOEY, CHAN] + SEARCHERS:
    _s.setdefault('hs', 1.0)

SPK = {'jace': 'JACE', 'zoey': 'ZOEY', 'chan': 'CHAN'}
rig.EXPR['joy'] = (-4, 0.9, 'happy', 'grin')
rig.EXPR['adore'] = (6, 0.6, 'soft', 'smile')
rig.EXPR['shock'] = (14, 2.0, 'wide', 'o')
rig.EXPR['worried'] = (20, 1.0, 'dot', 'flat')
rig.EXPR['lost'] = (18, 0.6, 'dot', 'frown')
rig.EXPR['search'] = (12, 0.4, 'dot', 'flat')
rig.EXPR['plea'] = (16, 1.0, 'dot', 'smile0')
rig.EXPR['wry'] = (10, 0.6, 'dot', 'smile0')
rig.EXPR['relaxed'] = (0, 0.2, 'soft', 'smile0')
rig.EXPR['focus'] = (-6, -0.2, 'dot', 'flat')
rig.EXPR['hug'] = (8, 0.4, 'closed', 'smile')
rig.EXPR['moved'] = (10, 0.5, 'closed', 'smile')


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    return {4: 3}.get(m, m)          # ovals only: shape 4 (flat-top "D") reads as a grin on sad / tender lines


def person(c, spec, x, y, h, T, gest=None, **st):
    """upright rig person (feet at x, y); speaker mouths + small talking gesture"""
    st.setdefault('mouth', mouth_of(spec, T))
    spk = SPK.get(spec['name'])
    if spk and gest and V.speaking(spk, T) and st.get(gest) is not None:
        gx, gy = gesture(T, spec.get('seed', 0), 0.8)
        hx, hy = st[gest]
        st[gest] = (hx + gx, hy + gy)
    draw_person(c, spec, x, y, h, st, T)


def rotv(vx, vy, deg):
    r = math.radians(deg)
    return vx * math.cos(r) - vy * math.sin(r), vx * math.sin(r) + vy * math.cos(r)


def ik_pick(sx, sy, tx, ty, l1, l2, pref):
    best = None
    for bend in (1, -1):
        (ex, ey), (hx, hy) = rig.ik(sx, sy, tx, ty, l1, l2, bend)
        sc = (ex - (sx + tx) / 2) * pref[0] + (ey - (sy + ty) / 2) * pref[1]
        if best is None or sc > best[0]:
            best = (sc, (ex, ey), (hx, hy))
    return best[1], best[2]


def arm(c, x, y, h, spec, side, elbow, hand, rot=0.0, hand_draw=True):
    """solid, joined sleeve arm over an upright rig person whose own hand on that side was None (local u from the feet).
    rot: the person's body rotation about the feet (deg)."""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    ox, oy = rotv(side * 11.0 * u, -51.5 * u, rot)
    sx, sy = x + ox, y + oy
    ehx, ehy = x + elbow[0] * u, y + elbow[1] * u
    tx, ty = x + hand[0] * u, y + hand[1] * u
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u, 13.2 * u, (ehx - (sx + tx) / 2, ehy - (sy + ty) / 2))
    p = poly([(sx, sy), (ex, ey), (hx, hy)], False)
    wd = 4.6 * u if spec.get('full_sleeve') else 1.25 * u
    if spec.get('full_sleeve'):
        c.drawPath(p, strokep(INK, wd + 2 * sw))
        c.drawPath(p, strokep(spec['top_col'], wd))
        c.drawLine(sx, sy, ex, ey, strokep(shade(spec['top_col'], 0.14), wd * 0.32, 0.5))
    else:   # dress: plain stick arm like the rig's own
        c.drawPath(p, strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
    if hand_draw:
        c.drawCircle(hx, hy, 3.1 * u, fillp(spec['skin']))
        c.drawCircle(hx, hy, 3.1 * u, strokep(INK, sw * 0.8))
    return hx, hy


def hand_dot(c, spec, x, y, u):
    c.drawCircle(x, y, 3.1 * u, fillp(spec['skin']))
    c.drawCircle(x, y, 3.1 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))


# ------------------------------------------------------------------ posed figure (kneeling / carried)
def W_of(P):
    u = P['h'] / 90.0
    x, y, r = P['x'], P['y'], P.get('rot', 0.0)

    def W(lx, ly):
        vx, vy = rotv(lx * u, (ly + 24) * u, r)
        return x + vx, y + vy
    return W


def to_local(P, wx, wy):
    u = P['h'] / 90.0
    vx, vy = rotv(wx - P['x'], wy - P['y'], -P.get('rot', 0.0))
    return vx / u, vy / u - 24


def leg_draw(c, spec, pts, u, d, back):
    sw = clamp(u * 1.05, 2.2, 5.0)
    col = shade(spec['pants'], -0.18) if back else spec['pants']
    pth = poly(pts, False)
    if spec['top'] == 'dress':      # bare legs under a dress
        c.drawPath(pth, strokep(INK, 3.4 * u + sw * 1.6))
        c.drawPath(pth, strokep(shade(spec['skin'], -0.06 if back else 0), 3.4 * u))
    else:
        c.drawPath(pth, strokep(INK, 4.6 * u + sw * 1.6))
        c.drawPath(pth, strokep(col, 4.6 * u))
    (kx, ky), (fx, fy) = pts[1], pts[2]
    L = math.hypot(fx - kx, fy - ky) + 1e-6
    sx, sy = rotv((fx - kx) / L, (fy - ky) / L, -90 * d)
    c.save()
    c.translate(fx + sx * 1.6 * u, fy + sy * 1.6 * u)
    c.rotate(math.degrees(math.atan2(sy, sx)))
    draw(c, oval(0, 0, 4.4 * u, 2.4 * u), spec['shoes'] or spec['skin'], INK, sw * 0.8)
    c.restore()


def fig_legs(P):
    u = P['h'] / 90.0
    W = W_of(P)
    d = 1 if P.get('facing', 0.0) >= 0 else -1
    legs = []
    for s in (-1, 1):
        hp = W(s * P.get('hipw', 2.5), -24)
        f = P['f1'] if s < 0 else P['f2']
        kp = P.get('k1' if s < 0 else 'k2', (d, 0.0))
        knee, foot = ik_pick(hp[0], hp[1], f[0], f[1], 12.6 * u, 12.6 * u, kp)
        legs.append((s, [hp, knee, foot]))
    return legs


def fig_arms(c, spec, P, sides=(-1, 1)):
    u = P['h'] / 90.0
    W = W_of(P)
    rot = P.get('rot', 0.0)
    sw = clamp(u * 1.05, 2.2, 5.0)
    out = {}
    for s in sides:
        key = 'hl' if s < 0 else 'hr'
        lx, ly = P.get(key, (s * 15, -31))
        tx, ty = W(lx, ly)
        sx, sy = W(s * 11.0, -51.5)
        pref = P.get('el' if s < 0 else 'er', (s, 0.6))
        pw = rotv(pref[0], pref[1], rot)
        (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u, 13.2 * u, pw)
        pth = poly([(sx, sy), (ex, ey), (hx, hy)], False)
        if spec.get('full_sleeve'):
            wd = 4.6 * u
            c.drawPath(pth, strokep(INK, wd + 2 * sw))
            c.drawPath(pth, strokep(spec['top_col'], wd))
        else:
            c.drawPath(pth, strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
        c.drawCircle(hx, hy, 3.1 * u, fillp(spec['skin']))
        c.drawCircle(hx, hy, 3.1 * u, strokep(INK, sw * 0.8))
        out[s] = (hx, hy)
    return out


def draw_fig(c, spec, P, T, arms=True, body=True, mouth=None, shadow=True):
    u = P['h'] / 90.0
    legs = fig_legs(P)
    rot = P.get('rot', 0.0)
    d = 1 if P.get('facing', 0.0) >= 0 else -1
    if body and shadow and P.get('gy') is not None:
        W = W_of(P)
        xs = [P['x'], W(0, -72)[0]] + [pts[2][0] for _, pts in legs]
        c.drawOval(skia.Rect.MakeLTRB(min(xs) - 10 * u, P['gy'] - 3.0 * u, max(xs) + 10 * u, P['gy'] + 3.0 * u),
                   fillp('#000000', 0.22))

    def dl():
        for s, pts in legs:
            leg_draw(c, spec, pts, u, d, s < 0)
    if body and not P.get('legs_front'):
        dl()
    if body:
        st = dict(legs='none', shadow=False, lhand=None, rhand=None, bob=False, facing=P.get('facing', 0.0),
                  expr=P.get('expr', 'neutral'), tilt=P.get('tilt', 0.0), nod=P.get('nod', 0.0), look=P.get('look', 0.0),
                  mouth=mouth_of(spec, T) if mouth is None else mouth, noblink=P.get('noblink', False))
        c.save()
        c.translate(P['x'], P['y'])
        c.rotate(rot)
        draw_person(c, spec, 0, 24 * u, P['h'], st, T)
        c.restore()
    if body and P.get('legs_front'):
        dl()
    if arms:
        return fig_arms(c, spec, P)
    return None


def with_hands_world(P, hl=None, hr=None):
    P = dict(P)
    if hl is not None:
        P['hl'] = to_local(P, *hl)
    if hr is not None:
        P['hr'] = to_local(P, *hr)
    return P


def p_kneel(x, g, h, d=1, lean=10.0, **kw):
    """on one knee: front foot planted forward (d), back knee on the ground"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 13.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 12.5 * u, g), k2=(0.0, -1.0),
             f1=(x - d * 12.5 * u, g - 0.6 * u), k1=(0.0, 1.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


# ------------------------------------------------------------------ small helpers
def blurred(c, fn, rx, ry=0.1):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(rx, ry))
    c.saveLayer(None, p)
    fn()
    c.restore()


def tint(c, col, a, mode=skia.BlendMode.kSrcOver):
    p = skia.Paint()
    p.setColor(hexc(col, a))
    p.setBlendMode(mode)
    c.drawRect(skia.Rect.MakeWH(VW, VH), p)


def star4(c, x, y, s, a=1.0, rot=20, col='#ffffff'):
    if s <= 0.3 or a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    p = poly([(-s, 0), (-s * 0.13, -s * 0.13), (0, -s), (s * 0.13, -s * 0.13), (s, 0), (s * 0.13, s * 0.13), (0, s),
              (-s * 0.13, s * 0.13)])
    c.drawCircle(0, 0, s * 0.55, fillp(col, 0.25 * a))
    c.drawPath(p, fillp(col, a))
    c.restore()


def heart(c, x, y, s, col='#ff4f7a', a=1.0):
    p = skia.Path()
    p.moveTo(x, y + s * 0.9)
    p.cubicTo(x - s * 1.4, y - s * 0.1, x - s * 0.7, y - s * 1.15, x, y - s * 0.45)
    p.cubicTo(x + s * 0.7, y - s * 1.15, x + s * 1.4, y - s * 0.1, x, y + s * 0.9)
    p.close()
    c.drawPath(p, fillp(col, a))
    c.drawPath(p, strokep('#ffffff', max(1.5, s * 0.12), 0.8 * a))


def shake(cam, amt, T, seed=0):
    if amt <= 0:
        return cam
    return VCam(cam.cx + amt * 10 * math.sin(T * 37 + seed), cam.cy + amt * 8 * math.sin(T * 43 + seed * 2), cam.z)


# ------------------------------------------------------------------ sunset beach set
HZ = 860           # horizon (world y)


def sunset_sky(c, cam, dusk=0.0, sun_x=780, sun_y=None, sun_a=1.0):
    top = mix('#3a2c66', '#141634', dusk)
    mid = mix('#c25a7c', '#3a2e5a', dusk)
    low = mix('#f59a5c', '#7a4a6a', dusk)
    hz = mix('#ffd69a', '#b07a6a', dusk)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, [top, top, mid, low, hz, hz],
                                                                     [0, 0.08, 0.30, 0.42, 0.5, 1.0])))
    with vlayer(c, cam, 0.12):
        sy = HZ - 70 + 160 * dusk if sun_y is None else sun_y
        if sun_a > 0 and dusk < 0.95:
            glow(c, sun_x, sy, 520, '#ffcf8a', 0.55 * (1 - dusk) * sun_a)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(-2000, -2000, 3000, HZ))
            c.drawCircle(sun_x, sy, 92, fillp('#fff0c0', (1 - dusk) * sun_a))
            c.restore()
        # long thin clouds lit from below
        for k in range(6):
            x = -300 + k * 330 + 60 * hash01(k, 3)
            y = 330 + 300 * hash01(k, 4)
            w = 260 + 200 * hash01(k, 5)
            draw(c, rrect(x, y, w, 26, 13), mix('#f4a07a', '#5a4a6a', dusk), None, 0, fa=0.55)
            c.drawLine(x + 14, y + 24, x + w - 14, y + 24, strokep(mix('#ffd0a0', '#6a5a7a', dusk), 4, 0.6))


def sea(c, cam, T, dusk=0.0, y0=HZ, y1=1400, depth=0.5, sun_x=780, glitter=1.0, x0=-1200, x1=2400):
    with vlayer(c, cam, depth):
        far, near = mix('#7a6a9a', '#2e3354', dusk), mix('#2f6a84', '#1a2c44', dusk)
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fillp(None, 1, shader=lin(0, y0, 0, y1, [far, near])))
        c.drawLine(x0, y0, x1, y0, strokep(mix('#ffd8a8', '#8a6a7a', dusk), 3, 0.8))
        # swell lines
        for r in range(9):
            f = (r + 0.5) / 9
            y = y0 + (y1 - y0) * f ** 1.4
            for k in range(14):
                ph = hash01(k + r * 17, 2)
                x = x0 + ((k * 260 + ph * 200 + T * (12 + 20 * f)) % 3600)
                c.drawLine(x, y, x + 60 + 120 * f, y, strokep(mix('#a9d4e0', '#5a6a8a', dusk), 2 + 3 * f, 0.35))
        # sun glitter path
        if glitter > 0:
            for k in range(70):
                ph = (T * 0.9 + hash01(k, 7)) % 1.0
                f = hash01(k, 8)
                y = y0 + 6 + (y1 - y0) * 0.9 * f ** 1.5
                x = sun_x + (hash01(k, 9) - 0.5) * (40 + 420 * f)
                L = 10 + 40 * f
                c.drawLine(x - L / 2, y, x + L / 2, y, strokep(mix('#ffe2a0', '#b0a0c0', dusk), 2 + 3 * f,
                                                               glitter * math.sin(ph * math.pi) * 0.9))


def sand(c, cam, T, y0=1240, dusk=0.0, depth=1.0, x0=-1200, x1=2400, wet=180, foam_line=True):
    with vlayer(c, cam, depth):
        wcol = mix('#a67c66', '#4a4054', dusk)
        dcol = mix('#d9ae84', '#6a5a62', dusk)
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, 3200), fillp(None, 1, shader=lin(0, y0, 0, y0 + wet * 2.5, [wcol, wcol, dcol])))
        # wet-sand sheen (sky reflection)
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + wet), fillp(None, 1, shader=lin(0, y0, 0, y0 + wet, [
            hexc(mix('#ffc09a', '#6a5a7a', dusk), 0.45), hexc('#ffc09a', 0)])))
        for k in range(40):
            x = x0 + (x1 - x0) * hash01(k, 21)
            y = y0 + wet * 1.2 + 900 * hash01(k, 22)
            c.drawOval(skia.Rect.MakeXYWH(x, y, 10 + 18 * hash01(k, 23), 4 + 4 * hash01(k, 24)), fillp(shade(dcol, -0.12), 0.6))
        if foam_line:
            sw_ = 18 * math.sin(T * 0.9)
            pts = [(x0 + k * 120, y0 + 8 + sw_ + 8 * math.sin(k * 1.3 + T * 1.4)) for k in range(int((x1 - x0) / 120) + 2)]
            c.drawPath(smooth_path(pts, False), strokep('#ffffff', 9, 0.75))
            c.drawPath(smooth_path([(x, y + 14) for x, y in pts], False), strokep('#ffffff', 3, 0.4))


def wave(c, T, base, peak_x, H, crash=0.0, x0=-500, x1=1600, dusk=0.0):
    """big breaking wave seen from the beach: rears up (H tall at peak_x), lip curling to the left; crash 0..1 = lip falls
    into a spray burst that billows up and out behind whatever is drawn after it"""
    fall = ease_in(clamp(crash * 1.7))
    Hc = H * (1 - 0.62 * fall)

    def prof(x):
        return 0.16 + 0.84 * math.exp(-((x - peak_x) / 640) ** 2)
    xs = np.linspace(x0, x1, 64)
    pts = [(x, base - Hc * prof(x) + 9 * math.sin(x * 0.013 + T * 1.7)) for x in xs]
    body = poly([(x0, base + 80)] + pts + [(x1, base + 80)])
    top_c = mix('#79d0c6', '#4a7a8a', dusk)
    c.drawPath(body, fillp(None, 1, shader=lin(0, base - H, 0, base + 80, [top_c, mix('#2f8f98', '#244a5a', dusk),
                                                                           mix('#1a4a60', '#12243a', dusk)])))
    c.save()
    c.clipPath(body, doAntiAlias=True)
    # translucent glow where the sun shines through the thin top of the wave
    glow(c, peak_x + 120, base - Hc * 0.72, Hc * 0.9, '#d8ffb0', 0.30 * (1 - dusk))
    # face streaks bending up into the curl
    for k in range(22):
        fx = x0 + (x1 - x0) * hash01(k, 31)
        fy = base + 40
        ty = base - Hc * prof(fx) * (0.5 + 0.4 * hash01(k, 32))
        drift = 26 * math.sin(T * 1.3 + k)
        c.drawPath(smooth_path([(fx, fy), (fx + 30 + drift, (fy + ty) / 2), (fx - 20 + drift, ty)], False),
                   strokep('#ffffff', 3 + 3 * hash01(k, 33), 0.16))
    # barrel shadow under the lip
    bx, by = peak_x - 120, base - Hc * 0.55
    c.drawOval(skia.Rect.MakeLTRB(bx - 220, by - Hc * 0.28, bx + 160, by + Hc * 0.3), fillp('#0e2c3c', 0.45 * (1 - fall)))
    c.restore()
    # lip: thick curl from the crest reaching over to the left
    cu = 1 - fall
    if cu > 0.02:
        py = base - Hc
        lip = smooth_path([(peak_x + 220, py + 30), (peak_x + 40, py - 18 * cu), (peak_x - 170, py + 10),
                           (peak_x - 300, py + 150 * cu + 60 * fall), (peak_x - 330, py + 260 * cu)], False, 0.5)
        c.drawPath(lip, strokep(mix('#5fbdb6', '#3a6a7a', dusk), 78 * cu + 10, 1.0))
        c.drawPath(lip, strokep('#ffffff', 26 * cu + 6, 0.92))
        for k in range(9):
            t = k / 8
            ax = lerp(peak_x + 200, peak_x - 320, t)
            ay = py - 10 * cu + (220 * cu) * t ** 2.2
            r = (16 + 18 * hash01(k, 41)) * cu + 6
            c.drawCircle(ax + 6 * math.sin(T * 5 + k), ay - 20 * cu, r, fillp('#ffffff', 0.92))
        # spray flicking off the lip
        for k in range(16):
            ph = (T * 1.6 + hash01(k, 42)) % 1.0
            sx = peak_x - 320 + 520 * hash01(k, 43)
            sy = py - 40 - 120 * ph
            c.drawCircle(sx - 60 * ph, sy, (3 + 6 * hash01(k, 44)) * cu, fillp('#ffffff', 0.8 * (1 - ph)))
    # foam crest along the whole wave top
    for k, (x, y) in enumerate(pts):
        p_ = prof(x)
        if p_ < 0.3:
            continue
        r = (10 + 22 * p_) * (1 + 0.15 * math.sin(T * 4 + k))
        c.drawCircle(x, y + 4, r, fillp('#f4fbff', 0.85 * p_))
    c.drawPath(smooth_path(pts, False), strokep(mix('#ffc27a', '#9a8aa0', dusk), 6, 0.55))
    # crash: white spray billowing up and out (all behind the figures drawn afterwards)
    if crash > 0:
        e = ease_out(clamp(crash * 1.25))
        for k in range(46):
            h1, h2, h3 = hash01(k, 51), hash01(k, 52), hash01(k, 53)
            sx = peak_x - 760 + 1500 * h1
            rise = (0.25 + 0.95 * h2) * H * e * (0.6 + 0.4 * math.exp(-((sx - peak_x) / 700) ** 2))
            sy = base - 40 - rise + 140 * clamp(crash - 0.6) ** 2
            r = (36 + 100 * h3) * (0.4 + 0.9 * e)
            a = 0.92 * (1 - clamp((crash - 0.55) / 0.45) ** 1.5)
            c.drawCircle(sx, sy, r, fillp(mix('#ffffff', '#d8eef4', h3), a))


def whitewash(c, T, y, x0, x1, amt, seed=0):
    """low foam rushing round the feet (drawn after the figures; at most ankle height)"""
    if amt <= 0:
        return
    n = int((x1 - x0) / 46) + 2
    for k in range(n):
        x = x0 + k * 46 + 16 * math.sin(T * 3 + k + seed)
        r = (16 + 14 * hash01(k, 61 + seed)) * amt
        c.drawOval(skia.Rect.MakeLTRB(x - r * 2.2, y - r * 0.55, x + r * 2.2, y + r * 0.7), fillp('#ffffff', 0.82 * amt))
    c.drawLine(x0, y - 4, x1, y - 4, strokep('#ffffff', 6 * amt, 0.6))


# ------------------------------------------------------------------ hook / loop composition
G_HOOK = 1320      # sand where the couple are (feet)
JX, ZX = 390, 670
HJ, HZ_H = 540, 525


def hook_wave(hk):
    """wave height factor and crash amount at hook-local time hk (hk<0 = the loop build-up)"""
    if hk < 0:
        rear = lerp(0.35, 0.92, ease_out(clamp((hk + 1.7) / 1.7)))
    else:
        rear = 0.92 + 0.08 * ease_io(clamp(hk / 2.8))
    crash = clamp((hk - 2.95) / 1.1)
    return rear, crash


def couple_hook(c, hk, react=0.0):
    """Jace on one knee offering (glint in his raised hand), Zoey hands to mouth nodding yes"""
    uJ = HJ / 90.0
    nod = 0.22 + 0.22 * math.sin(hk * 7.5)
    J = p_kneel(JX, G_HOOK, HJ, 1, lean=lerp(6, -4, react), facing=lerp(0.55, -0.2, react), expr='adore' if react < 0.5 else 'shock',
                look=lerp(1.0, 0.6, react), tilt=lerp(-4, 8, react))
    hand = (lerp(JX + 168, JX + 135, react), lerp(G_HOOK - 41 * uJ, G_HOOK - 50 * uJ, react))
    J = with_hands_world(J, (JX + 4 * uJ, G_HOOK - 25 * uJ), hand)
    J['el'] = (-1, 0.6)
    J['er'] = (0.3, 1.0)
    hands = draw_fig(c, JACE, J, hk, mouth=0)
    if react < 0.5:   # the ring, only a glint
        hx, hy = hands[1]
        star4(c, hx + 2, hy - 3.5 * uJ, 3.2 * uJ * (0.8 + 0.25 * math.sin(hk * 9)), 0.95, 20 + hk * 40)
    uZ = HZ_H / 90.0
    face = lerp(-0.5, 0.35, react)
    person(c, ZOEY, ZX, G_HOOK, HZ_H, hk, facing=face, expr='joy' if react < 0.5 else 'shock', nod=nod * (1 - react),
           tilt=lerp(-5, 6, react) + 3 * math.sin(hk * 7.5) * (1 - react), lhand=None, rhand=None, mouth=0)
    my = -72 + 6.4 + nod * 3.0 * (1 - react)
    fx = face * 4.2
    arm(c, ZX, G_HOOK, HZ_H, ZOEY, -1, (-20, -40), (fx - 1.6, my + 3.2))
    arm(c, ZX, G_HOOK, HZ_H, ZOEY, 1, (20, -40), (fx + 1.4, my + 4.6))


def hook_scene(c, cam, hk, dusk=0.0):
    rear, crash = hook_wave(hk)
    sunset_sky(c, cam, dusk)
    sea(c, cam, hk, dusk, HZ, 1260, 0.5)
    with vlayer(c, cam, 0.85):
        wave(c, hk, 1215, 700, 640 * rear, crash, dusk=dusk)
    sand(c, cam, hk, 1230, dusk)
    react = ease_io(ramp(hk, 3.05, 3.45))
    with vlayer(c, cam, 1.0):
        # backwash sheet sliding in from behind
        if crash > 0:
            e = ease_out(ramp(hk, 3.3, 3.9))
            c.drawRect(skia.Rect.MakeLTRB(-600, 1230, 1700, 1230 + 130 * e), fillp('#bfe6ee', 0.35 * e))
        couple_hook(c, hk, react)
        whitewash(c, hk, G_HOOK + 6, -300, 1400, ease_out(ramp(hk, 3.45, 3.95)))
    K.vvignette(c, 0.42)


def cam_hook(hk):
    """hk = 0 is the exact loop landing framing; fast push-in toward the couple"""
    e = ease_out(clamp(hk / 3.0))
    return VCam(lerp(540, 545, e) + 3 * math.sin(hk * 1.3), lerp(960, 1010, e) + 2 * math.sin(hk * 1.1), lerp(1.0, 1.16, e))


def sh_hook(c, lt, dur, T):
    cam = shake(cam_hook(lt), 0.9 * ramp(lt, 3.1, 3.3) * (1 - ramp(lt, 3.6, 4.0)), T, 1)
    hook_scene(c, cam, lt)


# ------------------------------------------------------------------ line 2: he lifts her, the glint falls into the foam
G_LIFT = 1500


def sh_lift(c, lt, dur, T):
    # camera follows the glint down into the foam
    dn = ease_io(ramp(lt, 1.75, 2.55))
    base = vcam(lt, dur, (560, 1020, 1.0), (520, 1000, 1.06), 'lin', 0.5, 2)
    cam = VCam(lerp(base.cx, 600, dn), lerp(base.cy, 1330, dn), lerp(base.z, 1.45, dn))
    sunset_sky(c, cam, 0.08)
    sea(c, cam, T, 0.08, HZ, 1360, 0.5)
    with vlayer(c, cam, 0.85):
        wave(c, T, 1300, 300, 170, 0.0)      # spent wave rolling on, low, behind them
    with vlayer(c, cam, 1.0):
        # shallow water / foam sheet they stand in
        c.drawRect(skia.Rect.MakeLTRB(-600, 1330, 1800, 3000), fillp(None, 1, shader=lin(0, 1330, 0, 1900, ['#5aa7b4', '#3f8a9a'])))
        for k in range(7):
            y = 1360 + k * 60 + 10 * math.sin(T * 2 + k)
            c.drawPath(smooth_path([(-600 + j * 160, y + 10 * math.sin(j + T * 2.4 + k)) for j in range(16)], False),
                       strokep('#ffffff', 5, 0.35))
        rise = ease_out(ramp(lt, 0.0, 0.7))
        turn = ease_io(ramp(lt, 0.6, 1.6))
        jx, g = lerp(470, 430, turn), G_LIFT
        hJ = 560
        uJ = hJ / 90.0
        jrot = lerp(12, 0, rise)
        # Jace standing in the wash, facing her
        person(c, JACE, jx, g, hJ, T, facing=0.45, expr='adore' if lt < 1.8 else 'shock', rot=jrot, lhand=None, rhand=None,
               mouth=0, nod=0.25, tilt=-4)
        # Zoey held across his arms: hip at his waist, legs over his right arm, faces turned to each other
        hZ = 430
        uZ = hZ / 90.0
        hipx, hipy = jx + 27 * uJ, g - lerp(24, 31, rise) * uJ
        Zp = dict(h=hZ, x=hipx, y=hipy, rot=-8, hipw=2.0, facing=-0.55, expr='joy' if lt < 1.8 else 'shock', tilt=-10,
                  f1=(hipx + 15 * uZ, hipy + 15 * uZ), f2=(hipx + 18 * uZ, hipy + 13 * uZ), k1=(0.4, -1), k2=(0.4, -1))
        neck = (jx + 8 * uJ, g - 54 * uJ)
        Zp = with_hands_world(Zp, neck, (hipx + 6 * uZ, hipy - 4 * uZ))
        Zp['el'] = (-1, 0.4)
        draw_fig(c, ZOEY, Zp, T, mouth=0, shadow=False)
        WZ = W_of(Zp)
        back = WZ(-9, -40)
        legs = fig_legs(Zp)
        knee = legs[0][1][1]
        ah = arm(c, jx, g, hJ, JACE, -1, (-6, -26), ((back[0] - jx) / uJ, (back[1] - g) / uJ), rot=jrot)
        rh = arm(c, jx, g, hJ, JACE, 1, (10, -20), ((knee[0] - jx) / uJ - 1, (knee[1] - g) / uJ + 3), rot=jrot)
        # the glint slips from his hand and tumbles into the foam
        t0 = 1.75
        if lt >= t0:
            k = lt - t0
            gx = rh[0] + 30 * k
            gy = rh[1] + 0.5 * 2600 * k * k
            water = 1505
            if gy < water:
                star4(c, gx, gy, 24 + 8 * math.sin(k * 30), 1.0, k * 900)
                c.drawCircle(gx, gy, 3, fillp('#ffffff'))
            else:
                tk = math.sqrt(2 * (water - rh[1]) / 2600)
                age = k - tk
                gx = rh[0] + 30 * tk
                if age < 0.7:
                    for j in range(8):
                        a = math.pi * (0.15 + 0.7 * j / 7)
                        r = 90 * age / 0.7
                        c.drawCircle(gx + math.cos(a) * r * (1 if j % 2 else -1), water - math.sin(a) * r * 0.9 + 160 * age * age,
                                     5 * (1 - age), fillp('#ffffff', 0.9 * (1 - age / 0.7)))
                    c.drawOval(skia.Rect.MakeLTRB(gx - 70 * age - 10, water - 10 * age - 3, gx + 70 * age + 10, water + 10 * age + 3),
                               strokep('#ffffff', 3, 1 - age / 0.7))
                # a faint flicker under the swirling foam, then gone
                fl = (1 - clamp(age / 0.55)) * (0.5 + 0.5 * math.sin(age * 40))
                star4(c, gx + 10 * age, water + 16 + 30 * age, 10 * fl, fl, age * 300)
                # foam swirling over the spot
                sw_ = ease_out(clamp(age / 0.6))
                for j in range(10):
                    a = j / 10 * 2 * math.pi + age * 2.0
                    rr = 40 + 50 * sw_
                    c.drawOval(skia.Rect.MakeXYWH(gx + math.cos(a) * rr * 1.6 - 34, water + 20 + math.sin(a) * rr * 0.4 - 9, 68, 18),
                               fillp('#ffffff', 0.7 * sw_))
        whitewash(c, T, g + 4, -300, 1400, 0.8, 3)
    K.vvignette(c, 0.42)


# ------------------------------------------------------------------ line 3: knee-deep, staring at the retreating foam
def sh_stare(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(540, 640, e) + 3 * math.sin(lt), lerp(1000, 1020, e), lerp(1.0, 1.32, e))
    sunset_sky(c, cam, 0.2)
    sea(c, cam, T, 0.2, HZ, 1400, 0.55)
    g = 1560
    wl = g - 13 * (560 / 90.0)        # knee-high water line
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-600, 1300, 1800, wl + 30), fillp('#3f8496'))
        hJ, hZ = 600, 545
        uJ, uZ = hJ / 90.0, hZ / 90.0
        jx, zx = 420, 690
        # Jace: right hand on her shoulder, looking down at the water with her
        person(c, JACE, jx, g, hJ, T, facing=0.25, expr='lost', nod=0.7, look=-0.4, lhand=(-14, -30), rhand=None, mouth=0, tilt=4)
        person(c, ZOEY, zx, g, hZ, T, facing=-0.3, expr='lost', nod=0.55, look=-0.3, tilt=-4, lhand=None, rhand=(14, -30),
               tear=lt > 0.9)
        el = (jx + 13 * uJ, g - 42 * uJ)
        arm(c, zx, g, hZ, ZOEY, -1, (-16, -26), ((el[0] + 4 * uJ - zx) / uZ, (el[1] + 6 * uJ - g) / uZ))
        arm(c, jx, g, hJ, JACE, 1, (16, -30), ((zx - 9 * uZ - jx) / uJ, (g - 52 * uZ - g) / uJ))
        # water in front of their legs (they stand in it to the knee)
        c.drawRect(skia.Rect.MakeLTRB(-600, wl, 1800, 3000), fillp(None, 1, shader=lin(0, wl, 0, wl + 500, [
            hexc('#4c9aaa', 0.94), hexc('#2f6f84', 1.0)])))
        for x in (jx - 20, jx + 20, zx - 16, zx + 16):
            c.drawOval(skia.Rect.MakeLTRB(x - 34, wl - 7, x + 34, wl + 9), strokep('#ffffff', 4, 0.7))
        # the foam retreating away from them (toward the sea)
        back = ease_out(clamp(lt / dur))
        for k in range(18):
            fx = -200 + k * 90 + 20 * math.sin(T * 2 + k)
            fy = lerp(wl + 220, wl + 40, back) + 40 * hash01(k, 71) - 300 * back * 0
            r = 26 * (1 - 0.55 * back)
            c.drawOval(skia.Rect.MakeLTRB(fx - r * 2, fy - r * 0.5, fx + r * 2, fy + r * 0.5), fillp('#ffffff', 0.75 * (1 - 0.4 * back)))
        c.drawLine(-600, wl + 2, 1800, wl + 2, strokep('#cfeef4', 3, 0.7))
    K.vvignette(c, 0.45)


# ------------------------------------------------------------------ line 4: dusk search
G_S = 1300


def detector(c, hx, hy, gx, gy, u):
    """plain metal detector: shaft from the hand to a disc just over the sand"""
    c.drawLine(hx, hy, gx, gy - 3 * u, strokep(INK, 2.4 * u))
    c.drawLine(hx, hy, gx, gy - 3 * u, strokep('#9aa3ad', 1.2 * u))
    c.drawLine(hx - 1 * u, hy + 5 * u, hx + 3 * u, hy + 8 * u, strokep('#2a2a30', 2.4 * u))
    draw(c, oval(gx, gy - 2.5 * u, 7 * u, 2.2 * u), '#3a3f46', INK, 0.6 * u)


def beam(c, hx, hy, tx, ty, w, a=0.35):
    dx, dy = tx - hx, ty - hy
    L = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / L, dx / L
    p = poly([(hx, hy), (tx + nx * w, ty + ny * w * 0.4), (tx - nx * w, ty - ny * w * 0.4)])
    c.drawPath(p, fillp(None, 1, shader=lin(hx, hy, tx, ty, [hexc('#fff2c0', a), hexc('#fff2c0', a * 0.5)])))
    c.drawOval(skia.Rect.MakeLTRB(tx - w, ty - w * 0.3, tx + w, ty + w * 0.3), fillp('#fff2c0', a * 0.9))


def torch(c, hx, hy, ang, u):
    c.save()
    c.translate(hx, hy)
    c.rotate(ang)
    draw(c, rrect(-1.5 * u, -1.4 * u, 8 * u, 2.8 * u, 0.8 * u), '#2a2a30', INK, 0.5 * u)
    c.drawCircle(6.5 * u, 0, 1.6 * u, fillp('#fff6d0'))
    c.restore()


def sh_search(c, lt, dur, T):
    k = clamp(lt / dur)
    cam = VCam(lerp(500, 600, k) + 3 * math.sin(lt * 0.9), 1000 + 4 * math.sin(lt * 0.7), 1.0)
    dusk = lerp(0.7, 0.95, k)
    sunset_sky(c, cam, dusk, sun_x=1100)
    with vlayer(c, cam, 0.15):
        for j in range(40):
            c.drawCircle(-200 + 1800 * hash01(j, 81), 120 + 520 * hash01(j, 82), 1.5 + 2 * hash01(j, 83),
                         fillp('#ffffff', (0.3 + 0.5 * hash01(j, 84)) * k))
    sea(c, cam, T, dusk, HZ, 1150, 0.5, sun_x=1100, glitter=0.3)
    sand(c, cam, T, 1140, dusk, wet=120)
    with vlayer(c, cam, 1.0):
        h = 430
        u = h / 90.0
        # 1: metal-detector hunter sweeping (cap, beard)
        x1 = 205
        sweep = math.sin(lt * 2.6)
        person(c, SEARCHERS[2], x1, G_S, h, T, facing=0.5, expr='search', nod=0.6, look=-0.4, rot=8, lhand=(-12, -34),
               rhand=None)
        hx, hy = x1 + 18 * u, G_S - 44 * u
        gx = x1 + 46 * u + sweep * 14 * u
        detector(c, hx, hy, gx, G_S - 4, u)
        arm(c, x1, G_S, h, SEARCHERS[2], 1, (16, -28), (18, -45), rot=8)
        if math.sin(lt * 7.3) > 0.6:
            c.drawCircle(gx, G_S - 10 * u, 1.4 * u, fillp('#ffd060', 0.8))
        # 2: Jace bent over with a flashlight
        x2 = 430
        person(c, JACE, x2, G_S, 450, T, facing=0.45, expr='search', nod=0.8, look=-0.6, rot=16, lhand=(-12, -32), rhand=None, mouth=0)
        u2 = 450 / 90.0
        tgt = (x2 + 70 * u2 / 5.0 * 5 + 40 * math.sin(lt * 1.6), G_S + 10)
        hx2, hy2 = x2 + 28 * u2, G_S - 38 * u2
        beam(c, hx2 + 4 * u2, hy2 + 2 * u2, tgt[0], tgt[1], 60, 0.3)
        arm(c, x2, G_S, 450, JACE, 1, (16, -30), ((hx2 - x2) / u2, (hy2 - G_S) / u2), rot=16)
        torch(c, hx2, hy2, math.degrees(math.atan2(tgt[1] - hy2, tgt[0] - hx2)), u2)
        # 3: a beachgoer on one knee, hands combing the sand
        x3 = 650
        P = p_kneel(x3, G_S, 410, 1, lean=24, facing=0.6, expr='search', nod=0.9, look=-0.4)
        u3 = 410 / 90.0
        comb = 12 * math.sin(lt * 3.0)
        P = with_hands_world(P, (x3 + 22 * u3 + comb, G_S - 1), (x3 + 30 * u3 - comb, G_S - 2))
        P['el'] = (0, 1)
        P['er'] = (0, 1)
        draw_fig(c, SEARCHERS[1], P, T, mouth=0)
        # 4: family member with a flashlight, sweeping slowly
        x4 = 950
        person(c, SEARCHERS[0], x4, G_S - 10, 440, T, facing=-0.5, expr='search', nod=0.6, look=-0.5, rot=-10, lhand=None,
               rhand=(14, -30))
        u4 = 440 / 90.0
        hx4, hy4 = x4 - 24 * u4, G_S - 10 - 44 * u4
        tgt4 = (x4 - 150 + 40 * math.sin(lt * 1.2 + 1), G_S + 60)
        beam(c, hx4, hy4, tgt4[0], tgt4[1], 55, 0.28)
        arm(c, x4, G_S - 10, 440, SEARCHERS[0], -1, (-16, -30), ((hx4 - x4) / u4, (hy4 - G_S + 10) / u4), rot=-10)
        torch(c, hx4, hy4, math.degrees(math.atan2(tgt4[1] - hy4, tgt4[0] - hx4)), u4)
    tint(c, '#0a0c24', 0.12 + 0.18 * k)
    K.vvignette(c, 0.5)


# ------------------------------------------------------------------ line 5: the viral clip on his phone, pull back
def phone_shell(c, x, y, w, h, scr_fn, buzz=0.0, T=0.0):
    bx = math.sin(T * 90) * 0.02 * w * buzz
    c.save()
    c.translate(bx, 0)
    glow(c, x + w / 2, y + h / 2, w * 1.2, '#d9ecff', 0.22)
    draw(c, rrect(x, y, w, h, w * 0.14), '#16171c', INK, max(2, w * 0.025))
    sx, sy, sw_, sh_ = x + w * 0.06, y + w * 0.06, w * 0.88, h - w * 0.12
    scr = rrect(sx, sy, sw_, sh_, w * 0.1)
    c.save()
    c.clipPath(scr, doAntiAlias=True)
    scr_fn(sx, sy, sw_, sh_)
    c.drawPath(poly([(sx, sy), (sx + sw_ * 0.45, sy), (sx, sy + sh_ * 0.3)]), fillp('#ffffff', 0.06))
    c.restore()
    c.restore()


def clip_screen(c, sx, sy, sw_, sh_, T, hearts=1.0, bubbles=1.0):
    """the proposal clip (tiny silhouettes + wave) with hearts and blank comment pills; no text, no numbers"""
    c.drawRect(skia.Rect.MakeXYWH(sx, sy, sw_, sh_), fillp(None, 1, shader=lin(0, sy, 0, sy + sh_, ['#c25a7c', '#f59a5c', '#ffd69a'])))
    hz = sy + sh_ * 0.52
    c.drawCircle(sx + sw_ * 0.62, hz - sh_ * 0.04, sw_ * 0.1, fillp('#fff0c0'))
    c.drawRect(skia.Rect.MakeLTRB(sx, hz, sx + sw_, sy + sh_), fillp('#2f6a84'))
    wv = smooth_path([(sx - 10, hz + sh_ * 0.2), (sx + sw_ * 0.3, hz + sh_ * 0.1), (sx + sw_ * 0.55, hz - sh_ * 0.1),
                      (sx + sw_ * 0.75, hz + sh_ * 0.05), (sx + sw_ + 10, hz + sh_ * 0.15), (sx + sw_ + 10, sy + sh_), (sx - 10, sy + sh_)])
    c.drawPath(wv, fillp('#3f9aa6'))
    c.drawPath(smooth_path([(sx + sw_ * 0.3, hz + sh_ * 0.1), (sx + sw_ * 0.55, hz - sh_ * 0.1), (sx + sw_ * 0.75, hz + sh_ * 0.05)], False),
               strokep('#ffffff', sw_ * 0.03))
    sg = sy + sh_ * 0.74
    c.drawRect(skia.Rect.MakeLTRB(sx, sg, sx + sw_, sy + sh_), fillp('#a67c66'))
    for xx, hh in ((0.38, 0.13), (0.55, 0.2)):
        x = sx + sw_ * xx
        hp = sh_ * hh
        c.drawCircle(x, sg - hp * 0.85, hp * 0.17, fillp('#2a1f2a'))
        c.drawPath(smooth_path([(x - hp * 0.16, sg - hp * 0.05), (x - hp * 0.12, sg - hp * 0.66), (x + hp * 0.12, sg - hp * 0.66),
                                (x + hp * 0.16, sg - hp * 0.05)]), fillp('#2a1f2a'))
    # progress bar (no numbers)
    c.drawLine(sx + sw_ * 0.08, sy + sh_ * 0.93, sx + sw_ * 0.92, sy + sh_ * 0.93, strokep('#ffffff', sw_ * 0.012, 0.5))
    c.drawLine(sx + sw_ * 0.08, sy + sh_ * 0.93, sx + sw_ * (0.08 + 0.84 * ((T * 0.12) % 1)), sy + sh_ * 0.93,
               strokep('#ff4f7a', sw_ * 0.014))
    # blank comment pills sliding up on the left
    for k in range(4):
        ph = (T * 0.45 + k / 4) % 1.0
        y = sy + sh_ * (0.86 - 0.5 * ph)
        a = bubbles * math.sin(ph * math.pi)
        draw(c, rrect(sx + sw_ * 0.06, y, sw_ * (0.38 + 0.14 * hash01(k, 5)), sh_ * 0.045, sh_ * 0.022), '#000000', None, 0, fa=0.35 * a)
        c.drawCircle(sx + sw_ * 0.1, y + sh_ * 0.0225, sh_ * 0.014, fillp('#ffffff', 0.85 * a))
    # hearts streaming up on the right
    for k in range(12):
        ph = (T * 0.8 + hash01(k, 9)) % 1.0
        x = sx + sw_ * (0.82 + 0.08 * math.sin(ph * 6 + k))
        y = sy + sh_ * (0.9 - 0.75 * ph)
        heart(c, x, y, sw_ * (0.035 + 0.02 * hash01(k, 10)), ['#ff4f7a', '#ff7aa0', '#ff3b5c'][k % 3], hearts * (1 - ph) ** 0.7)


def sh_phone(c, lt, dur, T):
    e = ease_io(clamp(lt / (dur - 0.3)))
    hJ, g, jx = 640, 1560, 540
    u = hJ / 90.0
    ph_w, ph_h = 15 * u, 27 * u
    px, py = jx - ph_w / 2 + 1 * u, g - 58 * u
    zc = (px + ph_w / 2, py + ph_h / 2)
    cam = VCam(lerp(zc[0], 540, e) + 2 * math.sin(lt), lerp(zc[1], 1020, e), lerp(4.0, 1.0, e))
    look_up = ease_io(ramp(lt, 2.1, 2.8))
    sunset_sky(c, cam, 0.35)
    sea(c, cam, T, 0.35, HZ, 1240, 0.5)
    sand(c, cam, T, 1230, 0.35)
    with vlayer(c, cam, 1.0):
        person(c, JACE, jx, g, hJ, T, facing=lerp(0.1, -0.35, look_up), expr='wry' if look_up < 0.5 else 'plea',
               nod=lerp(0.8, 0.0, look_up), look=lerp(-0.6, 0.4, look_up), lhand=None, rhand=None, mouth=0)
        phone_shell(c, px, py, ph_w, ph_h, lambda sx, sy, sw_, sh_: clip_screen(c, sx, sy, sw_, sh_, T), T=T)
        arm(c, jx, g, hJ, JACE, -1, (-18, -30), ((px - jx) / u + 0.5, (py + ph_h * 0.62 - g) / u))
        arm(c, jx, g, hJ, JACE, 1, (18, -30), ((px + ph_w - jx) / u - 0.5, (py + ph_h * 0.66 - g) / u))
        # hearts drifting up out of the phone into the sunset air
        for k in range(14):
            ph = (T * 0.55 + hash01(k, 13)) % 1.0
            x = px + ph_w * (0.7 + 0.5 * hash01(k, 14)) + 30 * math.sin(ph * 5 + k) + (60 + 260 * hash01(k, 15)) * ph
            y = py - 10 - 520 * ph
            heart(c, x, y, 10 + 10 * hash01(k, 16), ['#ff4f7a', '#ff7aa0', '#ff3b5c'][k % 3], 0.9 * (1 - ph) * ramp(lt, 0.3, 0.8))
    K.vvignette(c, 0.4)


# ------------------------------------------------------------------ line 6: the plea to Mother Nature
def sh_plea(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(600, 690, e) + 2 * math.sin(lt), lerp(1060, 1020, e), lerp(1.0, 1.42, e))
    sunset_sky(c, cam, 0.42, sun_x=300)
    with vlayer(c, cam, 1.0):
        # diagonal shoreline: sea upper-left, sand lower-right
        shore = lambda x: 1460 - (x + 200) * 0.42
        roll = math.sin(math.pi * clamp((lt - 0.9) / 1.9))     # small wave runs up the sand and slides back
        c.drawRect(skia.Rect.MakeLTRB(-800, HZ, 2000, 2600), fillp(None, 1, shader=lin(0, HZ, 0, 1500, ['#7a6a9a', '#2f5a7a'])))
        for r in range(8):
            y = HZ + 20 + r * 70
            for k in range(10):
                x = -700 + ((k * 300 + hash01(k + r * 9, 3) * 200 + T * 25) % 2800)
                c.drawLine(x, y, x + 80 + r * 10, y, strokep('#a9c4d8', 2 + r * 0.5, 0.3))
        for k in range(50):
            ph = (T * 0.9 + hash01(k, 7)) % 1.0
            f = hash01(k, 8)
            y = HZ + 8 + 500 * f ** 1.5
            x = 300 + (hash01(k, 9) - 0.5) * (40 + 360 * f)
            c.drawLine(x - 12 - 20 * f, y, x + 12 + 20 * f, y, strokep('#ffd8a0', 2 + 3 * f, math.sin(ph * math.pi) * 0.8))
        off = 150 * roll
        sand_p = poly([(-800, shore(-800) + off), (2000, shore(2000) + off), (2000, 2600), (-800, 2600)])
        c.drawPath(poly([(-800, shore(-800)), (2000, shore(2000)), (2000, 2600), (-800, 2600)]),
                   fillp(None, 1, shader=lin(0, 900, 0, 1900, ['#9a7a6a', '#c9a07e'])))
        # the run-up sheet of water and its foam edge (only reaching his toes)
        c.save()
        c.clipPath(poly([(-800, shore(-800)), (2000, shore(2000)), (2000, 2600), (-800, 2600)]), doAntiAlias=True)
        wet = smooth_path([(-800, shore(-800)), (2000, shore(2000))] + [(2000 - j * 140, shore(2000 - j * 140) + off * (0.8 + 0.2 * math.sin(j))) for j in range(21)], True)
        c.drawPath(wet, fillp('#5aa0b0', 0.55))
        edge = [(2000 - j * 140, shore(2000 - j * 140) + off * (0.8 + 0.2 * math.sin(j)) + 6 * math.sin(T * 3 + j)) for j in range(21)]
        c.drawPath(smooth_path(edge, False), strokep('#ffffff', 12, 0.85))
        for j in range(30):   # foam left behind as it slides back
            fx = -600 + j * 90
            fy = shore(fx) + off * 0.8 + 18 + 30 * hash01(j, 91) + 60 * clamp(lt - 2.0) * hash01(j, 92)
            c.drawOval(skia.Rect.MakeXYWH(fx, fy, 40 + 40 * hash01(j, 93), 10), fillp('#ffffff', 0.5 * ramp(lt, 1.6, 2.4)))
        c.restore()
        hJ, jx, g = 660, 720, 1560
        u = hJ / 90.0
        reach = ease_out(ramp(lt, 0.1, 0.6))
        person(c, JACE, jx, g, hJ, T, facing=-0.78, expr='plea', look=0.5, tilt=-6 + 2 * math.sin(lt * 2), lhand=None, rhand=None,
               rot=-4 * reach)
        cup = (lerp(-14, -27, reach), lerp(-30, -46, reach) + 1.2 * math.sin(T * 4))
        hl = arm(c, jx, g, hJ, JACE, -1, (-20, -26), (cup[0] - 2, cup[1]), rot=-4 * reach)
        hr = arm(c, jx, g, hJ, JACE, 1, (-4, -24), (cup[0] + 2.5, cup[1] + 0.5), rot=-4 * reach)
        # cupped palms (a small bowl shape under the hands)
        if reach > 0.6:
            mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
            c.drawArc(skia.Rect.MakeLTRB(mx - 5 * u, my - 2 * u, mx + 5 * u, my + 4 * u), 10, 160, False, strokep(INK, 0.9 * u))
    K.vvignette(c, 0.42)


# ------------------------------------------------------------------ lines 7-8: Kyle Chan at home in LA
def room(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a2230'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-600, -300, 1700, 1380), fillp(None, 1, shader=lin(0, 0, 0, 1380, ['#e7d3b6', '#d7bf9e'])))
        # window: dusk sky with palm silhouettes (LA hint, no signs)
        wx, wy, ww, wh = 600, 260, 420, 520
        c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), fillp(None, 1, shader=lin(0, wy, 0, wy + wh, ['#3a3a7a', '#e07a6a', '#ffc58a'])))
        for k, (bx, bh) in enumerate(((680, 380), (900, 300), (980, 420))):
            c.drawLine(bx, wy + wh, bx + 14, wy + wh - bh, strokep('#1a1426', 9))
            for j in range(7):
                a = -150 + j * 50 + 6 * math.sin(T * 1.1 + j + k)
                ex, ey = bx + 14 + math.cos(math.radians(a)) * 70, wy + wh - bh + math.sin(math.radians(a)) * 34 + 22
                c.drawPath(smooth_path([(bx + 14, wy + wh - bh), ((bx + 14 + ex) / 2, wy + wh - bh - 14), (ex, ey)], False),
                           strokep('#1a1426', 7))
        c.drawRect(skia.Rect.MakeLTRB(-600, wy + wh - 90, 1700, wy + wh), fillp('#1a1426', 0.0))
        draw(c, rect(wx, wy, ww, wh), None, '#f4ece0', 14)
        c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokep('#f4ece0', 10))
        # floor lamp + plant + blank frames
        glow(c, 180, 560, 360, '#ffd98a', 0.45)
        c.drawLine(180, 600, 180, 1360, strokep('#3a3030', 8))
        draw(c, poly([(120, 610), (240, 610), (210, 500), (150, 500)]), '#f2e2c0', INK, 4)
        draw(c, rect(250, 330, 170, 130), '#b9c7c0', '#7a5a3c', 10)
        c.drawRect(skia.Rect.MakeLTRB(-600, 1380, 1700, 3000), fillp('#7a5a44'))
        for k in range(14):
            c.drawLine(-600, 1400 + k * 70, 1700, 1400 + k * 70, strokep('#6a4c38', 3))


def couch(c, x, y, w):
    """x centre, y = seat top"""
    draw(c, rrect(x - w / 2, y - 260, w, 280, 40), '#a85a3a', INK, 6)          # back
    draw(c, rrect(x - w / 2 - 40, y - 120, 110, 260, 36), '#b8664a', INK, 6)   # arms
    draw(c, rrect(x + w / 2 - 70, y - 120, 110, 260, 36), '#b8664a', INK, 6)
    draw(c, rrect(x - w / 2 + 40, y - 10, w - 80, 120, 28), '#c06e50', INK, 6)  # seat cushion
    c.drawLine(x, y, x, y + 100, strokep(shade('#c06e50', -0.2), 3))
    draw(c, rrect(x - w / 2 + 70, y - 200, 150, 150, 40), '#e8c26a', INK, 5)    # throw pillow


def blank_bubble(c, x, y, w, h, a=1.0, col='#ffffff', av='#7aa8e0'):
    draw(c, rrect(x, y, w, h, h * 0.45), col, INK, max(2, h * 0.05), fa=a, sa=a)
    c.drawPath(poly([(x + h * 0.4, y + h * 0.85), (x + h * 0.15, y + h * 1.18), (x + h * 0.8, y + h * 0.9)]), fillp(col, a))
    c.drawCircle(x + h * 0.5, y + h * 0.5, h * 0.3, fillp(av, a))


def sh_couch(c, lt, dur, T):
    hC = 560
    u = hC / 90.0
    cx, seat = 420, 1300
    ph_w, ph_h = 12 * u, 21 * u
    hx, hy = cx + 20 * u, seat - 30 * u
    px, py = hx - ph_w * 0.45, hy - ph_h * 0.75
    zin = ease_in(ramp(lt, 1.6, dur))
    tgt = (cx + 190, py - 120)
    cam = VCam(lerp(540, tgt[0], zin) + 2 * math.sin(lt), lerp(1010, tgt[1], zin), lerp(1.0, 1.75, zin))
    room(c, cam, T)
    with vlayer(c, cam, 1.0):
        couch(c, 480, seat, 760)
        n_b = min(7, int((lt - 0.5) / 0.42) + 1) if lt > 0.5 else 0
        buzz = 1.0 if (0.5 < lt < 0.5 + 7 * 0.42 and ((lt - 0.5) % 0.42) < 0.18) else 0.0
        person(c, CHAN, cx, seat + 24, hC, T, legs='sit', facing=0.45, expr='relaxed' if lt < 2.0 else 'focus', nod=0.45,
               look=-0.3, lhand=(-12, -26), rhand=None, mouth=0, tilt=-6 + 4 * ramp(lt, 1.8, 2.4), shadow=False)

        def scr(sx, sy, sw_, sh_):
            c.drawRect(skia.Rect.MakeXYWH(sx, sy, sw_, sh_), fillp('#f2f2f6'))
            for k in range(min(n_b, 6)):
                yy = sy + sh_ * 0.08 + k * sh_ * 0.14
                c.drawCircle(sx + sw_ * 0.14, yy + sh_ * 0.05, sw_ * 0.08, fillp(['#7aa8e0', '#e08a7a', '#8ac08a', '#d0a0e0'][k % 4]))
                draw(c, rrect(sx + sw_ * 0.28, yy + sh_ * 0.02, sw_ * 0.62, sh_ * 0.06, sh_ * 0.03), '#dcdce6', None, 0)
        phone_shell(c, px, py, ph_w, ph_h, scr, buzz, T)
        arm(c, cx, seat + 24, hC, CHAN, 1, (16, -20), ((hx - cx) / u, (hy - seat - 24) / u))
        # blank message bubbles stacking up out of the phone
        for k in range(n_b):
            t0 = 0.5 + k * 0.42
            a = ease_out(ramp(lt, t0, t0 + 0.15))
            bw, bh = 230 + 40 * hash01(k, 3), 72
            bx = px + ph_w + 40 + (k % 2) * 40
            by = py + ph_h * 0.2 - k * 88 - 20 * (1 - a)
            blank_bubble(c, bx, by, bw * (0.7 + 0.3 * a), bh, a, '#ffffff', ['#7aa8e0', '#e08a7a', '#8ac08a', '#d0a0e0'][k % 4])
        if buzz:
            for s in (-1, 1):
                for j in range(2):
                    xx = px + ph_w / 2 + s * (ph_w / 2 + 14 + j * 12)
                    c.drawLine(xx, py + ph_h * 0.3, xx, py + ph_h * 0.7, strokep(INK, 4))
    K.vvignette(c, 0.4)


def sh_omg(c, lt, dur, T):
    snap = ease_out(ramp(lt, 0.0, 0.28))
    cam = VCam(470 + 2 * math.sin(lt), lerp(1060, 900, snap) - 10 * ramp(lt, 0.3, dur), lerp(1.0, 1.32, snap) + 0.05 * ramp(lt, 0.3, dur))
    room(c, cam, T)
    with vlayer(c, cam, 1.0):
        couch(c, 500, 1330, 760)
        hC = 600
        u = hC / 90.0
        cx, g = 470, 1354
        up = ease_out(ramp(lt, 0.0, 0.25))
        later = ramp(lt, 1.0, 1.4)
        person(c, CHAN, cx, g - 8 * u * up, hC, T, legs='sit', facing=0.35, expr='shock' if later < 0.5 else 'worried',
               tilt=lerp(-6, 3, up), lhand=None, rhand=None, nod=lerp(0.4, 0.15, up), look=-0.2, shadow=False)
        gy = g - 8 * u * up
        # left hand to the head
        arm(c, cx, gy, hC, CHAN, -1, (-24, -60), (-15, -83))
        # right hand holds the phone up toward his face (the wave clip playing)
        ph_w, ph_h = 12 * u, 21 * u
        hx, hy = cx + 27 * u, gy - 52 * u
        px, py = hx - ph_w * 0.3, hy - ph_h * 0.7
        c.save()
        c.translate(px + ph_w / 2, py + ph_h / 2)
        c.rotate(-12)
        c.translate(-(px + ph_w / 2), -(py + ph_h / 2))
        phone_shell(c, px, py, ph_w, ph_h, lambda sx, sy, sw_, sh_: clip_screen(c, sx, sy, sw_, sh_, T, 0.8, 0.0), 0.0, T)
        c.restore()
        arm(c, cx, gy, hC, CHAN, 1, (22, -30), ((hx - cx) / u, (hy - gy) / u))
        if up > 0.9 and lt < 1.0:
            for s in (-1, 1):
                c.drawLine(cx + s * 150, gy - 92 * u, cx + s * 190, gy - 100 * u, strokep('#ffffff', 6, 0.8))
    K.vvignette(c, 0.4)


# ------------------------------------------------------------------ line 9: the new ring
def new_ring(c, x, y, s, ang=0.0, sparkle=0.0, T=0.0):
    """white-gold band (seen at an angle) with small accent stones and a rectangular (emerald-cut) centre stone on top"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    ry = s * 0.42
    th = s * 0.16
    outer = oval(0, 0, s, ry)
    inner = oval(0, -th * 0.2, s - th, max(ry - th * 0.8, 1))
    band = skia.Op(outer, inner, skia.PathOp.kDifference_PathOp)
    c.drawPath(band, fillp(None, 1, shader=lin(-s, -ry, s, ry, ['#ffffff', '#c9ced6', '#8a919c', '#eef1f5', '#9aa1ac'],
                                              [0, 0.3, 0.55, 0.75, 1])))
    c.drawPath(band, strokep('#3a3f48', max(1.5, s * 0.03)))
    # accent stones along the front of the band
    for k in range(11):
        a = math.radians(25 + k * 13)
        c.drawCircle(math.cos(a) * (s - th / 2), math.sin(a) * (ry - th * 0.4), th * 0.28, fillp('#f4fbff'))
        c.drawCircle(math.cos(a) * (s - th / 2), math.sin(a) * (ry - th * 0.4), th * 0.28, strokep('#7a8a9a', max(1, s * 0.01)))
    # setting + centre stone (emerald cut: rectangle with cut corners and step facets)
    sw_, sh_ = s * 0.62, s * 0.44
    cy = -ry - sh_ * 0.32
    c.drawPath(poly([(-sw_ * 0.3, -ry + th * 0.2), (sw_ * 0.3, -ry + th * 0.2), (sw_ * 0.2, cy + sh_ * 0.3), (-sw_ * 0.2, cy + sh_ * 0.3)]),
               fillp('#b9c0ca'))

    def octo(f):
        w, h = sw_ * f / 2, sh_ * f / 2
        k = min(w, h) * 0.32
        return poly([(-w + k, cy - h), (w - k, cy - h), (w, cy - h + k), (w, cy + h - k), (w - k, cy + h), (-w + k, cy + h),
                     (-w, cy + h - k), (-w, cy - h + k)])
    c.drawPath(octo(1.0), fillp(None, 1, shader=lin(-sw_ / 2, cy - sh_ / 2, sw_ / 2, cy + sh_ / 2, ['#ffffff', '#d6ecfa', '#a9cde4', '#eaf6ff'])))
    for f, col in ((0.74, '#bcdcf0'), (0.5, '#e6f4ff')):
        c.drawPath(octo(f), strokep(col, max(1, s * 0.012)))
    c.drawPath(octo(0.5), fillp('#ffffff', 0.55))
    for sx_, sy_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        c.drawLine(sx_ * sw_ * 0.25, cy + sy_ * sh_ * 0.25, sx_ * sw_ * 0.5 * 0.92, cy + sy_ * sh_ * 0.5 * 0.92, strokep('#bcdcf0', max(1, s * 0.01)))
        c.drawCircle(sx_ * sw_ * 0.47, cy + sy_ * sh_ * 0.46, s * 0.035, fillp('#dfe3ea'))
        c.drawCircle(sx_ * sw_ * 0.47, cy + sy_ * sh_ * 0.46, s * 0.035, strokep('#5a6270', max(1, s * 0.008)))
    c.drawPath(octo(1.0), strokep('#4a5a6a', max(1.2, s * 0.018)))
    c.drawArc(skia.Rect.MakeLTRB(-s * 0.85, -ry * 0.9, s * 0.1, ry * 0.5), 190, 50, False, strokep('#ffffff', max(1.5, s * 0.03), 0.9))
    c.restore()
    if sparkle > 0:
        star4(c, x + s * 0.18, y - ry - sh_ * 0.5, s * 0.55 * sparkle, 0.95, 20 + T * 60)
        star4(c, x - s * 0.7, y + s * 0.1, s * 0.25 * sparkle, 0.8, 10 - T * 50)


def bench(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#1e1a20'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-600, -300, 1700, 1300), fillp(None, 1, shader=lin(0, 0, 0, 1300, ['#4a3e48', '#5a4a4a'])))
        # pegboard with tool outlines (no labels)
        draw(c, rect(60, 360, 760, 420), '#8a7258', INK, 5)
        for r in range(7):
            for k in range(13):
                c.drawCircle(90 + k * 58, 390 + r * 58, 4, fillp('#5a4838'))
        for k, (tx, ty) in enumerate(((140, 420), (260, 420), (380, 430), (520, 420), (660, 430))):
            c.drawLine(tx, ty, tx, ty + 150 + 30 * (k % 2), strokep('#b9c0ca', 10))
            c.drawLine(tx, ty, tx, ty + 150 + 30 * (k % 2), strokep(INK, 2))
            draw(c, rrect(tx - 14, ty + 150 + 30 * (k % 2), 28, 70, 10), ['#c0392b', '#e0a030', '#3a6a9a'][k % 3], INK, 3)
    with vlayer(c, cam, 1.0):
        # lamp arm
        c.drawLine(900, 200, 760, 640, strokep('#3a3a40', 14))
        draw(c, poly([(690, 640), (840, 640), (800, 700), (730, 700)]), '#2f3a44', INK, 4)
        glow(c, 765, 900, 420, '#fff0c8', 0.5)
        c.drawPath(poly([(730, 700), (800, 700), (1000, 1180), (520, 1180)]), fillp('#fff4d8', 0.10))
        # bench top
        draw(c, rect(-300, 1180, 1700, 70), '#8a6a48', INK, 6)
        c.drawRect(skia.Rect.MakeLTRB(-300, 1250, 1400, 3000), fillp('#3a2e2a'))
        c.drawLine(-300, 1214, 1400, 1214, strokep('#9a7a58', 3))


def sh_bench(c, lt, dur, T):
    e = ease_in(clamp(lt / dur))
    cam = VCam(lerp(520, 700, e) + 2 * math.sin(lt), lerp(1000, 1140, e), lerp(1.0, 1.9, e))
    bench(c, cam, T)
    with vlayer(c, cam, 1.0):
        hC = 640
        u = hC / 90.0
        cx, g = 330, 1480
        # ring clamp on the bench with the ring in it
        rx, ry = 700, 1150
        draw(c, rrect(rx - 16, ry - 10, 32, 50, 6), '#6a4a30', INK, 4)
        new_ring(c, rx, ry - 18, 34, 0, 0.6 * (0.5 + 0.5 * math.sin(T * 6)), T)
        person(c, CHAN, cx, g, hC, T, facing=0.75, expr='focus', nod=0.45, look=-0.4, rot=8, lhand=None, rhand=None, mouth=0, shadow=False)
        # loupe at his eye
        hx, hy = cx + 4.2 * 0.75 * u + 5.4 * u + 8 * u * math.sin(math.radians(8)) + 2 * u, g - 72 * u + 0.5 * u
        lx, ly = hx + 2.5 * u, hy - 0.5 * u
        draw(c, oval(lx, ly, 2.6 * u, 2.6 * u), '#cfe8f4', '#3a3a40', 0.9 * u, fa=0.55)
        c.drawLine(lx + 2.6 * u, ly, lx + 4.4 * u, ly + 0.4 * u, strokep('#3a3a40', 1.4 * u))
        # tweezers in his right hand setting the stone
        tw = (rx - 6 + 4 * math.sin(T * 3), ry - 32)
        th = (tw[0] - 26 * u * 0.55, tw[1] + 4 * u)
        c.drawLine(th[0], th[1], tw[0], tw[1], strokep('#c9ced6', 5))
        c.drawLine(th[0], th[1] + 6, tw[0], tw[1] + 2, strokep('#c9ced6', 4))
        arm(c, cx, g, hC, CHAN, 1, (16, -26), ((th[0] - cx) / u, (th[1] - g) / u), rot=8)
        arm(c, cx, g, hC, CHAN, -1, (8, -24), ((rx - 60 - cx) / u, (ry + 10 - g) / u), rot=8)
        # bench edge in front of his body
        c.drawRect(skia.Rect.MakeLTRB(-300, 1180, 1400, 1250), fillp('#8a6a48'))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1180, 1400, 1250), strokep(INK, 5))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1250, 1400, 3000), fillp('#3a2e2a'))
        draw(c, rrect(rx - 16, ry - 10, 32, 50, 6), '#6a4a30', INK, 4)
        new_ring(c, rx, ry - 18, 34, 0, 0.0, T)
    K.vvignette(c, 0.45)


MACRO_BEATS = [0.06, 0.62, 1.16, 1.76]       # sparkle beats inside the macro shot (local time)


def sh_macro(c, lt, dur, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(540, 900, 1100, ['#3a2a4a', '#1a1222', '#0e0a12'])))
    z = lerp(1.0, 1.15, clamp(lt / dur))
    c.save()
    c.translate(540, 900)
    c.scale(z, z)
    c.translate(-540, -900)
    # velvet cushion
    draw(c, oval(540, 1120, 420, 120), '#4a2a4a', None, 0)
    c.drawOval(skia.Rect.MakeLTRB(160, 1020, 920, 1180), fillp('#6a3a62', 0.6))
    beat = max([b for b in MACRO_BEATS if b <= lt], default=None)
    idx = MACRO_BEATS.index(beat) if beat is not None else 0
    ang = [-8, 4, -3, 6][idx] + 2 * math.sin(lt * 2)
    sp = math.exp(-(lt - beat) * 5) if beat is not None else 0
    new_ring(c, 540, 1000, 330, ang, 0.4 + 0.8 * sp, T)
    c.restore()
    if beat is not None and lt - beat < 0.12:
        tint(c, '#ffffff', 0.35 * (1 - (lt - beat) / 0.12))
    K.vvignette(c, 0.5)


# ------------------------------------------------------------------ lines 9c-10: ring on her finger, the hug, foreheads
def indoor(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e8d8c0'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-600, -300, 1700, 1520), fillp(None, 1, shader=lin(0, 0, 0, 1520, ['#f2e2c8', '#e2c9a6'])))
        # soft window light (no view, no signs)
        c.drawPath(poly([(760, 200), (1060, 200), (1200, 1520), (700, 1520)]), fillp('#fff8e6', 0.35))
        draw(c, rect(780, 220, 260, 420), '#fff6e0', '#f8efe0', 12)
        c.drawLine(910, 220, 910, 640, strokep('#f8efe0', 8))
        glow(c, 910, 430, 420, '#fff2cc', 0.5)
        # plant in a pot
        draw(c, poly([(60, 1520), (190, 1520), (210, 1380), (40, 1380)]), '#c9784a', INK, 4)
        for k in range(7):
            a = -150 + k * 20
            c.drawPath(smooth_path([(125, 1380), (125 + math.cos(math.radians(a)) * 60, 1300), (125 + math.cos(math.radians(a)) * 120, 1150 + 40 * (k % 2))], False),
                       strokep('#4f8a3d', 14))
        c.drawRect(skia.Rect.MakeLTRB(-600, 1520, 1700, 3000), fillp('#b8926a'))


def sh_ringon(c, lt, dur, T):
    cam = vcam(lt, dur, (560, 1000, 1.05), (540, 960, 1.14), 'io', 0.4, 9)
    indoor(c, cam, T)
    with vlayer(c, cam, 1.0):
        g = 1650
        hJ, hZ = 720, 660
        uJ, uZ = hJ / 90.0, hZ / 90.0
        lean = ease_io(ramp(lt, 0.0, 0.35))
        jump = ease_out(ramp(lt, 0.85, 1.1)) - 0.45 * ease_io(ramp(lt, 1.2, 1.55))
        hug = ease_io(ramp(lt, 0.8, 1.05))
        jx = lerp(420, 430, hug)
        zx = lerp(lerp(740, 715, lean), jx + 23 * uJ, hug)
        zy = g - 10 * uZ * jump
        ring_on = ramp(lt, 0.3, 0.68)
        if hug < 0.5:
            # close, turned to each other; he leans in, holding her left hand, and slides the ring on
            jr, zr = 4 * lean, -2 * lean
            meet = ((jx + zx) / 2 + 8, g - 47 * uJ)
            person(c, JACE, jx, g, hJ, T, facing=0.65, expr='adore', nod=0.45, look=-0.4, tilt=6, rot=jr, lhand=(-14, -30),
                   rhand=None, mouth=0)
            person(c, ZOEY, zx, g, hZ, T, facing=-0.65, expr='shock' if ring_on < 1 else 'joy', nod=0.3, look=-0.4, tilt=-4, rot=zr,
                   lhand=None, rhand=(14, -30))
            zh = arm(c, zx, g, hZ, ZOEY, -1, (-14, -20), ((meet[0] + 4 - zx) / uZ, (meet[1] - g) / uZ), rot=zr)
            jh = arm(c, jx, g, hJ, JACE, 1, (14, -24), ((meet[0] - 18 - jx) / uJ, (meet[1] + 6 - g) / uJ), rot=jr)
            rx = lerp(meet[0] - 22, zh[0] + 8, ease_io(ring_on))
            new_ring(c, rx, zh[1] - 6, 21, 70, 0.6 + 0.6 * ring_on * math.exp(-max(0, lt - 0.68) * 4), T)
        else:
            # she jumps into his arms: bodies touching, both turned in, arms around each other
            person(c, JACE, jx, g, hJ, T, facing=0.6, expr='hug', tilt=8, rot=4, lhand=None, rhand=None)
            person(c, ZOEY, zx, zy, hZ, T, facing=-0.6, expr='hug', tilt=-10, rot=-6, lhand=None, rhand=None, mouth=0,
                   legs='jump' if jump > 0.5 else 'stand')
            arm(c, jx, g, hJ, JACE, 1, (16, -22), ((zx + 11 * uZ - jx) / uJ, (zy - 36 * uZ - g) / uJ), rot=4)
            arm(c, jx, g, hJ, JACE, -1, (-6, -30), ((zx + 6 * uZ - jx) / uJ, (zy - 50 * uZ - g) / uJ), rot=4)
            zl = arm(c, zx, zy, hZ, ZOEY, -1, (-10, -34), ((jx - 2 * uJ - zx) / uZ, (g - 47 * uJ - zy) / uZ), rot=-6)
            arm(c, zx, zy, hZ, ZOEY, 1, (8, -40), ((jx + 12 * uJ - zx) / uZ, (g - 53 * uJ - zy) / uZ), rot=-6)
            new_ring(c, zl[0] + 4, zl[1] - 8, 16, 70, 0.4 + 0.4 * math.sin(T * 5), T)
    K.vvignette(c, 0.35)


def sh_foreheads(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 980, 1.0), (540, 960, 1.07), 'lin', 0.3, 10)
    indoor(c, cam, T)
    with vlayer(c, cam, 1.0):
        h = 1000
        u = h / 90.0
        g = 1800
        jx, zx = 380, 702
        person(c, JACE, jx, g, h, T, facing=0.6, expr='moved', tilt=16, mouth=min(mouth_of(JACE, T), 2), lhand=(-14, -30),
               rhand=(14, -30), legs='stand', shadow=False)
        hz_ = h * 0.96
        uz = hz_ / 90.0
        person(c, ZOEY, zx, g + 30, hz_, T, facing=-0.55, expr='moved', tilt=-16, lhand=None, rhand=(14, -30), mouth=0,
               legs='stand', shadow=False)
        # her left hand at her chest, in front of her own body: the new ring sits on her finger and catches the light
        hx, hy = zx - 3 * uz, g + 30 - 47 * uz - 6 * ease_out(ramp(lt, 0.0, 0.5))
        hh = arm(c, zx, g + 30, hz_, ZOEY, -1, (-16, -28), ((hx - zx) / uz, (hy - g - 30) / uz))
        glow(c, hh[0], hh[1] - 14, 120, '#fff6d0', 0.45)
        new_ring(c, hh[0] + 2, hh[1] - 12, 26, 72, 0.6 + 0.5 * math.sin(T * 4), T)
    K.vvignette(c, 0.35)


# ------------------------------------------------------------------ line 11: the first ring, still out there -> loop
L_BEACH, L_DIVE, L_UNDER, L_RISE = 1.75, 2.15, 3.45, 3.85


def underwater(c, cam, T, glint=1.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#2f8aa0', '#1a5a74', '#0e3a52'])))
    with vlayer(c, cam, 0.5):
        for k in range(7):     # light rays
            x = -200 + k * 230 + 40 * math.sin(T * 0.6 + k)
            c.drawPath(poly([(x, -100), (x + 90, -100), (x + 260, 1500), (x + 120, 1500)]), fillp('#bfeaf2', 0.08))
    with vlayer(c, cam, 1.0):
        sd = smooth_path([(-400, 1240), (200, 1200), (600, 1230), (1000, 1190), (1500, 1220), (1500, 2400), (-400, 2400)])
        c.drawPath(sd, fillp(None, 1, shader=lin(0, 1190, 0, 1800, ['#c2a77a', '#8a7a5a'])))
        for k in range(18):   # sand ripples
            y = 1260 + k * 34
            c.drawPath(smooth_path([(-400 + j * 120, y + 8 * math.sin(j * 1.7 + k)) for j in range(17)], False), strokep('#a08a62', 3, 0.6))
        for k in range(14):
            draw(c, oval(-200 + 1500 * hash01(k, 101), 1270 + 400 * hash01(k, 102), 10 + 10 * hash01(k, 103), 6), '#9a8a7a', None, 0)
        # the glint, half buried
        gx, gy = 600, 1300
        c.drawOval(skia.Rect.MakeLTRB(gx - 12, gy - 4, gx + 12, gy + 4), fillp('#e8eef4'))
        tw = 0.6 + 0.4 * math.sin(T * 6)
        star4(c, gx + 2, gy - 4, 70 * tw * glint, glint, T * 30)
        glow(c, gx, gy, 160, '#ffffff', 0.4 * glint)
        # drifting particles + caustics
        for k in range(30):
            ph = (T * 0.15 + hash01(k, 104)) % 1.0
            c.drawCircle(-100 + 1300 * hash01(k, 105), 1300 - 1200 * ph, 2 + 3 * hash01(k, 106), fillp('#dff6ff', 0.4))
    tint(c, '#0a3a5a', 0.12)


def sh_loop(c, lt, dur, T):
    if lt < L_BEACH:
        # empty sunset beach, the sea glittering; camera tilts down to the water
        k = lt / L_BEACH
        cam = VCam(560 + 30 * k, lerp(980, 1180, ease_in(k)), lerp(1.0, 1.25, ease_in(k)))
        sunset_sky(c, cam, 0.15)
        sea(c, cam, T, 0.15, HZ, 1260, 0.5, glitter=1.3)
        sand(c, cam, T, 1230, 0.15)
        K.vvignette(c, 0.4)
    elif lt < L_DIVE:
        # dive: the water surface rushes up and fills the frame
        k = (lt - L_BEACH) / (L_DIVE - L_BEACH)
        cam = VCam(590, lerp(1180, 1260, k), lerp(1.25, 3.2, ease_in(k)))
        sunset_sky(c, cam, 0.15)
        sea(c, cam, T, 0.15, HZ, 1260, 1.0, glitter=1.3)
        sand(c, cam, T, 1230, 0.15)
        a = ease_in(k)
        underwater(c, VCam(540, 1100, 1.0), T, 0.0) if a > 0.98 else None
        tint(c, '#2f8aa0', a)
        for j in range(26):
            y = VH * (1 - (k * 1.6 + hash01(j, 111)) % 1.0)
            c.drawCircle(VW * hash01(j, 112), y, 6 + 14 * hash01(j, 113), strokep('#ffffff', 3, 0.7 * a))
    elif lt < L_UNDER:
        k = (lt - L_DIVE) / (L_UNDER - L_DIVE)
        cam = VCam(lerp(560, 600, ease_io(k)), lerp(1000, 1260, ease_io(k)), lerp(1.0, 1.9, ease_io(k)))
        underwater(c, cam, T, ease_out(ramp(lt, L_DIVE + 0.2, L_DIVE + 0.7)))
        if lt < L_DIVE + 0.15:
            tint(c, '#2f8aa0', 1 - (lt - L_DIVE) / 0.15)
        K.vvignette(c, 0.5)
    elif lt < L_RISE:
        # rise: bubbles rush up, bright surface break
        k = (lt - L_UNDER) / (L_RISE - L_UNDER)
        cam = VCam(600, lerp(1260, 900, ease_in(k)), lerp(1.9, 1.3, k))
        underwater(c, cam, T, 1 - k)
        for j in range(40):
            y = VH * (1.1 - ((k * 1.8 + hash01(j, 121)) % 1.1))
            c.drawCircle(VW * hash01(j, 122), y, 8 + 18 * hash01(j, 123), strokep('#ffffff', 3, 0.8))
        tint(c, '#fff4e0', ease_in(clamp((k - 0.6) / 0.4)) * 0.9)
    else:
        # back on the shore: Jace on one knee, the wave rearing up -> lands exactly on frame 1
        k = clamp((lt - L_RISE) / (dur - L_RISE))
        hk = lt - dur                       # hook-local time (negative, reaching 0 at the loop point)
        c0 = cam_hook(0.0)
        e = ease_out(k)
        cam = VCam(lerp(560, c0.cx, e) + 2 * math.sin(hk * 1.3) * (1 - e), lerp(1080, c0.cy, e), lerp(1.12, c0.z, e))
        hook_scene(c, cam, hk)
        if lt < L_RISE + 0.25:
            tint(c, '#fff4e0', 0.9 * (1 - (lt - L_RISE) / 0.25))


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook, centred in the upper band, inset from the right-edge UI"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'SHE SAID YES…', 'THEN THE WAVE'
    sz = 100
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 760 or sz <= 50:
            break
        sz -= 2
    cx, cy = 470, 330
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.04 * math.exp(-T * 6)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    Wd = max(w1, w2) + 64
    draw(c, rrect(-Wd / 2, -sz * 1.12, Wd, sz * 2.24, 28), '#000000', None, 0, fa=0.5 * a)
    draw_text(c, l1, 0, -sz * 0.1, f, '#ffffff', 'center', '#0b0b0b', 11, a, a)
    draw_text(c, l2, 0, sz * 0.92, f, '#ffd23a', 'center', '#0b0b0b', 11, a, a)
    c.restore()


def draw_true_story(c, T, dur=3.0, text='Based on a true story'):
    if T < dur:
        a = 1 - ramp(T, dur - 0.4, dur)
        f = font(FONT_UI, 30)
        w = f.measureText(text)
        x, y = 470 - w / 2, 512
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
T_LOOP = 36.9
SHOTS = [
    (0.0, 4.0, sh_hook), (4.0, 7.35, sh_lift), (7.35, 9.9, sh_stare), (9.9, 14.9, sh_search), (14.9, 18.4, sh_phone),
    (18.4, 22.0, sh_plea), (22.0, 26.55, sh_couch), (26.55, 29.6, sh_omg), (29.6, 31.0, sh_bench), (31.0, 33.05, sh_macro),
    (33.05, 35.05, sh_ringon), (35.05, T_LOOP, sh_foreheads), (T_LOOP, 999, sh_loop),
]
CUTS = [s[0] for s in SHOTS[1:]]


def frame(c, T):
    for a, b, fn in SHOTS:
        if a <= T < b:
            break
    b = min(b, TOTAL)
    c.save()
    fn(c, T - a, b - a, T)
    c.restore()
    draw_true_story(c, T)
    draw_hook(c, T)
    K.draw_caption(c, V.caps, T, COLORS, maxw=716)


# ------------------------------------------------------------------ audio
def sfx(n):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(1115)
    fx = np.zeros(n)
    tt = np.arange(n) / SR
    t_ = lambda d: np.arange(int(d * SR)) / SR

    def bp(x, lo, hi):
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
        return lfilter(b, a, x)

    def lp(x, fc):
        b, a = butter(2, fc / (SR / 2))
        return lfilter(b, a, x)

    def norm(x):
        return x / (np.abs(x).max() + 1e-9)

    def fade(x, fi=0.3, fo=0.3):
        x = x.copy()
        a, b = int(fi * SR), int(fo * SR)
        if a:
            x[:a] *= np.linspace(0, 1, a)
        if b:
            x[-b:] *= np.linspace(1, 0, b)
        return x

    def whoosh(d=0.3, g=0.03):
        t = t_(d)
        return norm(bp(rng.standard_normal(len(t)), 500, 4500)) * np.sin(np.pi * t / d) ** 2 * g

    def ping(f0=1320.0, g=0.05):
        t = t_(0.35)
        s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 14) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * t) * np.exp(-np.clip(t - 0.06, 0, None) * 14) * (t > 0.06)
        return s * g

    def sparkle(g=0.05):
        t = t_(0.9)
        s = np.zeros_like(t)
        for i, f0 in enumerate((2093.0, 2637.0, 3136.0, 4186.0)):
            tt_ = np.clip(t - i * 0.05, 0, None)
            s += np.sin(2 * np.pi * f0 * tt_) * np.exp(-tt_ * 7) * (t >= i * 0.05)
        return s / 3 * g

    def beep(g=0.02):
        t = t_(0.08)
        return np.sin(2 * np.pi * 1800 * t) * np.sin(np.pi * t / 0.08) * g

    # surf: continuous low wash with slow swells; level by scene (beach shots only), equal at both loop ends
    sw = norm(lp(np.random.default_rng(5).standard_normal(n), 700)) * 0.7 + norm(bp(np.random.default_rng(6).standard_normal(n), 900, 4000)) * 0.3
    swell = 0.65 + 0.35 * np.sin(2 * np.pi * tt / 5.5) ** 2
    pts = [(0.0, 0.05), (3.0, 0.05), (4.0, 0.06), (7.35, 0.06), (9.9, 0.04), (14.9, 0.035), (22.0, 0.035), (22.05, 0.0),
           (36.9, 0.0), (36.95, 0.04), (38.65, 0.04), (38.85, 0.0), (40.7, 0.0), (40.8, 0.05), (TOTAL, 0.05)]
    lvl = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])
    fx += norm(sw) * swell * uniform_filter1d(lvl, int(0.05 * SR))
    # underwater muffled rumble during the dive
    uw = norm(lp(np.random.default_rng(7).standard_normal(int(2.1 * SR)), 220)) * 0.08
    K.place(fx, fade(uw, 0.15, 0.25), T_LOOP + L_BEACH)
    # the wave: rising roar, then the crash on "hit" (and a gentler one in the line 2 wash)
    t = t_(3.6)
    roar = norm(bp(rng.standard_normal(len(t)), 150, 2500)) * np.minimum(1, t / 2.9) ** 2 * 0.06
    K.place(fx, fade(roar, 0.4, 0.5), 0.0)
    t = t_(2.6)
    crash = (norm(lp(rng.standard_normal(len(t)), 900)) * 0.8 + norm(bp(rng.standard_normal(len(t)), 1200, 6000)) * 0.4) * \
        np.minimum(1, t / 0.04) * np.exp(-t * 1.6)
    boom = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6) * 0.6
    K.place(fx, norm(crash + boom) * 0.30, 3.08)
    K.place(fx, fade(norm(bp(rng.standard_normal(int(2.4 * SR)), 300, 3000)) * 0.05, 0.1, 1.2), 4.0)
    # the build-up roar under the loop landing (matches the start)
    t = t_(1.8)
    K.place(fx, norm(bp(rng.standard_normal(len(t)), 150, 2500)) * np.minimum(1, t / 1.8) ** 1.5 * 0.035, TOTAL - 1.8)
    # glint: tiny tinkle as it drops, plop into the foam
    K.place(fx, sparkle(0.03), 4.0 + 1.75)
    t = t_(0.25)
    K.place(fx, np.sin(2 * np.pi * (500 - 1200 * t) * t) * np.exp(-t * 20) * 0.05, 4.0 + 2.05)
    # metal detector beeps during the search
    for k in range(9):
        K.place(fx, beep(0.012), 10.3 + k * 0.52)
    # phone pings as DMs flood in (one per bubble)
    for k in range(7):
        K.place(fx, ping(1320 + 90 * (k % 3), 0.04), 22.0 + 0.5 + k * 0.42)
    # sparkles on the new ring (four beats) + on the finger
    for b_ in MACRO_BEATS:
        K.place(fx, sparkle(0.05), 31.0 + b_)
    K.place(fx, sparkle(0.04), 33.05 + 0.6)
    K.place(fx, sparkle(0.03), 35.1)
    K.place(fx, sparkle(0.03), T_LOOP + L_DIVE + 0.3)
    # soft whooshes on cuts
    for tc in CUTS:
        if tc in (4.0,):
            continue
        K.place(fx, whoosh(0.3, 0.02), tc - 0.15)
    K.place(fx, whoosh(0.4, 0.035), T_LOOP + L_BEACH)
    K.place(fx, whoosh(0.4, 0.035), T_LOOP + L_UNDER)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-6 suspense (track bars 16-19 twice: lines 1-5) -> 6 tender (track 4: line 6) -> 7-11 lift (track 20-24:
    # Chan + new ring) -> 11 resolve (track 40: line 11 start) -> 12- suspense (track 16: "lost moments after—" into the loop)
    segs = [(16 * B, 19 * B), (16 * B, 19 * B), (4 * B, 5 * B), (20 * B, 24 * B), (40 * B, 41 * B), (16 * B, None)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.05)
    tt = np.arange(n) / K.SR
    # the suspense section is quieter than the rest: lift it under its stretches
    g_db = 5.0 * (np.clip((20.6 - tt) / 1.2, 0, 1) + np.clip((tt - 39.6) / 1.0, 0, 1))
    mus = mus * (10 ** (g_db / 20))[:, None]
    st = K.mix(voice, sfx(n), mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-2.4)
    print('music splices (video s, track s):', spl)
    print(st)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'audio':
        build_audio()
    elif mode == 'caps':
        print('total', TOTAL, 'nf', NF)
        for cp in V.caps:
            print('%6.2f %6.2f %-9s %s' % (cp['start'], cp['end'], cp['speaker'], cp['text']))
    elif mode == 'still':
        outdir = os.environ.get('OSA_STILLS', os.path.join(WORK, 'frames'))
        ps = K.stills(frame, [float(t) for t in sys.argv[2:]], outdir)
        K.contact(ps, os.path.join(WORK, 'contact_%s.png' % sys.argv[2]))
        print('\n'.join(ps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=2, tmpdir=WORK)
        print('rendered', OUT_MP4)
