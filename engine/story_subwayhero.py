"""Short: "Subway Superman" (2026-12-subway-hero). Wesley Autrey, New York, 2 Jan 2007: a young man (Cameron Hollopeter)
has a seizure and falls onto the subway tracks; Autrey leaves his two little girls with a woman on the platform, jumps,
pushes him into the trough between the rails and lies on top of him as the train rolls over them. Both survive.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_subwayhero.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. No route number, station name or number, signs,
logos or lettering anywhere (train, walls, uniforms). Non-graphic: the fall cuts away before impact, no convulsions,
the train passing is darkness / strobing light / sparks with both figures shown safe in the trough.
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
STORY = os.path.join(REPO, 'stories', '2026-12-subway-hero')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-subway-hero-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/1b35c632-3415-5efb-95b6-182446d31fc2/scratchpad/subwayhero/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 35.397 s; speech runs re-measured in the wav (all within ~40 ms of timing.json).
# Tail so the video is 36.667 s = 44 beats at 72 BPM (11 bars): the music plan stays bar-aligned and loops on the bar.
B = 10 / 3
TOTAL_TARGET = 44 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 35.396875)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """re-chunk a few captions on phrase boundaries"""
    drop = lambda cp: (2.6 < cp['start'] < 7.0) or (15.3 < cp['start'] < 16.8) or (25.3 < cp['start'] < 27.4)
    add = [
        dict(text='A young man had a seizure', start=2.73, end=4.30, speaker='NARRATOR'),
        dict(text='and fell onto the subway tracks.', start=4.30, end=5.79, speaker='NARRATOR'),
        dict(text='A train was coming.', start=5.79, end=6.98, speaker='NARRATOR'),
        dict(text='and lay on top of him.', start=15.43, end=16.65, speaker='NARRATOR'),
        dict(text='The train just nicked his cap.', start=25.46, end=27.53, speaker='NARRATOR'),
    ]
    caps = sorted([cp for cp in V.caps if not drop(cp)] + add, key=lambda cp: cp['start'])
    for cp in caps:
        cp['end'] = min(cp['end'], TOTAL - 0.05)
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'AUTREY': '#cfe0ff'}

# ------------------------------------------------------------------ cast (winter clothes, plain, no lettering)
AUTREY = dict(name='autrey', skin='#8a5a3c', hair='buzz', hair_col='#1c1410', cap='#2a5db8', top='cardigan',
              top_col='#8a6a3e', inner_col='#5e4a30', pants='#2f3440', shoes='#3a2a1e', seed=31, stubble=True,
              full_sleeve=True)
AUTREY_NOCAP = dict(AUTREY, cap=None)
HOLLO = dict(name='hollo', skin='#f0cfae', hair='short', hair_col='#6a4a30', top='jumper', top_col='#4a5a78',
             scarf='#b0453a', pants='#3a3f4a', shoes='#2a2a2a', seed=32, full_sleeve=True)
GIRL1 = dict(name='girl1', skin='#8a5a3c', hair='long', hair_col='#1c1410', top='cardigan', top_col='#d9607a',
             inner_col='#f4d9df', pants='#5a3a5a', shoes='#3a2a2a', seed=33, full_sleeve=True, kid=True)
GIRL2 = dict(name='girl2', skin='#8a5a3c', hair='pony', hair_col='#1c1410', top='cardigan', top_col='#7a5ab0',
             inner_col='#e4dcf2', pants='#3a3a5a', shoes='#3a2a2a', seed=34, full_sleeve=True, kid=True)
WOMAN = dict(name='woman', skin='#c99470', hair='long', hair_col='#2e2420', top='cardigan', top_col='#7a3b3b',
             inner_col='#e8dcc0', scarf='#e3c26a', pants='#2f2f38', shoes='#2a1f1f', seed=35, full_sleeve=True)
RESCUER = dict(name='rescuer', skin='#e2b088', hair='short', hair_col='#3a2a1e', top='suit', top_col='#24324a',
               inner_col='#24324a', pants='#24324a', shoes='#1a1a1a', seed=36, full_sleeve=True, cap='#2a3446')
COMMUTERS = [
    dict(name='c1', skin='#e9bf98', hair='short', hair_col='#3a2a1e', top='cardigan', top_col='#4a4a52', inner_col='#2f2f36',
         pants='#2a2a30', shoes='#1a1a1a', seed=41, full_sleeve=True, scarf='#3f7f6a'),
    dict(name='c2', skin='#b57c56', hair='bun', hair_col='#1f1712', top='cardigan', top_col='#3f5f7a', inner_col='#d9d0bc',
         pants='#2a2a30', shoes='#1a1a1a', seed=42, full_sleeve=True),
    dict(name='c3', skin='#f0cfae', hair='short', hair_col='#bdbdb6', top='suit', top_col='#3a3530', inner_col='#d9d0bc',
         pants='#2a2a30', shoes='#1a1a1a', seed=43, full_sleeve=True, beard=True),
    dict(name='c4', skin='#6b4430', hair='long', hair_col='#120c09', top='cardigan', top_col='#6a5a2a', inner_col='#efe6d4',
         pants='#2a2a30', shoes='#1a1a1a', seed=44, full_sleeve=True, scarf='#c0392b'),
]
for _s in [AUTREY, HOLLO, GIRL1, GIRL2, WOMAN, RESCUER] + COMMUTERS:
    _s.setdefault('hs', 1.0)

SPK = {'autrey': 'AUTREY'}
rig.EXPR['asleep'] = (0, 0, 'closed', 'smile0')
rig.EXPR['out'] = (4, 0, 'closed', 'flat')
rig.EXPR['urgent'] = (14, 1.4, 'wide', 'flat')
rig.EXPR['worried'] = (20, 1.0, 'dot', 'flat')
rig.EXPR['shield'] = (16, 0.4, 'closed', 'flat')
rig.EXPR['call'] = (14, 0.9, 'dot', 'flat')
rig.EXPR['relief'] = (10, 0.6, 'soft', 'smile')
rig.EXPR['hug'] = (8, 0.4, 'closed', 'smile')
rig.EXPR['humble'] = (8, 0.5, 'soft', 'smile')
rig.EXPR['woozy'] = (10, 0.2, 'soft', 'flat')


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    return {4: 3}.get(m, m)          # ovals only: shape 4 (flat-top "D") reads as a grin on urgent / tender lines


def person(c, spec, x, y, h, T, gest=None, **st):
    """upright rig person (feet at x, y); speaker mouths + small talking gesture"""
    st.setdefault('mouth', mouth_of(spec, T))
    spk = SPK.get(spec['name'])
    if spk and gest and V.speaking(spk, T) and st.get(gest) is not None:
        gx, gy = gesture(T, spec.get('seed', 0), 0.8)
        hx, hy = st[gest]
        st[gest] = (hx + gx, hy + gy)
    draw_person(c, spec, x, y, h, st, T)


def beanie(c, x, y, h, col, tilt=0.0, pom='#f4f1ea'):
    """knitted hat over an upright rig head (feet at x, y)"""
    u = h / 90.0
    R = 15.5 * u
    c.save()
    c.translate(x, y - 72 * u)
    c.rotate(tilt)
    p = skia.Path()
    p.moveTo(-R * 1.04, -R * 0.2)
    p.cubicTo(-R * 1.08, -R * 1.42, R * 1.08, -R * 1.42, R * 1.04, -R * 0.2)
    p.close()
    draw(c, p, col, INK, max(2.2, u * 1.0))
    draw(c, rrect(-R * 1.08, -R * 0.42, R * 2.16, R * 0.32, R * 0.12), shade(col, -0.18), INK, max(2.0, u * 0.9))
    for k in range(-3, 4):
        c.drawLine(k * R * 0.28, -R * 0.4, k * R * 0.28, -R * 0.12, strokep(shade(col, -0.35), u * 0.5))
    draw(c, oval(0, -R * 1.14, R * 0.26, R * 0.26), pom, INK, max(2.0, u * 0.8))
    c.restore()


def arm(c, x, y, h, spec, side, elbow, hand):
    """solid, joined coat-sleeve arm over an upright rig person whose own hand on that side was None (u from the feet)"""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    sx, sy = x + side * 11.0 * u, y - 51.5 * u
    ehx, ehy = x + elbow[0] * u, y + elbow[1] * u
    tx, ty = x + hand[0] * u, y + hand[1] * u
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u, 13.2 * u, (ehx - (sx + tx) / 2, ehy - (sy + ty) / 2))
    p = poly([(sx, sy), (ex, ey), (hx, hy)], False)
    wd = 4.6 * u
    c.drawPath(p, strokep(INK, wd + 2 * sw))
    c.drawPath(p, strokep(spec['top_col'], wd))
    c.drawLine(sx, sy, ex, ey, strokep(shade(spec['top_col'], 0.14), wd * 0.32, 0.5))
    c.drawCircle(hx, hy, 3.1 * u, fillp(spec['skin']))
    c.drawCircle(hx, hy, 3.1 * u, strokep(INK, sw * 0.8))
    return hx, hy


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


def leg_draw(c, spec, pts, u, d, back):
    sw = clamp(u * 1.05, 2.2, 5.0)
    col = shade(spec['pants'], -0.18) if back else spec['pants']
    pth = poly(pts, False)
    c.drawPath(pth, strokep(INK, 4.6 * u + sw * 1.6))
    c.drawPath(pth, strokep(col, 4.6 * u))
    (kx, ky), (fx, fy) = pts[1], pts[2]
    L = math.hypot(fx - kx, fy - ky) + 1e-6
    sx, sy = rotv((fx - kx) / L, (fy - ky) / L, -90 * d)
    c.save()
    c.translate(fx + sx * 1.6 * u, fy + sy * 1.6 * u)
    c.rotate(math.degrees(math.atan2(sy, sx)))
    draw(c, oval(0, 0, 4.4 * u, 2.5 * u), spec['shoes'], INK, sw * 0.8)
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
    """coat-sleeve arms, joined at the elbow (one continuous stroke), mitten hands"""
    u = P['h'] / 90.0
    W = W_of(P)
    rot = P.get('rot', 0.0)
    sw = clamp(u * 1.05, 2.2, 5.0)
    out = {}
    for s in sides:
        key = 'hl' if s < 0 else 'hr'
        if P.get(key + 'w') is not None:
            tx, ty = P[key + 'w']
        else:
            lx, ly = P.get(key, (s * 15, -31))
            tx, ty = W(lx, ly)
        sx, sy = W(s * 11.0, -51.5)
        pref = P.get('el' if s < 0 else 'er', (s, 0.6))
        pw = rotv(pref[0], pref[1], rot)
        (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u, 13.2 * u, pw)
        pth = poly([(sx, sy), (ex, ey), (hx, hy)], False)
        wd = 4.6 * u
        c.drawPath(pth, strokep(INK, wd + 2 * sw))
        c.drawPath(pth, strokep(spec['top_col'], wd))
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
                   fillp('#000000', 0.25))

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


def p_kneel(x, g, h, d=1, lean=10.0, **kw):
    """on one knee: front foot planted forward (d), back knee on the ground"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 13.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 12.5 * u, g), k2=(0.0, -1.0),
             f1=(x - d * 12.5 * u, g - 0.6 * u), k1=(0.0, 1.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def p_back(x, g, h, ang=0.0, **kw):
    """lying on the back along screen direction ang (deg; 0 = head to the left), knees slightly bent; x = hip"""
    u = h / 90.0
    r = -90 + ang
    P = dict(h=h, x=x, y=g - 13 * u, rot=r, hipw=3.0, facing=0.0, tilt=72, expr='out', gy=None, noblink=True,
             hl=(-13, -28), hr=(13, -28), el=(-1, 0.3), er=(1, 0.3))
    W = W_of(P)
    P['f1'] = W(-3, 1)
    P['f2'] = W(4, 0)
    P['k1'] = rotv(-1.0, -0.2, r)
    P['k2'] = rotv(1.0, -0.2, r)
    P.update(kw)
    return P


# ------------------------------------------------------------------ helpers
def blurred(c, fn, rx, ry=0.1):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(rx, ry))
    c.saveLayer(None, p)
    fn()
    c.restore()


