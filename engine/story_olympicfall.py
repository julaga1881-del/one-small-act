"""Short: "The Olympic Fall" (2026-12-olympic-fall). Rio 2016, women's 5000 m heat: New Zealand's Nikki Hamblin falls,
American Abbey D'Agostino trips over her, stops and helps her up; metres later Abbey's knee gives and Nikki holds back for
her; Abbey limps to the finish where Nikki waits to hug her; both later receive Fair Play awards.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_olympicfall.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. Plain singlets, blank bibs (no numbers, names, flags
or crests), a generic stadium with the crowd as coloured blobs, no rings, logos, mascots, scoreboards, clocks or lap counters,
plain trophies with no text. The second fall is gentle (she sinks to the track holding her knee); Nikki holds back and turns
to her, no second lift.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-olympic-fall')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-olympic-fall-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/4d72b276-3797-591e-8cb2-84912a1e661f/scratchpad/olympicfall/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 42.926 s (192 kHz mono); speech onsets re-measured in the wav, all within ~30 ms of timing.json.
# Tail so the video is 43.333 s = 52 beats at 72 BPM (13 bars): the music plan stays bar-aligned and loops on the bar.
B = 10 / 3
TOTAL_TARGET = 52 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 42.925521)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """re-chunk a few captions to the measured phrase onsets (keeps names together)"""
    keep = [cp for cp in V.caps if not (cp['start'] < 2.6 or 2.6 < cp['start'] < 11.0 or 28.2 < cp['start'] < 30.9 or 33.5 < cp['start'] < 36.5)]
    add = [
        dict(text='Get up,', start=0.20, end=0.70, speaker='ABBEY'),
        dict(text='get up,', start=0.70, end=1.08, speaker='ABBEY'),
        dict(text='we have to finish this!', start=1.08, end=2.58, speaker='ABBEY'),
        dict(text='Rio Olympics,', start=2.66, end=3.45, speaker='NARRATOR'),
        dict(text='2016.', start=3.45, end=4.85, speaker='NARRATOR'),
        dict(text="New Zealand's", start=5.18, end=5.92, speaker='NARRATOR'),
        dict(text='Nikki Hamblin', start=5.92, end=6.72, speaker='NARRATOR'),
        dict(text='fell mid-race,', start=6.72, end=7.90, speaker='NARRATOR'),
        dict(text='and American', start=7.90, end=8.85, speaker='NARRATOR'),
        dict(text="Abbey D'Agostino", start=8.85, end=9.77, speaker='NARRATOR'),
        dict(text='tripped right over her.', start=9.77, end=10.98, speaker='NARRATOR'),
        dict(text='Abbey limped', start=28.29, end=29.15, speaker='NARRATOR'),
        dict(text='all the way to the finish.', start=29.15, end=30.96, speaker='NARRATOR'),
        dict(text='I am so grateful', start=33.63, end=34.57, speaker='NIKKI'),
        dict(text='to Abbey for helping me.', start=34.57, end=36.48, speaker='NIKKI'),
    ]
    caps = sorted(keep + add, key=lambda cp: cp['start'])
    for cp in caps:
        cp['end'] = min(cp['end'], TOTAL - 0.05)
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'ABBEY': '#cfe0ff', 'NIKKI': '#ffe2b0'}

# ------------------------------------------------------------------ cast
ABBEY = dict(name='abbey', skin='#f2caa6', hair='pony', hair_col='#c89a58', top='vest', top_col='#1f3a72', trim='#d0353d',
             shorts='#1f3a72', pants='#1f3a72', shoes='#f4f4f4', seed=61, bib=True)
NIKKI = dict(name='nikki', skin='#eabf98', hair='pony', hair_col='#6a4428', top='vest', top_col='#1c1c22', shorts='#1c1c22',
             pants='#1c1c22', shoes='#d8dde2', seed=62, bib=True)
PACK_LOOKS = [('#8a5a3c', 'bun', '#1f1712', '#2e8b57', '#f2c230'), ('#f0cfae', 'pony', '#c9963a', '#e8742a', None),
              ('#5b3a26', 'buzz', '#120c09', '#c0392b', '#f4f1ea'), ('#e2b088', 'pony', '#2a1f19', '#7a2a8a', None),
              ('#b57c56', 'bun', '#1f1712', '#2a7fd0', '#f4f1ea'), ('#f0cfae', 'pony', '#7a4a26', '#f4f1ea', '#c0392b'),
              ('#6b4430', 'buzz', '#120c09', '#f2c230', '#2e8b57'), ('#e9bf98', 'bun', '#a0632c', '#3fb3a8', None)]


def pack_spec(i):
    sk, hr, hc, top, trim = PACK_LOOKS[i % len(PACK_LOOKS)]
    return dict(name='pack%d' % i, skin=sk, hair=hr, hair_col=hc, top='vest', top_col=top, trim=trim,
                shorts=shade(top, -0.35) if top != '#f4f1ea' else '#2a2a30', pants='#2a2a30', shoes='#f2f2f2', seed=70 + i,
                bib=True)


SPK = {'abbey': 'ABBEY', 'nikki': 'NIKKI'}
rig.EXPR['pain'] = (16, 0.5, 'squint', 'teeth')
rig.EXPR['wince'] = (14, 0.4, 'soft', 'flat')
rig.EXPR['brave'] = (14, 0.5, 'soft', 'smile')
rig.EXPR['grateful'] = (12, 0.6, 'soft', 'smile')
rig.EXPR['hug'] = (8, 0.4, 'closed', 'smile')
rig.EXPR['daze'] = (10, 0.3, 'dot', 'o')
rig.EXPR['urgent'] = (12, 0.9, 'dot', 'flat')
rig.EXPR['worried'] = (20, 1.0, 'dot', 'flat')
rig.EXPR['run'] = (-8, 0.0, 'dot', 'flat')


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    return V.mouth(spk, T) if spk else 0


# ------------------------------------------------------------------ posed figure (side view, any rotation)
def rotv(vx, vy, deg):
    r = math.radians(deg)
    return vx * math.cos(r) - vy * math.sin(r), vx * math.sin(r) + vy * math.cos(r)


def ik_pick(sx, sy, tx, ty, l1, l2, pref):
    """2-bone IK; of the two solutions take the joint lying furthest along pref (dx, dy)"""
    best = None
    for bend in (1, -1):
        (ex, ey), (hx, hy) = rig.ik(sx, sy, tx, ty, l1, l2, bend)
        sc = (ex - (sx + tx) / 2) * pref[0] + (ey - (sy + ty) / 2) * pref[1]
        if best is None or sc > best[0]:
            best = (sc, (ex, ey), (hx, hy))
    return best[1], best[2]


def W_of(P):
    """local rig coords (u, relative to the upright feet origin: hip at (0,-24)) -> world"""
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
    c.drawPath(pth, strokep(INK, 4.2 * u + sw * 1.6))
    c.drawPath(pth, strokep(skin, 4.2 * u))
    (ax, ay), (bx, by) = pts[0], pts[1]
    q = poly([(ax + up[0] * 3 * u, ay + up[1] * 3 * u), (lerp(ax, bx, 0.55), lerp(ay, by, 0.55))], False)
    c.drawPath(q, strokep(INK, 7.6 * u + sw * 1.4, cap='butt'))
    c.drawPath(q, strokep(spec['shorts'], 7.6 * u, cap='butt'))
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


def fig_arms(c, spec, P, sides=(-1, 1)):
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
        (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u, 13.2 * u, pw)
        c.drawPath(poly([(sx, sy), (ex, ey), (hx, hy)], False), strokep(INK, arm_w))
        c.drawCircle(hx, hy, 3.0 * u, fillp(spec['skin']))
        c.drawCircle(hx, hy, 3.0 * u, strokep(INK, sw * 0.8))
        out[s] = (hx, hy)
    return out


def fig_shadow(c, P, legs):
    if P.get('gy') is None:
        return
    u = P['h'] / 90.0
    W = W_of(P)
    xs = [P['x'], W(0, -72)[0]] + [pts[2][0] for _, pts in legs]
    x0, x1 = min(xs) - 10 * u, max(xs) + 10 * u
    c.drawOval(skia.Rect.MakeLTRB(x0, P['gy'] - 3.0 * u, x1, P['gy'] + 3.0 * u), fillp('#000000', 0.22))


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
                  mouth=mouth_of(spec, T) if mouth is None else mouth, tears=P.get('tears', False),
                  tear=P.get('tear', False), noblink=P.get('noblink', False))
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
    """keys: [(t, pose)] sorted; piecewise eased interpolation"""
    if t <= keys[0][0]:
        return dict(keys[0][1])
    for (ta, A), (tb, Bp) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            return lerp_pose(A, Bp, ease(clamp((t - ta) / max(tb - ta, 1e-6))))
    return dict(keys[-1][1])


def with_hands_world(P, hl=None, hr=None):
    """convert world hand targets to the pose's local frame (for clean interpolation)"""
    P = dict(P)
    if hl is not None:
        P['hl'] = to_local(P, *hl)
    if hr is not None:
        P['hr'] = to_local(P, *hr)
    return P


# ---- pose builders (d = +1 facing right, -1 facing left); feet in world coords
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
    """on one knee: front foot planted forward (d), back knee on the ground"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 13.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 12.5 * u, g), k2=(0.0, -1.0),
             f1=(x - d * 12.5 * u, g - 0.6 * u), k1=(0.0, 1.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def p_sit(x, g, h, d=1, lean=-6.0, **kw):
    """sitting on the track: front knee up, other leg out in front (legs drawn in front of the body)"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 4.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 15 * u, g), k2=(0.0, -1.0),
             f1=(x + d * 23 * u, g - 0.4 * u), k1=(0.0, -1.0), facing=0.5 * d, gy=g, legs_front=True, hl=(-15, -31),
             hr=(15, -31))
    P.update(kw)
    return P


