"""Short: "The Fair Finish" (2026-12-fair-finish). Burlada cross-country, 2 Dec 2012: Abel Mutai pulls up short of the
finish thinking he has won; Ivan Fernandez Anaya, second, stays behind and gestures him to the line.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_fairfinish.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story", captions and the "?" in the two speech bubbles (shot 6).
Plain vests (no numbers), blank finish arch, no banners, logos, race name, app UI, counts or prop text anywhere.
"""
import os, sys, math, json
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person, gesture
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-fair-finish')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-fair-finish-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/ef1dbd63-f8f0-5fde-a9da-a8c02a7ff9fb/scratchpad/fairfinish/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav is 43.661 s and matches timing.json (speech onsets re-measured in the wav: all within 30 ms).
# Tail so the video is 44.1667 s = 53 beats at 72 BPM (13.25 bars): the music loop stays on the beat.
B = 10 / 3
TOTAL_TARGET = 53 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 43.661208)
TOTAL, NF = V.total, V.nf
# line 10: snap chunks to the measured phrase onsets (38.66 / 39.87 / 41.96 s) and split "But the whole world | shared it..."
V.caps = [cp for cp in V.caps if cp['start'] < 38.5] + [
    dict(text='Maybe.', start=38.62, end=39.83, speaker='NARRATOR'),
    dict(text='But the whole world', start=39.83, end=40.85, speaker='NARRATOR'),
    dict(text='shared it...', start=40.85, end=41.92, speaker='NARRATOR'),
    dict(text='and still remembers the day', start=41.92, end=43.75, speaker='NARRATOR')]
for _i in range(len(V.caps) - 1):
    V.caps[_i]['end'] = min(V.caps[_i]['end'], V.caps[_i + 1]['start'])
COLORS = {'NARRATOR': '#ffffff', 'FERNANDEZ': '#cfe2ff', 'FIZ': '#ffe0b0'}

# ------------------------------------------------------------------ cast
CAST = {
    'mutai': dict(name='mutai', skin='#5b3a26', hair='buzz', hair_col='#120c09', top='vest', top_col='#d0453a',
                  shorts='#24242c', pants='#24242c', shoes='#f2f2f2', seed=51),
    'fern': dict(name='fern', skin='#eec7a2', hair='short', hair_col='#24170f', top='vest', top_col='#2f78c8',
                 shorts='#1d3c74', pants='#1d3c74', shoes='#f4d23a', seed=52),
    'fiz': dict(name='fiz', skin='#e4b590', hair='short', hair_col='#a9a6a2', cap='#33465e', top='jumper', top_col='#4d6a58', full_sleeve=True,
                pants='#3a3d46', shoes='#2a2a2a', seed=53),
}
SPK = {'fern': 'FERNANDEZ', 'fiz': 'FIZ'}
rig.EXPR['skeptic'] = (-10, 1.6, 'side', 'flat')
rig.EXPR['calm'] = (4, 0.4, 'soft', 'smile0')
rig.EXPR['puff'] = (6, 0.6, 'dot', 'o')      # breathing hard
rig.EXPR['gruff'] = (-8, 0.1, 'dot', 'smile0')   # dry half-smile


def person(c, who, x, y, h, T, gest='rhand', **st):
    s = CAST[who]
    spk = SPK.get(who)
    if spk:
        st.setdefault('mouth', V.mouth(spk, T))
        if V.speaking(spk, T) and gest:
            gx, gy = gesture(T, s.get('seed', 0))
            hx, hy = st.get(gest, (15, -31) if gest == 'rhand' else (-15, -31))
            st[gest] = (hx + gx, hy + gy)
    draw_person(c, s, x, y, h, st, T)


def fiz_age(c, x, y, h, facing=0.0, nod=0.0):
    """age lines and a grey moustache drawn over Fiz's face (head centre from rig geometry)"""
    u = h / 90.0
    hx, hy = x, y - 72 * u + nod * 1.2 * u + nod * 2.8 * u
    fx = facing * 4.2 * u
    for s in (-1, 1):
        ex = hx + fx + s * 5.4 * u
        c.drawLine(ex + s * 3.0 * u, hy - 1.0 * u, ex + s * 4.4 * u, hy - 2.0 * u, strokep(shade(CAST['fiz']['skin'], -0.35), 0.45 * u))
        c.drawLine(ex + s * 3.0 * u, hy + 0.2 * u, ex + s * 4.4 * u, hy + 0.6 * u, strokep(shade(CAST['fiz']['skin'], -0.35), 0.45 * u))


# ------------------------------------------------------------------ race choreography (world x along the straight)
GY_M, GY_F = 1262, 1214          # feet lines: Mutai near lane, Fernandez on the far side of the track
H_M, H_F = 450, 405
MUTAI_STOP = 600
ARCH_NEAR, ARCH_FAR = 860, 950
CAD = 9.4                        # stride phase rad per race-second
SLOW = 0.3                       # slow-motion factor of shot 1 and the loop return


def mutai_state(r):
    """r = race time (s); r=0 is the first frame. Decelerates from r=-0.6 to a stop at r=1.0."""
    v0, td = 260.0, 1.6
    if r < -0.6:
        x = MUTAI_STOP - v0 * td / 2 - v0 * (-0.6 - r)
        f = 1.0
        ph = CAD * r
    elif r < 1.0:
        x = MUTAI_STOP - v0 * (1 - r) ** 2 / (2 * td)
        f = (1 - r) / td
        ph = CAD * (-0.6) + CAD * (td * td - (1 - r) ** 2) / (2 * td)
    else:
        x, f, ph = MUTAI_STOP, 0.0, CAD * (-0.6) + CAD * td / 2
    return x, f, ph


PH_END = CAD * (-0.6) + CAD * 1.6 / 2
PH_OFF = math.ceil(PH_END / math.pi) * math.pi - PH_END   # legs together when he stops


def run_legs(c, spec, x, ground, h, ph, amp, d=1):
    """side-view running legs (knee drive + back kick), drawn behind the body. Returns the feet-y to pass to the rig
    (legs='none') so the hips sit at the right height above the lowest foot."""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    L1 = L2 = 12.6 * u
    legs = []
    for s, off in ((-1, math.pi), (1, 0.0)):
        q = ph + off
        a = amp * 0.62 * math.sin(q)
        bend = 0.12 + amp * (1.5 * max(0.0, math.cos(q)) * (1.0 if a < 0 else 0.45) + 0.25)
        kx, ky = L1 * math.sin(a), L1 * math.cos(a)
        fx_, fy_ = kx + L2 * math.sin(a - bend), ky + L2 * math.cos(a - bend)
        legs.append((s, kx, ky, fx_, fy_))
    drop = max(l[4] for l in legs)
    hip_y = ground - drop
    c.drawOval(skia.Rect.MakeLTRB(x - 16 * u, ground - 3 * u, x + 16 * u, ground + 3 * u), fillp('#000000', 0.22))
    for s, kx, ky, fx_, fy_ in legs:
        hx = x + s * 2.5 * u
        pts = [(hx, hip_y), (hx + d * kx, hip_y + ky), (hx + d * fx_, hip_y + fy_)]
        col_skin = spec['skin'] if s > 0 else shade(spec['skin'], -0.12)
        pth = poly(pts, close=False)
        c.drawPath(pth, strokep(INK, 4.2 * u + sw * 1.6))
        c.drawPath(pth, strokep(col_skin, 4.2 * u))
        q = poly([(hx, hip_y - 3 * u), (lerp(pts[0][0], pts[1][0], 0.55), lerp(pts[0][1], pts[1][1], 0.55))], close=False)
        c.drawPath(q, strokep(INK, 7.6 * u + sw * 1.4, cap='butt'))
        c.drawPath(q, strokep(spec['shorts'], 7.6 * u, cap='butt'))
        fx2, fy2 = pts[2]
        draw(c, oval(fx2 + 1.8 * u * d, fy2 - 0.8 * u, 4.2 * u, 2.3 * u), spec['shoes'], INK, sw * 0.8)
    return hip_y + 24 * u