def screen_glow(c, x, y, r, col, a):
    if a <= 0 or r <= 0:
        return
    p = skia.Paint(AntiAlias=True)
    p.setShader(rad(x, y, r, [hexc(col, a), hexc(col, a * 0.35), hexc(col, 0)], [0, 0.35, 1]))
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)


def tint(c, col, a, mode=skia.BlendMode.kSrcOver):
    p = skia.Paint()
    p.setColor(hexc(col, a))
    p.setBlendMode(mode)
    c.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 4000, 4000), p)


def shake_cam(cam, amt, T, seed=0):
    if amt <= 0:
        return cam
    return VCam(cam.cx + amt * (7 * math.sin(T * 37 + seed) + 4 * math.sin(T * 61)),
                cam.cy + amt * (6 * math.sin(T * 43 + 1) + 3 * math.sin(T * 71 + seed)), cam.z)


def cap_prop(c, x, y, s, ang=0.0, smudge=1.0, col='#2a5db8'):
    """the blue cap held in the hands, seen from above-front, with a dark grease smudge on top"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    draw(c, smooth_path([(-30, 6), (30, 6), (58, 18), (52, 28), (-52, 28), (-58, 18)], True, 0.3), shade(col, -0.15), INK, 3)
    p = skia.Path()
    p.moveTo(-40, 12)
    p.cubicTo(-42, -40, 42, -40, 40, 12)
    p.close()
    draw(c, p, col, INK, 3)
    c.drawLine(-38, 8, 38, 8, strokep(shade(col, -0.3), 2.5))
    c.drawLine(0, -27, 0, 8, strokep(shade(col, -0.25), 1.6))
    c.drawCircle(0, -27, 3.2, fillp(shade(col, -0.3)))
    c.drawArc(skia.Rect.MakeLTRB(-30, -24, 6, 6), 200, 60, False, strokep('#ffffff', 3, 0.35))
    if smudge > 0:
        c.save()
        c.clipPath(p, doAntiAlias=True)
        c.drawPath(smooth_path([(4, -26), (20, -24), (28, -14), (18, -6), (8, -12), (2, -18)], True, 0.5),
                   fillp('#14110e', 0.8 * smudge))
        c.drawPath(smooth_path([(14, -10), (24, -6), (20, 0), (12, -4)], True, 0.5), fillp('#14110e', 0.55 * smudge))
        c.drawLine(10, -22, 22, -12, strokep('#5a5550', 1.2, 0.5 * smudge))
        c.restore()
    c.restore()


# ------------------------------------------------------------------ 3/4 perspective track bed (hook, tunnel, loop)
class Proj:
    """pinhole camera over the track: X lateral (m, + = away from the platform), Y up, Z along the track"""

    def __init__(self, X, Y, Z, yaw, f, hy, hx=540.0):
        self.X, self.Y, self.Z, self.f, self.hy, self.hx = X, Y, Z, f, hy, hx
        self.sn, self.cs = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))

    def zc(self, X, Z):
        return (X - self.X) * self.sn + (Z - self.Z) * self.cs

    def p(self, X, Y, Z):
        dx, dz = X - self.X, Z - self.Z
        xc = dx * self.cs - dz * self.sn
        zc = max(dx * self.sn + dz * self.cs, 0.05)
        return self.hx + self.f * xc / zc, self.hy - self.f * (Y - self.Y) / zc

    def s(self, X, Z):
        return self.f / max(self.zc(X, Z), 0.05)

    def zmin(self, X, m=0.35):
        return self.Z + (m - (X - self.X) * self.sn) / self.cs

    def quad(self, X0, X1, Z0, Z1, Y=0.0):
        Z0 = max(Z0, self.zmin(X0), self.zmin(X1))
        if Z1 <= Z0:
            return None
        return poly([self.p(X0, Y, Z0), self.p(X1, Y, Z0), self.p(X1, Y, Z1), self.p(X0, Y, Z1)])

    def wall(self, X, Y0, Y1, Z0, Z1):
        Z0 = max(Z0, self.zmin(X))
        if Z1 <= Z0:
            return None
        return poly([self.p(X, Y0, Z0), self.p(X, Y1, Z0), self.p(X, Y1, Z1), self.p(X, Y0, Z1)])

    def front(self, X0, X1, Y0, Y1, Z):
        if self.zc(X0, Z) < 0.35 or self.zc(X1, Z) < 0.35:
            return None
        return poly([self.p(X0, Y0, Z), self.p(X1, Y0, Z), self.p(X1, Y1, Z), self.p(X0, Y1, Z)])


ZEND = 70.0
LIGHT_X, LIGHT_Y = 0.78, 0.95


def rail_line(c, P, X, Y, Z0, Z1, w, col, a=1.0, n=48):
    Z0 = max(Z0, P.zmin(X))
    zs = [Z0 + (Z1 - Z0) * (k / n) ** 2.2 for k in range(n + 1)]
    for za, zb in zip(zs, zs[1:]):
        xa, ya = P.p(X, Y, za)
        xb, yb = P.p(X, Y, zb)
        c.drawLine(xa, ya, xb, yb, strokep(col, max(0.8, w * P.s(X, (za + zb) / 2)), a, cap='butt'))


def track3d(c, P, T, lz, la, glint=1.0):
    """station track bed seen low from beside the rails; train lights at Z = lz with intensity la"""
    D = lambda pth, col, a=1.0: pth is not None and c.drawPath(pth, fillp(col, a))
    c.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 4000, 4000), fillp('#050608'))
    zn = P.Z
    # ceiling, far end wall with the tunnel arch
    D(P.quad(-9, 8, zn, ZEND, 3.9), '#0b0d10')
    D(P.front(-9, 8, 0, 3.9, ZEND), '#16181a')
    arch = skia.Path()
    ax0, ay0 = P.p(-2.0, 0, ZEND)
    ax1, ay1 = P.p(2.4, 3.0, ZEND)
    arch.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(ax0, ay1, ax1, ay0 + 4), (ax1 - ax0) * 0.45, (ax1 - ax0) * 0.45))
    c.drawPath(arch, fillp('#010102'))
    # tunnel lamps far inside (no signs): small dim dots
    for k in range(4):
        x, y = P.p(-1.9, 2.4, ZEND + 15 + k * 22)
        c.drawCircle(x, y, 2.2, fillp('#ffcf7a', 0.6))
    # platform: top surface, edge strip, face wall
    D(P.quad(-9, -2.0, zn, ZEND, 1.1), '#2e2e30')
    D(P.quad(-2.6, -2.0, zn, ZEND, 1.1), '#7a6a32', 0.9)
    D(P.wall(-2.0, 0, 1.1, zn, ZEND), '#24221f')
    D(P.wall(-2.0, 0, 0.32, zn, ZEND), '#121110')
    # platform columns (plain steel) and ceiling light strips
    for k in range(16):
        z = 6 + k * 5.0
        if z > ZEND:
            break
        for X in (-4.6,):
            pth = P.front(X - 0.16, X + 0.16, 1.1, 3.9, z)
            if pth is not None:
                c.drawPath(pth, fillp('#1a2421'))
                x0, y0 = P.p(X - 0.16, 1.1, z)
                x1, y1 = P.p(X - 0.16, 3.9, z)
                c.drawLine(x0, y0, x1, y1, strokep('#35443e', max(1, 0.04 * P.s(X, z))))
    for k in range(30):
        z = 4 + k * 2.4
        if z > ZEND:
            break
        xa, ya = P.p(-3.6, 3.7, z)
        xb, yb = P.p(-3.6, 3.7, z + 1.3)
        if P.zc(-3.6, z) > 0.4:
            c.drawLine(xa, ya, xb, yb, strokep('#cfe0c8', max(1.2, 0.07 * P.s(-3.6, z)), 0.75))
            screen_glow(c, (xa + xb) / 2, (ya + yb) / 2, max(10, 0.6 * P.s(-3.6, z)), '#9fb8a0', 0.18)
    # far-side steel columns between the tracks
    for k in range(14):
        z = 7 + k * 5.0
        if z > ZEND:
            break
        pth = P.front(3.4 - 0.16, 3.4 + 0.16, 0, 3.9, z)
        if pth is not None:
            c.drawPath(pth, fillp('#151c1a'))
    # track bed
    D(P.quad(-2.0, 8, zn, ZEND + 30, 0), '#121214')
    # light pool on the bed from the train lights
    lx, ly = P.p(0, 0.0, lz)
    if la > 0:
        r = 900 * la * clamp(30 / max(lz - P.Z, 4), 0.25, 2.2)
        pool = skia.Paint(AntiAlias=True)
        pool.setShader(rad(lx, ly + r * 0.15, r, [hexc('#e8eef5', 0.32 * la), hexc('#b0c0d0', 0.10 * la), hexc('#000000', 0)],
                           [0, 0.45, 1]))
        pool.setBlendMode(skia.BlendMode.kScreen)
        c.drawRect(skia.Rect.MakeLTRB(-2000, ly - 400, 4000, 4000), pool)
    # ties (sleepers), trough, rails, third rail with its cover board
    z = math.floor(zn) + 0.2
    ties = []
    while z < ZEND + 30:
        ties.append(z)
        z += 0.75
    for z in reversed(ties):
        pth = P.quad(-1.25, 1.25, z, z + 0.24, 0.06)
        if pth is not None:
            c.drawPath(pth, fillp('#2a2622'))
            fz = P.quad(-1.25, 1.25, z, z + 0.04, 0.06)
            if fz is not None:
                c.drawPath(fz, fillp('#3c3630'))
    D(P.quad(-0.3, 0.3, zn, ZEND + 30, 0.07), '#060607')
    near = clamp(1 - (lz - P.Z) / 80.0)
    D(P.quad(-1.67, -1.43, zn, ZEND + 30, 0.30), '#4a3e2c')
    for X in (-0.72, 0.72):
        D(P.quad(X - 0.04, X + 0.04, zn, ZEND + 30, 0.17), '#4a4e54')
        D(P.quad(X - 0.015, X + 0.015, zn, ZEND + 30, 0.175), '#c8d2dc', (0.25 + 0.6 * near * la) * glint)
    # the train front (only once it is out of the tunnel) + headlights
    if lz < ZEND + 2:
        pth = P.front(-1.5, 1.5, 0.28, 3.5, lz)
        if pth is not None:
            c.drawPath(pth, fillp('#0c0e10'))
            c.drawPath(pth, strokep('#3a4048', 2, 0.8))
            wpth = P.front(-1.0, 1.0, 2.0, 2.8, lz)
            if wpth is not None:
                c.drawPath(wpth, fillp('#1a2430'))
    return lx, ly


def lights_bloom(c, P, lz, la, T, core=1.0):
    """two bright white headlights blooming in the dark (drawn last, over everything)"""
    if la <= 0:
        return
    pts = [P.p(-LIGHT_X, LIGHT_Y, lz), P.p(LIGHT_X, LIGHT_Y, lz)]
    s = P.s(0, lz)
    fl = 1 + 0.03 * math.sin(T * 23) * math.sin(T * 9)
    for x, y in pts:
        R = max(80, 2.2 * s) * la * fl
        screen_glow(c, x, y, R * 6.0, '#b8d0ff', 0.32 * la)
        screen_glow(c, x, y, R * 2.4, '#ffffff', 0.85 * la)
        screen_glow(c, x, y, R * 0.9, '#ffffff', 0.9 * la)
        c.drawCircle(x, y, max(11, 0.22 * s) * core, fillp('#ffffff', min(1, 1.2 * la)))
    # soft anamorphic streak through both lights
    mx, my = (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2
    p = skia.Paint(AntiAlias=True)
    w = 900 * la
    p.setShader(lin(mx - w, my, mx + w, my, [hexc('#cfe0ff', 0), hexc('#e8f0ff', 0.45 * la), hexc('#cfe0ff', 0)]))
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawRect(skia.Rect.MakeLTRB(mx - w, my - 5 * la - 1, mx + w, my + 5 * la + 1), p)


# hook / loop composition: low camera beside the rails
P_HOOK = Proj(1.35, 0.62, 0.0, -9.0, 1150, 1060)
H_X, H_Z = -0.05, 4.6            # Hollopeter (hip) on the bed between the rails
A_X, A_Z = -0.85, 4.9            # Autrey kneeling on the far side, over him


def hook_figs(c, P, T, look=1.0, jolt=0.0, mouth=None, light=1.0):
    """Autrey crouched over Hollopeter by the rails, arm over him, head toward the lights (look 0 = down at him)"""
    hx, hy = P.p(H_X, 0.0, H_Z)
    sH = P.s(H_X, H_Z)
    hH = 1.5 * sH
    hx += 0.22 * hH
    HN = p_back(hx, hy, hH, -12)
    HN['tilt'] = -HN['rot'] - 16
    sA = P.s(A_X, A_Z)
    hA = 1.62 * sA
    u = hA / 90.0
    WH = W_of(HN)
    chest = WH(6, -46)
    belly = WH(4, -30)
    ax, ay = hx - 4 * u, hy - 0.06 * hH
    A = p_kneel(ax, ay, hA, 1, lean=lerp(40, 30, look), facing=lerp(0.1, 0.75, look), tilt=lerp(18, -10, look) + 5 * jolt,
                expr='urgent', look=1.2 * look, nod=lerp(0.6, 0.0, look))
    A = with_hands_world(A, (chest[0] - 2 * u, chest[1] + 2 * u), (belly[0] + 6 * u, belly[1]))
    A['el'] = (-0.4, -1.0)
    A['er'] = (0.6, -0.6)
    draw_fig(c, AUTREY, A, T, arms=False, mouth=mouth)
    fig_arms(c, AUTREY, A, sides=(1,))
    draw_fig(c, HOLLO, HN, T, mouth=0)
    fig_arms(c, AUTREY, A, sides=(-1,))
    # cold rim light from the tunnel side
    if light > 0:
        screen_glow(c, ax + 40 * u, ay - 60 * u, 60 * u, '#cfe0ff', 0.12 * light)


def hook_view(c, cam, P, T, lz, la, look=1.0, jolt=0.0, mouth=None):
    with vlayer(c, cam, 1.0):
        track3d(c, P, T, lz, la)
        hook_figs(c, P, T, look, jolt, mouth, la)
        lights_bloom(c, P, lz, la, T)
    K.vvignette(c, 0.55)


def cam_hook(lt):
    """lt = 0 is the exact loop landing framing; fast push-in toward Autrey's face"""
    e = ease_out(clamp(lt / 2.6))
    return VCam(lerp(520, 470, e) + 3 * math.sin(lt * 1.3), lerp(1010, 1000, e) + 2 * math.sin(lt * 1.1), lerp(1.22, 1.55, e))