def p_lie(x, g, h, d=1, **kw):
    """lying face-down-ish after a forward fall: head toward d, legs trailing"""
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 14 * u, rot=86 * d, hipw=2.5, f1=(x - d * 25 * u, g - 1.8 * u), k1=(0.0, -1.0),
             f2=(x - d * 23 * u, g - 4.5 * u), k2=(0.0, -1.0), facing=0.15 * d, tilt=-58 * d, gy=g)
    P.update(kw)
    hl = kw.get('hlw_', (x + d * 30 * u, g - 2.5 * u))
    hr = kw.get('hrw_', (x + d * 54 * u, g - 2.0 * u))
    P.pop('hlw_', None)
    P.pop('hrw_', None)
    return with_hands_world(P, hl, hr)


# ------------------------------------------------------------------ crowd / stadium images
SPEC_COLS = ['#7c6a8e', '#4f6b8a', '#8a5a4a', '#5f7a5a', '#9a7a4a', '#c8463c', '#a0555a', '#3f5f6a', '#e0b040', '#d9c9a0',
             '#2f7ab0', '#e07a3a', '#f4f1ea', '#3f8a5a']
SKINS = ['#e8c09a', '#c99470', '#8a5a3c', '#f0cfae', '#b57c56', '#6b4430']
SKY_HAZE = '#cfdde6'


def fan(c, x, y, s, T, seed, mode='idle', haze=0.0):
    """spectator, waist up (legs hidden by the row in front): waist at (x, y); s = px per unit; no signs or flags"""
    col = mix(SPEC_COLS[seed % len(SPEC_COLS)], SKY_HAZE, haze)
    sk = mix(SKINS[(seed * 7) % len(SKINS)], SKY_HAZE, haze * 0.8)
    bob = math.sin(T * 2.5 + seed) * 0.5 * s
    if mode == 'stand':
        bob -= 9 * s
    c.drawPath(rrect(x - 11 * s, y - 34 * s + bob, 22 * s, 36 * s, 8 * s), fillp(col))
    hy = y - 44 * s + bob
    c.drawCircle(x, hy, 9.5 * s, fillp(sk))
    hcol = ['#2a1f19', '#6a4a32', '#c9963a', '#1f1712', '#8a8a8a'][seed % 5]
    if seed % 4 == 0:
        hcol = SPEC_COLS[(seed + 3) % len(SPEC_COLS)]
    c.drawArc(skia.Rect.MakeLTRB(x - 10 * s, hy - 10.5 * s, x + 10 * s, hy + 2.5 * s), 180, 180, True, fillp(mix(hcol, SKY_HAZE, haze)))
    ph = seed * 1.7
    for k in (-1, 1):
        sx, sy = x + k * 10 * s, y - 28 * s + bob
        if mode == 'stand' and (seed + (k > 0)) % 3 == 0:
            hx, hy2 = x + k * 16 * s, y - 64 * s + bob + 3 * s * math.sin(ph)
        elif mode == 'stand':
            kk = 0.5 + 0.5 * math.sin(ph * 1.3)
            hx, hy2 = x + k * (2 + 5 * kk) * s, y - 36 * s + bob
        else:
            hx, hy2 = x + k * 12 * s, y - 6 * s + bob
        c.drawLine(sx, sy, hx, hy2, strokep(col, 5 * s))
        c.drawCircle(hx, hy2, 3 * s, fillp(sk))


STAND_W, STAND_H = 3600, 1700
STAND_Y0 = -900          # world y (depth-0.5 layer) of the image top


def make_stands(mode):
    surf = skia.Surface(STAND_W, STAND_H)
    c = surf.getCanvas()
    c.clear(hexc('#000000', 0))
    c.drawRect(skia.Rect.MakeWH(STAND_W, STAND_H), fillp(None, 1, shader=lin(0, 0, 0, STAND_H, ['#56606e', '#6f7782', '#59616c'])))
    rows = 21
    base = STAND_H - 60
    ys = []
    y = base
    for r in range(rows):
        s = 1.05 - 0.028 * r
        ys.append((y, s))
        y -= 74 * s
    for r in range(rows - 1, -1, -1):
        y, s = ys[r]
        haze = clamp(0.06 + r * 0.03, 0, 0.6)
        c.drawRect(skia.Rect.MakeLTRB(0, y - 74 * s, STAND_W, y), fillp(mix('#4a5260', SKY_HAZE, haze)))
        n = int(STAND_W / (27 * s))
        for k in range(n):
            sd = r * 389 + k * 7 + (5 if mode == 'stand' else 0) * 0
            if hash01(sd, 3) > 0.86:
                draw(c, rrect(k * 27 * s + 4 * s, y - 22 * s, 19 * s, 16 * s, 4 * s), mix('#3f6fb0', SKY_HAZE, haze), None, 0)
                continue
            fx = (k + 0.5) * 27 * s + 6 * s * (hash01(sd, 4) - 0.5)
            fan(c, fx, y - 8 * s, s * 0.95, 0.0, int(hash01(sd, 5) * 997), mode if hash01(sd, 6) < 0.85 else 'idle', haze)
        c.drawRect(skia.Rect.MakeLTRB(0, y - 10 * s, STAND_W, y), fillp(mix('#b9c0c6', SKY_HAZE, haze)))
        c.drawRect(skia.Rect.MakeLTRB(0, y, STAND_W, y + 3 * s), fillp(mix('#6f7780', SKY_HAZE, haze)))
    # aisles (stairs) every ~700 px
    for k in range(6):
        ax = 300 + k * 620
        c.drawPath(poly([(ax - 26, base), (ax + 26, base), (ax + 14, ys[-1][0] - 80), (ax - 14, ys[-1][0] - 80)]), fillp('#9aa2aa', 0.85))
        for r in range(rows):
            yy, s = ys[r]
            c.drawLine(ax - 24 * s, yy - 2, ax + 24 * s, yy - 2, strokep('#6f7780', 2))
    return surf.makeImageSnapshot()


STANDS = {'idle': make_stands('idle'), 'stand': make_stands('stand')}


def draw_stands(c, alpha_stand=0.0, dy=0.0):
    for k in range(-3, 6):
        x0 = k * STAND_W - 1200
        c.drawImage(STANDS['idle'], x0, STAND_Y0 + dy)
        if alpha_stand > 0:
            p = skia.Paint()
            p.setAlphaf(alpha_stand)
            c.drawImage(STANDS["stand"], x0, STAND_Y0 + dy - 2 * math.sin(alpha_stand * 3), skia.SamplingOptions(), p)


# ------------------------------------------------------------------ side-view stadium set (shots 1-3, 5, 6, 8, loop)
TRK_TOP, TRK_BOT = 1030, 1420
LANE_YS = [TRK_TOP + (TRK_BOT - TRK_TOP) * (k / 8.0) ** 1.25 for k in range(9)]
TRACK_COL = ['#b5503a', '#c45a40', '#c9603f']


def stadium(c, cam, T, crowd=0.0, warm=0.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 900, ['#8fbbe0', '#d4e6f2'])))
    with vlayer(c, cam, 0.2):
        glow(c, 900, -200, 700, '#fff4d8', 0.55 + 0.15 * warm)
    with vlayer(c, cam, 0.5):
        draw_stands(c, crowd, 0.0)
        # roof canopy (plain) with unlit floodlight boxes
        c.drawRect(skia.Rect.MakeLTRB(-6000, -2400, 9000, -880), fillp('#2c3440'))
        c.drawRect(skia.Rect.MakeLTRB(-6000, -900, 9000, -860), fillp('#454f5c'))
        for k in range(-12, 20):
            x = k * 420 + 100
            draw(c, rrect(x - 70, -850, 140, 44, 6), '#38414e', INK, 2)
            for j in range(4):
                c.drawCircle(x - 48 + j * 32, -828, 11, fillp('#e9eef4', 0.55))
    with vlayer(c, cam, 1.0):
        # padded barrier (plain), apron, track and lanes, inner kerb, infield
        c.drawRect(skia.Rect.MakeLTRB(-6000, 940, 9000, 1012), fillp(None, 1, shader=lin(0, 940, 0, 1012, ['#2f4f7a', '#24406a'])))
        c.drawRect(skia.Rect.MakeLTRB(-6000, 936, 9000, 946), fillp('#6d86a8'))
        c.drawRect(skia.Rect.MakeLTRB(-6000, 1010, 9000, TRK_BOT + 4), fillp(None, 1, shader=lin(0, 1010, 0, TRK_BOT, TRACK_COL)))
        for k in range(150):
            x = -3000 + k * 61 + 30 * hash01(k, 7)
            y = lerp(1015, TRK_BOT - 6, hash01(k, 8))
            w = (5 + 10 * hash01(k, 9)) * (0.6 + (y - 1010) / 400)
            c.drawOval(skia.Rect.MakeLTRB(x - w, y - w * 0.18, x + w, y + w * 0.18), fillp('#9a4230', 0.45))
        for k, y in enumerate(LANE_YS):
            c.drawRect(skia.Rect.MakeLTRB(-6000, y - 1.2 - k * 0.35, 9000, y + 1.2 + k * 0.35), fillp('#f6f1ea', 0.85))
        c.drawRect(skia.Rect.MakeLTRB(-6000, TRK_BOT + 4, 9000, TRK_BOT + 26), fillp('#e9e6df'))
        c.drawRect(skia.Rect.MakeLTRB(-6000, TRK_BOT + 22, 9000, TRK_BOT + 30), fillp('#9a9a94'))
        c.drawRect(skia.Rect.MakeLTRB(-6000, TRK_BOT + 30, 9000, 3200), fillp(None, 1, shader=lin(0, TRK_BOT, 0, 2200, ['#5f9a48', '#4a8238'])))
        for k in range(-30, 60):
            if k % 2:
                continue
            xa = k * 180
            c.drawPath(poly([(xa, TRK_BOT + 30), (xa + 180, TRK_BOT + 30), (xa + 300, 3200), (xa + 120, 3200)]), fillp('#ffffff', 0.06))
    if warm > 0:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(VW * 0.85, 300, 1300,
                                                                        [hexc('#ffc070', 0.22 * warm), hexc('#ffc070', 0)])))