def run_hands(ph, f, side=1):
    """side-view running arms (character facing right when side=1), blended toward hands-on-hips as f -> 0"""
    a = math.sin(ph)
    run_l = (side * (-1 - 15 * a), -41 + 6 * abs(math.cos(ph)))
    run_r = (side * (-1 + 15 * a), -41 + 6 * abs(math.cos(ph)))
    hips_l, hips_r = (-15.5, -27), (15.5, -27)
    k = ease_io(clamp(f / 0.7))
    return ((lerp(hips_l[0], run_l[0], k), lerp(hips_l[1], run_l[1], k)),
            (lerp(hips_r[0], run_r[0], k), lerp(hips_r[1], run_r[1], k)))


def draw_mutai_run(c, r, T, x_off=0.0, expr=None, facing=None):
    x, f, ph = mutai_state(r)
    ph += PH_OFF
    moving = f > 0.06
    lh, rh = run_hands(ph, f)
    fc = facing if facing is not None else lerp(0.12, 0.6, clamp(f / 0.6))
    ex = expr or ('determined' if f > 0.75 else 'smile')
    st = dict(lhand=lh, rhand=rh, facing=fc, expr=ex, rot=5 * f)
    if moving:
        fy = run_legs(c, CAST['mutai'], x + x_off, GY_M, H_M, ph, min(1.0, f * 1.25))
        person(c, 'mutai', x + x_off, fy, H_M, T, gest=None, legs='none', shadow=False, **st)
    else:
        person(c, 'mutai', x + x_off, GY_M, H_M, T, gest=None, legs='stand', **st)
    if moving:
        mud_kick(c, x + x_off, GY_M, ph, f, H_M)
    return x


def fern_x(r):
    return 230 + 70 * r


def draw_fern_run(c, x, r, T, speed=1.0):
    ph = CAD * r * 1.05 + 0.7
    lh, rh = run_hands(ph, 1.0)
    fy = run_legs(c, CAST['fern'], x, GY_F, H_F, ph, 1.0)
    person(c, 'fern', x, fy, H_F, T, gest=None, legs='none', shadow=False, lhand=lh, rhand=rh, facing=0.6, expr='determined',
           rot=7 * speed)
    mud_kick(c, x, GY_F, ph, speed, H_F)


def mud_kick(c, x, y, ph, f, h):
    """little mud flecks thrown back from the trailing foot"""
    u = h / 90.0
    for k in range(5):
        p = ((ph / (2 * math.pi)) * 2 + k * 0.21) % 1.0
        dx = -(10 + 40 * p + 8 * hash01(k, 3)) * u * 0.6
        dy = -(math.sin(p * math.pi) * (10 + 6 * hash01(k, 5))) * u * 0.6
        c.drawCircle(x + dx, y + dy - 1 * u, (1.6 - p) * u * 0.8, fillp('#5a3e26', 0.85 * f * (1 - p)))


# ------------------------------------------------------------------ set A: muddy finishing straight, low side angle
SPEC_COLS = ['#7c6a8e', '#4f6b8a', '#8a5a4a', '#5f7a5a', '#9a7a4a', '#6a6f7a', '#a0555a', '#3f5f6a']
SKINS = ['#e8c09a', '#c99470', '#8a5a3c', '#f0cfae', '#b57c56']


def spectator(c, x, y, h, T, seed, mode='idle', haze=0.0):
    """faceless crowd figure (no signs, no text): feet at (x, y)"""
    u = h / 90.0
    col = mix(SPEC_COLS[seed % len(SPEC_COLS)], '#c9d6dc', haze)
    sk = mix(SKINS[(seed * 7) % len(SKINS)], '#c9d6dc', haze * 0.8)
    dk = mix('#2a2a30', '#c9d6dc', haze)
    bob = math.sin(T * 3 + seed) * 0.6 * u
    for s in (-1, 1):
        c.drawLine(x + s * 4 * u, y - 26 * u, x + s * 5 * u, y, strokep(dk, 5 * u))
    body = rrect(x - 12 * u, y - 60 * u + bob, 24 * u, 38 * u, 9 * u)
    c.drawPath(body, fillp(col))
    hy = y - 70 * u + bob
    c.drawCircle(x, hy, 10 * u, fillp(sk))
    # beanie / hair
    c.drawArc(skia.Rect.MakeLTRB(x - 10.5 * u, hy - 11 * u, x + 10.5 * u, hy + 6 * u), 180, 180, True,
              fillp(mix(SPEC_COLS[(seed + 3) % len(SPEC_COLS)], '#c9d6dc', haze)))
    ph = T * 7 + seed * 1.7
    for s in (-1, 1):
        sx, sy = x + s * 11 * u, y - 55 * u + bob
        if mode == 'wave' and (seed + (s > 0)) % 2 == 0:
            hx, hy2 = x + s * (17 + 6 * math.sin(ph)) * u, y - 92 * u + bob
        elif mode == 'clap':
            k = 0.5 + 0.5 * math.sin(ph * 1.3)
            hx, hy2 = x + s * (2 + 6 * k) * u, y - 52 * u + bob
        elif mode == 'wave':
            hx, hy2 = x + s * 16 * u, y - 70 * u + bob + 4 * math.sin(ph) * u
        else:
            hx, hy2 = x + s * 13 * u, y - 30 * u + bob
        c.drawLine(sx, sy, hx, hy2, strokep(col, 5.5 * u))
        c.drawCircle(hx, hy2, 3.2 * u, fillp(sk))


def rope_line(c, x0, x1, y, post_h, step, sw, col='#f1ece0', post='#d8cfb8', a=1.0):
    k0 = int(math.floor(x0 / step))
    k1 = int(math.ceil(x1 / step))
    for k in range(k0, k1 + 1):
        px = k * step
        c.drawLine(px, y, px, y - post_h, strokep(INK, sw * 2.2, a))
        c.drawLine(px, y, px, y - post_h, strokep(post, sw * 1.5, a))
    for k in range(k0, k1):
        p = smooth_path([(k * step, y - post_h * 0.92), ((k + 0.5) * step, y - post_h * 0.82), ((k + 1) * step, y - post_h * 0.92)],
                        False, 0.6)
        c.drawPath(p, strokep(col, sw, a))


