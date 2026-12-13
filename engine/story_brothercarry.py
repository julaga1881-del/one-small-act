"""Short: "The Brother Carry" (2026-12-brother-carry). Cozumel, Mexico, 18 Sep 2016, World Triathlon Series Grand Final:
Jonny Brownlee, leading in the heat, wobbles metres from glory; his older brother Alistair hooks an arm round him, half-carries
him and pushes him over the line ahead of himself (Jonny 2nd, Alistair 3rd); Jonny goes to hospital and loses the world title
by four points; "Thanks Ali, your loyalty is incredible"; Alistair: "I wish the flipping idiot had just paced it right."
python3 story_brothercarry.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. Plain tri-suits (navy = Alistair, teal = Jonny,
white = the unnamed rival), no numbers, bibs, logos, flags, clocks, arch text or signage. Non-graphic: Jonny wobbles, is held,
crosses, sits down, is wheeled away; no collapse on the floor, no medical procedures (no drips, no needles).
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-brother-carry')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-brother-carry-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/4d312142-3fa9-5ad8-8f98-9fbbb24342ed/scratchpad/brothercarry/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 44.388 s (192 kHz mono); speech runs re-measured in the wav (all within ~40 ms of timing.json):
# L1 0.23-2.40 (Jonny? 0.23 / Jonny! 1.10 / I've got you 1.78) | L2 2.72-8.80 (Mexico 2.72 / Brutal heat 3.56 / Jonny... 4.65)
# L3 9.08-13.27 (buckled 9.08 / rival 10.51 / big brother 11.93) | L4 13.72-15.87 | L5 16.18-21.84 (arm 16.18 / half-carried
# 18.03 / pushed 19.60 / ahead 20.95) | L6 22.42-29.14 (hospital 25.12 / title 26.50 / four points 27.82) | L7 29.50-33.04
# L8 33.54-35.25 | L9 35.69-38.88 | L10 39.45-44.09 (wobble 40.95 / reached him 42.80).
# Tail so the video is 45.0 s = 54 beats at 72 BPM: the music plan stays bar-aligned and the loop restarts on a beat.
B = 10 / 3
TOTAL_TARGET = 54 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 44.387542)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """explicit caption chunks aligned to the measured phrase onsets in voiceover_full.wav"""
    N, A, J = 'NARRATOR', 'ALISTAIR', 'JONNY'
    rows = [
        ('Jonny?', 0.19, 1.06, A), ('...Jonny!', 1.06, 1.74, A), ("I've got you.", 1.74, 2.58, A),
        ('Mexico.', 2.66, 3.52, N), ('Brutal heat.', 3.52, 4.60, N),
        ('Jonny Brownlee was leading', 4.60, 5.86, N), ("the season's final race,", 5.86, 7.14, N),
        ('the world title within reach.', 7.14, 9.00, N),
        ('Then his legs buckled.', 9.03, 10.45, N), ('A rival ran past.', 10.45, 11.86, N),
        ('His big brother', 11.88, 12.62, N), ('could have, too.', 12.62, 13.45, N),
        ('I knew I had to help him', 13.66, 14.98, A), ('to the finish line.', 14.98, 16.05, A),
        ('Alistair threw', 16.13, 16.92, N), ('an arm around him,', 16.92, 17.98, N),
        ('half-carried him', 17.98, 18.74, N), ('to the line...', 18.74, 19.56, N),
        ('and pushed him over it,', 19.56, 20.88, N), ('ahead of himself.', 20.88, 22.02, N),
        ('Jonny second,', 22.36, 23.53, N), ('Alistair third.', 23.53, 24.70, N),
        ('Then hospital...', 25.06, 26.44, N), ('and the world title,', 26.44, 27.76, N),
        ('lost by four points.', 27.76, 29.32, N),
        ('Thanks, Ali...', 29.46, 31.07, J), ('your loyalty is incredible.', 31.07, 33.22, J),
        ("And big brother's verdict?", 33.49, 35.42, N),
        ('I wish the flipping idiot', 35.63, 37.29, A), ('had just paced it right.', 37.29, 39.05, A),
        ('But back in that heat,', 39.42, 40.90, N), ('Jonny started to wobble...', 40.90, 42.74, N),
        ('and his brother reached him—', 42.74, 44.30, N),
    ]
    V.caps = [dict(text=t, start=a, end=min(b, TOTAL - 0.05), speaker=sp) for t, a, b, sp in rows]


def check_caption_coverage(gap=0.35):
    """every frame inside a measured VO speech run must have a caption on screen; returns uncovered spans"""
    act = V.db > -40
    bad = []
    for fi in range(len(act)):
        if not act[fi]:
            continue
        T = fi / K.FPS
        if not any(cp['start'] <= T < cp['end'] for cp in V.caps):
            bad.append(round(T, 2))
    return bad


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'ALISTAIR': '#cfe0ff', 'JONNY': '#c9f5e6'}

# ------------------------------------------------------------------ cast (plain tri-suits, no lettering)
ALI = dict(name='ali', skin='#efc29e', hair='short', hair_col='#4a3426', top='vest', top_col='#1f3263', shorts='#1f3263',
           pants='#1f3263', shoes='#2b2f38', seed=81)
JONNY = dict(name='jonny', skin='#f3cba8', hair='wavy', hair_col='#a8743f', top='vest', top_col='#16a497', shorts='#16a497',
             pants='#16a497', shoes='#f2f2f2', seed=82)
RIVAL = dict(name='rival', skin='#e2b088', hair='buzz', hair_col='#2a1f19', top='vest', top_col='#f4f4f2', trim='#9aa3ad',
             shorts='#e6e8ea', pants='#e6e8ea', shoes='#d0d4d8', seed=83)
MEDIC = dict(name='medic', skin='#c99470', hair='short', hair_col='#1f1712', top='tee', top_col='#f4f6f8', pants='#dfe4ea',
             shoes='#f0f0f0', seed=84)
HA = 1.05           # Alistair is slightly taller

SPK = {'ali': 'ALISTAIR', 'jonny': 'JONNY'}
rig.EXPR['run'] = (-8, 0.0, 'dot', 'flat')
rig.EXPR['spent'] = (24, 0.4, 'soft', 'o')
rig.EXPR['daze'] = (12, 0.3, 'soft', 'flat')
rig.EXPR['alarm'] = (14, 2.0, 'wide', 'o')
rig.EXPR['urgent'] = (14, 0.9, 'dot', 'flat')
rig.EXPR['worried'] = (20, 1.0, 'dot', 'flat')
rig.EXPR['squint'] = (-6, -0.4, 'squint', 'flat')
rig.EXPR['weakgrin'] = (10, 0.4, 'soft', 'smile')
rig.EXPR['sideeye'] = (-8, 0.3, 'side', 'flat')
rig.EXPR['sadlook'] = (16, 0.5, 'dot', 'frown')
rig.EXPR['warm'] = (6, 0.5, 'soft', 'smile')
rig.EXPR['blank'] = (2, 0.2, 'dot', 'flat')
rig.EXPR['strain'] = (-16, -0.6, 'squint', 'teeth')

L9 = (35.6, 39.0)


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    if L9[0] <= T <= L9[1]:
        return m                      # line 9 (the joke) may use the wide shape
    return {4: 3}.get(m, m)           # ovals only on tense / tender lines


# ------------------------------------------------------------------ posed figure (side view, any rotation)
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


def leg_draw(c, spec, pts, u, d, back, up):
    sw = clamp(u * 1.05, 2.2, 5.0)
    skin = shade(spec['skin'], -0.12) if back else spec['skin']
    pth = poly(pts, False)
    if spec.get('shorts'):
        c.drawPath(pth, strokep(INK, 4.2 * u + sw * 1.6))
        c.drawPath(pth, strokep(skin, 4.2 * u))
        (ax, ay), (bx, by) = pts[0], pts[1]
        q = poly([(ax + up[0] * 3 * u, ay + up[1] * 3 * u), (lerp(ax, bx, 0.55), lerp(ay, by, 0.55))], False)
        c.drawPath(q, strokep(INK, 7.6 * u + sw * 1.4, cap='butt'))
        c.drawPath(q, strokep(shade(spec['shorts'], -0.1) if back else spec['shorts'], 7.6 * u, cap='butt'))
    else:       # long trousers
        c.drawPath(pth, strokep(INK, 4.8 * u + sw * 1.6))
        c.drawPath(pth, strokep(shade(spec['pants'], -0.1) if back else spec['pants'], 4.8 * u))
    (kx, ky), (fx, fy) = pts[1], pts[2]
    L = math.hypot(fx - kx, fy - ky) + 1e-6
    sx, sy = rotv((fx - kx) / L, (fy - ky) / L, -90 * d)
    c.save()
    c.translate(fx + sx * 1.6 * u, fy + sy * 1.6 * u - 0.6 * u)
    c.rotate(math.degrees(math.atan2(sy, sx)))
    draw(c, oval(0, 0, 4.2 * u, 2.3 * u), spec['shoes'], INK, sw * 0.8)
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


def fig_arms(c, spec, P, sides=(-1, 1), reach=1.0):
    """joined stick arms (shoulder -> elbow -> mitten); reach > 1 lengthens the bones a little for hugs / carries"""
    u = P['h'] / 90.0
    W = W_of(P)
    rot = P.get('rot', 0.0)
    arm_w = clamp(u * 1.25, 2.0, 6.5)
    sw = clamp(u * 1.05, 2.2, 5.0)
    out = {}
    for s in sides:
        key = 'hl' if s < 0 else 'hr'
        if P.get(key + 'w') is not None:
            tx, ty = P[key + 'w']
        else:
            lx, ly = P.get(key, (s * 15, -31))
            tx, ty = W(lx, ly)
        sx, sy = W(s * 11.5, -52)
        pref = P.get('el' if s < 0 else 'er', (s, 0.6))
        pw = rotv(pref[0], pref[1], rot)
        L = 13.2 * u * (P.get('reach_l' if s < 0 else 'reach_r', reach))
        (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, L, L, pw)
        c.drawPath(poly([(sx, sy), (ex, ey), (hx, hy)], False), strokep(INK, arm_w))
        if not P.get('nohand_' + key):
            c.drawCircle(hx, hy, 3.0 * u, fillp(spec['skin']))
            c.drawCircle(hx, hy, 3.0 * u, strokep(INK, sw * 0.8))
        out[s] = (hx, hy)
    return out


def hand_dot(c, spec, x, y, u):
    c.drawCircle(x, y, 3.0 * u, fillp(spec['skin']))
    c.drawCircle(x, y, 3.0 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))


def fig_shadow(c, P, legs):
    if P.get('gy') is None:
        return
    u = P['h'] / 90.0
    W = W_of(P)
    xs = [P['x'], W(0, -72)[0]] + [pts[2][0] for _, pts in legs]
    x0, x1 = min(xs) - 10 * u, max(xs) + 10 * u
    sk = P.get('shadow_skew', -14 * u)          # hard midday sun from the upper right: shadow pools a little left
    c.drawOval(skia.Rect.MakeLTRB(x0 + sk, P['gy'] - 3.4 * u, x1 + sk * 0.4, P['gy'] + 3.4 * u), fillp('#3a2a18', 0.32))


def draw_fig(c, spec, P, T, arms=True, body=True, mouth=None):
    u = P['h'] / 90.0
    legs = fig_legs(P)
    rot = P.get('rot', 0.0)
    up = rotv(0, -1, rot)
    d = 1 if P.get('facing', 0.0) >= 0 else -1
    if body:
        fig_shadow(c, P, legs)

    def dl():
        for s, pts in legs:
            leg_draw(c, spec, pts, u, d, s < 0, up)
    if body and not P.get('legs_front'):
        dl()
    if body:
        st = dict(legs='none', shadow=False, lhand=None, rhand=None, bob=False, facing=P.get('facing', 0.0),
                  expr=P.get('expr', 'neutral'), tilt=P.get('tilt', 0.0), nod=P.get('nod', 0.0), look=P.get('look', 0.0),
                  mouth=mouth_of(spec, T) if mouth is None else mouth, sweat=P.get('sweat', False),
                  noblink=P.get('noblink', False))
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


def lerp_pose(A, Bp, k):
    P = {}
    for key in set(A) | set(Bp):
        a = A.get(key, Bp.get(key))
        b = Bp.get(key, a)
        if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or a is None or b is None:
            P[key] = a if k < 0.5 else b
        elif isinstance(a, tuple) and isinstance(b, tuple):
            P[key] = tuple(lerp(p, q, k) for p, q in zip(a, b))
        else:
            P[key] = lerp(a, b, k)
    return P


def kf(keys, t, ease=ease_io):
    if t <= keys[0][0]:
        return dict(keys[0][1])
    for (ta, A), (tb, Bp) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            return lerp_pose(A, Bp, ease(clamp((t - ta) / max(tb - ta, 1e-6))))
    return dict(keys[-1][1])


def with_hands_world(P, hl=None, hr=None):
    P = dict(P)
    if hl is not None:
        P['hl'] = to_local(P, *hl)
    if hr is not None:
        P['hr'] = to_local(P, *hr)
    return P


def blend_hand(P, key, world, k):
    """move a hand target toward a world point by k (0..1), in the pose's local frame"""
    if k <= 0:
        return
    dflt = P.get(key, (15 if key == 'hr' else -15, -31))
    tl = to_local(P, *world)
    P[key] = (lerp(dflt[0], tl[0], k), lerp(dflt[1], tl[1], k))