def finish_line(c, x):
    """plain white line across all lanes (no text, no clock)"""
    c.drawPath(poly([(x - 16, TRK_BOT), (x + 16, TRK_BOT), (x + 70, TRK_TOP), (x + 54, TRK_TOP)]), fillp('#ffffff', 0.95))


# ------------------------------------------------------------------ runners
GR0 = 1360                 # near-lane ground (race shot)
LANE_G = [1360, 1318, 1282, 1250, 1222]


def draw_runner(c, spec, x, g, h, ph, T, amp=1.0, d=1, expr='run'):
    P = run_pose(x, g, h, ph, amp, d, expr=expr)
    draw_fig(c, spec, P, T, mouth=0)


def blurred(c, fn, rx, ry=0.1):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(rx, ry))
    c.saveLayer(None, p)
    fn()
    c.restore()


def soft_blur_layer(c, fn, r):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(r, r))
    c.saveLayer(None, p)
    fn()
    c.restore()


# ------------------------------------------------------------------ the open / loop set: Nikki down, Abbey kneeling
H0 = 560
U0 = H0 / 90.0
GY0, GYA = 1350, 1300
NIK_LIE = p_lie(330, GY0, H0, 1, expr='pain')
_nik_sh = W_of(NIK_LIE)(-11.5, -52)
A_KNEEL0 = p_kneel(600, GYA, H0, -1, lean=18, facing=-0.4, expr='urgent')
SHOULDER_TGT = (432, 1186)
REACH_TGT = (522, 1168)
A_KNEEL0 = with_hands_world(A_KNEEL0, SHOULDER_TGT, REACH_TGT)
A_KNEEL0['el'] = (-0.3, 1.0)
A_KNEEL0['er'] = (0.4, 1.0)


def bg_runners(c, cam, T, bgt):
    """a few runners blurring past in the outer lanes behind (seamless with bgt: bgt = T at the start, T - TOTAL at the end)"""
    with vlayer(c, cam, 1.0):
        def fn():
            for i, (lane, off, hh) in enumerate(((3, 0.0, 430), (2, 0.35, 450), (4, 0.8, 410), (3, 1.25, 430), (2, 1.6, 450))):
                span = 3400.0
                x = -900 + ((bgt * 1350.0 + off * 1350.0 * 1.0 + i * 37) % span)
                ph = (bgt + off) * 14.0
                draw_runner(c, pack_spec(i + 1), x, LANE_G[lane], hh, ph, T)
        blurred(c, fn, 18, 0.1)


def open_scene(c, cam, T, la, bgt, nik=None, abb=None, shake=0.0, crowd=0.0, warm=0.0):
    stadium(c, cam, T, crowd=crowd, warm=warm)
    bg_runners(c, cam, T, bgt)
    with vlayer(c, cam, 1.0):
        A = dict(abb or A_KNEEL0)
        N = dict(nik or NIK_LIE)
        if shake > 0 and abb is None:
            A['hlw'] = (SHOULDER_TGT[0] + 3 * shake * math.sin(T * 15), SHOULDER_TGT[1] + 5 * shake * math.sin(T * 15))
            A['hl'] = None
        draw_fig(c, ABBEY, A, T, arms=False)
        draw_fig(c, NIKKI, N, T)
        if abb is None and A.get('hlw'):
            A2 = dict(A)
            A2.pop('hl', None)
            fig_arms(c, ABBEY, A2)
        else:
            fig_arms(c, ABBEY, A)


def cam_open(lt):
    """first shot camera; lt = 0 is the exact loop landing framing"""
    e = ease_out(clamp(lt / 2.7))
    return VCam(lerp(498, 505, e) + 3 * math.sin(lt * 1.3), lerp(1122, 1118, e) + 2 * math.sin(lt * 1.1),
                lerp(1.5, 1.62, e))


def sh_open(c, lt, dur, T):
    """line 1: Nikki down on the track, Abbey on one knee with a hand on her shoulder; runners blur past behind"""
    cam = cam_open(lt)
    shake = ramp(lt, 0.15, 0.5) * (1 - ramp(lt, 2.2, 2.6))
    N = dict(NIK_LIE)
    lift = ease_io(ramp(lt, 1.6, 2.2))
    N['tilt'] = lerp(-58, -68, lift)
    N['expr'] = 'pain' if lift < 0.5 else 'wince'
    open_scene(c, cam, T, lt, T, nik=N, shake=shake)
    K.vvignette(c, 0.34)


# ------------------------------------------------------------------ bowl (establishing, line 2 start)
BOWL_CX, BOWL_CY = 540, 1000


def make_bowl():
    Wb, Hb = 3000, 2600
    ox, oy = 1500 - BOWL_CX, 1100 - BOWL_CY      # image offset: world (x, y) -> image (x + ox, y + oy)
    surf = skia.Surface(Wb, Hb)
    c = surf.getCanvas()
    c.clear(hexc('#000000', 0))
    c.translate(ox, oy)
    cx, cy = BOWL_CX, BOWL_CY
    # roof ring and outer wall
    c.drawOval(skia.Rect.MakeLTRB(cx - 1480, cy - 1000, cx + 1480, cy + 1200), fillp('#2c3440'))
    c.drawOval(skia.Rect.MakeLTRB(cx - 1380, cy - 900, cx + 1380, cy + 1100), fillp('#5a6370'))
    # stands: tiers of crowd dots between ellipses
    rng = np.random.default_rng(16)
    for i in range(60):
        k = i / 59.0
        rx = lerp(1340, 830, k)
        ry = lerp(860, 330, k)
        yoff = lerp(-130, -10, k)
        n = int(2 * math.pi * rx / 15)
        for j in range(n):
            th = 2 * math.pi * (j + 0.5 * (i % 2)) / n
            x = cx + rx * math.cos(th)
            y = cy + yoff + ry * math.sin(th)
            near = 0.5 + 0.5 * math.sin(th)
            rr = 4.5 + 4.5 * near
            col = SPEC_COLS[int(rng.integers(len(SPEC_COLS)))] if rng.random() < 0.9 else '#3f6fb0'
            c.drawCircle(x, y, rr, fillp(mix(col, '#9aa4ae', 0.25 * (1 - near))))
            c.drawCircle(x, y - rr * 0.9, rr * 0.55, fillp(mix(SKINS[int(rng.integers(len(SKINS)))], '#9aa4ae', 0.2 * (1 - near))))
    # barrier ring
    c.drawOval(skia.Rect.MakeLTRB(cx - 830, cy - 345, cx + 830, cy + 345), fillp('#2f4f7a'))
    # track
    c.drawOval(skia.Rect.MakeLTRB(cx - 800, cy - 318, cx + 800, cy + 318), fillp('#c45a40'))
    for k in range(9):
        f = k / 8.0
        rx, ry = lerp(790, 650, f), lerp(310, 236, f)
        c.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry - 6 * f, cx + rx, cy + ry - 6 * f), strokep('#f6f1ea', 2.2, 0.8))
    c.drawOval(skia.Rect.MakeLTRB(cx - 645, cy - 238, cx + 645, cy + 226), fillp('#e9e6df'))
    c.drawOval(skia.Rect.MakeLTRB(cx - 635, cy - 232, cx + 635, cy + 220), fillp('#5f9a48'))
    c.save()
    c.clipPath(oval(cx, cy - 6, 635, 226))
    for k in range(-8, 9):
        if k % 2 == 0:
            c.drawRect(skia.Rect.MakeLTRB(cx + k * 90, cy - 300, cx + k * 90 + 90, cy + 300), fillp('#ffffff', 0.07))
    c.restore()
    return surf.makeImageSnapshot(), ox, oy


BOWL = make_bowl()


def bowl_pos(th, lane):
    rx, ry = lerp(785, 660, lane / 8.0), lerp(305, 240, lane / 8.0)
    return BOWL_CX + rx * math.cos(th), BOWL_CY - 6 * lane / 8.0 + ry * math.sin(th)


def tiny_runner(c, x, y, s, ph, col, skin):
    """small far-away runner (legs + body + head), no detail"""
    for k, off in ((-1, 0), (1, math.pi)):
        a = 0.6 * math.sin(ph + off)
        c.drawLine(x, y - 12 * s, x + 9 * s * math.sin(a), y, strokep('#2a2a30', 2.8 * s))
    c.drawPath(rrect(x - 4 * s, y - 26 * s, 8 * s, 15 * s, 3 * s), fillp(col))
    c.drawCircle(x + 1 * s, y - 31 * s, 4.5 * s, fillp(skin))