LZ0 = 46.0                       # headlight distance at t = 0 (and at the loop end)


def sh_hook(c, lt, dur, T):
    lz = LZ0 - 7.0 * lt
    la = 1.0 + 0.15 * clamp(lt / dur)
    cam = shake_cam(cam_hook(lt), 0.4 * ramp(lt, 0.6, 2.4), T, 1)
    hook_view(c, cam, P_HOOK, T, lz, la, 1.0, math.exp(-lt * 4) * 0.0)
    # light sweep across the frame
    sw = ramp(lt, 0.3, 2.4)
    p = skia.Paint(AntiAlias=True)
    x0 = lerp(1300, -400, sw)
    p.setShader(lin(x0 - 260, 0, x0 + 260, 0, [hexc('#ffffff', 0), hexc('#e8f0ff', 0.10), hexc('#ffffff', 0)]))
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawRect(skia.Rect.MakeWH(VW, VH), p)


# ------------------------------------------------------------------ platform, side view from the track
PF = 1040          # platform floor line (feet of people standing on the platform)
PIT = 1300         # track bed in the pit


def platform_side(c, cam, T, light=0.0, lx=1500):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#0e0f12'))
    with vlayer(c, cam, 0.85):
        c.drawRect(skia.Rect.MakeLTRB(-900, -600, 2200, 330), fillp('#121418'))
        for k in range(-3, 9):
            x = k * 300
            draw(c, rect(x + 30, 300, 200, 22), '#dfe8d8', None, 0, fa=0.9)
            screen_glow(c, x + 130, 320, 220, '#cfe0c8', 0.22)
        c.drawRect(skia.Rect.MakeLTRB(-900, 330, 2200, PF - 40), fillp('#a39d84'))
        for r in range(int((PF - 40 - 330) / 34) + 1):
            c.drawLine(-900, 330 + r * 34, 2200, 330 + r * 34, strokep('#8a846c', 2))
        for k in range(-30, 70):
            c.drawLine(k * 46, 330, k * 46, PF - 40, strokep('#8a846c', 1.5, 0.7))
        c.drawRect(skia.Rect.MakeLTRB(-900, 780, 2200, 812), fillp('#5a6e5a'))       # plain trim band, no lettering
        c.drawRect(skia.Rect.MakeLTRB(-900, PF - 90, 2200, PF - 40), fillp('#6a6a5a'))
    with vlayer(c, cam, 0.95):
        for k in range(-2, 6):
            x = -300 + k * 560
            c.drawRect(skia.Rect.MakeLTRB(x - 22, 300, x + 22, PF - 30), fillp('#26332e'))
            c.drawRect(skia.Rect.MakeLTRB(x - 34, 300, x + 34, 316), fillp('#1e2925'))
            c.drawRect(skia.Rect.MakeLTRB(x - 34, PF - 46, x + 34, PF - 30), fillp('#1e2925'))
            c.drawLine(x - 8, 316, x - 8, PF - 46, strokep('#3a4a44', 3))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, PF - 40, 2200, PF + 8), fillp('#7c7a74'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PF - 6, 2200, PF + 8), fillp('#d6ae38'))
        for k in range(-200, 500):
            c.drawCircle(k * 9 + 4, PF + 1, 1.6, fillp('#a8862a'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PF + 8, 2200, PIT - 120), fillp('#4a4842'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PF + 8, 2200, PF + 22), fillp('#2e2c28'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT - 120, 2200, 3000), fillp('#111113'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT - 120, 2200, PIT - 70), fillp('#0a0a0b'))
        # track: far rail, ties, trough, near rail
        for k in range(-40, 100):
            x = k * 44
            draw(c, poly([(x, PIT - 30), (x + 26, PIT - 30), (x + 30, PIT + 30), (x - 4, PIT + 30)]), '#2a2622', None, 0)
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT - 8, 2200, PIT + 10), fillp('#060607'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT - 40, 2200, PIT - 30), fillp('#4e535a'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT - 41, 2200, PIT - 38), fillp('#9aa4ae', 0.5 + 0.4 * light))
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT + 34, 2200, PIT + 48), fillp('#4e535a'))
        c.drawRect(skia.Rect.MakeLTRB(-900, PIT + 33, 2200, PIT + 37), fillp('#aab4be', 0.5 + 0.4 * light))
        if light > 0:
            p = skia.Paint(AntiAlias=True)
            p.setShader(rad(lx, PIT - 100, 1100, [hexc('#e8f0ff', 0.45 * light), hexc('#b0c0d0', 0.12 * light), hexc('#000000', 0)],
                            [0, 0.4, 1]))
            p.setBlendMode(skia.BlendMode.kScreen)
            c.drawRect(skia.Rect.MakeLTRB(-900, PF + 8, 2200, 3000), p)