def run_pose(x, g, h, ph, amp=1.0, d=1, lean=7.0, **kw):
    u = h / 90.0
    L1 = L2 = 12.6 * u
    legs = []
    for s, off in ((-1, math.pi), (1, 0.0)):
        q = ph + off
        a = amp * 0.62 * math.sin(q)
        bend = 0.12 + amp * (1.5 * max(0.0, math.cos(q)) * (1.0 if a < 0 else 0.45) + 0.25)
        kx, ky = L1 * math.sin(a), L1 * math.cos(a)
        fx, fy = kx + L2 * math.sin(a - bend), ky + L2 * math.cos(a - bend)
        legs.append((s, fx, fy))
    drop = max(l[2] for l in legs)
    hy = g - drop
    P = dict(h=h, x=x, y=hy, rot=lean * d * min(1.0, amp + 0.2), hipw=2.5, k1=(d, 0.0), k2=(d, 0.0), facing=0.6 * d, gy=g,
             el=(0.0, 1.0), er=(0.0, 1.0), expr='run')
    for s, fx, fy in legs:
        P['f1' if s < 0 else 'f2'] = (x + s * 2.5 * u + d * fx, hy + fy)
    a_ = math.sin(ph)
    sw_ = 0.4 + 0.6 * amp
    P['hl'] = (d * (-1 - 15 * a_ * sw_), -41 + 6 * abs(math.cos(ph)) * sw_)
    P['hr'] = (d * (-1 + 15 * a_ * sw_), -41 + 6 * abs(math.cos(ph)) * sw_)
    P.update(kw)
    return P


def p_stand(x, g, h, d=1, rot=0.0, **kw):
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 24.2 * u, rot=rot * d, hipw=3.0, f1=(x - 3.5 * u, g), f2=(x + 3.5 * u, g), k1=(d, 0.0),
             k2=(d, 0.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def p_kneel(x, g, h, d=1, lean=10.0, **kw):
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 13.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 12.5 * u, g), k2=(0.0, -1.0),
             f1=(x - d * 12.5 * u, g - 0.6 * u), k1=(0.0, 1.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def p_sit(x, g, h, d=1, lean=-6.0, **kw):
    """sitting on the ground: front knee up, other leg out (legs drawn in front of the body)"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 4.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 15 * u, g), k2=(0.0, -1.0),
             f1=(x + d * 23 * u, g - 0.4 * u), k1=(0.0, -1.0), facing=0.5 * d, gy=g, legs_front=True, hl=(-15, -31),
             hr=(15, -31))
    P.update(kw)
    return P


def p_chair(x, g, seat, h, d=1, lean=0.0, **kw):
    """sitting on a chair/seat whose top is `seat` px above the floor g; knees forward (d), feet on the floor"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - seat, rot=lean * d, hipw=2.0, f1=(x + d * 15 * u, g), f2=(x + d * 18 * u, g),
             k1=(d * 0.3, -1.0), k2=(d * 0.3, -1.0), facing=0.5 * d, gy=g, legs_front=True, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


# ------------------------------------------------------------------ small helpers
def blurred(c, fn, rx, ry=0.1):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(rx, ry))
    c.saveLayer(None, p)
    fn()
    c.restore()


def soft_blur(c, fn, r):
    """background blur with clamped edges (no dark fringe at the frame edges)"""
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(r, r, skia.TileMode.kClamp, None, skia.IRect.MakeWH(VW, VH)))
    c.saveLayer(None, p)
    fn()
    c.restore()


def tint(c, col, a):
    if a > 0:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(col, a))


def shimmer(c, fn, T, amp=12.0, speed=90.0):
    """heat haze: draw fn() through an animated Perlin displacement (background only)"""
    fn()                    # base pass: the displaced layer's edges sample transparency, this fills them
    if amp <= 0.2:
        return
    rec = skia.PictureRecorder()
    cc = rec.beginRecording(skia.Rect.MakeWH(VW, VH))
    sh = skia.PerlinNoiseShader.MakeFractalNoise(0.0035, 0.03, 2, 7.0)
    p = skia.Paint()
    p.setShader(sh.makeWithLocalMatrix(skia.Matrix.Translate(0, -T * speed)))
    cc.drawPaint(p)
    pic = rec.finishRecordingAsPicture()
    f = skia.ImageFilters.DisplacementMap(skia.ColorChannel.kR, skia.ColorChannel.kG, amp, skia.ImageFilters.Picture(pic),
                                          skia.ImageFilters.Offset(0, 0))
    lp = skia.Paint()
    lp.setImageFilter(f)
    c.saveLayer(None, lp)
    fn()
    c.restore()


def vis(cam, d, pad=200):
    z = 1 + (cam.z - 1) * d
    base = VW / 2 + (cam.cx - VW / 2) * d
    return base - VW / 2 / z - pad, base + VW / 2 / z + pad


def sun_flare(c, x, y, a=1.0, T=0.0):
    """white-hot sun with soft rings (screen space)"""
    if a <= 0:
        return
    glow(c, x, y, 900, '#fffbe6', 0.55 * a)
    glow(c, x, y, 380, '#ffffff', 0.75 * a)
    c.drawCircle(x, y, 92, fillp('#ffffff', a))
    for k in range(12):
        ang = k * 30 + T * 6
        r0, r1 = 120, 230 + 40 * math.sin(T * 2 + k)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        c.drawLine(x + ca * r0, y + sa * r0, x + ca * r1, y + sa * r1, strokep('#fffbe6', 10, 0.35 * a))
    dx, dy = 540 - x, 1100 - y
    for k, (f, r, col, al) in enumerate(((0.45, 40, '#ffe6a0', 0.18), (0.75, 70, '#bfe8ff', 0.12), (1.1, 26, '#ffd0a0', 0.2))):
        c.drawCircle(x + dx * f, y + dy * f, r, fillp(col, al * a))


# ------------------------------------------------------------------ the seafront run course (side view)
HZ = 820            # horizon (world y, depth 0.35 layer)
ROAD_TOP = 1140
SKINS = ['#e8c09a', '#c99470', '#8a5a3c', '#f0cfae', '#b57c56', '#6b4430']
SPEC_COLS = ['#e05a4a', '#f2c230', '#3f8ad0', '#f4f1ea', '#2e9a6a', '#e07a3a', '#8a5ab0', '#ff8fb0', '#40b8c0', '#c8463c']


def palm(c, x, y, h, T, seed=0, col='#3f8f4a'):
    lean = (hash01(seed, 3) - 0.5) * 0.5
    tx, ty = x + h * lean * 0.6, y - h
    trunk = skia.Path()
    trunk.moveTo(x, y)
    trunk.quadTo(x + h * lean * 0.1, y - h * 0.5, tx, ty)
    c.drawPath(trunk, strokep(INK, 0.075 * h + 6))
    c.drawPath(trunk, strokep('#a77b4f', 0.075 * h))
    for k in range(6):
        yy = y - h * (0.15 + k * 0.13)
        xx = x + h * lean * 0.6 * (0.15 + k * 0.13) ** 1.6
        c.drawLine(xx - 0.03 * h, yy, xx + 0.03 * h, yy - 0.01 * h, strokep('#7a5634', 3))
    sway = math.sin(T * 1.3 + seed) * 0.05
    for k in range(7):
        ang = math.radians(-170 + k * 28 + 6 * math.sin(T * 1.1 + k + seed)) + sway
        L = h * (0.42 + 0.08 * hash01(seed, k))
        ex, ey = tx + math.cos(ang) * L, ty + math.sin(ang) * L * 0.55 + L * 0.28
        mx, my = tx + math.cos(ang) * L * 0.5, ty + math.sin(ang) * L * 0.5 - L * 0.12
        leaf = skia.Path()
        leaf.moveTo(tx, ty)
        leaf.quadTo(mx, my - L * 0.08, ex, ey)
        leaf.quadTo(mx, my + L * 0.10, tx, ty)
        draw(c, leaf, shade(col, -0.1 + 0.2 * hash01(seed, k + 9)), INK, 3)
    c.drawCircle(tx, ty + 6, 0.035 * h, fillp('#6b4a2e'))


def fan(c, x, y, s, T, seed, cheer=0.0):
    """spectator, waist up behind the barrier (no faces, no signs, no flags)"""
    col = SPEC_COLS[seed % len(SPEC_COLS)]
    sk = SKINS[(seed * 7) % len(SKINS)]
    bob = math.sin(T * 2.5 + seed) * 0.6 * s - cheer * (4 + 3 * math.sin(T * 9 + seed)) * s
    c.drawPath(rrect(x - 11 * s, y - 34 * s + bob, 22 * s, 36 * s, 8 * s), fillp(col))
    hy = y - 44 * s + bob
    c.drawCircle(x, hy, 9.5 * s, fillp(sk))
    hcol = ['#2a1f19', '#6a4a32', '#c9963a', '#1f1712', '#8a8a8a'][seed % 5]
    if seed % 3 == 0:            # sun hat / cap
        hc2 = ['#f4f1ea', '#e0b040', '#3f8ad0', '#e05a4a'][seed % 4]
        c.drawArc(skia.Rect.MakeLTRB(x - 10 * s, hy - 11 * s, x + 10 * s, hy + 3 * s), 180, 180, True, fillp(hc2))
        c.drawLine(x - 14 * s, hy - 3 * s, x + 14 * s, hy - 3 * s, strokep(hc2, 2.5 * s))
    else:
        c.drawArc(skia.Rect.MakeLTRB(x - 10 * s, hy - 10.5 * s, x + 10 * s, hy + 2.5 * s), 180, 180, True, fillp(hcol))
    for k in (-1, 1):
        sx, sy = x + k * 10 * s, y - 28 * s + bob
        up = cheer > 0.3 and (seed + (k > 0)) % 2 == 0
        if up:
            hx, hy2 = x + k * 15 * s, y - 66 * s + bob + 4 * s * math.sin(T * 8 + seed)
        else:
            hx, hy2 = x + k * 12 * s, y - 6 * s + bob
        c.drawLine(sx, sy, hx, hy2, strokep(col, 5 * s))
        c.drawCircle(hx, hy2, 3 * s, fillp(sk))