def sh_bowl(c, lt, dur, T):
    """line 2a (Rio Olympics, 2016): wide over a generic stadium bowl, the pack on the near straight; replay look"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(540, 620, e), lerp(1080, 1230, e), lerp(0.82, 1.55, e))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#8fbbe0', '#d4e6f2'])))
    img, ox, oy = BOWL
    with vlayer(c, cam, 1.0):
        c.drawImage(img, -ox, -oy)
        # the pack on the near straight, moving right
        cols = [NIKKI['top_col'], ABBEY['top_col']] + [pack_spec(i)['top_col'] for i in range(1, 9)]
        sks = [NIKKI['skin'], ABBEY['skin']] + [pack_spec(i)['skin'] for i in range(1, 9)]
        base = math.radians(118) - lt * 0.13
        offs = [(0.0, 2.0), (0.03, 2.0), (-0.035, 3.2), (-0.07, 4.4), (-0.02, 5.6), (0.05, 3.6), (-0.1, 2.6), (0.08, 5.0),
                (-0.13, 4.0), (0.11, 2.8)]
        order = sorted(range(len(offs)), key=lambda i: offs[i][1], reverse=True)
        for i in order:
            dth, lane = offs[i]
            x, y = bowl_pos(base - dth, lane)
            tiny_runner(c, x, y, 1.0, T * 12 + i * 1.3, cols[i], sks[i])
    replay_grade(c, lt, T)


def replay_grade(c, lt, T, rewind=True):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#6f8fb0', 0.10))
    K.vvignette(c, 0.42)
    if rewind:
        rw = 1 - ramp(lt, 0.0, 0.35)
        if rw > 0:
            for k in range(16):
                y = (k * 131 + lt * 5200) % VH
                c.drawRect(skia.Rect.MakeLTRB(0, y, VW, y + 5 + 12 * hash01(k, 2)), fillp('#ffffff', 0.28 * rw))


# ------------------------------------------------------------------ the race replay (line 2b): fall, freeze on Abbey, trip
HR = 440
UR = HR / 90.0
V_R = 70 * UR              # px per race-second
CAD = 9.4
XN0 = 600                  # Nikki's x at r = 0 (fall start)
GAP_A = 42 * UR
R_TRIP = 0.25
T_FALL = 6.72


def race_r(T):
    if T < T_FALL:
        return T - T_FALL
    if T < 7.72:
        return 0.25 * (T - T_FALL)
    if T < 9.78:
        return 0.25 + 0.02 * (T - 7.72)
    return 0.2912 + 0.6 * (T - 9.78)


def r_to_T(r):
    if r < 0:
        return T_FALL + r
    if r < 0.25:
        return T_FALL + r / 0.25
    if r < 0.2912:
        return 7.72 + (r - 0.25) / 0.02
    return 9.78 + (r - 0.2912) / 0.6


def nikki_race(r):
    g = GR0
    u = UR
    if r <= 0:
        return run_pose(XN0 + V_R * r, g, HR, CAD * r, 1.0, 1, expr='run')
    x0 = XN0
    K0 = run_pose(XN0, g, HR, 0.0, 1.0, 1, expr='run')
    k1 = dict(K0, x=x0 + 9 * u, y=g - 21 * u, rot=30, f1=(x0 - 15 * u, g - 8 * u), f2=(x0 + 8 * u, g - 0.5 * u), k1=(1, 0.4),
              k2=(1, 0.0), hl=(16, -58), hr=(22, -52), expr='surprised', el=(0, 1), er=(0, 1))
    k2 = dict(k1, x=x0 + 15 * u, y=g - 16 * u, rot=62, f1=(x0 - 13 * u, g - 6 * u), f2=(x0 - 6 * u, g - 1 * u),
              hl=(20, -66), hr=(25, -60))
    lie = p_lie(x0 + 19 * u, g, HR, 1, expr='pain')
    return kf([(0.0, K0), (0.12, k1), (0.26, k2), (0.40, lie)], r, ease=lambda k: ease_in(k) * 0.5 + k * 0.5)


def abbey_x_run(r):
    return XN0 - GAP_A + V_R * r


def abbey_race(r):
    g = GR0 - 22
    u = UR
    if r <= R_TRIP:
        return run_pose(abbey_x_run(r), g, HR, CAD * r + 2.2, 1.0, 1, expr='run')
    xt = abbey_x_run(R_TRIP)
    K0 = run_pose(xt, g, HR, CAD * R_TRIP + 2.2, 1.0, 1, expr='run')
    k1 = dict(K0, x=xt + 22 * u, y=g - 30 * u, rot=36, f1=(xt - 6 * u, g - 8 * u), f2=(xt + 15 * u, g - 9 * u), k1=(1, 0.2),
              k2=(1, 0.0), hl=(18, -58), hr=(22, -53), expr='surprised', el=(0, 1), er=(0, 1))
    k2 = dict(k1, x=xt + 52 * u, y=g - 30 * u, rot=80, f1=(xt + 4 * u, g - 16 * u), f2=(xt + 9 * u, g - 21 * u),
              hl=(22, -68), hr=(26, -62))
    land = p_lie(xt + 82 * u, g, HR, 1, expr='pain', rot=94)
    settle = p_lie(xt + 85 * u, g, HR, 1, expr='daze', rot=88)
    return kf([(0.0, K0), (0.36, k1), (0.50, k2), (0.64, land), (0.85, settle)], r)


PACK = [(1, 62, 0.9, 1), (2, 112, 2.1, 2), (1, -104, 3.0, 3), (3, 88, 4.2, 4), (2, -140, 1.3, 5), (4, 150, 5.0, 6)]


def race_scene(c, cam, T, r, hl_n=0.0, hl_a=0.0):
    stadium(c, cam, T)
    with vlayer(c, cam, 1.0):
        items = []
        for lane, dx, ph0, i in PACK:
            x = XN0 + dx * UR + V_R * r + 6 * UR * math.sin(r * 0.7 + i)
            items.append((LANE_G[lane], 'pack', (pack_spec(i), x, HR * (1 - 0.05 * lane), CAD * r + ph0)))
        items.append((GR0 - 22, 'abbey', None))
        items.append((GR0, 'nikki', None))
        for g, kind, data in sorted(items, key=lambda q: q[0]):
            if kind == 'pack':
                sp, x, hh, ph = data
                draw_runner(c, sp, x, g, hh, ph, T)
            elif kind == 'abbey':
                P = abbey_race(r)
                if hl_a > 0:
                    highlight(c, P, hl_a, T)
                draw_fig(c, ABBEY, P, T)
            else:
                P = nikki_race(r)
                if hl_n > 0:
                    highlight(c, P, hl_n, T)
                draw_fig(c, NIKKI, P, T)


def highlight(c, P, a, T):
    """telestrator-style ring at the feet and a chevron above the head (no text)"""
    u = P['h'] / 90.0
    g = P.get('gy', P['y'] + 24 * u)
    k = ease_out(clamp(a))
    rx = 26 * u * (0.8 + 0.2 * k)
    c.drawOval(skia.Rect.MakeLTRB(P['x'] - rx, g - 6 * u, P['x'] + rx, g + 6 * u), strokep('#ffd23a', 1.4 * u, 0.95 * a))
    hx, hy = W_of(P)(0, -72)
    by = hy - 24 * u - 3 * u * math.sin(T * 6)
    draw(c, poly([(hx - 6 * u, by - 6 * u), (hx + 6 * u, by - 6 * u), (hx, by + 2 * u)]), '#ffd23a', INK, 0.6 * u, fa=a, sa=a)


def cam_race(T):
    r = race_r(T)
    rd = 0.9
    if r < 0:
        fx = XN0 + V_R * r
    elif r < rd:
        fx = XN0 + V_R * (r - r * r / (2 * rd))
    else:
        fx = XN0 + V_R * rd / 2
    base = (fx - 70, 1066, 1.18 + 0.07 * clamp((T - 5.18) / 1.6))
    fz = ease_io(ramp(T, 7.72, 8.75)) * (1 - ease_io(ramp(T, 9.62, 10.05)))
    ax = abbey_x_run(0.27) + 40
    tgt = (ax, 1080, 1.75)
    rel = ease_io(ramp(T, 9.62, 10.4))
    pile = (XN0 + 52 * UR, 1110, 1.2)
    cx = lerp(lerp(base[0], tgt[0], fz), pile[0], rel)
    cy = lerp(lerp(base[1], tgt[1], fz), pile[1], rel)
    z = lerp(lerp(base[2], tgt[2], fz), pile[2], rel)
    hb = 0.0
    if 7.72 < T < 9.78:
        for k in range(4):
            t0 = 7.9 + k * 0.62
            hb = max(hb, math.exp(-((T - t0) / 0.06) ** 2))
    return VCam(cx + 3 * math.sin(T * 0.9), cy + 2 * math.sin(T * 0.7), z * (1 + 0.012 * hb)), hb


def sh_race(c, lt, dur, T):
    cam, hb = cam_race(T)
    r = race_r(T)
    hl_n = ramp(T, 5.85, 6.05) * (1 - ramp(T, 6.75, 7.0))
    hl_a = ramp(T, 8.8, 9.0) * (1 - ramp(T, 9.7, 9.9))
    race_scene(c, cam, T, r, hl_n, hl_a)
    freeze = ramp(T, 7.72, 7.9) * (1 - ramp(T, 9.7, 9.85))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#6f8fb0', 0.10 + 0.08 * freeze))
    K.vvignette(c, 0.42 + 0.18 * freeze + 0.1 * hb)
    rw = 1 - ramp(lt, 0.0, 0.2)
    if rw > 0:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#ffffff', 0.25 * rw))


# ------------------------------------------------------------------ line 3: Abbey gets up and pulls Nikki to her feet


def line3_poses(lt):
    """returns (Abbey pose, Nikki pose): Abbey hooks Nikki's arm and pulls; Nikki grips Abbey's forearm"""
    u = U0
    a_sit = p_sit(860, GYA, H0, -1, lean=-8, facing=-0.45, expr='daze', hl=(-16, -30), hr=(17, -26))
    a_kneel = p_kneel(815, GYA, H0, -1, lean=14, facing=-0.45, expr='concerned')
    a_stand = p_stand(790, GYA, H0, -1, rot=6, facing=-0.45, expr='determined')
    a_bend = p_stand(730, GYA, H0, -1, rot=45, facing=-0.4, expr='determined', y=GYA - 22 * u, f1=(730 + 7 * u, GYA),
                     f2=(730 - 7 * u, GYA))
    a_pull = p_stand(805, GYA, H0, -1, rot=10, facing=-0.4, expr='determined', y=GYA - 23.5 * u, f1=(805 + 9 * u, GYA),
                     f2=(805 - 6 * u, GYA))
    a_up = p_stand(800, GYA, H0, -1, rot=0, facing=-0.4, expr='smile')
    A = kf([(0.0, a_sit), (0.5, a_kneel), (1.0, a_stand), (1.4, a_bend), (2.0, a_pull), (2.75, a_up)], lt)
    n_lie = dict(NIK_LIE, expr='pain')
    n_look = dict(NIK_LIE, expr='wince', tilt=-66)
    n_push = p_lie(370, GY0, H0, 1, rot=50, y=GY0 - 15 * u, expr='strain', f1=(370 - 22 * u, GY0 - 1 * u),
                   f2=(370 - 12 * u, GY0), k2=(0.3, -1.0), hrw_=(500, GY0 - 1 * u), hlw_=(380, GY0 - 2 * u))
    n_kneel = p_kneel(455, GY0, H0, 1, lean=14, expr='strain')
    n_stand = p_stand(475, GY0, H0, 1, rot=0, expr='wince')
    N = kf([(0.0, n_lie), (1.0, n_lie), (1.4, n_look), (1.75, n_push), (2.2, n_kneel), (2.8, n_stand)], lt)
    # grab point on Nikki's upper arm: on the top side while she lies, the front side once she is up
    up = clamp(1 - N.get('rot', 0.0) / 86.0)
    G = W_of(N)(lerp(-8, 8, up), -47)
    grab = ease_io(ramp(lt, 1.05, 1.4))
    dl = A.get('hl', (-15, -31))
    tl = to_local(A, *G)
    A['hl'] = (lerp(dl[0], tl[0], grab), lerp(dl[1], tl[1], grab))
    A['hr'] = (lerp(A.get('hr', (15, -31))[0], 17, grab), lerp(A.get('hr', (15, -31))[1], -28, grab))
    A['el'] = (-0.2, 1.0)
    # Nikki grips Abbey's forearm with her front hand once she pushes up
    ash = W_of(A)(-11.5, -52)
    F = (lerp(ash[0], G[0], 0.62), lerp(ash[1], G[1], 0.62) + 4)
    hold = ease_io(ramp(lt, 1.6, 1.95))
    if hold > 0:
        dr = N.get('hr', (15, -31))
        tr = to_local(N, *F)
        N['hr'] = (lerp(dr[0], tr[0], hold), lerp(dr[1], tr[1], hold))
        N['er'] = (0.3, 1.0)
    return A, N


def sh_up(c, lt, dur, T):
    """line 3: Abbey rises first, takes Nikki's hand and pulls her up; slow push-in, warm rim light"""
    cam = vcam(lt, dur, (580, 1080, 1.12), (600, 1060, 1.2), 'io', 0.5, 3)
    stadium(c, cam, T, warm=1.0)
    bg_runners(c, cam, T, T)
    A, N = line3_poses(lt)
    with vlayer(c, cam, 1.0):
        draw_fig(c, ABBEY, A, T, arms=False)
        draw_fig(c, NIKKI, N, T)
        fig_arms(c, ABBEY, A)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ line 4: close two-shot, Nikki: "Yup, you're right..."