def commuters_bg(c, T, xs, alpha=1.0, h=400, expr='neutral', facing=None, reach=0.0):
    for i, x in enumerate(xs):
        sp = COMMUTERS[i % len(COMMUTERS)]
        person(c, sp, x, PF - 16, h * (0.94 + 0.06 * (i % 2)), T, facing=facing if facing is not None else (0.3 if i % 2 else -0.2),
               expr=expr, noblink=True, lhand=(-14, -30), rhand=(lerp(14, 24, reach), lerp(-30, -50, reach)))


def sh_fall(c, lt, dur, T):
    """line 2a: platform seconds earlier: the young man sways at the edge and tips toward the tracks (cut before impact)"""
    cam = vcam(lt, dur, (520, 980, 1.05), (600, 1020, 1.14), 'io', 0.5, 2)
    tip = ease_in(ramp(lt, 1.45, 2.2))
    fall_y = 260 * ease_in(ramp(lt, 1.9, 2.4))
    platform_side(c, cam, T, 0.0)
    with vlayer(c, cam, 1.0):
        commuters_bg(c, T, [260, 440], expr='worried' if lt < 1.5 else 'surprised', facing=0.6, reach=ease_out(ramp(lt, 1.6, 2.0)))
        sway = 3.5 * math.sin(lt * 2.4) * (1 - tip) + 32 * tip
        hx = 700 + 40 * tip
        person(c, HOLLO, hx, PF - 4 + fall_y, 400, T, rot=sway, expr='woozy' if lt < 1.4 else 'out', facing=0.2,
               lhand=(-15, -30), rhand=(15 + 6 * tip, -30 - 10 * tip), legs='stand' if tip < 0.3 else 'jump', tilt=4 * math.sin(lt * 1.7))
    # rewind-feel entry: quick white flash with horizontal streaks
    if lt < 0.3:
        a = 1 - lt / 0.3
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e8f0ff', 0.55 * a))
        for k in range(14):
            y = (hash01(k, 7) * VH + lt * 4000 * (1 if k % 2 else -1)) % VH
            c.drawRect(skia.Rect.MakeXYWH(0, y, VW, 6 + 10 * hash01(k, 8)), fillp('#ffffff', 0.35 * a))
    K.vvignette(c, 0.5)


P_TUNNEL = Proj(-0.9, 2.55, 50.0, 0.0, 1250, 900)


def sh_tunnel(c, lt, dur, T):
    """line 2b: whip-pan to the tunnel: two lights appear far off and grow"""
    cam = vcam(lt, dur, (540, 960, 1.0), (560, 930, 1.12), 'out', 0.4, 3)
    lz = lerp(150, 112, lt / dur)
    la = 0.55 + 0.45 * ease_out(ramp(lt, 0.2, dur))
    whip = 1 - ease_out(ramp(lt, 0.0, 0.32))

    def scene():
        cm = VCam(cam.cx - 900 * whip, cam.cy, cam.z)
        with vlayer(c, cm, 1.0):
            track3d(c, P_TUNNEL, T, lz, la)
            lights_bloom(c, P_TUNNEL, lz, la, T, 0.8)
    if whip > 0.02:
        blurred(c, scene, 60 * whip, 0.1)
    else:
        scene()
    K.vvignette(c, 0.55)


def girls_with(c, T, ax, g1x, g2x, gy, h1=270, h2=228, holding=True, face1=0.3, face2=0.35, expr='worried'):
    """the two little girls in winter coats and knitted hats; girl1 holds Autrey's hand and her sister's"""
    u1 = h1 / 90.0
    st1 = dict(facing=face1, expr=expr, lhand=(-15, -30), rhand=(15, -30))
    st2 = dict(facing=face2, expr=expr, lhand=(-14, -30), rhand=(14, -30))
    if holding:
        st1['rhand'] = ((ax - g1x) / u1, -34)
        st1['lhand'] = ((g2x - g1x) / u1 + 4, -27)
        st2['rhand'] = ((g1x - g2x) / (h2 / 90.0) - 4, -30)
    person(c, GIRL2, g2x, gy, h2, T, **st2)
    beanie(c, g2x, gy, h2, '#f2c14e', st2.get('tilt', 0))
    person(c, GIRL1, g1x, gy, h1, T, **st1)
    beanie(c, g1x, gy, h1, '#3fb3a8', st1.get('tilt', 0))