def track_band(c, x0, x1, y0, y1):
    top = [(x, y0 + 10 * math.sin(x * 0.011) + 6 * math.sin(x * 0.031)) for x in range(int(x0), int(x1) + 80, 80)]
    bot = [(x, y1 + 12 * math.sin(x * 0.009 + 1) + 6 * math.sin(x * 0.027)) for x in range(int(x1), int(x0) - 80, -80)]
    p = poly(top + bot)
    c.drawPath(p, fillp(None, 1, shader=lin(0, y0, 0, y1, ['#6e4c2e', '#8a6440', '#7a5534'])))
    for k in range(int((x1 - x0) / 140)):
        x = x0 + k * 140 + 60 * hash01(k, 21)
        y = lerp(y0 + 25, y1 - 20, hash01(k, 22))
        w = 50 + 90 * hash01(k, 23)
        c.drawOval(skia.Rect.MakeLTRB(x - w, y - w * 0.12, x + w, y + w * 0.12), fillp('#5c3f25', 0.8))
        c.drawOval(skia.Rect.MakeLTRB(x - w * 0.6, y - w * 0.05, x + w * 0.3, y + w * 0.02), fillp('#c3d2dc', 0.32))
    for k in range(int((x1 - x0) / 46)):     # churned ruts / footprints
        x = x0 + k * 46 + 20 * hash01(k, 24)
        y = lerp(y0 + 15, y1 - 10, hash01(k, 25))
        c.drawOval(skia.Rect.MakeLTRB(x - 9, y - 3, x + 9, y + 3), fillp('#4e3520', 0.55))
    c.drawPath(poly(top, False), strokep('#5d7a3a', 6, 0.7))


def tuft(c, x, y, s, col='#5f7f3e'):
    for k in (-1, 0, 1):
        c.drawLine(x, y, x + k * 6 * s, y - (12 + 4 * (k == 0)) * s, strokep(col, 2.4 * s))


def arch_far(c):
    col = '#1f8f86'
    draw(c, rrect(ARCH_FAR - 30, 590, 60, 1142 - 590, 28), shade(col, -0.12), INK, 4)
    c.drawLine(ARCH_FAR - 12, 620, ARCH_FAR - 12, 1120, strokep('#ffffff', 5, 0.18))


def finish_line(c):
    c.drawPath(poly([(ARCH_NEAR - 18, 1352), (ARCH_NEAR + 18, 1352), (ARCH_FAR + 14, 1142), (ARCH_FAR - 10, 1142)]),
               fillp('#f4f1ea', 0.9))


def arch_near(c):
    col = '#1f8f86'
    # beam across the track (near top -> far top), blank
    beam = poly([(ARCH_NEAR - 38, 640), (ARCH_FAR - 30, 560), (ARCH_FAR + 30, 560), (ARCH_FAR + 30, 640), (ARCH_NEAR + 38, 728),
                 (ARCH_NEAR - 38, 728)])
    draw(c, beam, col, INK, 4)
    c.drawLine(ARCH_NEAR - 30, 652, ARCH_FAR - 22, 572, strokep('#ffffff', 6, 0.2))
    draw(c, rrect(ARCH_NEAR - 38, 640, 76, 1355 - 640, 34), col, INK, 5)
    c.drawLine(ARCH_NEAR - 16, 680, ARCH_NEAR - 16, 1320, strokep('#ffffff', 7, 0.22))
    c.drawOval(skia.Rect.MakeLTRB(ARCH_NEAR - 60, 1346, ARCH_NEAR + 60, 1364), fillp('#000000', 0.25))


def setA(c, cam, T, actors=None, crowd='wave', blur=0.0):
    """muddy cross-country straight, side-on. actors(c) draws runners in world coords."""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH * 0.55, ['#a9c3d8', '#dfe8ea'])))
    with vlayer(c, cam, 0.25):
        c.drawCircle(820, 420, 260, fillp('#fff6dc', 0.35, blur=60))
        hills = smooth_path([(-1600, 1000), (-900, 860), (-300, 900), (300, 840), (900, 880), (1500, 830), (2400, 900),
                             (2400, 1400), (-1600, 1400)], True, 0.4)
        c.drawPath(hills, fillp('#9db3a0'))
    with vlayer(c, cam, 0.55):
        for k in range(-20, 30):
            x = k * 95 + 30 * hash01(k, 31)
            r_ = 55 + 35 * hash01(k, 32)
            if hash01(k, 33) > 0.35:
                c.drawCircle(x, 1010 - r_ * 0.6, r_, fillp(mix('#58704c', '#9db3a0', 0.35)))
            else:   # bare winter tree
                c.drawLine(x, 1010, x, 1010 - r_ * 2.1, strokep('#6e6258', 7))
                for b in range(3):
                    yy = 1010 - r_ * (0.9 + b * 0.4)
                    c.drawLine(x, yy, x + (b % 2 * 2 - 1) * r_ * 0.6, yy - r_ * 0.5, strokep('#6e6258', 4))
        c.drawRect(skia.Rect.MakeLTRB(-2400, 1000, 3200, 1400), fillp('#86a664'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1060, 4000, 1160), fillp('#7f9f5c'))
        # crowd behind the back rope
        for k in range(-30, 40):
            if hash01(k, 41) < 0.22:
                continue
            x = k * 74 + 24 * hash01(k, 42)
            if ARCH_NEAR - 60 < x < ARCH_FAR + 60:
                continue
            spectator(c, x, 1112 + 6 * hash01(k, 43), 210 + 30 * hash01(k, 44), T, k + 60, crowd, haze=0.32)
        rope_line(c, -3000, 4000, 1132, 62, 230, 3.5)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1130, 4000, 1400), fillp('#7f9f5c'))
        track_band(c, -3000, 4000, 1142, 1350)
        for k in range(-40, 60):
            tuft(c, k * 70 + 20 * hash01(k, 46), 1146 + 6 * hash01(k, 47), 1.2, '#5d7a3a')
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1356, 4000, 2600), fillp(None, 1, shader=lin(0, 1350, 0, 2000, ['#7c9c58', '#5f7f44'])))
        for k in range(-40, 60):
            tuft(c, k * 64 + 30 * hash01(k, 48), 1362 + 300 * hash01(k, 49), 2.0, '#4f6f36')
        arch_far(c)
        finish_line(c)
        if actors:
            actors(c)
        arch_near(c)
        rope_line(c, -3000, 4000, 1452, 120, 300, 5)