H4 = 1000
U4 = H4 / 90.0
G4 = 1960


def person_front(c, spec, x, y, h, T, **st):
    st.setdefault('mouth', mouth_of(spec, T))
    draw_person(c, spec, x, y, h, st, T)


def blurred_stadium(c, cam, T, r=10, crowd=0.0):
    soft_blur_layer(c, lambda: stadium(c, cam, T, crowd=crowd), r)


def sh_two(c, lt, dur, T):
    run = ease_io(ramp(lt, 2.05, 2.5))
    mv = max(0.0, lt - 2.05)
    dx = 300 * mv * mv / (2 * 1.0) if mv < 1.0 else 150 + 300 * (mv - 1.0)
    cam = VCam(540 + dx * 0.85 + 4 * math.sin(lt * 0.9), 1410 + 3 * math.sin(lt * 0.7), lerp(1.0, 1.04, lt / dur))
    bg = VCam(700 + lt * 60 + dx * 0.6, 760, 1.35)
    blurred_stadium(c, bg, T, 9)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#ffffff', 0.06))
    nod = 0.7 * math.sin(math.pi * clamp((lt - 0.0) / 0.35)) if lt < 0.35 else 0.0
    wipe = ease_io(ramp(lt, 0.55, 0.8)) * (1 - ease_io(ramp(lt, 1.15, 1.4)))
    with vlayer(c, cam, 1.0):
        xn, xa = 345 + dx, 775 + dx
        legs = 'walk' if run > 0.3 else 'stand'
        ph = mv * 13
        fac_n = lerp(0.45, 0.7, run)
        fac_a = lerp(-0.4, 0.7, run)
        jog = (lambda s: (s * 14 + 6 * math.sin(ph + (s > 0) * math.pi), -38)) if run > 0.3 else None
        lh = None if wipe > 0 else ((-15, -31) if not jog else jog(-1))
        rh = (15, -31) if not jog else jog(1)
        person_front(c, NIKKI, xn, G4 - (abs(math.sin(ph)) * 8 if legs == 'walk' else 0), H4, T, facing=fac_n,
                     expr='determined' if lt > 1.3 else 'wince', nod=nod, lhand=lh, rhand=rh, legs=legs, phase=ph,
                     tear=lt < 1.3, sweat=True)
        if wipe > 0:       # wipe drawn over the face: short, round motion, elbow out and down
            u4 = U4
            sx, sy = xn - 11.5 * u4, G4 - 52 * u4
            tx = lerp(xn - 15 * u4, xn - 7.5 * u4 + 1.2 * u4 * math.sin(lt * 18), wipe)
            ty = lerp(G4 - 31 * u4, G4 - 66 * u4 + 1.0 * u4 * math.cos(lt * 18), wipe)
            (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u4, 13.2 * u4, (-1.0, 0.7))
            c.drawPath(poly([(sx, sy), (ex, ey), (hx, hy)], False), strokep(INK, clamp(u4 * 1.25, 2.0, 6.5)))
            c.drawCircle(hx, hy, 3.0 * u4, fillp(NIKKI['skin']))
            c.drawCircle(hx, hy, 3.0 * u4, strokep(INK, 4.2))
        a_l = (lerp(-24, -14, run), lerp(-50, -38, run)) if run < 0.3 else jog(-1)
        person_front(c, ABBEY, xa, G4 - (abs(math.sin(ph + 1)) * 8 if legs == 'walk' else 0), H4, T, facing=fac_a,
                     expr='smile' if lt < 2.0 else 'determined', lhand=a_l, rhand=(15, -31) if run < 0.3 else jog(1),
                     legs=legs, phase=ph + 1.0)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ line 5: Abbey's knee gives; she sinks to the track
H5 = 480
U5 = H5 / 90.0
G5A, G5N = 1360, 1318
XA5 = 300


def integ(fn, t, dt=1 / 120.0):
    n = int(t / dt)
    s = sum(fn(k * dt) for k in range(n)) * dt
    return s + fn(n * dt) * (t - n * dt)


def a5_speed(t):
    return 50 * U5 * (1 - 0.45 * ease_io(ramp(t, 1.0, 1.7))) * (1 - ease_io(ramp(t, 2.6, 3.35)))


def a5_limp(t):
    return ease_io(ramp(t, 1.0, 1.6))


def abbey5(lt):
    u = U5
    t_stop = 3.35
    if lt <= t_stop:
        x = XA5 + integ(a5_speed, lt)
        ph = integ(lambda t: 8.0 * (0.35 + 0.65 * a5_speed(t) / (50 * u)), lt)
        lp = a5_limp(lt)
        amp = 0.75 * (1 - 0.5 * lp) * (1 - 0.6 * ramp(lt, 2.6, 3.35))
        P = run_pose(x, G5A, H5, ph, amp, 1, expr='wince' if lp > 0.3 else 'run')
        dip = 2.6 * u * max(0.0, math.sin(ph)) * lp
        P['y'] += dip
        P['rot'] += 5 * lp * math.sin(ph)
        if lp > 0:
            P['hr'] = (lerp(P['hr'][0], 9, 0.8 * lp), lerp(P['hr'][1], -18, 0.8 * lp))
            P['expr'] = 'pain' if lt > 2.6 else 'wince'
        return P
    xs = XA5 + integ(a5_speed, t_stop)
    k0 = abbey5(t_stop - 1e-4)
    knee = (xs + 9 * u, G5A - 16 * u)
    k1 = p_stand(xs + 2 * u, G5A, H5, 1, rot=26, y=G5A - 21 * u, f1=(xs - 4 * u, G5A), f2=(xs + 7 * u, G5A), expr='pain')
    k1 = with_hands_world(k1, (xs + 7 * u, G5A - 13 * u), (xs + 9 * u, G5A - 15 * u))
    k2 = p_kneel(xs + 3 * u, G5A, H5, 1, lean=14, expr='pain')
    k2 = with_hands_world(k2, (xs + 13 * u, G5A - 12 * u), (xs + 15 * u, G5A - 13 * u))
    k3 = p_sit(xs + 4 * u, G5A, H5, 1, lean=-4, expr='pain')
    k3 = with_hands_world(k3, (xs + 12 * u, G5A - 16 * u), (xs + 14 * u, G5A - 18 * u))
    return kf([(t_stop, k0), (3.7, k1), (4.0, k2), (4.4, k3)], lt)