def sh_girls(c, lt, dur, T):
    """line 3: Autrey with his girls; a woman draws them back; he glances back once and jumps (camera tilts down)"""
    jump = ramp(lt, 4.95, 5.55)
    tilt_dn = ease_io(ramp(lt, 4.8, 5.9))
    cx = lerp(520, 540, ease_io(clamp(lt / 4.8)))
    cam = VCam(cx + 3 * math.sin(lt), lerp(980, 1180, tilt_dn), lerp(1.0, 1.06, tilt_dn))
    light = 0.35 + 0.5 * ramp(lt, 3.0, 5.9)
    platform_side(c, cam, T, light, 1900)
    with vlayer(c, cam, 1.0):
        # the young man lying still in the pit (seen at the bottom right as the camera tilts)
        pb = p_back(870, PIT + 14, 420, 0, tilt=70)
        draw_fig(c, HOLLO, pb, T, mouth=0)
        # woman steps in and draws the girls back from the edge
        wa = ease_io(ramp(lt, 3.55, 4.25))
        back = ease_io(ramp(lt, 3.95, 4.7))
        wx = lerp(-160, 150, wa)
        gy = PF - 4 - 22 * back
        g1x, g2x = lerp(420, 330, back), lerp(300, 245, back)
        ax0 = 600
        holding = back < 0.15
        AH = 430
        uA = AH / 90.0
        # Autrey
        glance = ramp(lt, 4.1, 4.4) * (1 - ramp(lt, 4.65, 4.9))
        if jump <= 0:
            crouch = ease_io(ramp(lt, 4.75, 4.95))
            look_pit = ramp(lt, 0.0, 0.4) * (1 - ramp(lt, 1.6, 2.0)) + ramp(lt, 3.0, 3.4) * (1 - glance)
            face = lerp(0.35, -0.65, glance) if glance > 0 else lerp(-0.2, 0.45, look_pit)
            st = dict(facing=face, expr='worried', nod=0.5 * look_pit, rot=10 * crouch,
                      lhand=((g1x - ax0) / uA + 15 if holding else -16, -30 if holding else -36), rhand=(16, -32 - 8 * crouch))
            if crouch > 0:
                st['legs'] = 'jump'
            person(c, AUTREY, ax0, PF - 4 + 40 * crouch, AH, T, **st)
        else:
            e = ease_io(jump)
            x = lerp(ax0, 420, e)
            y = lerp(PF - 4, PIT - 6, e) - 140 * math.sin(math.pi * e)
            h = lerp(AH, 450, e)
            land = ramp(lt, 5.55, 5.75)
            person(c, AUTREY, x, y, h, T, facing=0.6, expr='urgent', rot=12 * (1 - land), legs='jump' if land < 0.5 else 'stand',
                   lhand=(-22, -50 + 20 * land), rhand=(24, -52 + 20 * land))
        WH = 410
        uW = WH / 90.0
        hug = wa >= 0.92
        hands = []
        if wa > 0:
            if hug:
                # turned toward the girls, leaning in; arms wrap round both (upper arms behind them, hands on their backs)
                person(c, WOMAN, wx, gy - 8, WH, T, facing=0.7, expr='concerned', noblink=True, nod=0.3, tilt=8,
                       lhand=None, rhand=None)
                hands.append(arm(c, wx, gy - 8, WH, WOMAN, -1, (-6, -24), ((g2x - 18 - wx) / uW, -26)))
                hands.append(arm(c, wx, gy - 8, WH, WOMAN, 1, (22, -40), ((g1x - 14 - wx) / uW, -34)))
            else:
                person(c, WOMAN, wx, gy - 8, WH, T, facing=0.6, expr='concerned', noblink=True, legs='walk', phase=T * 9,
                       lhand=(-14, -32), rhand=(18, -36))
        girls_with(c, T, ax0 - 15 * uA, g1x, g2x, gy, holding=holding,
                   face1=lerp(0.4, -0.3, back) if not holding else 0.45, face2=lerp(0.4, -0.3, back), expr='worried')
        for hx_, hy_ in hands:     # her hands, visible on the girls' backs / shoulders
            c.drawCircle(hx_, hy_, 3.1 * uW, fillp(WOMAN['skin']))
            c.drawCircle(hx_, hy_, 3.1 * uW, strokep(INK, 3.8))
    K.vvignette(c, 0.5)


# ------------------------------------------------------------------ side view of the track bed (shield, train, under-train)
TG = 1196        # trough floor where Hollopeter lies
SH_H = 330       # figure height in the side-view track shots


def track_side(c, cam, T, light=0.0, train=None, dim=0.0):
    """side view, slightly from above: back platform wall, far rail, trough, near rail, ballast. train: dict(x, open)"""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#07080a'))
    with vlayer(c, cam, 0.8):
        c.drawRect(skia.Rect.MakeLTRB(-1200, 300, 2400, 860), fillp('#1a1a1c'))
        c.drawRect(skia.Rect.MakeLTRB(-1200, 860, 2400, 1040), fillp('#2a2824'))           # platform edge face (behind)
        c.drawRect(skia.Rect.MakeLTRB(-1200, 850, 2400, 868), fillp('#6a5a2a'))
        c.drawRect(skia.Rect.MakeLTRB(-1200, 990, 2400, 1040), fillp('#141310'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1040, 2400, 3000), fillp('#121214'))
        for k in range(-40, 80):
            x = k * 52
            draw(c, poly([(x, 1100), (x + 30, 1100), (x + 36, 1250), (x - 6, 1250)]), '#262220', None, 0)
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1128, 2400, 1214), fillp('#08080a'))       # trough
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1088, 2400, 1102), fillp('#4e535a'))       # far rail
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1087, 2400, 1091), fillp('#b8c2cc', 0.35 + 0.55 * light))
        # ballast speckle
        for k in range(160):
            x = -1100 + hash01(k, 3) * 3400
            y = 1270 + hash01(k, 4) * 700
            c.drawCircle(x, y, 4 + 6 * hash01(k, 5), fillp('#1e1e22'))
    if light > 0:
        with vlayer(c, cam, 1.0):
            p = skia.Paint(AntiAlias=True)
            p.setShader(rad(1500, 1060, 1500, [hexc('#f0f6ff', 0.6 * light), hexc('#b0c4dc', 0.18 * light), hexc('#000000', 0)],
                            [0, 0.45, 1]))
            p.setBlendMode(skia.BlendMode.kScreen)
            c.drawRect(skia.Rect.MakeLTRB(-1200, 0, 2400, 3000), p)


def near_rail(c, cam, light=0.0):
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1216, 2400, 1236), fillp('#4e535a'))
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1215, 2400, 1220), fillp('#c0cad4', 0.35 + 0.55 * light))
        c.drawRect(skia.Rect.MakeLTRB(-1200, 1236, 2400, 1250), fillp('#2a2c30'))


def hollo_lie(x, g, ang=0.0, **kw):
    return p_back(x, g, SH_H, ang, **kw)


def shield_pose(hx, g, curl=1.0, look_up=0.0, mouth_open=False):
    """Autrey lying over Hollopeter (heads to the left), curled protectively; arm around his head"""
    u = SH_H / 90.0
    P = dict(h=SH_H, x=hx + 6 * u, y=g - 33 * u - 4 * u * look_up, rot=-96 + 10 * look_up, hipw=2.5, facing=-0.2,
             tilt=lerp(78, 50, look_up), expr='shield' if look_up < 0.5 else 'call', noblink=look_up < 0.5, look=1.5 * look_up,
             gy=None)
    P['f1'] = (hx + 22 * u, g - 10 * u)
    P['f2'] = (hx + 27 * u, g - 4 * u)
    P['k1'] = (0.3, 1.0)
    P['k2'] = (0.5, 1.0)
    return P


def train_under(c, cam, T, x0, speed=0.0, a=1.0):
    """train undercarriage passing over: car bodies above, bogies with wheels on both rails (near wheels in front later)"""
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1200, -600, 2400, 948), fillp('#0b0c0e', a))
        c.drawRect(skia.Rect.MakeLTRB(-1200, 948, 2400, 958), fillp('#16181b', a))
        CL = 1500.0
        for k in range(-2, 3):
            cx = x0 + k * CL
            # gap between cars: strobing light from the platform
            gx = cx + CL / 2
            fl = 0.5 + 0.5 * math.sin(T * 40 + k)
            p = skia.Paint(AntiAlias=True)
            p.setShader(lin(gx - 60, 0, gx + 60, 0, [hexc('#dfe8ff', 0), hexc('#dfe8ff', (0.5 + 0.3 * fl) * a), hexc('#dfe8ff', 0)]))
            c.drawRect(skia.Rect.MakeLTRB(gx - 60, -600, gx + 60, 948), p)
            # undercarriage boxes and pipes
            for j, (bx, bw, bh) in enumerate(((-420, 220, 14), (-120, 160, 10), (160, 260, 14), (470, 140, 10))):
                draw(c, rect(cx + bx, 958, bw, bh), '#1c1e22', '#2e3238', 2, fa=a)
            c.drawLine(cx - 700, 962, cx + 700, 962, strokep('#2a2e34', 6, a))
    return CL


def sparks_behind(c, cam, T, x0, CL, amt, x_lo=150, x_hi=760):
    """spark showers where the (unseen) wheels meet the far rail, only outside the figures' span, drawn behind them"""
    if amt <= 0:
        return
    with vlayer(c, cam, 1.0):
        for k in range(-3, 4):
            for bx in (-650, -470, 470, 650):
                x = x0 + k * CL + bx
                if x_lo < x < x_hi or x < -400 or x > 1300:
                    continue
                screen_glow(c, x, 1060, 90, '#ffb040', 0.55 * amt)
                for s_ in range(9):
                    ph = (T * 6 + s_ / 9 + hash01(k * 11 + s_, 5)) % 1
                    dx = -ph * 160 * (0.5 + hash01(s_, 3))
                    dy = -ph * 50 * hash01(s_, 4) + ph * ph * 120
                    c.drawCircle(x + dx, 1060 + dy, 3.5 * (1 - ph) + 1, fillp('#ffd36a', amt * (1 - ph)))