def course_bg(c, cam, T, cheer=0.0, sun=(860, 150), sun_a=1.0, carpet_x=None, finish_x=None, arch_x=None):
    """sky, sun, turquoise sea, palms, spectators behind plain barriers, pale road. All plain: no text anywhere."""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 1100, ['#a9dcf2', '#c9ecf6', '#e9f7f8'])))
    c.drawCircle(sun[0], sun[1], 900, fillp(None, 1, shader=rad(sun[0], sun[1], 900, [hexc('#ffffff', 0.95), hexc('#fffbea', 0.6),
                                                                                      hexc('#fffbea', 0)], [0, 0.4, 1])))
    # sea (depth 0.35)
    with vlayer(c, cam, 0.35):
        x0, x1 = vis(cam, 0.35, 400)
        c.drawRect(skia.Rect.MakeLTRB(x0, HZ - 8, x1, HZ + 6), fillp('#d9f1f3', 0.8))
        c.drawRect(skia.Rect.MakeLTRB(x0, HZ, x1, 1300), fillp(None, 1, shader=lin(0, HZ, 0, 1060, ['#38b7c9', '#47d0cf', '#8ae6da'])))
        for k in range(60):
            gx = x0 + ((k * 197.3 + T * 14 * (1 + hash01(k, 2))) % (x1 - x0))
            gy = HZ + 12 + 200 * hash01(k, 3) ** 1.6
            w = 8 + 26 * hash01(k, 4) * (gy - HZ) / 200
            a = 0.35 + 0.35 * math.sin(T * 3 + k)
            c.drawLine(gx - w, gy, gx + w, gy, strokep('#ffffff', 2.4, max(0.0, a)))
    # promenade wall + palms (depth 0.6)
    with vlayer(c, cam, 0.6):
        x0, x1 = vis(cam, 0.6, 400)
        c.drawRect(skia.Rect.MakeLTRB(x0, 1020, x1, 1300), fillp('#efe2c8'))
        c.drawRect(skia.Rect.MakeLTRB(x0, 1016, x1, 1030), fillp('#fbf3e2'))
        c.drawRect(skia.Rect.MakeLTRB(x0, 1030, x1, 1036), fillp('#c9b89a'))
        k0, k1 = int(math.floor(x0 / 430)) - 1, int(math.ceil(x1 / 430)) + 1
        for k in range(k0, k1):
            palm(c, k * 430 + 120 * hash01(k, 5), 1040, 380 + 90 * hash01(k, 6), T, seed=k % 97 + 100)
    # spectators behind plain crowd barriers (depth 0.85)
    with vlayer(c, cam, 0.85):
        x0, x1 = vis(cam, 0.85, 200)
        c.drawRect(skia.Rect.MakeLTRB(x0, 1090, x1, 1300), fillp('#d8ccb4'))
        k0, k1 = int(math.floor(x0 / 30)), int(math.ceil(x1 / 30))
        for k in range(k0, k1):
            if hash01(k, 11) < 0.18:
                continue
            fan(c, k * 30 + 8 * (hash01(k, 12) - 0.5), 1122 - 10 * hash01(k, 13), 0.95, T, int(hash01(k, 14) * 997), cheer)
        # barrier: plain steel crowd fence
        c.drawRect(skia.Rect.MakeLTRB(x0, 1098, x1, 1150), fillp('#f2f4f5', 0.55))
        for y in (1096, 1148):
            c.drawRect(skia.Rect.MakeLTRB(x0, y - 3, x1, y + 3), fillp('#9aa3ab'))
        k0, k1 = int(math.floor(x0 / 18)), int(math.ceil(x1 / 18))
        for k in range(k0, k1):
            c.drawLine(k * 18, 1096, k * 18, 1148, strokep('#b7bec4', 2))
        k0, k1 = int(math.floor(x0 / 190)), int(math.ceil(x1 / 190))
        for k in range(k0, k1):
            c.drawRect(skia.Rect.MakeLTRB(k * 190 - 3, 1090, k * 190 + 3, 1158), fillp('#7f8890'))
        if arch_x is not None:      # finish gantry, far post + plain overhead beam (no text)
            ax = arch_x * 0.85 + (1 - 0.85) * 0  # same x frame (drawn at depth 0.85 for parallax)
            draw(c, rrect(ax - 26, 520, 52, 640, 10), '#2f6fc0', INK, 3)
            draw(c, poly([(ax - 26, 520), (ax + 26, 520), (ax + 520, -400), (ax + 440, -420)]), '#2f6fc0', INK, 3)
            c.drawRect(skia.Rect.MakeLTRB(ax - 12, 540, ax - 4, 1150), fillp('#ffffff', 0.25))
    # road (depth 1)
    with vlayer(c, cam, 1.0):
        x0, x1 = vis(cam, 1.0, 300)
        c.drawRect(skia.Rect.MakeLTRB(x0, ROAD_TOP, x1, 2600), fillp(None, 1, shader=lin(0, ROAD_TOP, 0, 1700,
                                                                                         ['#e6e0d2', '#cfc8b8', '#c3bba9'])))
        c.drawRect(skia.Rect.MakeLTRB(x0, ROAD_TOP, x1, ROAD_TOP + 10), fillp('#a59d8c'))
        c.drawRect(skia.Rect.MakeLTRB(x0, ROAD_TOP + 10, x1, ROAD_TOP + 50), fillp('#ffffff', 0.35))   # mirage sheen
        for k in range(int(x0 // 160), int(x1 // 160) + 1):
            c.drawRect(skia.Rect.MakeLTRB(k * 160, 1236, k * 160 + 80, 1242), fillp('#f8f6f0', 0.8))
        for k in range(int(x0 // 53), int(x1 // 53) + 1):
            yy = lerp(ROAD_TOP + 30, 1640, hash01(k, 21))
            w = 4 + 9 * hash01(k, 22)
            c.drawOval(skia.Rect.MakeLTRB(k * 53 - w, yy - w * 0.2, k * 53 + w, yy + w * 0.2), fillp('#a9a191', 0.35))
        if carpet_x is not None:    # plain blue finish carpet
            c.drawRect(skia.Rect.MakeLTRB(carpet_x, 1200, x1 + 400, 1560), fillp('#2f63b5', 0.92))
            c.drawRect(skia.Rect.MakeLTRB(carpet_x, 1200, x1 + 400, 1208), fillp('#244f93'))
        if finish_x is not None:
            fx = finish_x
            c.drawPath(poly([(fx - 22, 1560), (fx + 22, 1560), (fx + 70, 1200), (fx + 46, 1200)]), fillp('#ffffff', 0.96))
        c.drawRect(skia.Rect.MakeLTRB(x0, 1560, x1, 1580), fillp('#9a9282'))
        c.drawRect(skia.Rect.MakeLTRB(x0, 1580, x1, 2600), fillp('#e8dfcc'))


def post_course(c, T, sx=880, sy=170, sun_a=1.0, heat=1.0, vig=0.14):
    """light vignette (keep the white-hot sky bright), then the sun on top, then the warm heat grade"""
    K.vvignette(c, vig)
    sun_flare(c, sx, sy, sun_a, T)
    heat_grade(c, heat)


def heat_grade(c, a=1.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, [hexc('#fff3d0', 0.16 * a), hexc('#fff0c0', 0.0),
                                                                                 hexc('#ffd890', 0.08 * a)])))


# ------------------------------------------------------------------ the open / loop moment: Jonny wobbling, Alistair reaching
H0 = 600
U0 = H0 / 90.0
GJ0, GA0 = 1352, 1318
XJ0, VJ = 700.0, 110.0
G0, DV, G1 = 360.0, 300.0, 215.0


def xj_open(hk):
    return XJ0 + VJ * hk


def gap_open(hk):
    if hk <= 0:
        return G0 + DV * (-hk)
    return G0 - (G0 - G1) * ease_io(clamp(hk / 1.7))


def ph_ali(hk):
    if hk <= 0:
        return 10.0 * hk
    t = min(hk, 1.7)
    v = 10.0 * t - 4.5 * t * t / (2 * 1.7)
    return v + 5.5 * max(0.0, hk - 1.7)


def wobble_pose(x, g, h, t, sev=1.0, lean_bias=0.0):
    """Jonny overheating: short shuffling steps, body swaying, knees giving, one arm flailing"""
    u = h / 90.0
    P = run_pose(x, g, h, 5.0 * t, 0.35, 1, lean=3, expr='spent', sweat=True)
    sway = math.sin(t * 2.3 + 1.2)
    P['rot'] = 2 - 17 * sway * sev + lean_bias
    P['y'] += (4.5 + 2.5 * math.sin(t * 4.6)) * u * sev
    P['hl'] = (lerp(10, 29 + 4 * math.sin(t * 3.1), sev), lerp(-36, -62 + 5 * math.sin(t * 2.7), sev))
    P['hr'] = (lerp(16, 27 + 3 * math.sin(t * 2.2), sev), lerp(-36, -48 + 6 * math.sin(t * 3.3), sev))
    P['el'] = (0.6, 0.6)
    P['er'] = (0.2, 1.0)
    P['tilt'] = 9 * math.sin(t * 1.7 + 0.5) * sev
    P['nod'] = 0.3
    return P


def open_poses(hk):
    """(Ali pose, Jonny pose) for hook-local time hk (0 = the first frame; negative = the loop run-up)"""
    xj = xj_open(hk)
    hold = ease_io(ramp(hk, 0.6, 1.8))
    J = wobble_pose(xj, GJ0, H0, hk, sev=lerp(1.0, 0.45, hold), lean_bias=lerp(0, -3, hold))
    if hk < -2.6:
        J['expr'] = 'daze'
    xa = xj - gap_open(hk)
    amp = 1.0 if hk <= 0 else lerp(1.0, 0.45, ease_io(clamp(hk / 1.7)))
    A = run_pose(xa, GA0, H0 * HA, ph_ali(hk), amp, 1, lean=lerp(9, 4, hold) + 6 * ease_io(ramp(hk, -1.3, -0.3)) * (1 - hold),
                 expr='alarm' if hk < 0.9 else 'urgent')
    WJ = W_of(J)
    reach = ease_io(ramp(hk, -1.3, -0.3))
    # reaching: straight-ish arm toward Jonny's shoulder blade, the hand stopping at his back (never inside him)
    ua = A['h'] / 90.0
    sx, sy = W_of(A)(11.5, -52)
    bx, by = WJ(-14, -50)
    dx, dy = bx - sx, by - sy
    dd = math.hypot(dx, dy) + 1e-6
    L = min(dd, 25.5 * ua)
    tgt = (sx + dx / dd * L, sy + dy / dd * L)
    blend_hand(A, 'hr', tgt, reach)
    if hold > 0:
        hr0 = A['hr']
        tl = to_local(A, *WJ(-10, -51))
        A['hr'] = (lerp(hr0[0], tl[0], hold), lerp(hr0[1], tl[1], hold))
        blend_hand(A, 'hl', WJ(-12, -38), ease_io(ramp(hk, 0.9, 1.8)))
    A['er'] = (0.0, 1.0)
    A['el'] = (0.0, 1.0)
    return A, J


def cam_course(hk):
    """camera for the open + loop run-up; continuous in hk, the first frame is cam_course(0)"""
    xj = xj_open(hk)
    if hk <= 0:
        lead = 180 + 170 * ease_io(clamp((-hk - 0.4) / 1.6)) * (1 - ease_io(clamp((-hk - 3.0) / 1.2)))
        z = lerp(1.12, 0.98, ease_io(clamp(-hk / 3.0)))
        return VCam(xj - lead + 3 * math.sin(hk * 1.3), 1010 + 2 * math.sin(hk * 1.1), z)
    e = ease_in(clamp(hk / 2.6)) * 0.6 + ease_io(clamp(hk / 2.6)) * 0.4
    return VCam(xj - lerp(180, 90, e) + 3 * math.sin(hk * 1.3), lerp(1010, 960, e) + 2 * math.sin(hk * 1.1), lerp(1.12, 1.5, e))


def open_scene(c, cam, hk, T, shimmer_amp=11.0):
    shimmer(c, lambda: course_bg(c, cam, T), T, shimmer_amp)
    A, J = open_poses(hk)
    with vlayer(c, cam, 1.0):
        draw_fig(c, ALI, A, T, arms=False)
        draw_fig(c, JONNY, J, T)
        fig_arms(c, ALI, A)
        hx, hy = W_of(J)(0, -72)
        sweat_drops(c, hx, hy - 6 * U0, U0, T, 5, 0.9, 9, dirx=1)
    post_course(c, T, 880, 170, 1.0)


def sh_open(c, lt, dur, T):
    """line 1: t = 0 is the moment: Jonny mid-wobble, Alistair sprinting in with his arm reaching; fast push-in"""
    cam = cam_course(lt)
    hb = math.exp(-((lt - 0.05) / 0.08) ** 2) + 0.6 * math.exp(-((lt - 1.1) / 0.08) ** 2)
    cam = VCam(cam.cx, cam.cy, cam.z * (1 + 0.012 * hb))
    open_scene(c, cam, lt, T)


# ------------------------------------------------------------------ line 2a: aerial over the seafront course (rewind)
def tiny_runner(c, x, y, s, ph, col, skin):
    for k, off in ((-1, 0), (1, math.pi)):
        a = 0.6 * math.sin(ph + off)
        c.drawLine(x, y - 12 * s, x + 9 * s * math.sin(a), y, strokep('#2a2a30', 2.8 * s))
    c.drawPath(rrect(x - 4 * s, y - 26 * s, 8 * s, 15 * s, 3 * s), fillp(col))
    c.drawCircle(x + 1 * s, y - 31 * s, 4.5 * s, fillp(skin))


AER_ANG = -28


def sh_aerial(c, lt, dur, T):
    """line 2a (Mexico. Brutal heat.): high drone glide over the seafront road; Jonny alone in front, the field far behind"""
    e = ease_io(clamp(lt / dur))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#45c3cc'))
    c.save()
    c.translate(540, 980)
    z = lerp(0.9, 1.18, e)
    c.scale(z, z)
    c.rotate(AER_ANG)
    track = lerp(-260, 260, e)
    c.translate(-track, 0)
    # sea (top), surf, sand, palms strip, road, crowd verge, town blocks (bottom); bands along x
    X0, X1 = -3000, 3000
    c.drawRect(skia.Rect.MakeLTRB(X0, -3000, X1, -260), fillp(None, 1, shader=lin(0, -1400, 0, -260, ['#1f8fb4', '#35b8c8', '#6fdcd6'])))
    for k in range(140):
        gx = X0 + hash01(k, 31) * (X1 - X0)
        gy = -1500 + hash01(k, 32) * 1230
        w = 14 + 30 * hash01(k, 33)
        c.drawLine(gx - w, gy, gx + w, gy, strokep('#ffffff', 3, 0.3 + 0.3 * math.sin(T * 3 + k)))
    for j in range(3):
        yy = -270 + j * 9 + 4 * math.sin(T * 2 + j)
        c.drawRect(skia.Rect.MakeLTRB(X0, yy, X1, yy + 5), fillp('#ffffff', 0.55 - j * 0.15))
    c.drawRect(skia.Rect.MakeLTRB(X0, -255, X1, -150), fillp('#f3e6c4'))
    c.drawRect(skia.Rect.MakeLTRB(X0, -150, X1, -110), fillp('#efe2c8'))
    for k in range(-40, 40):            # palm crowns from above
        px, py = k * 120 + 40 * hash01(k, 41), -130 + 8 * hash01(k, 42)
        for j in range(6):
            a = j * 60 + 20 * hash01(k, 43)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            c.drawLine(px, py, px + ca * 30, py + sa * 30, strokep('#3f8f4a', 9))
        c.drawCircle(px, py, 6, fillp('#6b4a2e'))
    c.drawRect(skia.Rect.MakeLTRB(X0, -100, X1, -80), fillp('#d8ccb4'))
    for k in range(-200, 200):          # crowd dots along the barrier
        if hash01(k, 51) < 0.2:
            continue
        c.drawCircle(k * 15 + 5 * hash01(k, 52), -90 + 6 * hash01(k, 53), 6, fillp(SPEC_COLS[int(hash01(k, 54) * 10)]))
    c.drawRect(skia.Rect.MakeLTRB(X0, -80, X1, 120), fillp('#d9d2c2'))
    c.drawRect(skia.Rect.MakeLTRB(X0, -82, X1, -76), fillp('#9aa3ab'))
    c.drawRect(skia.Rect.MakeLTRB(X0, 116, X1, 122), fillp('#9aa3ab'))
    for k in range(-30, 30):
        c.drawRect(skia.Rect.MakeLTRB(k * 140, 17, k * 140 + 70, 23), fillp('#ffffff', 0.85))
    c.drawRect(skia.Rect.MakeLTRB(X0, 122, X1, 3000), fillp('#d8cdb6'))
    c.drawRect(skia.Rect.MakeLTRB(X0, 122, X1, 220), fillp('#e8dfcc'))
    for k in range(-30, 30):            # town blocks (roofs), plain
        bx = k * 230 + 40 * hash01(k, 61)
        draw(c, rrect(bx, 240 + 30 * hash01(k, 62), 170 + 40 * hash01(k, 63), 160 + 80 * hash01(k, 64), 6),
             ['#f2ede2', '#e8c8a0', '#d9e4ea', '#f0d8c8'][k % 4], INK, 2)
    # runners: Jonny alone in front, the field strung out far behind
    s = 2.0
    jx = 330 + 60 * lt
    c.save()
    c.rotate(-AER_ANG)          # upright figures
    for i, (dx, col, sk) in enumerate([(0, JONNY['top_col'], JONNY['skin']), (-460, ALI['top_col'], ALI['skin']),
                                       (-510, RIVAL['top_col'], RIVAL['skin']), (-590, '#e05a4a', '#c99470'),
                                       (-640, '#2a2a30', '#e8c09a'), (-720, '#e0b040', '#8a5a3c')]):
        wx, wy = rotv(jx + dx, 40 + (i % 3) * 30 - 20, AER_ANG)
        tiny_runner(c, wx, wy, s, T * 11 + i, col, sk)
    c.restore()
    c.restore()
    # glare + heat
    post_course(c, T, 900, 160, 0.9, heat=1.2)
    rw = 1 - ramp(lt, 0.0, 0.35)
    if rw > 0:
        for k in range(16):
            y = (k * 131 + lt * 5200) % VH
            c.drawRect(skia.Rect.MakeLTRB(0, y, VW, y + 5 + 12 * hash01(k, 2)), fillp('#ffffff', 0.28 * rw))


# ------------------------------------------------------------------ line 2b: close on Jonny, running strong in the glare
H2 = 1150
U2 = H2 / 90.0
G2 = 2280


def side_arms(P, ph, amp=1.0):
    """close-up running arms that pump at the sides instead of crossing the chest"""
    P['hl'] = (-15 + 7 * amp * math.sin(ph), -37 + 5 * amp * math.cos(ph))
    P['hr'] = (15 - 7 * amp * math.sin(ph), -37 - 5 * amp * math.cos(ph))
    P['el'] = (-1.0, 0.5)
    P['er'] = (1.0, 0.5)
    return P


def sweat_drops(c, x, y, u, T, n=6, a=1.0, seed=0, dirx=-1):
    for k in range(n):
        ph = (T * 1.6 + hash01(k, seed)) % 1.0
        dx = dirx * (ph * 40 * u + 4 * u * hash01(k, seed + 1))
        dy = -6 * u * math.sin(ph * math.pi) + ph * 14 * u
        sx = x + dirx * (15 * u + hash01(k, seed + 2) * 8 * u) + dx
        sy = y - 6 * u + dy + (hash01(k, seed + 3) - 0.5) * 14 * u
        r = (0.9 + 0.8 * hash01(k, seed + 4)) * u
        draw(c, smooth_path([(sx, sy - 1.6 * r), (sx + r, sy + 0.4 * r), (sx, sy + r), (sx - r, sy + 0.4 * r)]),
             '#bfe8ff', INK, 0.25 * u, fa=a * (1 - ph * 0.6), sa=a * 0.6)


def sh_lead(c, lt, dur, T):
    """line 2b: Jonny alone in front, strong stride; sun flare, sweat flicking off, squinting; drone glide -> push in"""
    u = U2
    xj = 500 + 300 * lt
    e = ease_io(clamp(lt / dur))
    cam = VCam(xj + lerp(120, 40, e), lerp(1420, 1330, e), lerp(1.0, 1.22, e))
    bg = VCam(xj * 0.5 + 800, 1000, 1.6)
    soft_blur(c, lambda: shimmer(c, lambda: course_bg(c, bg, T), T, 9), 7)
    with vlayer(c, cam, 1.0):
        P = side_arms(run_pose(xj, G2, H2, lt * 8.4, 0.95, 1, lean=8, expr='determined', sweat=True), lt * 8.4)
        draw_fig(c, JONNY, P, T)
        hx, hy = W_of(P)(0, -72)
        sweat_drops(c, hx, hy, u, T, 7, 1.0, 5)
    post_course(c, T, 900, 170, 1.0, heat=1.1)


# ------------------------------------------------------------------ line 3: the stagger; a rival runs past; whip to Alistair
H3 = 520
U3 = H3 / 90.0
G3J, G3R, G3A = 1362, 1190, 1330
XJ3 = 300.0
T_BUCK = 0.1           # local: stride starts to fail (9.1)
WHIP3 = (2.80, 3.10)   # local whip to Alistair (11.9 - 12.2)


def jonny3(lt):
    u = U3
    k = ease_io(ramp(lt, T_BUCK, 1.3))
    v0, v1 = 260.0, 105.0
    x = XJ3 + (v0 * lt if lt < T_BUCK else v0 * T_BUCK + integ_lin(lt - T_BUCK, v0, v1, 1.2))
    if k <= 0:
        return run_pose(x, G3J, H3, lt * 8.6, 0.95, 1, lean=8, expr='squint', sweat=True)
    R = run_pose(x, G3J + 30 * k, H3, lt * lerp(8.6, 5.0, k), lerp(0.95, 0.35, k), 1, lean=8, expr='squint', sweat=True)
    Wb = wobble_pose(x, G3J + 30 * k, H3, lt * 1.0 + 3.0, 1.0)
    P = lerp_pose(R, Wb, k)
    P['expr'] = 'spent' if k > 0.4 else 'squint'
    return P


def integ_lin(t, v0, v1, d):
    """distance under a speed that eases linearly v0 -> v1 over d s, then stays v1"""
    if t <= d:
        return v0 * t + (v1 - v0) * t * t / (2 * d)
    return v0 * d + (v1 - v0) * d / 2 + v1 * (t - d)


def rival_x(lt):
    return jonny3(2.1)['x'] + 520 * (lt - 2.1)


def ali3_x(lt):
    return XJ3 - 2100 + 380 * lt


def sh_buckle(c, lt, dur, T):
    u = U3
    J = jonny3(lt)
    xr = rival_x(lt)
    xa = ali3_x(lt)
    w = clamp((lt - WHIP3[0]) / (WHIP3[1] - WHIP3[0]))
    wk = ease_io(w)
    camJ = (J['x'] + 60, 1110, 1.12 + 0.04 * ease_io(ramp(lt, 0.0, 2.6)))
    camA = (xa + 150, 1100, 1.25 + 0.08 * ease_io(ramp(lt, WHIP3[1], dur)))
    cam = VCam(lerp(camJ[0], camA[0], wk) + 3 * math.sin(T * 0.9), lerp(camJ[1], camA[1], wk), lerp(camJ[2], camA[2], wk))

    def scene():
        shimmer(c, lambda: course_bg(c, cam, T), T, 10)
        with vlayer(c, cam, 1.0):
            R = side_arms(run_pose(xr, G3R, H3 * 0.82, lt * 9.0 + 1.0, 1.0, 1, lean=8, expr='determined'), lt * 9.0 + 1.0)
            items = [(G3R, 'r', R), (G3A, 'a', None), (G3J, 'j', J)]
            for g, kind, P in sorted(items, key=lambda q: q[0]):
                if kind == 'r':
                    draw_fig(c, RIVAL, P, T)
                elif kind == 'j':
                    draw_fig(c, JONNY, J, T)
                else:
                    A = run_pose(xa, G3A, H3 * HA, lt * 10.0, 1.0, 1, lean=9,
                                 expr='alarm' if lt > WHIP3[1] + 0.15 else 'run')
                    draw_fig(c, ALI, A, T)
        post_course(c, T, 880, 170, 1.0, vig=0.14 + 0.12 * ease_io(ramp(lt, 0.2, 1.3)) * (1 - wk))
    if 0 < w < 1:
        blurred(c, scene, 60 * math.sin(math.pi * w) + 0.1, 0.1)
    else:
        scene()


# ------------------------------------------------------------------ line 4: close on Alistair running, eyes locked ahead
H4 = 1250
U4 = H4 / 90.0
G4 = 2340


def sh_ali(c, lt, dur, T):
    u = U4
    xa = 300 + 330 * lt
    cam = VCam(xa + lerp(150, 110, lt / dur) + 3 * math.sin(T * 0.9), lerp(1430, 1380, lt / dur), lerp(1.0, 1.08, ease_io(lt / dur)))
    bg = VCam(xa * 0.4 + 900, 1010, 1.45)

    def back():
        shimmer(c, lambda: course_bg(c, bg, T), T, 9)
        with vlayer(c, bg, 1.0):
            J = wobble_pose(bg.cx + 260 + 40 * lt, 1330, 470, lt + 5.0, 1.0)
            draw_fig(c, JONNY, J, T, mouth=0)
    soft_blur(c, back, 9)
    with vlayer(c, cam, 1.0):
        P = side_arms(run_pose(xa, G4, H4 * HA, lt * 8.8, 0.95, 1, lean=10, expr='determined', sweat=True), lt * 8.8)
        P['look'] = 0.4
        draw_fig(c, ALI, P, T)
    post_course(c, T, 900, 170, 0.8, heat=0.9)


# ------------------------------------------------------------------ line 5a: KINDNESS: arm round him, half-carrying (frontal)
H5 = 860
G5 = 1830


def shoulder_w(x, g, h, rot, s, ly=-52.0):
    u = h / 90.0
    vx, vy = rotv(s * 11.5 * u, ly * u, rot)
    return x + vx, g + vy


def joined_arm(c, spec, sx, sy, tx, ty, u, pref, L=13.2, hand=True):
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, L * u, L * u, pref)
    c.drawPath(poly([(sx, sy), (ex, ey), (hx, hy)], False), strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
    if hand:
        hand_dot(c, spec, hx, hy, u)
    return hx, hy


def carry_pair(c, T, xj, xa, g, h, ph, lt):
    """Jonny (left) leaning into Alistair (right); Jonny's arm over Ali's shoulders, Ali's arm round Jonny's back"""
    uj, ua = h / 90.0, h * HA / 90.0
    bob = abs(math.sin(ph)) * 6
    rj = 5 + 2.5 * math.sin(ph * 0.5)
    ra = -5.0 + 1.0 * math.sin(ph * 0.5 + 1)
    lol = 5 * math.sin(lt * 1.6) + 4
    # Jonny's arm behind Ali's neck first, then Ali, then Ali's arm behind Jonny's back, then Jonny, then the hands on top
    sj = shoulder_w(xj, g - bob * 0.8, h, rj, 1)
    fa = shoulder_w(xa, g - bob, h * HA, ra, 1, -53)
    hj = joined_arm(c, JONNY, sj[0], sj[1], fa[0] - 1 * ua, fa[1], uj, (0.0, -1.0), L=17.0, hand=False)
    draw_person(c, ALI, xa, g - bob, h * HA, dict(legs='walk', phase=ph + math.pi, rot=ra, facing=-0.55, expr='urgent',
                                                    lhand=None, rhand=(14 + 1.5 * math.sin(ph), -27), tilt=-6,
                                                    mouth=mouth_of(ALI, T), sweat=True), T)
    sa = shoulder_w(xa, g - bob, h * HA, ra, -1)
    tgt = shoulder_w(xj, g - bob * 0.8, h, rj, -1, -45)
    tgt = (tgt[0] + 2 * uj, tgt[1])
    hb = joined_arm(c, ALI, sa[0], sa[1], tgt[0], tgt[1], ua, (0.0, 1.0), L=16.0, hand=False)
    draw_person(c, JONNY, xj, g - bob * 0.8, h, dict(legs='walk', phase=ph, rot=rj, facing=0.25, expr='spent', lhand=None,
                                                       rhand=None, tilt=lol, nod=0.45, mouth=0, sweat=True), T)
    hand_dot(c, JONNY, hj[0], hj[1], uj)
    # his other arm hangs limp
    sj2 = shoulder_w(xj, g - bob * 0.8, h, rj, -1)
    joined_arm(c, JONNY, sj2[0], sj2[1], sj2[0] - 4 * uj + 2 * uj * math.sin(ph), sj2[1] + 24 * uj, uj, (-1.0, 0.0))
    hand_dot(c, ALI, hb[0], hb[1], ua)


def sh_carry(c, lt, dur, T):
    """line 5a, KINDNESS: side-on tracking shot, shuffling toward the line. Jonny sags, head lolling, his arm draped over
    Alistair's shoulders; Alistair turned toward him, leaning in, his arm round Jonny's back taking his weight."""
    H = 700
    u = H / 90.0
    ph = lt * 5.6
    xj = 300 + 150 * lt
    gj, ga = 1410, 1384
    e = ease_io(clamp(lt / dur))
    cam = VCam(xj + 150 + lerp(0, 20, e) + 3 * math.sin(T * 0.9), lerp(1085, 1065, e), lerp(1.06, 1.16, e))
    shimmer(c, lambda: course_bg(c, cam, T, cheer=0.5 * e), T, 7)
    # Jonny: dragging shuffle, sagging forward onto his brother, knees giving
    J = run_pose(xj, gj, H, ph, 0.38, 1, lean=0, expr='spent', sweat=True)
    J['rot'] = 14 + 3 * math.sin(lt * 2.2)
    J['y'] += (6 + 1.5 * math.sin(ph * 2)) * u
    J['tilt'] = 12 + 7 * math.sin(lt * 1.7)
    J['nod'] = 0.55
    J['facing'] = 0.45
    J['hl'] = (-15 + 2 * math.sin(ph), -24)        # limp hanging arm, down his back side
    J['el'] = (-0.6, 1.0)
    # Alistair: half a body ahead on the far side, leaning back into him, head turned to him
    xa = xj + 33 * u
    A = run_pose(xa, ga, H * HA, ph + 1.9, 0.5, 1, lean=0, expr='urgent', sweat=True)
    A['rot'] = -5 + 1.5 * math.sin(lt * 2.2)
    A['facing'] = -0.5
    A['tilt'] = -6
    with vlayer(c, cam, 1.0):
        WA, WJ = W_of(A), W_of(J)
        draw_fig(c, ALI, A, T, arms=False)
        # Ali's arm round Jonny's back (drawn behind Jonny; the hand shows at his back, gripping his waist)
        Ab = dict(A, hlw=WJ(-12.5, -40), el=(0.0, 1.0), nohand_hl=True, reach_l=1.25)
        hb = fig_arms(c, ALI, Ab, sides=(-1,))[-1]
        draw_fig(c, JONNY, J, T, arms=False)
        fig_arms(c, JONNY, J, sides=(-1,))
        hand_dot(c, ALI, hb[0], hb[1], A['h'] / 90.0)
        # Jonny's arm draped over Ali's shoulders, hand hanging over his far shoulder
        Jd = dict(J, hrw=WA(11, -46), er=(0.2, -1.0), reach_r=1.15)
        hj = fig_arms(c, JONNY, Jd, sides=(1,))[1]
        # Ali's free hand grips Jonny's hanging wrist in front of his chest
        Af = dict(A, hrw=(hj[0] + 0.5 * u, hj[1] + 3.5 * u), er=(-0.5, 1.0))
        fig_arms(c, ALI, Af, sides=(1,))
    post_course(c, T, 900, 160, 0.8, heat=0.9)


# ------------------------------------------------------------------ line 5b: at the line, Ali pushes Jonny over it first
H5B = 560
U5B = H5B / 90.0
G5J, G5A = 1372, 1340
XF = 900.0


def jonny5b_x(lt):
    if lt < 0.15:
        return XF - 250 + 200 * lt
    if lt < 0.75:
        return XF - 220 + integ_lin(lt - 0.15, 200, 330, 0.3)
    x1 = XF - 220 + integ_lin(0.6, 200, 330, 0.3)
    t = lt - 0.75
    return x1 + 300 * t - 110 * t * t if t < 1.36 else x1 + 300 * 1.36 - 110 * 1.36 ** 2


def ali5b_x(lt):
    return XF - 250 - 45 * U5B + 215 * lt - (0 if lt < 1.9 else 60 * (lt - 1.9) ** 2)


def push_k(lt):
    return ease_io(ramp(lt, 0.0, 0.25)) * (1 - ease_io(ramp(lt, 0.7, 1.0)))


def jonny5b(lt):
    u = U5B
    x = jonny5b_x(lt)
    ph = 5.0 * lt + 2.0
    P = wobble_pose(x, G5J, H5B, lt + 7.0, 0.6)
    pk = push_k(lt)
    tip = ease_io(ramp(lt, 0.25, 0.8)) * (1 - ease_io(ramp(lt, 1.3, 2.0)))
    P['rot'] = lerp(P['rot'], 20, tip)
    P['hl'] = (lerp(P['hl'][0], 20, tip), lerp(P['hl'][1], -40, tip))
    P['hr'] = (lerp(P['hr'][0], 24, tip), lerp(P['hr'][1], -36, tip))
    sink = ease_io(ramp(lt, 1.9, 2.85))
    P['y'] += 6 * u * sink
    P['expr'] = 'spent' if lt < 1.6 else 'daze'
    return P


def ali5b(lt, J):
    u = U5B * HA
    x = ali5b_x(lt)
    pk = push_k(lt)
    A = run_pose(x, G5A, H5B * HA, 7.5 * lt, 0.7, 1, lean=lerp(8, 18, pk), expr='strain' if pk > 0.3 else 'urgent')
    WJ = W_of(J)
    side_arms(A, 7.5 * lt, 0.5)
    after = ease_io(ramp(lt, 0.7, 1.0))
    blend_hand(A, 'hr', WJ(-13, -47), max(pk, after))
    blend_hand(A, 'hl', WJ(-13, -36), pk)
    A['reach_r'] = 1.1
    A['er'] = (0.0, 1.0)
    A['el'] = (-1.0, 0.5)
    catch = ease_io(ramp(lt, 2.0, 2.6))
    blend_hand(A, 'hr', WJ(-10, -52), catch)
    A['facing'] = 0.6
    if lt > 2.1:
        A['expr'] = 'worried'
    return A


def sh_line(c, lt, dur, T):
    """line 5b: low side-on at the finish: Ali, both hands on Jonny's back, pushes him across first, then steps over"""
    J = jonny5b(lt)
    A = ali5b(lt, J)
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(XF - 130, XF + 60, e) + 3 * math.sin(T * 0.9), lerp(1050, 1090, e), lerp(1.1, 1.24, e))
    cheer = ease_io(ramp(lt, 0.4, 1.0))
    shimmer(c, lambda: course_bg(c, cam, T, cheer=cheer, carpet_x=XF - 2600, finish_x=XF, arch_x=XF + 40), T, 7)
    with vlayer(c, cam, 1.0):
        draw_fig(c, ALI, A, T, arms=False)
        draw_fig(c, JONNY, J, T)
        fig_arms(c, ALI, A)
    post_course(c, T, 900, 160, 0.8, heat=0.9)


# ------------------------------------------------------------------ line 6a: past the line: Jonny sits, Ali kneels beside him
H6 = 640
U6 = H6 / 90.0
G6 = 1420


def sh_after(c, lt, dur, T):
    u = U6
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(560, 575, e) + 3 * math.sin(T * 0.9), lerp(1080, 1040, e), lerp(1.3, 1.12, e))   # slow pull-back
    shimmer(c, lambda: course_bg(c, cam, T, cheer=0.3, carpet_x=-3000), T, 6)
    with vlayer(c, cam, 1.0):
        J = p_sit(420, G6, H6, 1, lean=-10, expr='spent', facing=0.35, nod=0.5, tilt=-6 + 3 * math.sin(T * 1.2), sweat=True)
        J = with_hands_world(J, (420 + 14 * u, G6 - 18 * u), (420 + 16 * u, G6 - 20 * u))
        xa = 420 + 44 * u
        A = p_kneel(xa, G6 - 6, H6 * HA, -1, lean=16, facing=-0.55, expr='worried')
        WJ = W_of(J)
        A = with_hands_world(A, WJ(8, -55), WJ(5, -42))
        A['el'] = (0.0, 1.0)
        A['er'] = (0.2, 1.0)
        draw_fig(c, ALI, A, T, arms=False)
        draw_fig(c, JONNY, J, T)
        fig_arms(c, ALI, A)
    post_course(c, T, 900, 150, 0.6, heat=0.8)