def nikki5_x(lt):
    return XA5 + 16 * U5 + 52 * U5 * lt


def sh_knee(c, lt, dur, T):
    """line 5: running side by side; Abbey's stride falters, she holds her knee and sinks to the track"""
    u = U5
    A = abbey5(lt)
    ax = A['x']
    shake = ramp(lt, 3.3, 3.45) * math.exp(-max(0.0, lt - 3.45) * 2.5)
    cam = VCam(ax + 110 + 10 * shake * math.sin(lt * 47), 1120 + 7 * shake * math.sin(lt * 39),
               1.36 + 0.08 * ease_io(ramp(lt, 2.8, 4.2)))
    stadium(c, cam, T)
    with vlayer(c, cam, 1.0):
        ph = 8.2 * lt + 1.0
        draw_fig(c, NIKKI, run_pose(nikki5_x(lt), G5N, H5, ph, 0.78, 1, expr='run'), T)
        draw_fig(c, ABBEY, A, T)
    K.vvignette(c, 0.3 + 0.08 * ramp(lt, 3.0, 3.6))


# ------------------------------------------------------------------ line 6: Nikki holds back, turns, crouches toward her
XA6 = 400
U6 = U5


def abbey_sit6(x, T, lt=0.0):
    u = U6
    P = p_sit(x + 4 * u, G5A, H5, 1, lean=-4, expr='pain')
    return with_hands_world(P, (x + 12 * u, G5A - 16 * u), (x + 14 * u, G5A - 18 * u))


def nikki6(lt):
    """slows and stops (0-0.8), turns back toward Abbey (0.8-1.25), steps back leaning in with a hand out (1.25-2.0),
    then crouches toward her, hand reaching, worried (2.0-2.6). No lift."""
    u = U6
    g = G5N
    x_stop = XA6 + 92 * u
    if lt < 0.8:
        k = lt / 0.8
        x = lerp(XA6 + 62 * u, x_stop, 1 - (1 - k) ** 2)
        amp = 0.78 * (1 - k) + 0.05
        ph = 8.2 * (lt - lt * lt / (2 * 0.8 * 1.2)) + 2.0
        return run_pose(x, g, H5, ph, amp, 1, expr='run' if lt < 0.45 else 'concerned')
    st_r = p_stand(x_stop, g, H5, 1, expr='concerned', facing=0.5, hl=(-14, -33), hr=(14, -33))
    look = p_stand(x_stop - 1 * u, g, H5, -1, rot=6, expr='worried', facing=-0.6, hl=(-20, -40), hr=(13, -32))
    if lt < 1.25:
        return kf([(0.8, nikki6(0.7999)), (0.95, st_r), (1.25, look)], lt)
    x_back = XA6 + 52 * u
    if lt < 2.0:
        k = ease_io(ramp(lt, 1.25, 2.0))
        x = lerp(x_stop - 1 * u, x_back, k)
        P = run_pose(x, g, H5, 7.0 * (lt - 1.25), 0.32 * math.sin(math.pi * k) + 0.03, -1, lean=4,
                     expr='worried', facing=-0.6)
        P['rot'] = -lerp(6, 14, k)
        P['hl'] = (lerp(-20, -26, k), lerp(-40, -45, k))
        P['hr'] = (13, -31)
        P['el'] = (0.0, 1.0)
        return P
    kn = p_kneel(x_back - 2 * u, g, H5, -1, lean=24, expr='worried', facing=-0.6, hl=(-27, -44), hr=(12, -30),
                 el=(0.0, 1.0))
    P = kf([(2.0, nikki6(1.9999)), (2.6, kn)], lt)
    if lt > 2.6:
        P['hl'] = (-27 + 1.0 * math.sin(lt * 3), -44 + 0.8 * math.sin(lt * 2.3))
    return P


def sh_hold(c, lt, dur, T):
    """line 6: Nikki, a few steps ahead, slows, stops, turns back and crouches toward Abbey, hand out"""
    u = U6
    cam = vcam(lt, dur, (XA6 + 60 * u, 1125, 1.12), (XA6 + 44 * u, 1130, 1.24), 'io', 0.5, 6)
    stadium(c, cam, T)
    with vlayer(c, cam, 1.0):
        N = nikki6(lt)
        draw_fig(c, NIKKI, N, T)
        draw_fig(c, ABBEY, abbey_sit6(XA6, T), T)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ line 7: close on Abbey: "Keep going, keep going."
H7 = 1250
U7 = H7 / 90.0
G7 = 1930


def abbey7(lt):
    u = U7
    x = 420
    sit = p_sit(x, G7, H7, 1, lean=-4, facing=0.3, expr='brave')
    sit = with_hands_world(sit, (x + 12 * u, G7 - 16 * u), None)
    wave = ease_io(ramp(lt, 0.0, 0.25)) * (1 - ease_io(ramp(lt, 1.35, 1.6)))
    hr = (lerp(15, 25 + 3 * math.sin(lt * 10), wave), lerp(-31, -62 + 5 * math.sin(lt * 10), wave))
    sit['hr'] = hr
    up = p_kneel(x + 2 * u, G7, H7, 1, lean=12, facing=0.3, expr='brave')
    up = with_hands_world(up, (x + 12 * u, G7 - 14 * u), (x - 8 * u, G7 - 1 * u))
    if lt < 1.45:
        return sit
    return kf([(1.45, sit), (2.1, up)], lt)


def sh_wave(c, lt, dur, T):
    u = U7
    rise = ease_io(ramp(lt, 1.45, 2.0))
    cam = VCam(560 + 4 * math.sin(lt * 0.9), lerp(1385, 1290, rise) + 3 * math.sin(lt * 0.7), lerp(1.0, 1.05, lt / dur))
    bg = VCam(1150 + lt * 20, 900, 1.6)

    def back():
        stadium(c, bg, T)
        with vlayer(c, bg, 1.0):
            hes = lt < 0.95
            if hes:
                P = p_stand(1390, 1318, 480, -1, expr='concerned', facing=-0.5)
                P['hl'] = (-15 - 4 * math.sin(lt * 5), -33)
            else:
                k = lt - 0.95
                P = run_pose(1390 + 330 * k * k / 0.6 if k < 0.3 else 1390 + 50 + 330 * (k - 0.3), 1318, 480, 9 * k + 1.0,
                             clamp(k / 0.3) * 0.9 + 0.05, 1, expr='determined')
                if k < 0.12:
                    P['facing'] = lerp(-0.5, 0.6, k / 0.12)
            draw_fig(c, NIKKI, P, T)
    soft_blur_layer(c, back, 7)
    with vlayer(c, cam, 1.0):
        draw_fig(c, ABBEY, abbey7(lt), T)
    K.vvignette(c, 0.32)


# ------------------------------------------------------------------ line 8: Abbey limps to the finish; Nikki waits; hug
H8 = 440
U8 = H8 / 90.0
G8 = 1355
XA8 = 0
XFIN = XA8 + 98 * U8
XN8 = XA8 + 150 * U8
T_HUG = 4.05


def a8_x(lt):
    return XA8 + 30 * U8 * lt if lt < T_HUG - 0.35 else XA8 + 30 * U8 * (T_HUG - 0.35) + 30 * U8 * 0.35 * ease_out(
        clamp((lt - (T_HUG - 0.35)) / 0.35))


def hug_poses(xa, xn, g, h, T, k=1.0, expr_a='hug', expr_n='grateful', tears=True):
    u = h / 90.0
    A = p_stand(xa, g, h, 1, rot=5, facing=0.4, expr=expr_a, tilt=4)
    N = p_stand(xn, g + 2, h, -1, rot=5, facing=-0.35, expr=expr_n, tilt=-4, tears=tears)
    A = with_hands_world(A, (xn + 15.5 * u, g - 46 * u), (xn + 14.5 * u, g - 37 * u))
    N = with_hands_world(N, (xa - 15.5 * u, g - 48 * u), (xa - 13.5 * u, g - 33 * u))
    A['el'] = (0.2, 1.0)
    A['er'] = (0.2, 1.0)
    N['el'] = (-0.2, 1.0)
    N['er'] = (-0.2, 1.0)
    return A, N


def limp_pose(x, g, h, lt, rate=6.5, amp=0.42):
    u = h / 90.0
    ph = lt * rate
    P = run_pose(x, g, h, ph, amp * (1 - 0.35 * (math.sin(ph) > 0)), 1, lean=3, expr='brave')
    P['y'] += 2.4 * u * max(0.0, math.sin(ph))
    P['rot'] += 4 * math.sin(ph)
    P['hr'] = (8, -20)
    return P