# ------------------------------------------------------------------ hook text
def draw_hook(c, T):
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.9, 2.25)
    sz = 96
    l1, l2a, l2b = 'HE STOPPED SHORT', 'OF THE ', 'LINE…'
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
        if max(w1, w2) <= 720 or sz <= 50:
            break
        sz -= 2
    cx, cy = 440, 342
    pulse = 1 + 0.02 * math.sin(T * 7)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    W = max(w1, w2) + 64
    draw(c, rrect(-W / 2, -sz * 1.22, W, sz * 2.44, 30), '#000000', None, 0, fa=0.45 * a)
    draw_text(c, l1, 0, -sz * 0.12, f, '#ffffff', 'center', '#0b0b0b', 11, a, a)
    x0 = -w2 / 2
    draw_text(c, l2a, x0, sz * 0.98, f, '#ffffff', 'left', '#0b0b0b', 11, a, a)
    draw_text(c, l2b, x0 + f.measureText(l2a), sz * 0.98, f, '#ffd23a', 'left', '#0b0b0b', 11, a, a)
    c.restore()


# ------------------------------------------------------------------ shots  fn(c, lt, dur, T)
CAM0 = (560, 1050, 1.2)
CAM1 = (560, 1040, 1.3)


def opening_actors(r, T):
    def act(cc):
        draw_fern_run(cc, fern_x(r), r, T)
        draw_mutai_run(cc, r, T)
    return act


def sh_open(c, lt, dur, T):
    cam = vcam(lt, dur, CAM0, CAM1, 'io', 0.6, 0)
    r = SLOW * lt
    setA(c, cam, T, opening_actors(r, T))


def sh_track(c, lt, dur, T):
    """line 2: wide; on Mutai (thinks he's done, crowd urging), then pan back and track Fernandez closing in"""
    z = 0.95
    fx = lerp(-600, 260, lt / dur)
    pan = ease_io(ramp(lt, 2.3, 3.8))
    cxa = lerp(640, 680, clamp(lt / 2.3))
    cxb = fx + 300
    cam = VCam(lerp(cxa, cxb, pan) + 4 * math.sin(lt * 0.9), 1090 + 3 * math.sin(lt * 0.7), z + 0.04 * lt / dur)

    def act(cc):
        rr = lt * 1.0
        draw_fern_run(cc, fx, 20 + rr, T)
        look = math.sin(lt * 1.3)
        person(cc, 'mutai', MUTAI_STOP, GY_M, H_M, T, gest=None, lhand=(-15.5, -27) if lt < 1.4 else (-20, -76 + 4 * math.sin(T * 5)),
               rhand=(15.5, -27), facing=0.2 * look, expr='smile' if lt < 1.4 else 'happy')
    setA(c, cam, T, act, crowd='wave')


def sh_face(c, lt, dur, T):
    """line 3: slow-motion close-up on Fernandez reaching Mutai's shoulder, eyes flick to the arch (heartbeat)"""
    cam = vcam(lt, dur, (540, 960, 1.0), (560, 940, 1.07), 'lin', 0.3, 3)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#a9c3d8', '#dfe8ea', '#86a664'])))
    with vlayer(c, cam, 0.4):
        # soft background: blurred crowd blobs, the arch beyond
        for k in range(14):
            x = -200 + k * 110
            c.drawCircle(x, 1180 + 30 * hash01(k, 2), 70, fillp(SPEC_COLS[k % 8], 0.55, blur=22))
            c.drawCircle(x, 1060 + 30 * hash01(k, 2), 40, fillp(SKINS[k % 5], 0.5, blur=18))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1300, 1500, 2400), fillp('#7a5534', 1, blur=10))
        c.drawRect(skia.Rect.MakeLTRB(1000, 500, 1110, 1320), fillp('#1f8f86', 0.75, blur=14))
        c.drawRect(skia.Rect.MakeLTRB(700, 470, 1110, 560), fillp('#1f8f86', 0.75, blur=14))
    with vlayer(c, cam, 0.75):
        # Mutai ahead, standing, unaware (slightly soft focus)
        p = skia.Paint()
        p.setImageFilter(skia.ImageFilters.Blur(3.5, 3.5))
        c.saveLayer(None, p)
        person(c, 'mutai', 880, 1360, 640, T, gest=None, lhand=(-15.5, -27), rhand=(15.5, -27), facing=0.35, expr='smile')
        c.restore()
    with vlayer(c, cam, 1.0):
        h = 1500
        u = h / 90
        slow = T * 0.9
        flick = 1.0 if (0.7 < lt < 1.5 or 2.0 < lt < 2.5) else 0.0
        y = 1960 + 6 * math.sin(slow * 2.0)
        person(c, 'fern', 380, y, h, T, gest=None, facing=0.55, expr='thinking' if flick else 'determined', look=0.6 * flick,
               lhand=(-8 - 6 * math.sin(slow), -36), rhand=(10 + 6 * math.sin(slow), -38), sweat=True, noblink=bool(flick))
    # heartbeat pulse
    hb = 0.0
    for k in range(5):
        t0 = 0.18 + k * 0.62
        hb = max(hb, math.exp(-((lt - t0) / 0.07) ** 2), 0.6 * math.exp(-((lt - t0 - 0.2) / 0.07) ** 2))
    K.vvignette(c, 0.35 + 0.25 * hb)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 0.10 * hb, shader=rad(540, 960, 1150, [hexc('#000000', 0), hexc('#7a0a0a', 1)],
                                                                         [0.5, 1])))


def sh_gesture(c, lt, dur, T):
    """line 4: Fernandez slows behind, points at the arch and waves Mutai on; Mutai looks back, then goes"""
    cam = vcam(lt, dur, (560, 1030, 1.08), (600, 1025, 1.16), 'io', 0.6, 4)
    arrive = ease_out(ramp(lt, 0.0, 1.1))
    fx = lerp(200, 300, arrive)
    point = ease_io(ramp(lt, 0.9, 1.25))
    waveon = ramp(lt, 2.45, 2.6)
    go = ease_io(ramp(lt, 3.0, dur + 0.6))

    def act(cc):
        ph = 6.5 * lt
        if arrive < 0.97:
            k = 1 - arrive
            lh, rh = run_hands(ph, k)
            fy = run_legs(cc, CAST['fern'], fx, GY_F, H_F, ph, k)
            person(cc, 'fern', fx, fy, H_F, T, gest=None, legs='none', shadow=False, lhand=lh, rhand=rh, facing=0.6,
                   expr='puff', rot=4 * k)
        else:
            wv = math.sin(T * 7) * 7 * waveon
            rh = (lerp(15, 36.5, point), lerp(-31, -53, point))      # arm straight out, aimed at the arch
            if waveon > 0:
                rh = (30 + wv * 0.4, -56 + wv)
            person(cc, 'fern', fx, GY_F, H_F, T, gest=None, facing=0.6, expr='smile' if waveon else 'determined', rhand=rh,
                   lhand=(-15, -30))
            if point > 0.9 and waveon == 0:      # extended index finger
                u = H_F / 90
                hx, hy = fx + rh[0] * u, GY_F + rh[1] * u
                cc.drawLine(hx + 2 * u, hy, hx + 7 * u, hy - 0.4 * u, strokep(INK, 2.4 * u))
                cc.drawLine(hx + 2 * u, hy, hx + 7 * u, hy - 0.4 * u, strokep(CAST['fern']['skin'], 1.4 * u))
        # Mutai
        look = ease_io(ramp(lt, 1.25, 1.5)) * (1 - ease_io(ramp(lt, 2.9, 3.15)))
        und = lt > 2.35
        mx = MUTAI_STOP + 110 * go
        moving = go > 0.02
        person(cc, 'mutai', mx, GY_M, H_M, T, gest=None, legs='walk' if moving else 'stand', phase=7.5 * lt,
               facing=lerp(0.15, -0.9, look) if lt < 2.95 else 0.6, tilt=-6 * look,
               nod=0.35 * math.sin(math.pi * clamp((lt - 2.4) / 0.45)) if 2.4 < lt < 2.85 else 0.0,
               expr='happy' if und else ('surprised' if look > 0.5 else 'smile'),
               lhand=(-15.5, -27) if look < 0.3 else (-16, -33), rhand=(15.5, -27) if look < 0.3 else (17, -34))
    setA(c, cam, T, act, crowd='wave')