# ------------------------------------------------------------------ line 6b: wheelchair, wheeled away (medic in plain white)
def wheelchair(c, x, g, s, T, spin=0.0):
    """side view, facing right; (x, g) = big wheel contact point; s = px per unit (~rig u)"""
    R = 13 * s
    cx, cy = x, g - R
    c.drawCircle(cx, cy, R, strokep(INK, 3.2 * s))
    c.drawCircle(cx, cy, R, strokep('#8a929a', 1.8 * s))
    c.drawCircle(cx, cy, R * 0.82, strokep('#c0c6cc', 0.8 * s))
    for k in range(8):
        a = spin + k * math.pi / 4
        c.drawLine(cx, cy, cx + math.cos(a) * R * 0.8, cy + math.sin(a) * R * 0.8, strokep('#9aa2aa', 0.45 * s))
    c.drawCircle(cx, cy, 1.6 * s, fillp('#5a6068'))
    fx = x + 17 * s
    c.drawCircle(fx, g - 3 * s, 3 * s, fillp('#3a3e44'))
    c.drawLine(fx, g - 3 * s, fx - 1 * s, g - 12 * s, strokep('#6a7078', 1.4 * s))
    # seat, back, footrest, push handle
    c.drawLine(x - 6 * s, g - 17 * s, x + 14 * s, g - 17 * s, strokep(INK, 3.4 * s))
    c.drawLine(x - 6 * s, g - 17 * s, x + 14 * s, g - 17 * s, strokep('#3a4048', 2.2 * s))
    c.drawLine(x - 7 * s, g - 17 * s, x - 10 * s, g - 44 * s, strokep(INK, 3.4 * s))
    c.drawLine(x - 7 * s, g - 17 * s, x - 10 * s, g - 44 * s, strokep('#3a4048', 2.2 * s))
    c.drawLine(x - 10 * s, g - 44 * s, x - 17 * s, g - 45 * s, strokep('#6a7078', 1.6 * s))
    c.drawLine(x + 14 * s, g - 17 * s, x + 20 * s, g - 4 * s, strokep('#6a7078', 1.4 * s))
    c.drawLine(x + 18 * s, g - 4 * s, x + 25 * s, g - 4 * s, strokep('#6a7078', 1.6 * s))