def sh_finish(c, lt, dur, T):
    """line 8: wide tracking: Abbey limping alone down the straight, the crowd rising; Nikki waiting past the finish line"""
    u = U8
    xa = a8_x(lt)
    hugk = ease_io(ramp(lt, T_HUG - 0.3, T_HUG + 0.3))
    settle = ease_io(ramp(lt, 3.2, 4.4))
    mid = (xa + XN8) / 2
    cam = VCam(lerp(xa + 90, mid, settle) + 4 * math.sin(lt * 0.9), lerp(1120, 1130, settle) + 3 * math.sin(lt * 0.7), lerp(1.22, 1.5, settle))
    crowd = ease_io(ramp(lt, 1.6, 3.4))
    stadium(c, cam, T, crowd=crowd)
    with vlayer(c, cam, 1.0):
        finish_line(c, XFIN)
        open_a = ease_io(ramp(lt, 2.4, 2.9))
        xn = XN8 - 5 * u * ease_io(ramp(lt, 3.3, 3.9))
        if hugk <= 0:
            N = p_stand(xn, G8 + 2, H8, -1, facing=-0.55, expr='concerned' if lt < 2.6 else 'tender')
            N['hl'] = (lerp(-15, -27, open_a), lerp(-31, -50, open_a))
            N['hr'] = (lerp(15, 24, open_a), lerp(-31, -48, open_a))
            A = limp_pose(xa, G8, H8, lt)
            draw_fig(c, ABBEY, A, T)
            draw_fig(c, NIKKI, N, T)
        else:
            hA, hN = hug_poses(xn - 27 * u, xn, G8, H8, T, expr_n='tender', tears=False)
            A0 = limp_pose(xa, G8, H8, T_HUG - 0.3)
            N0 = p_stand(xn, G8 + 2, H8, -1, facing=-0.55, expr='tender', hl=(-27, -50), hr=(24, -48))
            A = lerp_pose(A0, hA, hugk)
            N = lerp_pose(N0, hN, hugk)
            draw_fig(c, ABBEY, A, T, arms=False)
            draw_fig(c, NIKKI, N, T, arms=False)
            fig_arms(c, ABBEY, A)
            fig_arms(c, NIKKI, N)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ line 9: close on the hug, Nikki: "I am so grateful..."
H9 = 1150
U9 = H9 / 90.0
G9 = 2050


def sh_hug(c, lt, dur, T):
    u = U9
    cam = vcam(lt, dur, (560, 1340, 1.0), (585, 1240, 1.07), 'io', 0.4, 9)
    bg = VCam(1500 - lt * 25, 760 - lt * 30, 1.5)
    soft_blur_layer(c, lambda: stadium(c, bg, T, crowd=1.0), 10)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(820, 500, 1100, [hexc('#ffd9a0', 0.22), hexc('#ffd9a0', 0)])))
    with vlayer(c, cam, 1.0):
        xn = 700
        A, N = hug_poses(xn - 24 * u, xn, G9, H9, T, expr_a='hug', expr_n='grateful', tears=True)
        draw_fig(c, ABBEY, A, T, arms=False)
        draw_fig(c, NIKKI, N, T, arms=False)
        fig_arms(c, ABBEY, A)
        fig_arms(c, NIKKI, N)
    K.vvignette(c, 0.34)


# ------------------------------------------------------------------ line 10: plain trophies, then match-cut back to t = 0
H10 = 1350
U10 = H10 / 90.0
G10 = 2240


def trophy(c, x, y, s):
    """small plain gold cup on a dark base (no text, no emblem); (x, y) = where the hands hold the stem"""
    sw = 3.2 * s
    draw(c, rrect(x - 26 * s, y + 18 * s, 52 * s, 20 * s, 4 * s), '#3a2e2a', INK, sw)
    draw(c, rrect(x - 7 * s, y - 8 * s, 14 * s, 28 * s, 3 * s), '#d9a92e', INK, sw)
    p = skia.Path()
    p.moveTo(x - 30 * s, y - 70 * s)
    p.lineTo(x + 30 * s, y - 70 * s)
    p.cubicTo(x + 30 * s, y - 30 * s, x + 14 * s, y - 12 * s, x, y - 10 * s)
    p.cubicTo(x - 14 * s, y - 12 * s, x - 30 * s, y - 30 * s, x - 30 * s, y - 70 * s)
    p.close()
    c.save()
    c.clipPath(p, doAntiAlias=True)
    c.drawPaint(fillp(None, 1, shader=lin(x - 30 * s, 0, x + 30 * s, 0, ['#f6d76a', '#e0b13a', '#b8861f'])))
    c.drawRect(skia.Rect.MakeLTRB(x - 20 * s, y - 68 * s, x - 13 * s, y - 20 * s), fillp('#fff4c0', 0.6))
    c.restore()
    c.drawPath(p, strokep(INK, sw))
    for k in (-1, 1):
        c.drawArc(skia.Rect.MakeLTRB(x + k * 30 * s - 12 * s, y - 64 * s, x + k * 30 * s + 12 * s, y - 38 * s),
                  -90 if k > 0 else 90, 180, False, strokep(INK, sw * 2.2))
        c.drawArc(skia.Rect.MakeLTRB(x + k * 30 * s - 12 * s, y - 64 * s, x + k * 30 * s + 12 * s, y - 38 * s),
                  -90 if k > 0 else 90, 180, False, strokep('#e0b13a', sw * 1.1))
    c.drawOval(skia.Rect.MakeLTRB(x - 30 * s, y - 75 * s, x + 30 * s, y - 65 * s), fillp('#8a6416'))
    c.drawOval(skia.Rect.MakeLTRB(x - 30 * s, y - 75 * s, x + 30 * s, y - 65 * s), strokep(INK, sw * 0.8))


def award_bg(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#3a2f45', '#6a4a52', '#2f2a3a'])))
    with vlayer(c, cam, 0.4):
        for k in range(22):
            x = -300 + 1700 * hash01(k, 3)
            y = 100 + 1500 * hash01(k, 4)
            r = 40 + 90 * hash01(k, 5)
            col = ['#ffd9a0', '#ffe9c8', '#f0b070', '#c8d8ff'][k % 4]
            c.drawCircle(x, y, r, fillp(col, 0.10 + 0.12 * hash01(k, 6) + 0.03 * math.sin(T * 1.5 + k), blur=10))
    glow(c, 540, 700, 900, '#ffd9a0', 0.25)


def awards_view(c, cam, T, lt):
    award_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        u = U10
        for spec, x, fac in ((NIKKI, 330, 0.25), (ABBEY, 770, -0.25)):
            person_front(c, spec, x, G10, H10, T, facing=fac, expr='happy' if lt > 0.6 else 'smile', lhand=(-4, -44),
                         rhand=(4, -44), legs='stand', mouth=0)
            trophy(c, x, G10 - 44 * u, 2.6)
            for s in (-1, 1):       # fingers over the stem
                hx, hy = x + s * 4 * u, G10 - 44 * u
                c.drawCircle(hx, hy, 3.0 * u, fillp(spec['skin']))
                c.drawCircle(hx, hy, 3.0 * u, strokep(INK, 4))
        tw = 0.5 + 0.5 * math.sin(T * 5)
        for k, (sx, sy) in enumerate(((330 - 7 * u, G10 - 60 * u), (770 + 7 * u, G10 - 59 * u))):
            a = clamp(math.sin(T * 3 + k * 2)) * 0.9
            c.drawLine(sx - 3 * u * a, sy, sx + 3 * u * a, sy, strokep('#fff6d0', 0.8 * u, a))
            c.drawLine(sx, sy - 3 * u * a, sx, sy + 3 * u * a, strokep('#fff6d0', 0.8 * u, a))


WHIP0, WHIP1 = 3.55, 3.85        # within line 10's shot (starts 36.6)
T10 = 36.6


def loop_poses(Tl):
    """the loop return in the open set; Tl = T - TOTAL (<= 0); ends exactly on the t = 0 poses"""
    lt = Tl + (TOTAL - (T10 + WHIP0))       # time since the whip started
    # Nikki: last part of the fall, landing at ~0.45 s
    n_fall = dict(p_lie(330 - 14 * U0, GY0, H0, 1, rot=48, y=GY0 - 18 * U0, expr='surprised', f1=(330 - 34 * U0, GY0 - 6 * U0),
                        f2=(330 - 27 * U0, GY0 - 2 * U0)))
    N = kf([(0.0, n_fall), (0.45, dict(NIK_LIE, expr='pain'))], lt, ease=ease_in)
    a_roll = p_lie(700, GYA, H0, 1, rot=72, expr='daze')
    a_sit = p_sit(735, GYA, H0, -1, lean=-8, facing=-0.45, expr='daze', hl=(-16, -30), hr=(17, -26))
    a_kneel = dict(A_KNEEL0)
    a_kneel_open = with_hands_world(dict(A_KNEEL0), (A_KNEEL0['x'] - 150, A_KNEEL0['y'] - 40), (A_KNEEL0['x'] - 60, A_KNEEL0['y'] - 30))
    A = kf([(0.0, a_roll), (0.55, a_sit), (1.25, a_kneel_open), (2.0, a_kneel)], lt)
    A['expr'] = 'daze' if lt < 0.9 else 'urgent'
    return A, N, lt


def sh_awards(c, lt, dur, T):
    """line 10: both holding plain trophies (waist up), then whip back to the track: the exact first frame"""
    if lt < WHIP0:
        cam = vcam(lt, WHIP0, (545, 1268, 0.82), (545, 1250, 0.85), 'io', 0.4, 10)
        awards_view(c, cam, T, lt)
        K.vvignette(c, 0.3)
        return
    Tl = T - TOTAL
    A, N, llt = loop_poses(Tl)
    land = ease_io(clamp((T - (T10 + WHIP1)) / (TOTAL - (T10 + WHIP1))))
    c0 = cam_open(0.0)
    cam_l = VCam(lerp(560, c0.cx, land), lerp(1080, c0.cy, land), lerp(1.0, c0.z, land))

    def loop_view():
        open_scene(c, cam_l, T, 0.0, Tl, nik=N, abb=A)
        K.vvignette(c, lerp(0.3, 0.34, land))
    w = (lt - WHIP0) / (WHIP1 - WHIP0)
    if w < 1:
        o = VW * ease_io(w)
        blur = 60 * math.sin(math.pi * w)
        p = skia.Paint()
        p.setImageFilter(skia.ImageFilters.Blur(blur + 0.1, 0.1))
        c.saveLayer(None, p)
        c.save()
        c.translate(-o, 0)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, VH))
        awards_view(c, vcam(WHIP0, WHIP0, (545, 1268, 0.82), (545, 1250, 0.85), 'io', 0.4, 10), T, lt)
        c.restore()
        c.save()
        c.translate(VW - o, 0)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, VH))
        loop_view()
        c.restore()
        c.restore()
        return
    loop_view()


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook, left of centre and below 8% height (clear of the top-right UI)"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2a, l2b = 'SHE FELL AT', 'THE ', 'OLYMPICS…'
    sz = 100
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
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
    x0 = -w2 / 2
    draw_text(c, l2a, x0, sz * 0.92, f, '#ffffff', 'left', '#0b0b0b', 11, a, a)
    draw_text(c, l2b, x0 + f.measureText(l2a), sz * 0.92, f, '#ffd23a', 'left', '#0b0b0b', 11, a, a)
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
SHOTS = [
    (0.0, 2.70, sh_open), (2.70, 5.18, sh_bowl), (5.18, 11.30, sh_race), (11.30, 14.52, sh_up), (14.52, 17.95, sh_two),
    (17.95, 22.62, sh_knee), (22.62, 26.05, sh_hold), (26.05, 28.26, sh_wave), (28.26, 33.58, sh_finish),
    (33.58, T10, sh_hug), (T10, 999, sh_awards),
]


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
CUTS = [s[0] for s in SHOTS[1:]]