def bogies(c, cam, T, x0, CL, rail_y, r, col='#202226', a=1.0, sparks=0.0, rot=0.0, seed=0):
    with vlayer(c, cam, 1.0):
        for k in range(-2, 3):
            cx = x0 + k * CL
            for bx in (-560, 560):
                bxx = cx + bx
                draw(c, rrect(bxx - 150, rail_y - 2.1 * r, 300, 0.9 * r, 10), '#17191c', '#2c3036', 2, fa=a)
                for wx in (-90, 90):
                    x = bxx + wx
                    draw(c, oval(x, rail_y - r, r, r), col, '#3a3e44', 3, fa=a)
                    for q in range(3):
                        an = rot + q * 2.094
                        c.drawLine(x, rail_y - r, x + math.cos(an) * r * 0.7, rail_y - r + math.sin(an) * r * 0.7,
                                   strokep('#3a3e44', 3, a))
                    if sparks > 0:
                        for s_ in range(6):
                            ph = (T * 7 + s_ / 6 + hash01(k * 7 + s_, seed)) % 1
                            dx = -ph * 140 * (0.6 + hash01(s_, 3))
                            dy = -ph * 60 * hash01(s_, 4) + ph * ph * 90
                            c.drawCircle(x + dx, rail_y + dy, 3.2 * (1 - ph) + 1, fillp('#ffcf5a', sparks * (1 - ph)))
                        screen_glow(c, x, rail_y, 70, '#ffb040', 0.5 * sparks)


HX_S = 470      # Hollopeter hip x in the side-view track shots
X_STOP = 180 - 2 * 1500.0   # train position at rest: the figures sit between two bogies of one car


def sh_shield(c, lt, dur, T):
    """line 4: he pushes the stranger into the trough and lies over him like a shield; headlights flood in from the right"""
    push = ease_io(ramp(lt, 0.15, 1.3))
    down = ramp(lt, 1.3, 2.4)
    light = 0.3 + 0.7 * ease_in(ramp(lt, 0.0, dur))
    z = lerp(1.7, 2.05, ease_io(ramp(lt, 0.0, dur)))
    cam = shake_cam(VCam(lerp(480, 420, ease_io(clamp(lt / dur))), lerp(1120, 1140, ease_io(clamp(lt / dur))), z),
                    0.5 * ramp(lt, 1.5, dur), T, 4)
    track_side(c, cam, T, light)
    for yy in (930, 1060):
        screen_glow(c, 1130, yy, 520 * light, '#ffffff', 0.75 * light)
        screen_glow(c, 1130, yy, 1100 * light, '#b8d0ff', 0.25 * light)
    u = SH_H / 90.0
    with vlayer(c, cam, 1.0):
        gH = lerp(1118, TG, push)
        HN = hollo_lie(HX_S + 40 * (1 - push), gH, lerp(8, 0, push), tilt=62)
        WH = W_of(HN)
        head = WH(0, -72)
        chest = WH(0, -46)
        kneel = p_kneel(HX_S + 70, 1110, SH_H, -1, lean=lerp(38, 46, push), facing=-0.5, expr='urgent', tilt=-8)
        kneel = with_hands_world(kneel, (chest[0] + 4 * u, chest[1] - 6 * u), (WH(0, -26)[0], WH(0, -26)[1] - 6 * u))
        sp = shield_pose(HX_S, TG)
        sp = with_hands_world(sp, (head[0] - 8 * u, head[1] + 2 * u), (chest[0] + 6 * u, chest[1] - 2 * u))
        sp['el'] = (-0.2, 1.0)
        sp['er'] = (0.2, 1.0)
        A = lerp_pose(kneel, sp, ease_io(down)) if down > 0 else kneel
        draw_fig(c, HOLLO, HN, T, mouth=0)
        draw_fig(c, AUTREY, A, T, arms=False)
        fig_arms(c, AUTREY, A, sides=(1, -1))
    near_rail(c, cam, light)
    K.vvignette(c, 0.5)


def shield_figs(c, cam, T, look_up=0.0, wake=0.0):
    u = SH_H / 90.0
    with vlayer(c, cam, 1.0):
        HN = hollo_lie(HX_S, TG, 0, tilt=62, expr='out' if wake < 0.5 else 'woozy')
        WH = W_of(HN)
        head = WH(0, -72)
        chest = WH(0, -46)
        sh = WH(-11, -51)
        sp = shield_pose(HX_S, TG, look_up=look_up)
        hl = (head[0] - 8 * u, head[1] + 2 * u)
        hr = (chest[0] + 6 * u, chest[1] - 2 * u) if look_up < 0.01 else (lerp(chest[0] + 6 * u, sh[0], look_up),
                                                                          lerp(chest[1] - 2 * u, sh[1] - 3 * u, look_up))
        sp = with_hands_world(sp, hl, hr)
        sp['el'] = (-0.2, 1.0)
        sp['er'] = (0.2, 1.0)
        draw_fig(c, HOLLO, HN, T, mouth=0)
        draw_fig(c, AUTREY, sp, T, arms=False)
        fig_arms(c, AUTREY, sp)


def train_x(lt):
    """distance travelled by the train over the shot (decelerating to a stop)"""
    v0, dur = 2600.0, 3.0
    t = min(lt, dur)
    return v0 * (t - t * t / (2 * dur))


def sh_train(c, lt, dur, T):
    """line 5 + pause: darkness, the underside rolls over, strobing light and sparks; both figures safe in the trough"""
    cam = shake_cam(VCam(430, 1100, 1.85), 0.9 * (1 - ramp(lt, 2.0, 3.0)), T, 5)
    x0 = X_STOP + train_x(9) - train_x(lt)
    track_side(c, cam, T, 0.0)
    CL = train_under(c, cam, T, x0)
    sp = 1 - ramp(lt, 2.2, 3.0)
    sparks_behind(c, cam, T, x0 + 300, CL, sp)
    # spark streaks skittering along the underside, always above the figures (y <= 992)
    with vlayer(c, cam, 1.0):
        v = 2600 * (1 - lt / 3.0) if lt < 3.0 else 0
        for i in range(36):
            ph = (hash01(i, 21) + T * (0.9 + hash01(i, 22))) % 1
            x = 1000 - ph * 1100 - hash01(i, 23) * 200
            y = 962 + hash01(i, 24) * 28
            L = 12 + 40 * hash01(i, 25) * (v / 2600)
            al = sp * (1 - ph) * (0.6 + 0.4 * math.sin(T * 50 + i))
            if al > 0.02:
                c.drawLine(x, y, x + L, y - 2, strokep('#ffd36a', 2.4, al))
        screen_glow(c, 430, 975, 380, '#ffb040', 0.18 * sp * (0.6 + 0.4 * math.sin(T * 37)))
    near_rail(c, cam, 0.2)
    shield_figs(c, cam, T)
    # strobing light between the cars washes over the whole frame (never a solid shape over the figures)
    gap = min(abs(((x0 + 300 + 750 - 430) % CL) - CL / 2) for _ in (0,))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#dfe8ff', 0.10 * sp * clamp(1 - gap / 300)))
    # overall darkness with flicker
    fl = 0.5 + 0.5 * math.sin(T * 31) * math.sin(T * 17 + 1)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#000000', 0.15 + 0.2 * fl * sp))
    K.vvignette(c, 0.65)


def sh_under(c, lt, dur, T):
    """line 6a: dim light under the stopped train: Autrey lifts his head and calls up, hand on the young man's shoulder"""
    cam = vcam(lt, dur, (420, 1140, 2.05), (440, 1090, 1.85), 'io', 0.3, 6)
    x0 = X_STOP
    track_side(c, cam, T, 0.0)
    with vlayer(c, cam, 1.0):
        screen_glow(c, 900, 1000, 700, '#ffd9a0', 0.22)
    CL = train_under(c, cam, T, x0)
    near_rail(c, cam, 0.1)
    shield_figs(c, cam, T, look_up=ease_io(ramp(lt, 0.0, 0.4)))
    with vlayer(c, cam, 1.0):
        screen_glow(c, 1050, 940, 500, '#ffd9a0', 0.16)
    K.vvignette(c, 0.6)


# ------------------------------------------------------------------ platform, reverse view (train stopped behind)
RG = 1450     # floor line for the main group in the reverse platform shots