H6B = 560
U6B = H6B / 90.0
G6B = 1400


def sh_chair(c, lt, dur, T):
    """line 6b: a medic wheels Jonny away in a chair; Ali walks alongside, hand on his shoulder"""
    u = U6B
    v = 120.0
    xw = 380 + v * lt
    e = ease_io(clamp(lt / dur))
    cam = VCam(xw + lerp(60, 90, e) + 3 * math.sin(T * 0.9), lerp(1060, 1040, e), lerp(1.26, 1.14, e))
    shimmer(c, lambda: course_bg(c, cam, T, carpet_x=-3000), T, 6)
    with vlayer(c, cam, 1.0):
        # Ali walking on the far side (behind), hand on Jonny's shoulder
        xa = xw + 24 * u
        A = run_pose(xa, G6B - 40, H6B * HA, lt * 5.2, 0.3, 1, lean=-2, expr='worried')
        A['facing'] = -0.45
        # Jonny seated in the chair
        J = p_chair(xw + 2 * u, G6B, 19 * u, H6B, 1, lean=-6, expr='daze', nod=0.5, facing=0.4)
        J = with_hands_world(J, (xw + 13 * u, G6B - 22 * u), (xw + 15 * u, G6B - 23 * u))
        WJ = W_of(J)
        A = with_hands_world(A, WJ(2, -54), None)
        A['el'] = (0.0, 1.0)
        draw_fig(c, ALI, A, T, arms=False)
        fig_arms(c, ALI, A, sides=(1,))
        # medic behind the chair, pushing the handles
        xm = xw - 30 * u
        M = run_pose(xm, G6B + 2, H6B * 1.02, lt * 5.2 + 1.0, 0.32, 1, lean=6, expr='concerned')
        hdl = (xw - 17 * u, G6B - 45 * u)
        M = with_hands_world(M, (hdl[0] + 1, hdl[1] + 2), (hdl[0] + 3, hdl[1]))
        draw_fig(c, MEDIC, M, T)
        wheelchair(c, xw, G6B, u, T, spin=lt * v / (13 * u))
        draw_fig(c, JONNY, J, T)
        fig_arms(c, ALI, A, sides=(-1,))
    post_course(c, T, 900, 150, 0.6, heat=0.8)