def sfx(n):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(2016)
    fx = np.zeros(n)
    t_ = lambda d: np.arange(int(d * SR)) / SR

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

    def thud(g=0.35, f0=60):
        t = t_(0.4)
        body = np.sin(2 * np.pi * (f0 + 50 * np.exp(-t * 25)) * t) * np.exp(-t * 14)
        grit = bp(rng.standard_normal(len(t)), 300, 3000) * np.exp(-t * 35)
        x = body + 0.3 * grit / (np.abs(grit).max() + 1e-9)
        return x / np.abs(x).max() * g

    def crowd(d, lo=250, hi=2400, seed=0):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        x = bp(r2.standard_normal(len(t)), lo, hi) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.37 * t))
        voices = np.zeros(len(t))
        for _ in range(26):
            f0 = r2.uniform(170, 420)
            ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * r2.uniform(2, 5) * t + r2.uniform(0, 6)))) / SR
            voices += np.sin(ph) * r2.uniform(0.3, 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * r2.uniform(0.2, 0.7) * t + r2.uniform(0, 6)))
        x = x / np.abs(x).max() + 0.45 * bp(voices, 300, 1400) / (np.abs(voices).max() + 1e-9)
        return x / np.abs(x).max()

    def gasp(g=0.12, d=1.1, seed=3):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        v = np.zeros(len(t))
        for _ in range(30):
            f0 = r2.uniform(220, 480)
            ph = 2 * np.pi * np.cumsum(f0 * (1 - 0.18 * t / d)) / SR
            v += np.sin(ph + r2.uniform(0, 6)) * r2.uniform(0.4, 1.0)
        air = bp(r2.standard_normal(len(t)), 400, 3000)
        x = bp(v, 250, 1200) / (np.abs(v).max() + 1e-9) * 0.7 + air / np.abs(air).max() * 0.5
        env = np.minimum(1, t / 0.08) * np.exp(-np.clip(t - 0.25, 0, None) * 2.6)
        x = x * env
        return x / np.abs(x).max() * g

    def claps(d, rate=14.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        for _ in range(int(d * rate)):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    def whoosh(d=0.3, g=0.035):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * g

    def rewind(d=0.4, g=0.05):
        """tape-rewind chirp: rising band-passed noise + a fast warble"""
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 800, 6000)
        x = x / np.abs(x).max() * (0.4 + 0.6 * t / d)
        w = np.sin(2 * np.pi * np.cumsum(300 + 2600 * (t / d) ** 2) / SR) * 0.35
        return (x + w) * np.sin(np.pi * t / d) ** 1.5 * g

    def step(g=0.06):
        t = t_(0.08)
        x = bp(rng.standard_normal(len(t)), 400, 3200) * np.exp(-t * 70) + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 55) * 0.5
        return x * g

    def steps_at(times, g=0.05):
        out = np.zeros(n)
        for t0 in times:
            K.place(out, step(g * (0.8 + 0.4 * rng.random())), t0 + 0.006 * rng.standard_normal())
        return out

    def heartbeat(g=0.16):
        t = t_(0.5)
        b1 = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22)
        b2 = np.sin(2 * np.pi * 48 * t) * np.exp(-np.clip(t - 0.18, 0, None) * 26) * (t > 0.18)
        x = b1 + 0.7 * b2
        return x / np.abs(x).max() * g

    def chime(g=0.05):
        t = t_(1.6)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) * a for f, dcy, a in ((1568, 3.0, 1.0), (2093, 3.6, 0.6), (3136, 5.0, 0.3)))
        return x / np.abs(x).max() * g

    tt = np.arange(n) / SR
    # stadium murmur under everything (same level at both ends: seamless loop); quieter in close-ups, indoors for the trophies
    mur = crowd(TOTAL + 1, seed=5)[:n]
    lvl = np.full(n, 0.03)
    for a, b, l in ((14.52, 17.95, 0.02), (26.05, 28.26, 0.02), (33.58, 36.6, 0.026), (36.6, T10 + WHIP0, 0.008)):
        lvl = np.where((tt >= a) & (tt < b), l, lvl)
    lvl = uniform_filter1d(lvl, int(0.3 * SR))
    lvl[:int(0.25 * SR)] = 0.03
    lvl[-int(0.25 * SR):] = 0.03
    fx += mur * lvl
    # open + loop: runners rushing past behind (steps in quick bursts)
    for t0 in (0.15, 1.35, 2.3, 41.0, 42.2):
        fx += steps_at([t0 + k * 0.075 for k in range(8)], 0.03)
    # replay: rewind, pack footsteps (slowed with the replay), falls
    K.place(fx, rewind(0.42, 0.06), 2.62)
    K.place(fx, rewind(0.3, 0.04), 5.12)
    times = []
    t0 = 5.25
    while t0 < 7.6:
        times.append(t0)
        r = race_r(t0)
        t0 += 0.085 if r < 0 else 0.34
    fx += steps_at(times, 0.045)
    t_n = r_to_T(0.38)
    t_a = r_to_T(0.62)
    K.place(fx, gasp(0.11, 1.2, 3), 6.75)
    K.place(fx, thud(0.30), t_n)
    K.place(fx, gasp(0.10, 1.1, 4), 9.85)
    K.place(fx, thud(0.34, 55), t_a)
    for k in range(4):                                   # heartbeat under the near-freeze on Abbey
        K.place(fx, heartbeat(0.17), 7.9 + k * 0.62)
    # line 3/4: scuffs as they get up, jog steps
    fx += steps_at([12.4, 12.95, 13.55, 13.9], 0.035)
    fx += steps_at([16.6 + k * 0.24 for k in range(6)], 0.04)
    # line 5: jog steps then limp (uneven), soft thud as she sinks
    t0, times = 17.95, []
    while t0 < 21.3:
        lt = t0 - 17.95
        times.append(t0)
        t0 += 0.38 if lt < 1.0 else (0.55 if len(times) % 2 else 0.32)
    fx += steps_at(times, 0.045)
    K.place(fx, thud(0.16, 70), 17.95 + 4.05)
    K.place(fx, gasp(0.07, 1.0, 6), 17.95 + 3.5)
    # line 6: Nikki slows, turns, steps back
    fx += steps_at([22.7, 23.05, 23.45, 24.05, 24.4, 24.75], 0.035)
    # line 8: limp steps, crowd swell + applause at the finish and the hug
    t0, times = 28.3, []
    while t0 < 32.3:
        times.append(t0)
        t0 += 0.62 if len(times) % 2 else 0.36
    fx += steps_at(times, 0.04)
    K.place(fx, fade(crowd(5.5, 350, 3500, 13) * 0.06, 1.2, 2.2), 29.8)
    K.place(fx, fade(claps(6.0, 24, 0.055), 1.0, 2.2), 30.2)
    K.place(fx, fade(claps(3.0, 10, 0.03), 0.3, 1.5), 33.6)
    K.place(fx, chime(0.045), 36.75)
    for tc in CUTS:
        K.place(fx, whoosh(), tc - 0.15)
    K.place(fx, whoosh(0.5, 0.06), T10 + WHIP0 - 0.05)
    K.place(fx, gasp(0.08, 0.9, 7), T10 + WHIP1)
    K.place(fx, thud(0.22), T10 + WHIP0 + 0.45)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-3 suspense (track bars 16-19: lines 1-2) -> 3-5 tender (track 4-6: lines 3-4) -> 5-7 suspense
    # (track 17-19: line 5) -> 7-8 tender (track 6-7: line 6) -> 8-11 lift (track 20-23: line 7 rising, lines 8-9)
    # -> 11-13 resolve (track 40-42: line 10); the cut back to bar 0 lands on the suspense start when the Short loops.
    segs = [(16 * B, 19 * B), (4 * B, 6 * B), (17 * B, 19 * B), (6 * B, 7 * B), (20 * B, 23 * B), (40 * B, 42 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.01)
    tt = np.arange(n) / K.SR
    # the suspense section is ~7 dB quieter than the rest: lift it under its two stretches
    g_db = 6.0 * (np.clip((10.6 - tt) / 1.2, 0, 1) + np.clip((tt - 16.1) / 1.2, 0, 1) * np.clip((23.9 - tt) / 1.2, 0, 1))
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