def sh_cross(c, lt, dur, T):
    """line 5: front view through the arch: Mutai crosses first, Fernandez just behind; crowd clapping"""
    cam = vcam(lt, dur, (540, 960, 1.0), (540, 990, 1.06), 'io', 0.5, 5)
    HZ = 700
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, HZ, ['#a9c3d8', '#e3eaea'])))
    with vlayer(c, cam, 0.3):
        c.drawPath(smooth_path([(-500, HZ + 10), (0, HZ - 80), (500, HZ - 40), (1100, HZ - 100), (1600, HZ),
                                (1600, HZ + 200), (-500, HZ + 200)], True, 0.4), fillp('#9db3a0'))
    with vlayer(c, cam, 0.6):
        for k in range(-6, 18):
            x = k * 90
            r_ = 45 + 25 * hash01(k, 7)
            c.drawCircle(x, HZ + 5 - r_ * 0.5, r_, fillp(mix('#58704c', '#9db3a0', 0.4)))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-500, HZ, 1600, 2600), fillp(None, 1, shader=lin(0, HZ, 0, 1900, ['#86a664', '#5f7f44'])))
        hw = lambda y: (y - HZ) * 0.52 + 10
        c.drawPath(poly([(540 - hw(HZ), HZ), (540 + hw(HZ), HZ), (540 + hw(2600), 2600), (540 - hw(2600), 2600)]),
                   fillp(None, 1, shader=lin(0, HZ, 0, 1900, ['#7a5534', '#8a6440'])))
        for k in range(40):
            y = HZ + 20 + (k ** 1.6) * 6
            x = 540 + (hash01(k, 3) - 0.5) * 1.6 * hw(y)
            w = (14 + 30 * hash01(k, 4)) * (y - HZ) / 400
            c.drawOval(skia.Rect.MakeLTRB(x - w, y - w * 0.15, x + w, y + w * 0.15), fillp('#5c3f25', 0.8))
        # crowd + rope along both sides, receding
        items = []
        for k in range(26):
            d = 18 - k * 0.55
            s = 4.0 / d
            y = HZ + 640 * s
            for side in (-1, 1):
                if hash01(k * 2 + (side > 0), 9) < 0.15:
                    continue
                x = 540 + side * (hw(y) + 70 * s + 60 * s * hash01(k, side + 5))
                items.append((y, x, s, k * 2 + (side > 0)))
        for y, x, s, sd in sorted(items):
            if y > 1300:
                continue
            spectator(c, x, y, 300 * s, T, sd, 'clap' if lt > 0.9 else 'wave', haze=0.15)
        for side in (-1, 1):
            c.drawLine(540 + side * hw(HZ + 10) * 1.12, HZ + 4, 540 + side * hw(1330) * 1.12, 1330 - 60, strokep('#f1ece0', 5))
        # finish line on the ground (plain painted band)
        c.drawPath(poly([(540 - hw(1328), 1328), (540 + hw(1328), 1328), (540 + hw(1352), 1352), (540 - hw(1352), 1352)]),
                   fillp('#f4f1ea', 0.92))
        # runners (far first)
        runs = []
        dm = max(3.6, 5.0 - 1.15 * lt)
        df = max(3.75, 6.2 - 1.15 * lt)
        for who, d, xo, ph0 in (('mutai', dm, -0.62, 0.0), ('fern', df, 0.62, 1.2)):
            s = 4.0 / d
            runs.append((s, who, xo, ph0))
        for s, who, xo, ph0 in sorted(runs):
            y = HZ + 640 * s
            x = 540 + xo * 300 * s
            h = 520 * s
            moving = (who == 'mutai' and lt < 1.22) or (who == 'fern' and lt < 2.13)
            if who == 'mutai':
                person(c, who, x, y, h, T, gest=None, legs='walk' if moving else 'stand', phase=T * 9, facing=0.1,
                       expr='happy', lhand=(-20, -66) if lt > 1.0 else (-14, -38), rhand=(20, -66) if lt > 1.0 else (14, -38))
            else:
                person(c, who, x, y, h, T, gest=None, legs='walk' if moving else 'stand', phase=T * 9 + ph0, facing=-0.1,
                       expr='smile' if lt > 2.2 else 'puff', lhand=(-14, -36), rhand=(14, -36))
        # arch frames the shot (near the camera)
        col = '#1f8f86'
        for xp in (90, 990):
            draw(c, rrect(xp - 44, 330, 88, 1362 - 330, 40), col, INK, 6)
            c.drawLine(xp - 20, 370, xp - 20, 1330, strokep('#ffffff', 8, 0.22))
        draw(c, rrect(46, 290, 988, 110, 50), col, INK, 6)
        c.drawLine(90, 314, 990, 314, strokep('#ffffff', 8, 0.2))
    K.vvignette(c, 0.3)


def bubble(c, x, y, r, tail_dx, a, T, seed):
    """speech bubble with a single '?' (the only bubble text allowed)"""
    if a <= 0:
        return
    s = ease_out(a)
    c.save()
    c.translate(x, y + 4 * math.sin(T * 3 + seed))
    c.scale(s, s)
    p = oval(0, 0, r, r * 0.86)
    tail = poly([(-r * 0.15 + tail_dx * 0.2, r * 0.7), (tail_dx, r * 1.35), (r * 0.25 + tail_dx * 0.2, r * 0.7)])
    p2 = skia.Op(p, tail, skia.PathOp.kUnion_PathOp)
    c.drawPath(p2, fillp('#000000', 0.18, blur=8))
    draw(c, p2, '#ffffff', INK, 5)
    f = font(FONT_SUB, r * 1.15)
    draw_text(c, '?', 0, r * 0.4, f, '#2a2f3a', 'center')
    c.restore()