# ------------------------------------------------------------------ line 6c: plain podium, the second step empty
H6C = 560
U6C = H6C / 90.0


def podium(c, x, g, s):
    """plain three-step podium (2nd left, 1st centre, 3rd right), no numbers or text"""
    steps = [(-1, 0.62, '#e9eef3'), (0, 0.9, '#f4f7fa'), (1, 0.45, '#e2e8ee')]
    tops = {}
    for k, hgt, col in steps:
        x0 = x + k * 120 * s - 60 * s
        y0 = g - hgt * 200 * s
        draw(c, rrect(x0, y0, 120 * s, g - y0, 6 * s), col, INK, 3)
        c.drawRect(skia.Rect.MakeLTRB(x0 + 6 * s, y0 + 6 * s, x0 + 114 * s, y0 + 16 * s), fillp('#2f63b5', 0.85))
        tops[k] = (x + k * 120 * s, y0)
    return tops


def sh_podium(c, lt, dur, T):
    """line 6c (the world title, lost by four points): the second step stands empty; Ali on third looks across at it"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(560, 470, e) + 2 * math.sin(T * 0.8), lerp(1080, 1110, e), lerp(1.0, 1.22, e))
    shimmer(c, lambda: course_bg(c, cam, T, cheer=0.2), T, 5)
    with vlayer(c, cam, 1.0):
        s = 2.0
        tops = podium(c, 560, 1400, s)
        glow(c, tops[-1][0], tops[-1][1] - 140, 220, '#fff2c0', 0.35 + 0.1 * math.sin(T * 2))
        x1, y1 = tops[0]
        R = p_stand(x1, y1, H6C * 0.98, 1, expr='blank', facing=0.1, hl=(-15, -30), hr=(15, -30), shadow_skew=0)
        R['gy'] = None
        draw_fig(c, RIVAL, R, T)
        x3, y3 = tops[1]
        A = p_stand(x3, y3, H6C * HA, -1, expr='sadlook', facing=-0.6, hl=(-14, -32), hr=(14, -32))
        A['gy'] = None
        A['look'] = 0.0
        draw_fig(c, ALI, A, T)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#6f8fb0', 0.12 * e))
    heat_grade(c, 0.6)
    K.vvignette(c, 0.34 + 0.06 * e)


# ------------------------------------------------------------------ hospital room (lines 7-9): one set, three framings
FLOOR = 1640
BED_X = 650
HB = 820
UB = HB / 90.0
J_BED = (650, 1640)       # Jonny's feet-origin for the upper-body draw (torso bottom hidden under the blanket)
CHAIR_X = 270
J_ROT0 = -4.0


def room_bg(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#d7e9e4'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, -400, 2000, FLOOR), fillp(None, 1, shader=lin(0, 200, 0, FLOOR, ['#e3f0ec', '#cfe3de'])))
        c.drawRect(skia.Rect.MakeLTRB(-900, FLOOR - 70, 2000, FLOOR), fillp('#bcd3cc'))
        c.drawRect(skia.Rect.MakeLTRB(-900, FLOOR, 2000, 2800), fillp(None, 1, shader=lin(0, FLOOR, 0, 2200, ['#c9c0ae', '#b2a894'])))
        # window with soft daylight (no signage)
        wx, wy, ww, wh = -160, 520, 400, 560
        draw(c, rrect(wx - 16, wy - 16, ww + 32, wh + 32, 8), '#f4f4ef', INK, 3)
        c.drawRect(skia.Rect.MakeLTRB(wx, wy, wx + ww, wy + wh), fillp(None, 1, shader=lin(0, wy, 0, wy + wh, ['#bfe6f5', '#eaf6f8'])))
        c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokep('#f4f4ef', 10))
        c.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, strokep('#f4f4ef', 10))
        glow(c, wx + ww / 2, wy + wh / 2, 700, '#fff6dc', 0.35)
        # monitor on a wall arm (plain green trace, no numbers)
        mx, my = 1080, 700
        c.drawLine(mx, my + 70, mx + 70, 600, strokep('#9aa2aa', 8))
        draw(c, rrect(mx - 90, my - 60, 180, 130, 12), '#2a3038', INK, 3)
        c.drawRect(skia.Rect.MakeLTRB(mx - 76, my - 46, mx + 76, my + 56), fillp('#10241c'))
        pts = []
        for k in range(40):
            xx = mx - 72 + k * 3.7
            ph = (k / 40.0 + T * 0.9) % 1.0
            yy = my + 5 - (26 if 0.48 < ph < 0.52 else (-10 if 0.52 <= ph < 0.56 else 0))
            pts.append((xx, yy))
        c.drawPath(poly(pts, False), strokep('#5cf08a', 3))


def bed_back(c):
    """headboard + pillow, seen from the foot of the bed (behind Jonny)"""
    x = BED_X
    draw(c, rrect(x - 250, 930, 500, 560, 22), '#c8ccd0', INK, 3)
    c.drawRect(skia.Rect.MakeLTRB(x - 230, 950, x + 230, 965), fillp('#e2e5e8'))
    draw(c, rrect(x - 175, 1030, 350, 230, 80), '#ffffff', INK, 3)
    c.drawPath(smooth_path([(x - 120, 1080), (x, 1060), (x + 120, 1080)], False), strokep('#dfe4e8', 4))


def bed_front(c, T):
    """blanket over Jonny's legs (a mound toward camera) + bed frame; drawn over his lower body"""
    x = BED_X
    blanket = smooth_path([(x - 300, 1600), (x - 296, 1440), (x - 230, 1405), (x - 60, 1396 + 2 * math.sin(T * 2.1)),
                           (x + 90, 1392), (x + 240, 1404), (x + 300, 1440), (x + 304, 1600)], True, 0.35)
    draw(c, blanket, '#9cc3d8', INK, 3)
    c.drawPath(smooth_path([(x - 220, 1470), (x - 60, 1452), (x + 120, 1462)], False), strokep('#86b0c6', 5))
    c.drawPath(smooth_path([(x - 160, 1540), (x + 20, 1528), (x + 200, 1536)], False), strokep('#86b0c6', 5))
    draw(c, rrect(x - 310, 1596, 620, 26, 8), '#8a9299', INK, 3)
    for k in (-300, 284):
        c.drawRect(skia.Rect.MakeLTRB(x + k, 1620, x + k + 16, FLOOR + 30), fillp('#8a9299'))
        c.drawCircle(x + k + 8, FLOOR + 32, 12, fillp('#3a3e44'))