def platform_rev(c, cam, T, work=0.0, warm=0.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#0f1014'))
    with vlayer(c, cam, 0.8):
        c.drawRect(skia.Rect.MakeLTRB(-900, -400, 2200, 380), fillp('#131519'))
        for k in range(-3, 8):
            x = k * 320
            draw(c, rect(x + 40, 330, 200, 20), '#dfe8d8', None, 0)
            screen_glow(c, x + 140, 345, 220, '#cfe0c8', 0.2)
        # stopped train: plain stainless car side, windows and doors, no numbers or lettering
        c.drawRect(skia.Rect.MakeLTRB(-900, 430, 2200, 1150), fillp('#8e9399'))
        c.drawRect(skia.Rect.MakeLTRB(-900, 430, 2200, 470), fillp('#6e7379'))
        for k in range(-60, 120):
            c.drawLine(k * 22, 470, k * 22, 1150, strokep('#80858b', 2, 0.6))
        for k in range(-3, 7):
            x = k * 420
            draw(c, rrect(x + 40, 560, 230, 180, 14), '#2a3440', '#4a5058', 4)
            c.drawRect(skia.Rect.MakeLTRB(x + 50, 570, x + 260, 600), fillp('#e8ecd8', 0.12))
            draw(c, rect(x + 300, 520, 100, 630), '#9aa0a6', '#5a6066', 4)
            c.drawLine(x + 350, 520, x + 350, 1150, strokep('#5a6066', 3))
            draw(c, rrect(x + 312, 580, 30, 150, 8), '#2a3440', None, 0)
            draw(c, rrect(x + 358, 580, 30, 150, 8), '#2a3440', None, 0)
        c.drawRect(skia.Rect.MakeLTRB(-900, 1150, 2200, 1190), fillp('#1a1b1e'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, 1180, 2200, 3000), fillp(None, 1, shader=lin(0, 1180, 0, 1920, ['#5a5852', '#3e3c38'])))
        c.drawRect(skia.Rect.MakeLTRB(-900, 1180, 2200, 1222), fillp('#c9a234'))
        for k in range(-120, 260):
            c.drawCircle(k * 11 + 5, 1200, 2.0, fillp('#9a7a24'))
        for k in range(10):
            c.drawLine(-900, 1260 + k * k * 9, 2200, 1260 + k * k * 9, strokep('#4a4844', 2, 0.5))
    if work > 0:
        with vlayer(c, cam, 0.95):
            for x, y in ((1180, 560), (-140, 600)):
                c.drawLine(x, y, x, 1400, strokep('#2a2a2e', 8, work))
                c.drawLine(x, 1400, x - 60, 1480, strokep('#2a2a2e', 6, work))
                c.drawLine(x, 1400, x + 60, 1480, strokep('#2a2a2e', 6, work))
                draw(c, rrect(x - 50, y - 36, 100, 60, 10), '#3a3a40', INK, 3, fa=work)
                draw(c, rrect(x - 40, y - 26, 80, 40, 6), '#fff6dc', None, 0, fa=work)
                screen_glow(c, x, y, 520, '#fff0c8', 0.35 * work)
    if warm > 0:
        tint(c, '#ffb060', 0.08 * warm, skia.BlendMode.kSoftLight)


def sh_relax(c, lt, dur, T):
    """line 6b: up on the platform: the woman holding the girls; they turn toward his voice and relax; bystanders lean in"""
    cam = vcam(lt, dur, (540, 1200, 1.0), (520, 1170, 1.08), 'io', 0.4, 7)
    platform_rev(c, cam, T)
    rel = ease_io(ramp(lt, 0.5, 1.4))
    with vlayer(c, cam, 1.0):
        for i, (x, g, h, f) in enumerate(((120, 1290, 340, 0.3), (860, 1280, 340, -0.4), (990, 1300, 350, -0.3))):
            person(c, COMMUTERS[(i + 1) % 4], x, g, h, T, facing=f, expr='worried' if rel < 0.5 else 'relief', rot=-7 * (1 if f > 0 else -1) * -1,
                   nod=0.4, lhand=(-14, -30), rhand=(14, -30))
        WH = 520
        wx, gy = 500, RG - 20
        uW = WH / 90.0
        person(c, WOMAN, wx, gy, WH, T, facing=-0.35, expr='worried' if rel < 0.5 else 'relief', lhand=None, rhand=None, nod=0.3,
               tilt=-4 * rel)
        g1x, g2x = 640, 350
        for sp, x, h, col, f in ((GIRL2, g2x, 300, '#f2c14e', 0.4), (GIRL1, g1x, 340, '#3fb3a8', -0.4)):
            tl = lerp(-10 if f > 0 else 10, 0, rel)
            person(c, sp, x, RG + 40, h, T, facing=lerp(f * 0.6, f, rel), expr='worried' if rel < 0.5 else 'relief', nod=0.45 * (1 - rel),
                   tilt=tl + 3 * math.sin(T * 2 + x), lhand=(-14, -30), rhand=(14, -30))
            beanie(c, x, RG + 40, h, col, tl + 3 * math.sin(T * 2 + x))
        arm(c, wx, gy, WH, WOMAN, -1, (-14, -30), ((g2x - wx) / uW + 6, (RG + 40 - 300 * 0.55 - gy) / uW))
        arm(c, wx, gy, WH, WOMAN, 1, (16, -30), ((g1x - wx) / uW - 6, (RG + 40 - 340 * 0.55 - gy) / uW))
    K.vvignette(c, 0.45)


def sh_after(c, lt, dur, T):
    """line 7a: rescue lights; Autrey kneels to hug his daughters; the young man sits up in a blanket with a rescuer"""
    cam = vcam(lt, dur, (540, 1190, 1.04), (500, 1170, 1.1), 'io', 0.4, 8)
    platform_rev(c, cam, T, work=1.0, warm=0.6)
    with vlayer(c, cam, 1.0):
        # the young man sitting on a low case, blanket round his shoulders, rescuer kneeling beside him
        bx, bg = 760, 1330
        draw(c, rrect(bx - 90, bg - 70, 180, 70, 10), '#4a4038', INK, 3)
        person(c, RESCUER, bx + 150, bg + 30, 380, T, facing=-0.5, expr='relief', lhand=(-24, -40), rhand=(-12, -34), legs='kneel')
        u = 360 / 90.0
        person(c, HOLLO, bx, bg + 26, 360, T, facing=0.2, expr='woozy', legs='sit', lhand=(-8, -34), rhand=(8, -34), shadow=False)
        c.save()
        c.translate(bx, bg + 26)
        draw(c, smooth_path([(-12 * u, -59 * u), (12 * u, -59 * u), (18 * u, -44 * u), (17 * u, -30 * u), (8 * u, -34 * u),
                             (0, -30 * u), (-8 * u, -34 * u), (-17 * u, -30 * u), (-18 * u, -44 * u)], True, 0.35), '#8a8f96', INK, 3)
        for k in (-1, 1):
            c.drawLine(k * 6 * u, -54 * u, k * 9 * u, -34 * u, strokep('#6a7078', 0.8 * u))
        c.restore()
        # Autrey on his knees hugging both girls, who lean in on either side; his arms wrap round their backs
        ax, g = 420, RG
        hA = 560
        uA = hA / 90.0
        gLx, gRx = ax - 150, ax + 155
        person(c, AUTREY, ax, g, hA, T, facing=0.1, expr='hug', legs='kneel', tilt=3, lhand=None, rhand=None, mouth=0)
        person(c, GIRL2, gLx, g + 6, 300, T, facing=0.6, expr='hug', tilt=10, lhand=(-14, -30), rhand=(16, -40))
        beanie(c, gLx, g + 6, 300, '#f2c14e', 10)
        person(c, GIRL1, gRx, g + 6, 340, T, facing=-0.6, expr='hug', tilt=-10, lhand=(-16, -40), rhand=(14, -30))
        beanie(c, gRx, g + 6, 340, '#3fb3a8', -10)
        yk = g + 10 * uA            # kneeling drops the body 10u
        arm(c, ax, yk, hA, AUTREY, -1, (-30, -30), ((gLx - 40 - ax) / uA, (g - 300 * 0.36 - yk) / uA))
        arm(c, ax, yk, hA, AUTREY, 1, (30, -30), ((gRx + 44 - ax) / uA, (g - 340 * 0.36 - yk) / uA))
    K.vvignette(c, 0.45)


def sh_cap(c, lt, dur, T):
    """line 7b: Autrey takes off the blue cap and looks at the grease smudge on top; push-in on the cap, gentle smile"""
    z = lerp(1.0, 1.18, ease_io(clamp(lt / dur)))
    cam = VCam(lerp(540, 560, ease_io(clamp(lt / dur))) + 3 * math.sin(lt), lerp(980, 1000, ease_io(clamp(lt / dur))), z)
    platform_rev(c, cam, T, work=1.0, warm=0.8)
    with vlayer(c, cam, 1.0):
        def blur_bg():
            pass
        h = 1450
        u = h / 90.0
        x, y = 560, 1720
        hold_y = -44
        person(c, AUTREY_NOCAP, x, y, h, T, facing=0.2, expr='tender', nod=1.0, look=-0.8, lhand=(-9, hold_y + 2), rhand=(9, hold_y),
               legs='stand', shadow=False)
        smile = ramp(lt, 0.8, 1.6)
        cap_prop(c, x + 4 * u, y + (hold_y - 3) * u, 3.3, -6, 1.0)
        for s in (-1, 1):
            c.drawCircle(x + s * 9 * u, y + hold_y * u + 2 * u, 3.0 * u, fillp(AUTREY['skin']))
            c.drawCircle(x + s * 9 * u, y + hold_y * u + 2 * u, 3.0 * u, strokep(INK, 4.5))
    K.vvignette(c, 0.4)


def sh_humble(c, lt, dur, T, dim=0.0):
    """line 8: close on Autrey, cap back on, a daughter on each side holding his hands; small shrug, modest smile"""
    cam = vcam(lt, dur, (540, 1170, 1.0), (540, 1140, 1.06), 'lin', 0.3, 9)
    platform_rev(c, cam, T, work=0.7, warm=1.0)
    with vlayer(c, cam, 1.0):
        g = 1520
        h = 1150
        u = h / 90.0
        ax = 540
        shrug = math.sin(math.pi * ramp(lt, 0.6, 1.5))
        g1x, g2x = ax + 345, ax - 345
        hy = -30 + 2 * shrug
        person(c, AUTREY, ax, g, h, T, facing=0.3, expr='humble', tilt=-5 * shrug + 2, lhand=(-18, hy), rhand=(18, hy), legs='stand')
        for sp, x, hh, col, f in ((GIRL2, g2x, 640, '#f2c14e', 0.45), (GIRL1, g1x, 680, '#3fb3a8', -0.45)):
            uk = hh / 90.0
            side = 1 if x < ax else -1
            tgt = ((ax + side * -18 * u - x) / uk, (g + hy * u - g) / uk)
            person(c, sp, x, g, hh, T, facing=f, expr='smile', look=0.8, lhand=tgt if side < 0 else (-14, -30), rhand=tgt if side > 0 else (14, -30),
                   tilt=-6 * side)
            beanie(c, x, g, hh, col, -6 * side)
    if dim > 0:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#000000', dim))
    K.vvignette(c, 0.4)


def sh_loop(c, lt, dur, T):
    """line 9: the warm image dims, match-cut to the dark track bed; accelerating push-in lands exactly on frame 1"""
    CUT = 0.42
    if lt < CUT:
        sh_humble(c, 2.4 + lt, 2.8, T, dim=0.75 * lt / CUT)
        return
    k = clamp((lt - CUT) / (dur - CUT))
    e = ease_in(k)
    lz = lerp(64, LZ0, ease_out(k))
    la = lerp(0.35, 1.0, ease_io(ramp(lt, 1.4, 2.6)))
    look = ease_io(ramp(lt, 0.8, 1.4))
    c0 = cam_hook(0.0)
    cam = VCam(lerp(600, c0.cx, e), lerp(980, c0.cy, e), lerp(0.88, c0.z, e))
    hook_view(c, cam, P_HOOK, T, lz, la, look, 0.0, mouth=0)
    if lt < CUT + 0.12:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#000000', 0.75 * (1 - (lt - CUT) / 0.12)))


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook, left of centre in the upper band (clear of the top-right UI)"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'A TRAIN', 'WAS COMING…'
    sz = 104
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 700 or sz <= 50:
            break
        sz -= 2
    cx, cy = 450, 300
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.05 * math.exp(-T * 6)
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
        x, y = 56, 462
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
T_LOOP = 31.05
SHOTS = [
    (0.0, 2.64, sh_hook), (2.64, 5.0, sh_fall), (5.0, 6.98, sh_tunnel), (6.98, 12.88, sh_girls), (12.88, 16.72, sh_shield),
    (16.72, 19.72, sh_train), (19.72, 21.40, sh_under), (21.40, 23.78, sh_relax), (23.78, 25.42, sh_after),
    (25.42, 28.60, sh_cap), (28.60, T_LOOP, sh_humble), (T_LOOP, 999, sh_loop),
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
    rng = np.random.default_rng(2007)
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

    def rewind(d=0.32, g=0.05):
        t = t_(d)
        x = norm(bp(rng.standard_normal(len(t)), 800, 6000)) * (0.4 + 0.6 * t / d)
        w = np.sin(2 * np.pi * np.cumsum(300 + 2600 * (t / d) ** 2) / SR) * 0.35
        return (x + w) * np.sin(np.pi * t / d) ** 1.5 * g

    def horn(d=0.9, g=0.12):
        """two-tone transit horn chord"""
        t = t_(d)
        x = np.zeros_like(t)
        for f in (311.0, 370.0, 466.0):
            ph = 2 * np.pi * f * t
            x += np.sign(np.sin(ph)) * 0.35 + np.sin(2 * ph) * 0.2
        x = lp(x, 1800)
        env = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.12)
        return norm(x) * env * g

    # continuous rail hum: low rumble + 60/120 Hz electric buzz; level follows the train's approach (equal at both loop ends)
    base = norm(lp(np.random.default_rng(5).standard_normal(n), 160)) * 0.6 + 0.25 * np.sin(2 * np.pi * 60 * tt) + \
        0.12 * np.sin(2 * np.pi * 120 * tt)
    hiss = norm(bp(np.random.default_rng(6).standard_normal(n), 1500, 5000)) * 0.15
    hum = norm(base + hiss)
    pts = [(0.0, 0.05), (2.6, 0.075), (2.75, 0.012), (4.95, 0.012), (5.0, 0.03), (6.98, 0.045), (7.0, 0.018), (10.5, 0.025),
           (12.88, 0.06), (16.72, 0.09), (19.7, 0.0), (21.4, 0.0), (23.78, 0.0), (T_LOOP + 0.42, 0.0), (T_LOOP + 0.5, 0.02),
           (TOTAL, 0.05)]
    lvl = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])
    fx += hum * uniform_filter1d(lvl, int(0.05 * SR))
    # quiet station room tone (no voices, no announcements)
    room = norm(bp(np.random.default_rng(8).standard_normal(n), 120, 900)) * 0.008
    rl = np.where((tt >= 2.64) & (tt < 5.0), 1.0, 0.0) + np.where((tt >= 6.98) & (tt < 12.88), 1.0, 0.0) + \
        np.where((tt >= 21.4) & (tt < T_LOOP + 0.42), 1.0, 0.0)
    fx += room * uniform_filter1d(rl, int(0.1 * SR))
    # horn blasts: the hook (t=0, also lands after "and said—" when the Short loops), the jump, the shielding
    K.place(fx, horn(1.1, 0.10), 0.02)
    K.place(fx, horn(0.7, 0.07), 11.95)
    K.place(fx, horn(1.4, 0.10), 14.6)
    # brake screech under line 5 and its pause
    t = t_(3.3)
    f = 2900 + 400 * np.sin(2 * np.pi * 3.3 * t) + 150 * np.sin(2 * np.pi * 11 * t)
    scr = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    scr = scr * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.7 * t))) + 0.3 * norm(bp(rng.standard_normal(len(t)), 2500, 6000))
    K.place(fx, fade(norm(scr) * 0.035, 0.4, 0.8), 16.4)
    # rumble + wheel clacks as the cars roll over (fills the 0.8 s pause, dies away as the train stops)
    t = t_(3.4)
    rum = norm(lp(rng.standard_normal(len(t)), 120)) * 0.8 + 0.3 * np.sin(2 * np.pi * 42 * t)
    K.place(fx, fade(norm(rum) * 0.22, 0.15, 0.9), 16.6)
    for k in range(14):
        tc = 16.72 + (k * 0.2) * (1 + 0.15 * k)
        if tc > 19.6:
            break
        tk = t_(0.12)
        clack = (np.sin(2 * np.pi * 95 * tk) * np.exp(-tk * 40) + 0.5 * norm(bp(rng.standard_normal(len(tk)), 600, 3000)) *
                 np.exp(-tk * 60))
        K.place(fx, clack * 0.12 * (1 - (tc - 16.72) / 3.2), tc)
    # under the stopped train: a faint hiss of air
    K.place(fx, fade(norm(bp(rng.standard_normal(int(1.6 * SR)), 2000, 7000)) * 0.008, 0.4, 0.8), 19.8)
    # rescue: soft relieved murmur (no words) and a little rustle under line 7
    mur = norm(bp(np.random.default_rng(12).standard_normal(int(5.0 * SR)), 200, 1200)) * 0.012
    K.place(fx, fade(mur, 0.8, 1.2), 22.4)
    # cut whooshes + rewind into the platform
    K.place(fx, rewind(0.34, 0.06), 2.56)
    for tc in CUTS:
        if tc in (2.64,):
            continue
        K.place(fx, whoosh(0.28, 0.025 if tc < 20 else 0.016), tc - 0.14)
    K.place(fx, whoosh(0.45, 0.05), 4.88)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-6 suspense (track bars 16-19 twice: lines 1-5) -> 6 tender (track 4: line 6) -> 7-9 lift (track 20-22:
    # lines 7-8) -> 9-11 suspense (track 16-18: line 9) so the loop back to bar 0 stays in the tense colour.
    segs = [(16 * B, 19 * B), (16 * B, 19 * B), (4 * B, 5 * B), (20 * B, 22 * B), (16 * B, 18 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.01)
    tt = np.arange(n) / K.SR
    # the suspense section is quieter than the rest: lift it under its stretches
    g_db = 5.0 * (np.clip((20.6 - tt) / 1.2, 0, 1) + np.clip((tt - 29.4) / 1.2, 0, 1))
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