def sh_talk(c, lt, dur, T):
    """line 6 (Fernandez): past the line, facing each other; he shrugs and laughs, Mutai hand on chest and nods"""
    cam = vcam(lt, dur, (1405, 985, 1.38), (1410, 975, 1.46), 'io', 0.6, 6)
    X_F, X_M = 1260, 1540

    def act(cc):
        br = abs(math.sin(T * 3.2)) * 5
        shrug = ease_io(ramp(lt, 0.4, 0.8)) * (1 - ease_io(ramp(lt, 2.6, 3.0)))
        person(cc, 'fern', X_F, GY_M, 440, T, gest='rhand' if shrug < 0.1 else None, facing=0.55, expr='laugh',
               lhand=(lerp(-15, -24, shrug), lerp(-30, -50, shrug)), rhand=(lerp(15, 24, shrug), lerp(-30, -50, shrug)),
               tilt=4 * shrug)
        nod = 0.5 + 0.5 * math.sin(lt * 4.5) if 1.0 < lt < 3.8 else 0.0
        cc.save()
        cc.translate(0, -br * 0.3)
        person(cc, 'mutai', X_M, GY_M, H_M, T, gest=None, facing=-0.55, expr='tender' if lt > 0.8 else 'smile', mouth=0,
               lhand=(-3, -46) if lt > 0.6 else (-15.5, -27), rhand=(15.5, -27), nod=0.45 * nod)
        cc.restore()
    setA(c, cam, T, act, crowd='clap')
    # "?" bubbles in screen space, between and above the two heads
    def scr(wx, wy):
        return 540 + (wx - cam.cx) * cam.z, 960 + (wy - cam.cy) * cam.z
    hxF, hyF = scr(X_F, GY_M - 72 * 440 / 90)
    hxM, hyM = scr(X_M, GY_M - 72 * H_M / 90)
    bubble(c, hxF + 120, hyF - 230, 62, -70, ramp(lt, 0.5, 0.8), T, 1)
    bubble(c, hxM - 120, hyM - 250, 62, 70, ramp(lt, 1.6, 1.9), T, 2)


def plain_wall(c, cam, col_a='#d9cdbb', col_b='#b9ab98'):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, [col_a, col_b])))
    with vlayer(c, cam, 0.5):
        glow(c, 760, 520, 620, '#fff4dc', 0.5)
        c.drawRect(skia.Rect.MakeLTRB(-400, 1500, 1500, 1520), fillp('#a8987f', 0.6))


def sh_interview(c, lt, dur, T):
    """line 7 (Fernandez): later, calm close-up against a plain wall, plain microphone from off-screen left"""
    cam = vcam(lt, dur, (540, 960, 1.0), (552, 950, 1.06), 'io', 0.4, 7)
    plain_wall(c, cam)
    with vlayer(c, cam, 1.0):
        h = 1450
        u = h / 90
        person(c, 'fern', 600, 1990, h, T, gest=None, facing=-0.3, expr='calm', lhand=(-10, -34), rhand=(12, -34))
        # plain handheld microphone (no logo, no flag), interviewer's hand from the left edge
        mx, my = 250, 1085
        c.drawLine(-120, 1330, mx - 40, my + 40, strokep(INK, 46))
        c.drawLine(-120, 1330, mx - 40, my + 40, strokep('#2a2c33', 38))
        draw(c, oval(mx, my, 52, 52), '#5a5d66', INK, 5)
        for k in range(-3, 4):
            c.drawLine(mx + k * 13, my - 48 + abs(k) * 4, mx + k * 13, my + 48 - abs(k) * 4, strokep('#3a3c44', 3))
        draw(c, oval(-30, 1270, 70, 56), '#c99470', INK, 5)
        draw(c, rrect(-160, 1230, 110, 160, 30), '#6a6f7a', INK, 5)
    K.vvignette(c, 0.3)


def tablet_screen(c, quad, T, r_scene, crop=(0, 560, VW, 1360)):
    """draw a mini replay of the straight (stick-figure clip only, no UI) into a screen quad (perspective);
    crop = the landscape part of the frame shown on the tablet"""
    x0, y0, x1, y1 = crop
    src = [skia.Point(x0, y0), skia.Point(x1, y0), skia.Point(x1, y1), skia.Point(x0, y1)]
    dst = [skia.Point(*q) for q in quad]
    m = skia.Matrix()
    m.setPolyToPoly(src, dst)
    c.save()
    c.clipPath(poly(quad), doAntiAlias=True)
    c.concat(m)
    mini_clip(c, T, r_scene)
    c.restore()


def mini_clip(c, T, lt_g):
    """the finish moment, seen in a clip: Fernandez gesturing, Mutai going on (uses gesture-shot choreography)"""
    sh_gesture(c, lt_g, 4.1, T)


def coach_room(c, cam):
    plain_wall(c, cam, '#d6d9d0', '#b4b9ae')
    with vlayer(c, cam, 0.7):
        draw(c, rect(560, 330, 420, 380), '#cfe2ec', '#f4f1ea', 16)
        c.drawLine(770, 330, 770, 710, strokep('#f4f1ea', 10))
        glow(c, 770, 520, 380, '#fffbe6', 0.4)


def sh_coach(c, lt, dur, T):
    """line 8 (narrator): Fiz, cap, arms folded, watching the clip on a plain tablet propped on a table"""
    cam = vcam(lt, dur, (540, 960, 1.0), (520, 950, 1.07), 'io', 0.5, 8)
    coach_room(c, cam)
    with vlayer(c, cam, 1.0):
        # table: top seen from slightly above, front face below
        draw(c, poly([(-60, 1130), (690, 1130), (720, 1300), (-60, 1300)]), '#9a7650', INK, 5)
        draw(c, rect(-60, 1300, 780, 700), '#7e5f3f', INK, 5)
        # Fiz standing, arms folded, eyebrow up, looking at the tablet (to his right = screen left)
        h = 900
        tilt = -5 * ease_io(ramp(lt, 1.0, 1.6))
        person(c, 'fiz', 820, 1760, h, T, gest=None, facing=-0.55, flip=True, expr='skeptic' if lt > 1.0 else 'neutral',
               lhand=(9, -40), rhand=(-9, -37), tilt=tilt, nod=0.35, look=-0.8)
        # plain tablet lying flat on the table, the clip playing on it (same tablet as shot 9)
        draw(c, poly([(150, 1150), (520, 1150), (575, 1272), (95, 1272)]), '#1c1d22', INK, 5)
        quad = [(168, 1160), (502, 1160), (552, 1262), (118, 1262)]
        tablet_screen(c, quad, T, 0.6 + lt * 0.9)
    K.vvignette(c, 0.3)


def sh_fiz(c, lt, dur, T):
    """line 9 (Fiz): close-up, half-smile, slow head shake then a small reluctant nod; tablet in hand"""
    cam = vcam(lt, dur, (540, 960, 1.0), (540, 940, 1.06), 'io', 0.4, 9)
    coach_room(c, cam)
    with vlayer(c, cam, 1.0):
        h = 1450
        shake = math.sin(lt * 3.2) * 0.32 * ramp(lt, 0.6, 1.0) * (1 - ramp(lt, 2.8, 3.2))
        nod = 0.55 * math.sin(math.pi * clamp((lt - 3.5) / 0.8)) if lt > 3.5 else 0.0
        fc = -0.1 + shake
        m = V.mouth('FIZ', T)
        m = {3: 2, 4: 1}.get(m, m)                 # gruff: never the wide-open grin shapes
        person(c, 'fiz', 540, 1990, h, T, gest=None, facing=fc, expr='gruff', mouth=m, nod=nod, lhand=(-10, -34), rhand=(9, -33))
        fiz_age(c, 540, 1990, h, fc, nod)
        # table edge in the foreground, plain tablet lying on it (screen dark, no UI)
        draw(c, rect(-300, 1640, 1700, 60), '#9a7650', INK, 6)
        draw(c, rect(-300, 1700, 1700, 700), '#7e5f3f', INK, 6)
        draw(c, poly([(640, 1596), (930, 1596), (990, 1656), (590, 1656)]), '#1c1d22', INK, 5)
        tablet_screen(c, [(654, 1603), (918, 1603), (974, 1650), (604, 1650)], T, 1.6 + lt * 0.9)
    K.vvignette(c, 0.3)