def towel(c, x, g, u, rot=0.0):
    """damp white towel round the neck, short ends hanging down the front"""
    c.save()
    c.translate(x, g)
    c.rotate(rot)
    for s_ in (-1, 1):
        p = smooth_path([(s_ * 11 * u, -57.5 * u), (s_ * 4 * u, -55.5 * u), (s_ * 3.5 * u, -45 * u), (s_ * 7.5 * u, -45 * u),
                         (s_ * 8.5 * u, -53 * u)], True, 0.3)
        draw(c, p, '#f6f8fa', INK, max(2.2, u * 0.7))
        c.drawLine(s_ * 3.8 * u, -47.5 * u, s_ * 7.6 * u, -47.5 * u, strokep('#8fc3e0', u * 1.2))
    c.drawPath(smooth_path([(-11 * u, -57.5 * u), (0, -56 * u), (11 * u, -57.5 * u)], False), strokep('#f6f8fa', 2.6 * u))
    c.restore()


def thumb_up(c, spec, x, y, u, a=1.0):
    c.drawCircle(x, y, 3.4 * u, fillp(spec['skin']))
    c.drawCircle(x, y, 3.4 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))
    sw = clamp(u * 0.8, 1.8, 4.0)
    # fist seen side-on: curled-finger lines on the front, a short fat thumb tilted back over the top
    for k in range(3):
        c.drawLine(x - 3.2 * u, y - 1.4 * u + k * 1.4 * u, x - 1.2 * u, y - 1.4 * u + k * 1.4 * u, strokep(INK, u * 0.45))
    c.save()
    c.translate(x + 1.2 * u, y - 2.6 * u)
    c.rotate(28)
    draw(c, rrect(-1.6 * u, -4.4 * u, 3.2 * u, 5.0 * u, 1.6 * u), spec['skin'], INK, sw)
    c.restore()


def jonny_rot(T, lean=0.0, laugh=0.0):
    return J_ROT0 + lean + 2 * laugh * math.sin(T * 14)


def jonny_head_pat(T, lean=0.0, laugh=0.0):
    """world point on the top-left of Jonny's head (where Ali's hand lands)"""
    x, g = J_BED
    vx, vy = rotv(-5 * UB, -85 * UB, jonny_rot(T, lean, laugh))
    return x + vx, g + vy


def jonny_bed(c, T, expr='weakgrin', thumb=0.0, swat=0.0, mouth=None, laugh=0.0, lean=0.0):
    x, g = J_BED
    u = UB
    rot = jonny_rot(T, lean, laugh)
    st = dict(legs='none', shadow=False, lhand=None, rhand=None, rot=rot, facing=-0.35, expr=expr, tilt=-4,
              mouth=mouth_of(JONNY, T) if mouth is None else mouth, nod=0.1, bob=True)
    draw_person(c, JONNY, x, g, HB, st, T)
    towel(c, x, g, u, rot)
    # right arm (screen right) resting on the blanket
    sr = shoulder_w(x, g, HB, rot, 1)
    joined_arm(c, JONNY, sr[0], sr[1], x + 17 * u, g - 24 * u, u, (1.0, 0.3))
    # left arm (screen left): thumbs-up toward camera-left (chest height), or swatting at Ali's hand
    sl = shoulder_w(x, g, HB, rot, -1)
    rest = (x - 17 * u, g - 24 * u)
    up = (x - 31 * u, g - 50 * u + 1.0 * u * math.sin(T * 6))
    sw_ = (x - 24 * u + 3 * u * math.sin(T * 12), g - 70 * u)
    tx = lerp(lerp(rest[0], up[0], thumb), sw_[0], swat)
    ty = lerp(lerp(rest[1], up[1], thumb), sw_[1], swat)
    (ex, ey), (hx, hy) = ik_pick(sl[0], sl[1], tx, ty, 13.2 * u, 13.2 * u, (-1.0, 0.6))
    c.drawPath(poly([(sl[0], sl[1]), (ex, ey), (hx, hy)], False), strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
    if thumb > 0.6 and swat < 0.3:
        thumb_up(c, JONNY, hx, hy, u)
    else:
        hand_dot(c, JONNY, hx, hy, u)


def chair(c, x, g, s):
    draw(c, rrect(x - 130 * s, g - 560 * s, 40 * s, 420 * s, 12 * s), '#8a6a4a', INK, 3)
    draw(c, rrect(x - 140 * s, g - 220 * s, 300 * s, 46 * s, 14 * s), '#9a7a58', INK, 3)
    for k in (-120, 130):
        c.drawRect(skia.Rect.MakeLTRB(x + k * s, g - 176 * s, x + k * s + 14 * s, g), fillp('#6a5038'))


def ali_chair(c, T, lean=0.0, expr='sideeye', fold=1.0, pat=0.0, shake=0.0, mouth=None, jlean=0.0, jlaugh=0.0):
    """Ali sitting on the visitor chair, turned toward the bed; arms folded, or reaching to pat Jonny's head"""
    seat = 214
    P = p_chair(CHAIR_X, FLOOR, seat, HB * HA, 1, lean=lean, expr=expr, facing=0.55, tilt=shake * 7 * math.sin(T * 10))
    P['y'] = FLOOR - seat - 2
    P['gy'] = None
    fold_l, fold_r = (9, -41), (-9, -44)
    P['hl'] = fold_l
    P['hr'] = fold_r
    P['el'] = (-1.0, 0.6)
    P['er'] = (1.0, 0.6)
    if pat > 0:
        hx, hy = jonny_head_pat(T, jlean, jlaugh)
        hy -= 1.5 * UB * abs(math.sin(T * 9)) * ramp(pat, 0.8, 1.0)
        tl = to_local(P, hx, hy)
        P['hr'] = (lerp(fold_r[0], tl[0], pat), lerp(fold_r[1], tl[1], pat))
        P['er'] = (lerp(1.0, 0.3, pat), lerp(0.6, 1.0, pat))
        P['reach_r'] = 1.0 + 0.32 * pat
    if fold < 1:
        P['hl'] = (lerp(-14, fold_l[0], fold), lerp(-28, fold_l[1], fold))
    draw_fig(c, ALI, P, T, arms=False, mouth=mouth)
    fig_arms(c, ALI, P, sides=(1, -1) if pat < 0.5 else (-1, 1))
    return P


def sh_bed(c, lt, dur, T):
    """line 7: Jonny propped up in bed, towel round his neck, weak grin, thumbs-up to camera-left; gentle push-in"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(700, 680, e) + 2 * math.sin(T * 0.8), lerp(1120, 1090, e), lerp(1.05, 1.18, e))
    room_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        bed_back(c)
        jonny_bed(c, T, expr='weakgrin', thumb=ease_io(ramp(lt, 0.15, 0.6)))
        bed_front(c, T)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(200, 700, 1300, [hexc('#fff3d6', 0.25), hexc('#fff3d6', 0)])))
    K.vvignette(c, 0.3)


def sh_verdict(c, lt, dur, T):
    """line 8: reveal Ali on the chair, arms folded, giving his brother the side-eye; snap-zoom on his face"""
    pan = ease_io(ramp(lt, 0.0, 0.45))
    snap = ease_out(ramp(lt, 0.55, 0.8))
    pu = UB * HA
    fx, fy = CHAIR_X + 4 * pu, FLOOR - 214 - 72 * pu + 24 * pu
    cx = lerp(lerp(640, 470, pan), fx + 30, snap)
    cy = lerp(1130, fy + 160, snap)
    z = lerp(lerp(1.05, 1.0, pan), 1.75, snap)
    cam = VCam(cx + 2 * math.sin(T * 0.8), cy, z * (1 + 0.01 * math.sin(T * 3)))
    room_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        bed_back(c)
        jonny_bed(c, T, expr='weakgrin', thumb=1.0 - ease_io(ramp(lt, 0.6, 1.2)))
        chair(c, CHAIR_X, FLOOR, 1.0)
        ali_chair(c, T, lean=-3, expr='sideeye')
        bed_front(c, T)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(200, 700, 1300, [hexc('#fff3d6', 0.25), hexc('#fff3d6', 0)])))
    K.vvignette(c, 0.3)


def sh_joke(c, lt, dur, T):
    """line 9: two-shot; Ali deadpan, shakes his head... then a small smile and pats Jonny's head; Jonny laughs, swats"""
    e = ease_io(clamp(lt / (T10 - SHOTS_JOKE0)))
    cam = VCam(lerp(500, 520, e) + 3 * math.sin(T * 0.8), lerp(1120, 1100, e), lerp(1.0, 1.06, e))
    pat = ease_io(ramp(lt, 2.85, 3.25))
    room_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        bed_back(c)
        laugh = ease_io(ramp(lt, 3.1, 3.35))
        jl = -2 * pat
        jonny_bed(c, T, expr='laugh' if laugh > 0.5 else 'weakgrin', swat=ease_io(ramp(lt, 3.45, 3.75)), mouth=0, laugh=laugh,
                  lean=jl)
        chair(c, CHAIR_X, FLOOR, 1.0)
        shake = ramp(lt, 0.1, 0.25) * (1 - ramp(lt, 1.0, 1.2))
        ali_chair(c, T, lean=lerp(-3, 2, pat), expr='happy' if lt > 2.95 else ('sideeye' if lt < 1.4 else 'neutral'),
                  fold=1 - pat, pat=pat, shake=shake, jlean=jl, jlaugh=laugh)
        bed_front(c, T)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(200, 700, 1300, [hexc('#fff3d6', 0.28), hexc('#fff3d6', 0)])))
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ line 10: dissolve into the heat, back to frame 1
T10 = 39.3
SHOTS_JOKE0 = 35.55
L_WHITE = 1.0          # local: white-out peak
L_IN = 1.5             # local: course fully in


def sh_loop(c, lt, dur, T):
    hk = T - TOTAL
    if lt < L_WHITE:
        k = lt / L_WHITE
        sh_joke(c, T - SHOTS_JOKE0, T10 + L_WHITE - SHOTS_JOKE0, T)      # the bedside moment carries on under the white-out
        sun_flare(c, 880, 170, ease_in(k), T)
        tint(c, '#fffbea', ease_in(k) * 0.95)
        return
    open_scene(c, cam_course(hk), hk, T)
    if lt < L_IN:
        tint(c, '#fffbea', 0.95 * (1 - ease_out((lt - L_WHITE) / (L_IN - L_WHITE))))


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook in the upper band, inset from the right-edge UI"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'HE WAS ABOUT', 'TO WIN…'
    sz = 104
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 740 or sz <= 50:
            break
        sz -= 2
    cx, cy = 470, 300
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.04 * math.exp(-T * 6)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    Wd = max(w1, w2) + 64
    draw(c, rrect(-Wd / 2, -sz * 1.12, Wd, sz * 2.24, 28), '#000000', None, 0, fa=0.55 * a)
    draw_text(c, l1, 0, -sz * 0.1, f, '#ffffff', 'center', '#0b0b0b', 11, a, a)
    draw_text(c, l2, 0, sz * 0.92, f, '#ffd23a', 'center', '#0b0b0b', 11, a, a)
    c.restore()


def draw_true_story(c, T, dur=3.0, text='Based on a true story'):
    if T < dur:
        a = 1 - ramp(T, dur - 0.4, dur)
        f = font(FONT_UI, 30)
        w = f.measureText(text)
        x, y = 470 - w / 2, 498
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
SHOTS = [
    (0.0, 2.62, sh_open), (2.62, 4.55, sh_aerial), (4.55, 9.0, sh_lead), (9.0, 13.5, sh_buckle), (13.5, 16.1, sh_ali),
    (16.1, 19.5, sh_carry), (19.5, 22.35, sh_line), (22.35, 25.0, sh_after), (25.0, 27.6, sh_chair),
    (27.6, 29.4, sh_podium), (29.4, 33.42, sh_bed), (33.42, 35.55, sh_verdict), (35.55, T10, sh_joke), (T10, 999, sh_loop),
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
    rng = np.random.default_rng(2016)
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

    def crowd(d, lo=250, hi=2400, seed=0):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        x = bp(r2.standard_normal(len(t)), lo, hi) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.37 * t))
        voices = np.zeros(len(t))
        for _ in range(26):
            f0 = r2.uniform(170, 420)
            ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * r2.uniform(2, 5) * t + r2.uniform(0, 6)))) / SR
            voices += np.sin(ph) * r2.uniform(0.3, 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * r2.uniform(0.2, 0.7) * t + r2.uniform(0, 6)))
        x = norm(x) + 0.45 * norm(bp(voices, 300, 1400))
        return norm(x)

    def claps(d, rate=14.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        for _ in range(int(d * rate)):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    def whoosh(d=0.3, g=0.03):
        t = t_(d)
        return norm(bp(rng.standard_normal(len(t)), 500, 4500)) * np.sin(np.pi * t / d) ** 2 * g

    def rewind(d=0.4, g=0.05):
        t = t_(d)
        x = norm(bp(rng.standard_normal(len(t)), 800, 6000)) * (0.4 + 0.6 * t / d)
        w = np.sin(2 * np.pi * np.cumsum(300 + 2600 * (t / d) ** 2) / SR) * 0.35
        return (x + w) * np.sin(np.pi * t / d) ** 1.5 * g

    def step(g=0.06):
        t = t_(0.08)
        x = bp(rng.standard_normal(len(t)), 400, 3200) * np.exp(-t * 70) + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 55) * 0.5
        return x * g

    def steps_at(times, g=0.05):
        out = np.zeros(n)
        for t0 in times:
            if 0 <= t0 < TOTAL:
                K.place(out, step(g * (0.8 + 0.4 * rng.random())), t0 + 0.006 * rng.standard_normal())
        return out

    def heartbeat(g=0.16):
        t = t_(0.5)
        b1 = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22)
        b2 = np.sin(2 * np.pi * 48 * t) * np.exp(-np.clip(t - 0.18, 0, None) * 26) * (t > 0.18)
        return norm(b1 + 0.7 * b2) * g

    def breath(d=0.55, g=0.03, seed=0, inhale=False):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        x = bp(r2.standard_normal(len(t)), 500 if inhale else 350, 2600 if inhale else 1800)
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** (1.2 if inhale else 0.8)
        return norm(x) * env * g

    def beep(g=0.012):
        t = t_(0.12)
        return np.sin(2 * np.pi * 1046 * t) * np.sin(np.pi * t / 0.12) * g

    def pluck(f0=392.0, d=0.6, g=0.05):
        """Karplus-Strong plucked string"""
        N = int(SR / f0)
        buf = rng.uniform(-1, 1, N)
        out = np.zeros(int(d * SR))
        for i in range(len(out)):
            out[i] = buf[i % N]
            buf[i % N] = 0.996 * 0.5 * (buf[i % N] + buf[(i + 1) % N])
        return norm(out) * g * np.exp(-np.arange(len(out)) / SR * 4)

    def heat_swell(d=1.6, g=0.04):
        t = t_(d)
        x = norm(lp(rng.standard_normal(len(t)), 600)) * 0.7 + norm(bp(rng.standard_normal(len(t)), 2000, 7000)) * 0.3
        return norm(x) * np.sin(np.pi * t / d) ** 2 * g

    # crowd murmur under the course shots (equal level at both loop ends), none indoors
    mur = crowd(TOTAL + 1, seed=5)[:n]
    pts = [(0.0, 0.035), (2.6, 0.035), (2.62, 0.02), (4.55, 0.025), (13.5, 0.02), (16.1, 0.03), (19.5, 0.045), (22.3, 0.03),
           (27.6, 0.025), (29.35, 0.0), (40.25, 0.0), (40.9, 0.035), (TOTAL, 0.035)]
    lvl = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])
    fx += mur * uniform_filter1d(lvl, int(0.08 * SR))
    # heartbeat thuds under the opening frames (and the loop landing)
    for t0 in (0.0, 0.62, 1.24):
        K.place(fx, heartbeat(0.16), t0)
    for t0 in (TOTAL - 1.86, TOTAL - 1.24, TOTAL - 0.62):
        K.place(fx, heartbeat(0.14), t0)
    # footsteps: Ali's sprint (fast, from the loop run-up into the open), Jonny's shuffle
    fx += steps_at([TOTAL - 2.0 + k * 0.315 for k in range(7)] + [k * 0.315 + 0.12 for k in range(4)], 0.05)
    fx += steps_at([0.15 + k * 0.63 for k in range(4)] + [TOTAL - 4.4 + k * 0.63 for k in range(7)], 0.03)
    fx += steps_at([4.6 + k * 0.37 for k in range(12)], 0.045)
    fx += steps_at([9.0 + k * (0.36 + 0.12 * min(k, 6) / 6) for k in range(9)], 0.04)
    fx += steps_at([13.5 + k * 0.357 for k in range(7)], 0.05)
    fx += steps_at([16.1 + k * 0.49 for k in range(7)], 0.045)
    fx += steps_at([19.5 + k * 0.42 for k in range(6)], 0.045)
    # heavy breathing: Jonny in the open/loop and the carry
    for t0 in list(np.arange(0.1, 2.6, 0.7)) + list(np.arange(TOTAL - 4.3, TOTAL, 0.7)) + list(np.arange(16.2, 19.4, 0.8)):
        K.place(fx, breath(0.34, 0.035, int(t0 * 10), inhale=True), t0)
        K.place(fx, breath(0.32, 0.03, int(t0 * 10) + 1), t0 + 0.36)
    # rewind into the aerial, heat swells
    K.place(fx, rewind(0.42, 0.06), 2.56)
    K.place(fx, heat_swell(1.8, 0.04), 2.7)
    K.place(fx, heat_swell(1.4, 0.045), T10 + 0.2)
    # rival whooshes past, whip pan
    K.place(fx, whoosh(0.5, 0.05), 9.0 + 1.6)
    K.place(fx, whoosh(0.3, 0.05), 9.0 + WHIP3[0])
    # finish: crowd swells + applause as Jonny crosses
    K.place(fx, fade(crowd(5.0, 350, 3500, 13) * 0.07, 0.8, 2.0), 19.3)
    K.place(fx, fade(claps(5.0, 26, 0.06), 0.4, 2.0), 19.9)
    # hospital: soft monitor beeps
    for t0 in np.arange(29.6, 39.2, 1.05):
        K.place(fx, beep(0.010), t0)
    # verdict: playful pluck + snap zoom whoosh
    K.place(fx, whoosh(0.18, 0.04), 33.42 + 0.5)
    K.place(fx, pluck(392.0, 0.6, 0.05), 33.42 + 0.62)
    K.place(fx, pluck(523.3, 0.6, 0.04), 33.42 + 0.84)
    for tc in CUTS:
        if tc in (2.62, T10, 33.42):
            continue
        K.place(fx, whoosh(0.3, 0.025), tc - 0.15)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-4 suspense (track bars 16-20: lines 1-3) -> 4-7 lift (track 20-23: lines 4-5, the carry and the line)
    # -> 7-9 tender (track 4-6: line 6, hospital / title lost) -> 9-12 folk (track 28-31: bedside, the joke)
    # -> 12-13.5 the bars just before track bar 16 (line 10), so the loop back to bar 0 continues the track seamlessly.
    segs = [(16 * B, 20 * B), (20 * B, 23 * B), (4 * B, 6 * B), (28 * B, 31 * B), (14.5 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.2, fade_out=0.01)
    tt = np.arange(n) / K.SR
    g_db = float(os.environ.get('SUSP_DB', '7.0')) * np.clip((13.9 - tt) / 1.0, 0, 1)
    mus = mus * (10 ** (g_db / 20))[:, None]
    st = K.mix(voice, sfx(n), mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-3.0)
    print('music splices (video s, track s):', spl)
    print(st)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'audio':
        build_audio()
    elif mode == 'caps':
        print('total', TOTAL, 'nf', NF)
        print('uncovered speech frames:', check_caption_coverage() or 'none')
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