def phone_body(c, r, s):
    x, y, w, h = r.left(), r.top(), r.width(), r.height()
    pad = 0.045 * w
    p = rrect(x - pad, y - pad * 1.8, w + 2 * pad, h + 3.6 * pad, 0.14 * w)
    c.drawPath(p, fillp('#000000', 0.25, blur=12 * s))
    draw(c, p, '#1c1d22', INK, max(2, 5 * s))


def scene_in_rect(c, r, fn):
    c.save()
    c.clipRect(r, doAntiAlias=True)
    c.translate(r.left(), r.top())
    c.scale(r.width() / VW, r.height() / VH)
    fn(c)
    c.restore()


def loop_r(T):
    """race time of the loop return: a slow-motion speed ramp that lands exactly on the first frame's state"""
    t1 = TOTAL - 1.2
    if T >= t1:
        return SLOW * (T - TOTAL)
    return SLOW * (t1 - TOTAL) + 0.12 * (T - t1)


def loop_cam(T, t_start, t_end):
    u = ease_io(clamp((T - t_start) / (t_end - t_start)))
    mx = mutai_state(loop_r(T))[0]
    fxx = fern_x(loop_r(T))
    return VCam(lerp((mx + fxx) / 2 + 20, CAM0[0], u), lerp(1040, CAM0[1], u), lerp(1.32, CAM0[2], u))


T_GRID0, T_DIVE0, T_DIVE1 = 0.7, 2.4, 3.55


def sh_viral(c, lt, dur, T):
    """line 10: the clip multiplies into a grid of phones, the camera dives into one and back out onto the straight"""
    t_end = TOTAL - 1.0 / K.FPS
    t_loop0 = T - lt + T_DIVE0
    cam_l = loop_cam(T, t_loop0, t_end)
    r = loop_r(T)

    def straight(cc):
        setA(cc, cam_l, T, opening_actors(r, T))

    if lt >= T_DIVE1:
        straight(c)
        return
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#2a3550', '#141a2a'])))
    glow(c, 540, 900, 900, '#3f5f9a', 0.5)
    pw, ph_ = 250, 444
    gap_x, gap_y = 320, 540
    grid = ease_io(ramp(lt, 0.1, T_GRID0 + 0.5))
    dive = ease_in(ramp(lt, T_DIVE0, T_DIVE1)) if lt > T_DIVE0 else 0.0
    zs = lerp(1.0, 1.06, ramp(lt, 0, T_DIVE0))
    order = []
    for j in range(3):
        for i in range(3):
            if i == 1 and j == 1:
                continue
            order.append((i, j))
    order.append((1, 1))
    for i, j in order:
        centre = (i == 1 and j == 1)
        cx = 540 + (i - 1) * gap_x * grid
        cy = 940 + (j - 1) * gap_y * grid
        w, h = pw, ph_
        if centre and lt < T_GRID0 + 0.5:
            k = 1 - grid
            w, h = lerp(pw, 560, k), lerp(ph_, 995, k)
        if not centre and grid < 0.05:
            continue
        cx = 540 + (cx - 540) * zs
        cy = 940 + (cy - 940) * zs
        w *= zs
        h *= zs
        rct = skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h)
        if centre and dive > 0:
            rct = skia.Rect.MakeLTRB(lerp(rct.left(), 0, dive), lerp(rct.top(), 0, dive), lerp(rct.right(), VW, dive),
                                     lerp(rct.bottom(), VH, dive))
        a = 1.0 if centre else ease_out(ramp(lt, 0.25 + 0.05 * (i + j), 0.7 + 0.05 * (i + j)))
        if a <= 0:
            continue
        c.saveLayerAlpha(None, int(255 * a)) if a < 1 else c.save()
        phone_body(c, rct, rct.width() / 560)
        scene_in_rect(c, rct, straight)
        c.restore()


SHOTS = [
    (0.0, 4.10, sh_open), (4.10, 10.62, sh_track), (10.62, 13.52, sh_face), (13.52, 17.62, sh_gesture),
    (17.62, 21.22, sh_cross), (21.22, 26.09, sh_talk), (26.09, 29.92, sh_interview), (29.92, 33.56, sh_coach),
    (33.56, 38.52, sh_fiz), (38.52, 999, sh_viral),
]


def frame(c, T):
    for a, b, fn in SHOTS:
        if a <= T < b:
            break
    b = min(b, TOTAL)
    c.save()
    fn(c, T - a, b - a, T)
    c.restore()
    K.draw_true_story(c, T)
    draw_hook(c, T)
    if 26.09 <= T < 29.92:
        K.draw_caption(c, V.caps, T, COLORS, maxw=716, pill_a=0.75)     # pill <= 760 px incl. padding
    else:
        K.draw_caption(c, V.caps, T, COLORS, maxw=716)


# ------------------------------------------------------------------ audio
CUTS = [s[0] for s in SHOTS[1:]]


def sfx(n):
    from scipy.signal import lfilter, butter
    SR = K.SR
    rng = np.random.default_rng(91)
    fx = np.zeros(n)
    t_ = lambda d: np.arange(int(d * SR)) / SR

    def lp(x, fc):
        a = np.exp(-2 * np.pi * fc / SR)
        return lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], x))

    def bp(x, lo, hi):
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
        return lfilter(b, a, x)

    def fade(x, fi=0.3, fo=0.3):
        x = x.copy()
        a, b = int(fi * SR), int(fo * SR)
        if a:
            x[:a] *= np.linspace(0, 1, a)
        if b:
            x[-b:] *= np.linspace(1, 0, b)
        return x

    def whoosh(d=0.3, g=0.04):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * g

    def squelch(g=0.16):
        """foot in mud: soft low thump + wet smack"""
        t = t_(0.16)
        body = np.sin(2 * np.pi * (90 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 28)
        wet = bp(rng.standard_normal(len(t)), 300, 1800) * np.exp(-((t - 0.03) / 0.025) ** 2)
        return (body * 0.7 + wet * 0.5) * g

    def steps(d, rate, g=0.16):
        out = np.zeros(int(d * SR) + SR)
        k = 0
        while k / rate < d:
            K.place(out, squelch(g * (0.85 + 0.3 * rng.random())), k / rate + 0.01 * rng.standard_normal())
            k += 1
        return out[:int(d * SR)]

    def breaths(d, rate, g=0.05, fc=(500, 2500)):
        out = np.zeros(int(d * SR) + SR)
        k = 0
        while k / rate < d:
            ln = 0.28 if k % 2 == 0 else 0.22
            t = t_(ln)
            x = bp(rng.standard_normal(len(t)), *fc) * np.sin(np.pi * t / ln) ** 1.5
            K.place(out, x / (np.abs(x).max() + 1e-9) * g * (1.0 if k % 2 == 0 else 0.7), k / rate)
            k += 1
        return out[:int(d * SR)]

    def crowd(d, lo=250, hi=2400, seed=0):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        x = bp(r2.standard_normal(len(t)), lo, hi) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.37 * t))
        voices = np.zeros(len(t))
        for _ in range(28):
            f0 = r2.uniform(170, 400)
            ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * r2.uniform(2, 5) * t + r2.uniform(0, 6)))) / SR
            voices += np.sin(ph) * r2.uniform(0.3, 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * r2.uniform(0.2, 0.7) * t + r2.uniform(0, 6)))
        x = x / np.abs(x).max() + 0.45 * bp(voices, 300, 1400) / (np.abs(voices).max() + 1e-9)
        return x / np.abs(x).max()

    def claps(d, rate=14.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        nclap = int(d * rate)
        for _ in range(nclap):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    def heart(g=0.5):
        t = t_(0.5)
        lub = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22)
        t2 = np.clip(t - 0.2, 0, None)
        dub = np.sin(2 * np.pi * 62 * t2) * np.exp(-t2 * 26) * (t >= 0.2) * 0.7
        return (lub + dub) * g

    def tick(g=0.05):
        t = t_(0.03)
        return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 200) * g

    # distant crowd murmur under every outdoor shot (same level at the start and the end, so the loop is seamless)
    mur = crowd(TOTAL + 1, seed=5)
    menv = np.zeros(n)
    tt = np.arange(n) / SR

    def seg(a, b, lvl, fi=0.25, fo=0.25):
        e = lvl * np.clip((tt - a) / fi, 0, 1) * np.clip((b - tt) / fo, 0, 1) if a > 0 else lvl * np.clip((b - tt) / fo, 0, 1)
        e = np.where((tt >= a - fi) & (tt <= b + fo), e, 0)
        return e
    menv = np.maximum.reduce([seg(0.0, 10.62, 0.035), seg(10.62, 13.52, 0.012), seg(13.52, 26.09, 0.035),
                              seg(38.52 + T_DIVE0, TOTAL + 1, 0.035)])
    menv[int((38.52 + T_DIVE0) * SR):] = 0.035 * np.clip((tt[int((38.52 + T_DIVE0) * SR):] - (38.52 + T_DIVE0)) / 0.6, 0, 1)
    fx += mur[:n] * menv
    # urging: the crowd swells a little while Mutai stands (line 2) and in shot 4
    K.place(fx, fade(crowd(5.5, 400, 3000, 7) * 0.03, 0.8, 1.0), 4.3, 1.0)
    # cheer + applause when Mutai crosses (shot 5, ~lt 1.0)
    t_cross = 17.62 + 1.0
    ch = crowd(5.0, 350, 3500, 11)
    env = np.minimum(1, np.arange(len(ch)) / (0.35 * SR)) * np.exp(-np.clip(np.arange(len(ch)) / SR - 0.8, 0, None) * 0.9)
    K.place(fx, ch * env * 0.09, t_cross - 0.2, 1.0)
    K.place(fx, fade(claps(6.5, 24, 0.07), 0.3, 1.5), t_cross - 0.1, 1.0)
    # footsteps in the mud
    K.place(fx, steps(4.10, 0.9, 0.18), 0.0, 1.0)                 # slow-mo opening: heavy, slow footfalls
    K.place(fx, steps(6.4, 3.1, 0.14), 4.15, 1.0)
    K.place(fx, steps(1.2, 2.5, 0.14), 13.55, 1.0)
    K.place(fx, steps(1.5, 2.0, 0.12), 13.52 + 3.0, 1.0)
    K.place(fx, steps(1.8, 2.8, 0.13), 17.62, 1.0)
    K.place(fx, steps(1.6, 0.9, 0.18), 38.52 + T_DIVE1, 1.0)
    # breathing: hard breaths in the close-up and after the line
    K.place(fx, fade(breaths(2.9, 1.3, 0.05, (300, 1500)), 0.1, 0.3), 10.62, 1.0)
    K.place(fx, fade(breaths(4.0, 2.6, 0.035), 0.2, 0.4), 13.52, 1.0)
    K.place(fx, fade(breaths(4.6, 2.4, 0.03), 0.2, 0.6), 21.22, 1.0)
    # heartbeat + tick under line 3 (synced to the vignette pulse)
    for k in range(5):
        K.place(fx, heart(0.42), 10.62 + 0.18 + k * 0.62, 1.0)
        K.place(fx, tick(0.04), 10.62 + 0.18 + k * 0.62 + 0.31, 1.0)
    # whooshes on cuts; quiet room tone indoors
    for tc in CUTS:
        K.place(fx, whoosh(), tc - 0.15, 1.0)
    K.place(fx, whoosh(0.7, 0.05), 38.52 + T_DIVE0, 1.0)
    room = lp(rng.standard_normal(int(12.5 * SR)), 200)
    K.place(fx, fade(room / np.abs(room).max() * 0.006, 0.2, 0.3), 26.09, 1.0)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars: 0-4 suspense (track bars 16-20, lines 1-3) -> 4-7 lift (track 20-23: gesture, crossing, line 6)
    # -> 7-10 tender (track 4-7: lines 7-8) -> 10-12.25 resolve (track 40-42.25: Fiz, line 10)
    # -> 12.25-13.25 the last bar of the tender section (track 15-16), which leads straight into the suspense start on the loop.
    segs = [(16 * B, 20 * B), (20 * B, 23 * B), (4 * B, 7 * B), (40 * B, 42.25 * B), (15 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.01)
    tt = np.arange(n) / K.SR
    g = np.ones(n)
    # the suspense section is ~8 dB quieter than the rest: lift it under lines 1-3
    g *= 10 ** ((4.5 * np.clip((tt - 0.25) / 1.0, 0, 1) * (1 - np.clip((tt - 12.6) / 1.2, 0, 1))) / 20)
    # loop seam: the end is still ducked (line 10 just ended), so pre-duck the bed before line 1 starts at 0.2 s
    g *= 10 ** ((-5.0 * (1 - np.clip((tt - 0.16) / 0.12, 0, 1))) / 20)
    mus = mus * g[:, None]
    st = K.mix(voice, sfx(n), mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-3.0)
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
        ps = K.stills(frame, [float(t) for t in sys.argv[2:]], os.path.join(WORK, 'frames'))
        K.contact(ps, os.path.join(WORK, 'contact_%s.png' % sys.argv[2]))
        print('\n'.join(ps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=2, tmpdir=WORK)
        print('rendered', OUT_MP4)
