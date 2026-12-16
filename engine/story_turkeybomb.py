"""Short: "The Turkey Bomb" (2026-12-turkey-bomb). Every November in Alaska, Esther Keim drops frozen Thanksgiving turkeys in
plain brown sacks from a small plane to off-grid families, ideally onto a frozen lake, and only once the family has come out.
As a girl on a homestead, a family friend airdropped turkeys to her family (sometimes a newspaper with gum, just for her).
python3 story_turkeybomb.py audio | caps | still t1 t2 ... | qc | figcheck [t0 t1] | video
On-screen text is limited to: hook, "Based on a true story" and captions. No lettering anywhere: an unmarked plane (colour
only, no numbers), plain sacks, a newspaper with grey squiggle lines (no masthead), a plain gum pack, no signs, no maps with
names. The pilot is a dark silhouette with no features. Sacks never land near a person, a dog or a building.
Loop: the hook (S1) and the loop shot (S11) are both drawn from `hook_scene(tc)`, tc = time since the sack left the plane
(tc = T + TC0 in S1, tc = T - TOTAL + TC0 in S11), so the last frame flows straight into frame 0.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person
import shortkit as K
from shortkit import VCam, vlayer, VW, VH
from sets import glow, ridge, ridge_y

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-turkey-bomb')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-turkey-bomb-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/03a420e5-bead-58eb-a4b7-2477c9d300b5/scratchpad/'
                                  'turkeybomb/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 43.307 s (192 kHz mono). Speech runs re-measured in the wav (-36 dB, 10 ms hops):
# L1 0.22-3.24 | L2 3.55-6.16 | L3 6.59-7.09 | L4 7.49-8.90, 9.17-12.40 (10.01 / 10.82), 12.93-14.93 (13.70), 15.19-15.91 |
# L5 16.30-17.48, 17.79-20.37, 20.84-21.51 | L6 21.80-25.39 | L7 25.89-27.89, 28.24-29.56, 29.87-30.49 |
# L8 laugh 30.72-31.38, 31.41-35.66 (31.69 / 33.44 / 34.12 / 34.72) | L9 36.05-36.91, 37.28-37.72 | L10 37.97-39.87 |
# L11 40.39-41.38, 41.72-42.94.
# Video = 13 bars at 72 BPM = 43.333 s: the music plan ends on the bar that leads back into bar 0 for the loop.
B = 10 / 3
TOTAL_TARGET = 13 * B
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 43.307458)
TOTAL, NF = V.total, V.nf
LAUGH = (30.62, 31.36)


def _fix_caps():
    """explicit caption chunks (3-5 words) aligned to the measured phrase onsets in voiceover_full.wav"""
    N, E, D = 'NARRATOR', 'KEIM', 'LUCE'
    rows = [
        ('A frozen turkey drops', 0.0, 1.75, N), ('from a plane', 1.75, 2.35, N), ('toward an icy lake.', 2.35, 3.45, N),
        ("We won't drop the turkey", 3.45, 4.85, E), ('until we see them', 4.85, 5.62, E), ('come out.', 5.62, 6.45, E),
        ('Why?', 6.45, 7.3, N),
        ('When Esther Keim was little,', 7.38, 9.08, N), ('a family friend', 9.08, 10.03, N),
        ('airdropped turkeys', 10.03, 10.84, N), ("to her family's homestead.", 10.84, 12.8, N),
        ('Sometimes,', 12.8, 13.74, N), ('a newspaper with gum,', 13.74, 15.1, N), ('just for her.', 15.1, 16.15, N),
        ('In 2022,', 16.18, 17.65, N), ('she heard about', 17.65, 18.58, N), ('a nearby family', 18.58, 19.38, N),
        ('living off the land.', 19.38, 20.62, N), ('They told her:', 20.62, 21.7, N),
        ('A squirrel for dinner', 21.7, 22.95, E), ('did not split very far', 22.95, 24.25, E),
        ('between three people.', 24.25, 25.78, E),
        ('So she started', 25.8, 26.75, N), ('dropping turkeys herself.', 26.75, 28.08, N), ('42 this year.', 28.08, 29.72, N),
        ('Her aim?', 29.72, 30.62, N),
        ('I have never hit', 31.36, 32.65, E), ('a house,', 32.65, 33.47, E), ('a building,', 33.47, 34.17, E),
        ('person or dog.', 34.17, 35.95, E),
        ('Dave Luce, 80:', 35.98, 37.86, N),
        ('It makes a great Thanksgiving.', 37.86, 40.2, D),
        ('Every November,', 40.3, 41.55, N), ('somewhere in Alaska...', 41.55, TOTAL + 0.01, N),
    ]
    V.caps = [dict(text=t, start=a, end=min(b, TOTAL + 0.01), speaker=sp) for t, a, b, sp in rows]


def check_caption_coverage():
    """every frame inside a measured VO speech run must have a caption on screen; returns uncovered times"""
    act = V.db > -40
    bad = []
    for fi in range(len(act)):
        if act[fi]:
            T = fi / K.FPS
            if LAUGH[0] <= T < LAUGH[1]:          # Esther's laugh before line 8: no words, exempt
                continue
            if not any(cp['start'] <= T < cp['end'] for cp in V.caps):
                bad.append(round(T, 2))
    return bad


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'KEIM': '#ffd9c2', 'LUCE': '#d2e6ff'}

# ------------------------------------------------------------------ cast (plain winter clothes, no logos, no lettering)
ESTHER = dict(name='esther', skin='#efc6a2', hair='long', hair_col='#7a4e2e', top='jumper', top_col='#2f6f8f', pants='#3a3f4a',
              shoes='#4a3426', seed=41, beanie='#c8453a')
FAM = [dict(name='mom', skin='#e9c09c', hair='long', hair_col='#5a3a26', top='jumper', top_col='#8a5a9a', pants='#3a3f52',
            shoes='#3a2a20', seed=51, beanie='#e0b040'),
       dict(name='dad', skin='#d9a77e', hair='short', hair_col='#3a2a1e', beard=True, top='jumper', top_col='#6a7a3a',
            pants='#40434c', shoes='#2a2420', seed=52, beanie='#b0402a'),
       dict(name='teen', skin='#e9c09c', hair='short', hair_col='#7a5236', top='jumper', top_col='#3a7ab0', pants='#3a3f52',
            shoes='#2a2420', seed=53, beanie='#2f8a6a')]
GIRL = dict(name='girl', skin='#efc6a2', hair='bunches', hair_col='#7a4e2e', top='jumper', top_col='#e2668d', pants='#c9557a',
            shoes='#6a3a3a', seed=61, beanie='#f2c14e')
PA = dict(name='pa', skin='#e6bb94', hair='short', hair_col='#4a3424', beard=True, top='jumper', top_col='#7a5a3a',
          pants='#3e3a34', shoes='#2a2420', seed=62, beanie='#5a6a8a')
MA = dict(name='ma', skin='#efc6a2', hair='long', hair_col='#6a4428', top='jumper', top_col='#4a7a6a', pants='#3a3848',
          shoes='#3a2a20', seed=63, beanie='#b85a4a')
DAVE = dict(name='dave', skin='#ecc3a0', hair='short', hair_col='#d2cfc8', beard=True, top='jumper', top_col='#7a4e30',
            pants='#3e3a34', shoes='#2a2420', seed=71, beanie='#4a6a46')
CHRIS = dict(name='chris', skin='#ecc3a0', hair='long', hair_col='#c4beb4', top='jumper', top_col='#6a5a8a', pants='#3a3848',
             shoes='#2a2420', seed=72, beanie='#a05a6a')
NEIGH = dict(name='neigh', skin='#c99470', hair='short', hair_col='#2a201a', top='jumper', top_col='#d08a2a', pants='#3a3f4a',
             shoes='#2a2420', seed=81, beanie='#3a5a8a')

SPK = {'esther': 'KEIM', 'dave': 'LUCE'}
rig.EXPR['alert'] = (8, 1.4, 'dot', 'flat')
rig.EXPR['joy'] = (-4, 1.0, 'happy', 'grin')
rig.EXPR['beam'] = (-4, 1.0, 'happy', 'grin')
rig.EXPR['focus'] = (6, 0.3, 'dot', 'flat')
rig.EXPR['warm'] = (6, 0.5, 'soft', 'smile')
rig.EXPR['listen'] = (14, 0.9, 'soft', 'flat')
rig.EXPR['sadsoft'] = (12, 0.5, 'soft', 'flat')
rig.EXPR['sadtalk'] = (24, 1.0, 'dot', 'frown')
rig.EXPR['aim'] = (-12, -0.3, 'squint', 'smile0')
rig.EXPR['content'] = (6, 0.7, 'happy', 'smile')
rig.EXPR['determined'] = (-12, -0.3, 'dot', 'smile0')

L6 = (21.6, 25.7)


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    if L6[0] <= T <= L6[1]:
        return {4: 2, 3: 2}.get(m, m)       # sad line: small ovals only
    return m


# ------------------------------------------------------------------ posed figure (from story_montibolt.py)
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


def leg_draw(c, spec, pts, u, d, back):
    sw = clamp(u * 1.05, 2.2, 5.0)
    pth = poly(pts, False)
    c.drawPath(pth, strokep(INK, 4.8 * u + sw * 1.6))
    c.drawPath(pth, strokep(shade(spec['pants'], -0.12) if back else spec['pants'], 4.8 * u))
    (kx, ky), (fx, fy) = pts[1], pts[2]
    L = math.hypot(fx - kx, fy - ky) + 1e-6
    sx, sy = rotv((fx - kx) / L, (fy - ky) / L, -90 * d)
    c.save()
    c.translate(fx + sx * 1.6 * u, fy + sy * 1.6 * u - 0.6 * u)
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


FIGLOG = None      # set to a dict by `figcheck` to collect heads/hands/bodies/sacks/planes/buildings in screen space


def _scr(c, x, y, r):
    m = c.getTotalMatrix()
    p = m.mapXY(x, y)
    sc = math.hypot(m.getScaleX(), m.getSkewY())
    return (p.x(), p.y(), r * sc)


def _scr_box(c, x0, y0, x1, y1):
    m = c.getTotalMatrix()
    pts = [m.mapXY(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    return (min(p.x() for p in pts), min(p.y() for p in pts), max(p.x() for p in pts), max(p.y() for p in pts))


def hand_dot(c, spec, x, y, u):
    c.drawCircle(x, y, 3.0 * u, fillp(spec['skin'] if spec.get('bare') else spec.get('mitt', shade(spec['top_col'], -0.3))))
    c.drawCircle(x, y, 3.0 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))


def joined_arm(c, spec, sx, sy, tx, ty, u, pref, L=13.2, hand=True):
    """one joined stroke shoulder -> elbow -> mitten; winter coats get a full sleeve to the wrist"""
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, L * u, L * u, pref)
    sw = clamp(u * 1.05, 2.2, 5.0)
    wx, wy = lerp(ex, hx, 0.8), lerp(ey, hy, 0.8)
    pth = poly([(sx, sy), (ex, ey), (wx, wy)], False)
    c.drawPath(pth, strokep(INK, 5.0 * u + sw * 1.4))
    c.drawPath(pth, strokep(spec['top_col'], 5.0 * u))
    c.drawPath(poly([(wx, wy), (hx, hy)], False), strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
    c.drawCircle(wx, wy, 2.7 * u, fillp(shade(spec['top_col'], -0.15)))
    c.drawCircle(wx, wy, 2.7 * u, strokep(INK, sw * 0.6))
    if hand:
        hand_dot(c, spec, hx, hy, u)
    if FIGLOG is not None:
        FIGLOG['hands'].append((spec['name'],) + _scr(c, hx, hy, 3.0 * u))
    return hx, hy


def fig_arms(c, spec, P, sides=(-1, 1), reach=1.0):
    u = P['h'] / 90.0
    W = W_of(P)
    rot = P.get('rot', 0.0)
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
        L = 13.2 * P.get('reach_l' if s < 0 else 'reach_r', reach)
        out[s] = joined_arm(c, spec, sx, sy, tx, ty, u, pw, L, hand=not P.get('nohand_' + key))
    return out


def fig_shadow(c, P, legs):
    if P.get('gy') is None:
        return
    u = P['h'] / 90.0
    W = W_of(P)
    xs = [P['x'], W(0, -72)[0]] + [pts[2][0] for _, pts in legs]
    x0, x1 = min(xs) - 8 * u, max(xs) + 8 * u
    c.drawOval(skia.Rect.MakeLTRB(x0 + 3 * u, P['gy'] - 2.6 * u, x1 + 3 * u, P['gy'] + 2.6 * u), fillp('#5a6a86', 0.28))


def headgear(c, spec, P):
    """knitted beanie with a pompom"""
    if not spec.get('beanie') or P.get('nohat'):
        return
    u = P['h'] / 90.0
    R = 15.5 * u
    sw = clamp(u * 1.05, 2.2, 5.0)
    c.save()
    c.translate(P['x'], P['y'])
    c.rotate(P.get('rot', 0.0))
    c.translate(0, 24 * u - 72 * u + P.get('nod', 0.0) * 1.2 * u)
    c.rotate(P.get('tilt', 0.0))
    col = spec['beanie']
    c.drawCircle(0, -R * 1.32, R * 0.24, fillp(shade(col, 0.25)))
    c.drawCircle(0, -R * 1.32, R * 0.24, strokep(INK, sw * 0.7))
    p = skia.Path()
    p.moveTo(-R * 1.04, -R * 0.42)
    p.cubicTo(-R * 1.1, -R * 1.45, R * 1.1, -R * 1.45, R * 1.04, -R * 0.42)
    p.close()
    draw(c, p, col, INK, sw)
    draw(c, rrect(-R * 1.08, -R * 0.62, R * 2.16, R * 0.3, R * 0.12), shade(col, -0.15), INK, sw * 0.8)
    for k in range(-5, 6):
        c.drawLine(k * R * 0.18, -R * 0.6, k * R * 0.18, -R * 0.34, strokep(shade(col, -0.35), max(0.6, u * 0.5)))
    c.restore()


def draw_fig(c, spec, P, T, arms=True, body=True, mouth=None, after_body=None):
    u = P['h'] / 90.0
    legs = fig_legs(P)
    rot = P.get('rot', 0.0)
    d = 1 if P.get('facing', 0.0) >= 0 else -1
    if body:
        fig_shadow(c, P, legs)

    def dl():
        for s, pts in legs:
            leg_draw(c, spec, pts, u, d, s < 0)
    if body and not P.get('legs_front') and not P.get('nolegs'):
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
        headgear(c, spec, P)
        if FIGLOG is not None:
            W = W_of(P)
            hx_, hy_ = W(0, -72)
            FIGLOG['heads'].append((spec['name'],) + _scr(c, hx_, hy_, 15.5 * u * 1.1))
            pts = [W(0, -88), W(-15, -60), W(15, -60), W(0, -24)] + [pts[2] for _, pts in legs]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            FIGLOG['bodies'].append((spec['name'],) + _scr_box(c, min(xs), min(ys), max(xs), max(ys)))
        if after_body:
            after_body(c, u)
    if body and P.get('legs_front') and not P.get('nolegs'):
        dl()
    if arms:
        return fig_arms(c, spec, P)
    return None


def p_stand(x, g, h, d=1, rot=0.0, **kw):
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 24.2 * u, rot=rot * d, hipw=3.0, f1=(x - 3.5 * u, g), f2=(x + 3.5 * u, g), k1=(d, 0.0),
             k2=(d, 0.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31), el=(-0.6, 0.7), er=(0.6, 0.7))
    P.update(kw)
    return P


def p_kneel(x, g, h, d=1, lean=10.0, **kw):
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 13.5 * u, rot=lean * d, hipw=2.0, f2=(x + d * 12.5 * u, g), k2=(0.0, -1.0),
             f1=(x - d * 12.5 * u, g - 0.6 * u), k1=(0.0, 1.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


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
             el=(0.0, 1.0), er=(0.0, 1.0), expr='joy')
    for s, fx, fy in legs:
        P['f1' if s < 0 else 'f2'] = (x + s * 2.5 * u + d * fx, hy + fy)
    a_ = math.sin(ph)
    sw_ = 0.4 + 0.6 * amp
    P['hl'] = (d * (-1 - 15 * a_ * sw_), -41 + 6 * abs(math.cos(ph)) * sw_)
    P['hr'] = (d * (-1 + 15 * a_ * sw_), -41 + 6 * abs(math.cos(ph)) * sw_)
    P.update(kw)
    return P


def sit_pose(x, hip_y, h, d=1, lean=0.0, **kw):
    P = dict(h=h, x=x, y=hip_y, rot=lean * d, hipw=2.0, f1=(x + d * h * 0.2, hip_y), f2=(x + d * h * 0.22, hip_y),
             k1=(d, -1.0), k2=(d, -1.0), facing=0.5 * d, gy=None, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def wave_up(P, T, side=-1, amt=1.0, ph=0.0):
    """raise one arm (outer arm) high and wave"""
    key = 'hl' if side < 0 else 'hr'
    P[key] = (side * lerp(15, 24, amt) + side * 5 * math.sin(T * 9 + ph) * amt, lerp(-31, -76, amt))
    P['el' if side < 0 else 'er'] = (side * 1.0, 0.2)


def both_up(P, T, amt=1.0, ph=0.0):
    for s, key in ((-1, 'hl'), (1, 'hr')):
        P[key] = (s * lerp(15, 25, amt) + 4 * math.sin(T * 9 + ph + s) * amt, lerp(-31, -76, amt))
    P['el'], P['er'] = (-1.0, 0.2), (1.0, 0.2)


# ------------------------------------------------------------------ small helpers
def soft_blur(c, fn, r):
    """blur with clamped edges (no dark fringe at the frame edges)"""
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(r, r, skia.TileMode.kClamp, None, skia.IRect.MakeWH(VW, VH)))
    c.saveLayer(None, p)
    fn()
    c.restore()


def blur_x(c, fn, rx):
    if rx < 0.5:
        fn()
        return
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(rx, 0.5, skia.TileMode.kClamp, None, skia.IRect.MakeWH(VW, VH)))
    c.saveLayer(None, p)
    fn()
    c.restore()


def sepia(c, fn, a=0.8):
    """draw fn through a partial sepia colour matrix (memory tint)"""
    if a <= 0.01:
        fn()
        return
    S = [[.393, .769, .189], [.349, .686, .168], [.272, .534, .131]]
    M = []
    for i in range(3):
        row = [lerp(1.0 if i == j else 0.0, S[i][j], a) for j in range(3)]
        M += row + [0.0, 0.0]
    M += [0.0, 0.0, 0.0, 1.0, 0.0]
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Matrix(M))
    c.saveLayer(None, p)
    fn()
    c.restore()


def tint(c, col, a):
    if a > 0:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(col, a))


def shake_cam(cam, amt, T, seed=0):
    if amt <= 0:
        return cam
    return VCam(cam.cx + amt * (7 * math.sin(T * 37 + seed) + 4 * math.sin(T * 61)),
                cam.cy + amt * (6 * math.sin(T * 43 + 1) + 3 * math.sin(T * 71 + seed)), cam.z)


def snowfall(c, T, a=1.0, n=60, wind=30.0, seed=0):
    for i in range(n):
        r = 2.0 + 4.0 * hash01(i, 11 + seed)
        sp = 50 + 80 * hash01(i, 12 + seed)
        x = (hash01(i, 13 + seed) * 1180 + T * wind * (0.6 + r / 6) + 18 * math.sin(T * 0.9 + i)) % 1180 - 50
        y = (hash01(i, 14 + seed) * 2000 + T * sp * (0.5 + r / 8)) % 2000 - 40
        c.drawCircle(x, y, r, fillp('#ffffff', (0.4 + 0.4 * hash01(i, 15 + seed)) * a))


def grain(c, T, a=0.06):
    k0 = int(T * 12)
    for i in range(120):
        x = hash01(i, k0 * 3 + 1) * VW
        y = hash01(i, k0 * 3 + 2) * VH
        c.drawCircle(x, y, 1.2 + 1.5 * hash01(i, k0), fillp('#3a2a1a' if i % 2 else '#fff6e0', a))


def dissolve(c, a, fn):
    if a <= 0:
        return
    if a >= 1:
        fn()
        return
    c.saveLayerAlpha(None, int(255 * a))
    fn()
    c.restore()


def herm(keys, t):
    """Catmull-Rom/Hermite through (t, tuple) keys; zero tangents at the ends"""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    i = 0
    while not (keys[i][0] <= t <= keys[i + 1][0]):
        i += 1

    def tang(j):
        if j == 0 or j == len(keys) - 1:
            return tuple(0.0 for _ in keys[j][1])
        (ta, pa), (tb, pb) = keys[j - 1], keys[j + 1]
        return tuple((b - a) / (tb - ta) for a, b in zip(pa, pb))
    (t0, p0), (t1, p1) = keys[i], keys[i + 1]
    m0, m1 = tang(i), tang(i + 1)
    h = t1 - t0
    s = (t - t0) / h
    h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    return tuple(h00 * a + h10 * h * ma + h01 * b + h11 * h * mb for a, b, ma, mb in zip(p0, p1, m0, m1))


def keycam(keys, T, ease=True):
    """piecewise eased camera through (t, (cx, cy, z)) keys"""
    if T <= keys[0][0]:
        return keys[0][1]
    if T >= keys[-1][0]:
        return keys[-1][1]
    i = 0
    while not (keys[i][0] <= T <= keys[i + 1][0]):
        i += 1
    (t0, a), (t1, b) = keys[i], keys[i + 1]
    e = ease_io((T - t0) / (t1 - t0)) if ease else (T - t0) / (t1 - t0)
    return tuple(lerp(x, y, e) for x, y in zip(a, b))


# ------------------------------------------------------------------ props
def sack(c, x, y, h, rot=0.0, held=False, a=1.0):
    """plain brown sack (turkey inside) tied at the neck; (x, y) = centre, h = height"""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    lw = max(1.5, h * 0.03)
    if a < 1:
        c.saveLayerAlpha(None, int(255 * a))
    body = smooth_path([(0, -0.30 * h), (0.33 * h, -0.22 * h), (0.45 * h, 0.08 * h), (0.36 * h, 0.40 * h), (0, 0.47 * h),
                        (-0.36 * h, 0.40 * h), (-0.45 * h, 0.08 * h), (-0.33 * h, -0.22 * h)], True, 0.6)
    draw(c, body, None, INK, lw, shader=lin(-0.4 * h, -0.3 * h, 0.4 * h, 0.45 * h, ['#c99a62', '#a8784a', '#7e5532']))
    c.drawPath(body, strokep(INK, lw))
    for k in range(5):
        xx = -0.25 * h + k * 0.12 * h
        c.drawLine(xx, -0.1 * h + (k % 2) * 0.05 * h, xx + 0.04 * h, 0.3 * h, strokep('#6e4a2a', max(0.8, h * 0.01), 0.45))
    c.drawPath(smooth_path([(-0.3 * h, 0.12 * h), (0, 0.18 * h), (0.3 * h, 0.1 * h)], False),
               strokep('#6e4a2a', max(0.8, h * 0.012), 0.4))
    neck = poly([(-0.1 * h, -0.28 * h), (0.1 * h, -0.28 * h), (0.07 * h, -0.38 * h), (-0.07 * h, -0.38 * h)])
    draw(c, neck, '#a8784a', INK, lw * 0.8)
    frill = smooth_path([(-0.16 * h, -0.52 * h), (-0.06 * h, -0.45 * h), (0, -0.53 * h), (0.07 * h, -0.45 * h), (0.16 * h, -0.51 * h),
                         (0.08 * h, -0.37 * h), (-0.08 * h, -0.37 * h)], True, 0.4)
    draw(c, frill, '#b98a56', INK, lw * 0.8)
    c.drawLine(-0.1 * h, -0.355 * h, 0.1 * h, -0.355 * h, strokep('#e2cf9a', max(1.2, h * 0.04)))
    c.drawArc(skia.Rect.MakeLTRB(-0.32 * h, -0.2 * h, 0.1 * h, 0.2 * h), 200, 60, False, strokep('#e8c890', max(1, h * 0.03), 0.6))
    if a < 1:
        c.restore()
    if FIGLOG is not None:
        FIGLOG['sacks'].append(_scr(c, 0, 0.05 * h, 0.42 * h) + (held,))
    c.restore()


def puff(c, x, y, age, s=1.0):
    """soft snow puff where a sack lands"""
    if not (0 <= age < 1.1):
        return
    k = age / 1.1
    a = (1 - k) ** 1.5
    c.drawOval(skia.Rect.MakeLTRB(x - 70 * s * (0.6 + k), y - 10 * s, x + 70 * s * (0.6 + k), y + 12 * s), fillp('#ffffff', 0.8 * a))
    for i in range(12):
        ang = math.radians(-170 + i * 160 / 11)
        dist = (20 + 70 * hash01(i, 3)) * s * ease_out(min(1, k * 1.6))
        px, py = x + math.cos(ang) * dist, y + math.sin(ang) * dist * 0.7 + 40 * s * k * k
        c.drawCircle(px, py, (8 + 12 * hash01(i, 4)) * s * (1 - 0.4 * k), fillp('#ffffff', 0.9 * a))
        c.drawCircle(px, py, (8 + 12 * hash01(i, 4)) * s * (1 - 0.4 * k), strokep('#b8c6dc', 1.2, 0.6 * a))


def spruce(c, x, y, h, col='#28463a', snow=1.0, a=1.0, sw=None):
    w = h * 0.2
    lw = sw if sw is not None else max(1.0, h * 0.01)
    c.drawRect(skia.Rect.MakeLTRB(x - h * 0.025, y - h * 0.1, x + h * 0.025, y), fillp('#4a3426', a))
    n = 6
    R = [(0, y - h)]
    outs = []
    for i in range(1, n + 1):
        yy = y - h + i * (h * 0.86) / n
        wo = w * (0.22 + 0.78 * i / n)
        outs.append((wo, yy))
        R.append((wo, yy))
        if i < n:
            R.append((wo * 0.42, yy - h * 0.012))
    R.append((w * 0.12, y - h * 0.1))
    pts = [(x + px, py) for px, py in R] + [(x - px, py) for px, py in reversed(R[1:])]
    p = poly(pts)
    c.drawPath(p, fillp(col, a))
    c.drawPath(p, strokep(INK, lw, 0.5 * a))
    if snow > 0:
        prev = (0, y - h)
        for i, (wo, yy) in enumerate(outs):
            for s in (-1, 1):
                c.drawLine(x + s * prev[0], prev[1] + h * 0.01, x + s * wo * 0.9, yy - h * 0.012,
                           strokep('#f4f8ff', max(1.0, h * 0.022), 0.9 * snow * a))
            prev = (wo * 0.42, yy - h * 0.012)


def chimney_smoke(c, x, y, T, s=1.0, a=0.7, seed=0):
    for k in range(7):
        ph = (T * 0.22 + k / 7 + hash01(k, seed)) % 1.0
        px = x + math.sin(ph * 4 + k) * 14 * s + ph * 70 * s
        py = y - ph * 300 * s
        r = (12 + 34 * ph) * s
        c.drawCircle(px, py, r, fillp('#eef1f6', a * math.sin(ph * math.pi) * 0.8))


def cabin(c, x, yb, w, T, door=0.0, lit=0.7, smoke=1.0, logcol='#8a5a3a', seed=0, interior=None, roofcol='#5a4636',
          old=False):
    """log cabin, snowy roof, stone chimney with smoke; x = centre, yb = ground line; door 0..1 opens (dark/warm inside).
    Returns the door's ground point."""
    h = w * 0.42
    rh = h * 0.78
    lw = max(1.5, w * 0.008)
    chx = x + w * 0.24
    if smoke > 0:
        chimney_smoke(c, chx, yb - h - rh * 0.98, T, w / 300, 0.75 * smoke, seed)
    # chimney
    draw(c, rect(chx - w * 0.045, yb - h - rh * 0.95, w * 0.09, rh * 0.95), '#7a7068', INK, lw)
    c.drawRect(skia.Rect.MakeLTRB(chx - w * 0.055, yb - h - rh * 1.0, chx + w * 0.055, yb - h - rh * 0.92), fillp('#ffffff'))
    # walls: stacked logs with round ends
    draw(c, rect(x - w / 2, yb - h, w, h), logcol, INK, lw)
    nl = 6
    for k in range(nl):
        yy = yb - h + (k + 0.5) * h / nl
        c.drawLine(x - w / 2, yy + h / nl / 2, x + w / 2, yy + h / nl / 2, strokep(shade(logcol, -0.3), lw))
        c.drawLine(x - w / 2 + 4, yy - h / nl * 0.15, x + w / 2 - 4, yy - h / nl * 0.15, strokep(shade(logcol, 0.18), lw * 0.7, 0.6))
        for s in (-1, 1):
            ex = x + s * (w / 2 + h / nl * 0.25)
            draw(c, oval(ex, yy, h / nl * 0.5, h / nl * 0.48), shade(logcol, 0.25), INK, lw * 0.8)
            c.drawCircle(ex, yy, h / nl * 0.22, strokep(shade(logcol, -0.1), lw * 0.6))
    # window (warm light), plain cross mullion, snowy sill
    wx, wy, ww, wh = x + w * 0.08, yb - h * 0.74, w * 0.24, h * 0.36
    if lit > 0:
        glow(c, wx + ww / 2, wy + wh / 2, ww * 1.1, '#ffcf7a', 0.35 * lit)
    draw(c, rect(wx, wy, ww, wh), mix('#33405a', '#ffd98a', lit), INK, lw)
    if interior:
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(wx, wy, ww, wh))
        interior(c, wx, wy, ww, wh)
        c.restore()
    c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokep('#5a3a24', lw * 1.6))
    c.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, strokep('#5a3a24', lw * 1.6))
    c.drawPath(rrect(wx - 6, wy + wh - 2, ww + 12, wh * 0.16, 6), fillp('#ffffff'))
    # door
    dx = x - w * 0.26
    dw, dh = w * 0.17, h * 0.74
    draw(c, rect(dx - dw / 2, yb - dh, dw, dh), mix('#2a1c14', '#e8a850', 0.55 * door), INK, lw)
    pw = dw * (1 - 0.8 * ease_io(door))
    draw(c, rect(dx - dw / 2, yb - dh, pw, dh), '#6a4028', INK, lw)
    for k in range(1, 3):
        c.drawLine(dx - dw / 2 + pw * k / 3, yb - dh + 4, dx - dw / 2 + pw * k / 3, yb - 4, strokep('#4a2a18', lw * 0.6))
    # roof + snow
    roof = poly([(x - w * 0.62, yb - h + 4), (x, yb - h - rh), (x + w * 0.62, yb - h + 4)])
    draw(c, roof, roofcol, INK, lw)
    snow = smooth_path([(x - w * 0.66, yb - h + 2), (x - w * 0.3, yb - h - rh * 0.55), (x, yb - h - rh - h * 0.09),
                        (x + w * 0.3, yb - h - rh * 0.55), (x + w * 0.66, yb - h + 2), (x + w * 0.5, yb - h + h * 0.07),
                        (x + w * 0.3, yb - h - rh * 0.3), (x, yb - h - rh + h * 0.08), (x - w * 0.3, yb - h - rh * 0.3),
                        (x - w * 0.5, yb - h + h * 0.07)], True, 0.25)
    draw(c, snow, '#ffffff', INK, lw * 0.8, sa=0.5)
    for k in range(7):     # icicles
        ix = x - w * 0.55 + k * w * 0.18
        c.drawPath(poly([(ix - 3, yb - h + 6), (ix + 3, yb - h + 6), (ix, yb - h + 6 + (8 + 10 * hash01(k, seed)) * w / 300)]),
                   fillp('#e8f4ff', 0.9))
    if old:   # woodpile at the side
        for r_ in range(3):
            for k in range(4 - r_):
                cx_ = x + w * 0.62 + k * w * 0.07 + r_ * w * 0.035
                cy_ = yb - w * 0.035 - r_ * w * 0.06
                draw(c, oval(cx_, cy_, w * 0.035, w * 0.03), '#b0804e', INK, lw * 0.7)
    # snow drift at the base
    c.drawPath(smooth_path([(x - w * 0.7, yb + 6), (x - w * 0.45, yb - h * 0.08), (x - w * 0.1, yb - h * 0.03),
                            (x + w * 0.35, yb - h * 0.1), (x + w * 0.7, yb + 6)], True, 0.4), fillp('#ffffff'))
    if FIGLOG is not None:
        FIGLOG['builds'].append(_scr_box(c, x - w * 0.62, yb - h - rh, x + w * 0.62, yb))
    return (dx, yb)


def shed(c, x, yb, w, T):
    h = w * 0.55
    lw = max(1.5, w * 0.01)
    draw(c, rect(x - w / 2, yb - h, w, h), '#9a6a44', INK, lw)
    for k in range(1, 7):
        c.drawLine(x - w / 2 + k * w / 7, yb - h, x - w / 2 + k * w / 7, yb, strokep('#6e4a2c', lw * 0.8))
    draw(c, rect(x - w * 0.14, yb - h * 0.75, w * 0.28, h * 0.75), '#7a5234', INK, lw)
    c.drawLine(x - w * 0.14, yb - h * 0.75, x + w * 0.14, yb, strokep('#5a3a22', lw))
    roof = poly([(x - w * 0.6, yb - h + 2), (x - w * 0.5, yb - h - h * 0.35), (x + w * 0.5, yb - h - h * 0.35), (x + w * 0.6, yb - h + 2)])
    draw(c, roof, '#4a4a52', INK, lw)
    c.drawPath(smooth_path([(x - w * 0.62, yb - h), (x - w * 0.5, yb - h - h * 0.42), (x + w * 0.5, yb - h - h * 0.42),
                            (x + w * 0.62, yb - h), (x + w * 0.45, yb - h - h * 0.22), (x - w * 0.45, yb - h - h * 0.22)], True, 0.2),
               fillp('#ffffff'))
    c.drawPath(smooth_path([(x - w * 0.6, yb + 5), (x, yb - h * 0.12), (x + w * 0.6, yb + 5)], True, 0.4), fillp('#ffffff'))
    if FIGLOG is not None:
        FIGLOG['builds'].append(_scr_box(c, x - w * 0.62, yb - h * 1.42, x + w * 0.62, yb))


def dog(c, x, g, s, T, d=1, wag=1.0, sniff=0.0, hop=0.0):
    """friendly side-view dog; s = height px"""
    c.save()
    c.translate(x, g - hop)
    c.scale(d, 1)
    lw = max(1.5, s * 0.03)
    col, lite = '#9a6a3a', '#e8c89a'
    for k, lx in enumerate((-0.32, -0.2, 0.22, 0.34)):
        sw_ = 0.05 * s * math.sin(T * 10 + k) * (hop > 0)
        c.drawLine(lx * s, -0.42 * s, lx * s + sw_, 0, strokep(INK, 0.1 * s + lw))
        c.drawLine(lx * s, -0.42 * s, lx * s + sw_, 0, strokep(col if k % 2 else shade(col, -0.12), 0.1 * s))
    ang = -40 + 35 * math.sin(T * 18) * wag
    tx, ty = -0.48 * s, -0.56 * s
    c.drawLine(tx, ty, tx + math.cos(math.radians(180 + ang)) * 0.3 * s, ty + math.sin(math.radians(180 + ang)) * 0.3 * s,
               strokep(INK, 0.08 * s + lw))
    c.drawLine(tx, ty, tx + math.cos(math.radians(180 + ang)) * 0.3 * s, ty + math.sin(math.radians(180 + ang)) * 0.3 * s,
               strokep(col, 0.08 * s))
    draw(c, oval(0, -0.55 * s, 0.52 * s, 0.2 * s), col, INK, lw)
    draw(c, oval(0.05 * s, -0.48 * s, 0.3 * s, 0.09 * s), lite, None, 0)
    hx, hy = 0.5 * s, -0.78 * s + 0.3 * s * sniff
    c.drawLine(0.34 * s, -0.62 * s, hx - 0.05 * s, hy + 0.05 * s, strokep(INK, 0.2 * s + lw))
    c.drawLine(0.34 * s, -0.62 * s, hx - 0.05 * s, hy + 0.05 * s, strokep(col, 0.2 * s))
    c.drawLine(0.3 * s, -0.66 * s, 0.38 * s, -0.56 * s, strokep('#c8302a', 0.06 * s))
    draw(c, oval(hx, hy, 0.19 * s, 0.17 * s), col, INK, lw)
    draw(c, oval(hx + 0.17 * s, hy + 0.05 * s, 0.11 * s, 0.08 * s), lite, INK, lw * 0.8)
    c.drawCircle(hx + 0.27 * s, hy + 0.02 * s, 0.035 * s, fillp(INK))
    c.drawCircle(hx + 0.06 * s, hy - 0.04 * s, 0.03 * s, fillp(INK))
    draw(c, poly([(hx - 0.12 * s, hy - 0.1 * s), (hx - 0.02 * s, hy - 0.14 * s), (hx - 0.16 * s, hy + 0.12 * s)]), shade(col, -0.25),
         INK, lw * 0.8)
    c.drawArc(skia.Rect.MakeLTRB(hx + 0.1 * s, hy + 0.06 * s, hx + 0.24 * s, hy + 0.14 * s), 20, 120, False, strokep(INK, lw * 0.7))
    c.restore()
    if FIGLOG is not None:
        FIGLOG['bodies'].append(('dog',) + _scr_box(c, x - 0.6 * s, g - hop - s, x + 0.75 * s, g - hop))


def target_ring(c, x, y, s=1.0, a=1.0, pulse=0.0):
    for k, col in enumerate(('#d23b35', '#ffffff', '#d23b35', '#ffffff')):
        r = (1 - k * 0.24) * 70 * s * (1 + 0.15 * pulse)
        c.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 0.22, x + r, y + r * 0.22), fillp(col, 0.7 * a))
    c.drawOval(skia.Rect.MakeLTRB(x - 70 * s, y - 15.4 * s, x + 70 * s, y + 15.4 * s), strokep(INK, 1.5, 0.3 * a))


PLANE_BODY, PLANE_TRIM = '#ece6d6', '#c8463a'
OLD_BODY, OLD_TRIM = '#e8d8a8', '#3f74b0'


def plane(c, x, y, s, T, d=1, bank=0.0, body=PLANE_BODY, trim=PLANE_TRIM, occupant=None, door_open=True, pilot_wave=0.0):
    """generic small high-wing single-engine plane, side view, no markings. (x, y) = the cabin door; s = scale (1 = 400 px
    fuselage); d = +1 nose right. occupant(c) draws inside the open door (local units)."""
    c.save()
    c.translate(x, y)
    c.rotate(bank)
    c.scale(d * s, s)
    lw = 2.6 / s
    # tail fin + stabiliser
    draw(c, poly([(-168, -30), (-200, -94), (-226, -94), (-216, -22)]), trim, INK, lw)
    draw(c, rrect(-238, -27, 72, 9, 4), shade(body, -0.08), INK, lw)
    # fuselage
    fus = smooth_path([(172, -10), (152, -36), (100, -46), (40, -58), (-40, -56), (-120, -40), (-216, -24), (-220, -12),
                       (-120, 2), (-30, 18), (60, 22), (130, 16), (166, 4)], True, 0.3)
    draw(c, fus, None, INK, lw, shader=lin(0, -58, 0, 22, [shade(body, 0.2), body, shade(body, -0.18)]))
    c.save()
    c.clipPath(fus, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(118, -80, 200, 40), fillp(shade(body, -0.3)))
    c.drawPath(smooth_path([(170, -4), (60, -6), (-60, -10), (-220, -18)], False), strokep(trim, 9))
    c.restore()
    c.drawPath(fus, strokep(INK, lw))
    # windshield + rear window (pilot = dark silhouette, no features)
    ws = poly([(100, -46), (62, -57), (50, -30), (94, -28)])
    draw(c, ws, '#bfe0f0', INK, lw)
    c.save()
    c.clipPath(ws, doAntiAlias=True)
    c.drawCircle(70, -38, 10, fillp('#262833'))
    c.drawRect(skia.Rect.MakeLTRB(56, -30, 86, -20), fillp('#262833'))
    c.drawLine(96, -46, 80, -28, strokep('#ffffff', 3, 0.6))
    c.restore()
    if pilot_wave > 0:      # the pilot's arm waving out of the side window
        ax = 56 + 10 * math.sin(T * 9)
        c.drawLine(58, -30, ax, -62, strokep(INK, 7))
        c.drawLine(58, -30, ax, -62, strokep('#5a4a3a', 4.5))
        c.drawCircle(ax, -64, 4.5, fillp('#5a4a3a'))
        c.drawCircle(ax, -64, 4.5, strokep(INK, 1.4))
    draw(c, rrect(-74, -50, 36, 24, 5), '#bfe0f0', INK, lw)
    # door (open: dark cabin with the occupant leaning out)
    door = rrect(-24, -52, 48, 60, 5)
    if door_open:
        draw(c, door, '#2a2a30', INK, lw)
        if occupant:
            occupant(c)
    else:
        draw(c, door, shade(body, -0.05), INK, lw)
    # high wing + strut
    c.drawLine(56, -64, 14, 18, strokep(INK, 5.2))
    c.drawLine(56, -64, 14, 18, strokep('#a7a39a', 3))
    draw(c, rrect(-56, -72, 176, 12, 6), shade(body, -0.05), INK, lw)
    c.drawLine(-50, -68, 112, -68, strokep('#ffffff', 2, 0.6))
    # landing gear
    c.drawLine(40, 18, 54, 46, strokep(INK, 4))
    draw(c, oval(54, 48, 11, 11), '#2a2a2e', INK, lw)
    c.drawCircle(54, 48, 4, fillp('#9a9aa0'))
    c.drawLine(-206, -14, -212, -2, strokep(INK, 3))
    c.drawCircle(-212, 0, 4, fillp('#2a2a2e'))
    # propeller: spinning blur disc + one blade
    c.drawOval(skia.Rect.MakeLTRB(176, -54, 186, 42), fillp('#ffffff', 0.28))
    bl = math.cos(T * 47) * 46
    c.drawLine(181, -6 - bl, 181, -6 + bl, strokep('#3a3a3a', 4, 0.8))
    draw(c, oval(178, -6, 8, 9), '#4a4a4a', INK, lw)
    m = c.getTotalMatrix()
    if FIGLOG is not None:
        FIGLOG['planes'].append(_scr_box(c, -238, -96, 190, 60))
    c.restore()


def occupant_esther(mode='hold', T=0.0, k=1.0):
    """Esther in the plane door (plane local units): leaning out, sack held below the sill / waving down"""
    def fn(c):
        c.drawPath(rrect(-16, -22, 32, 34, 10), fillp(ESTHER['top_col']))
        c.drawPath(rrect(-16, -22, 32, 34, 10), strokep(INK, 2.4))
        c.drawCircle(4, -32, 11, fillp(ESTHER['skin']))
        c.drawCircle(4, -32, 11, strokep(INK, 2.2))
        c.drawCircle(9, -31, 1.6, fillp(INK))
        c.drawArc(skia.Rect.MakeLTRB(5, -28, 13, -23), 20, 140, False, strokep(INK, 1.4))
        p = skia.Path()
        p.moveTo(-8, -36)
        p.cubicTo(-9, -48, 17, -48, 16, -36)
        p.close()
        draw(c, p, ESTHER['beanie'], INK, 2)
        c.drawCircle(4, -46, 3.2, fillp(shade(ESTHER['beanie'], 0.25)))
        if mode == 'hold':
            c.drawLine(4, -14, -6, -4, strokep(INK, 5))
            c.drawLine(4, -14, -6, -4, strokep(ESTHER['top_col'], 3))
        else:
            ax = 22 + 8 * math.sin(T * 9)
            c.drawLine(8, -16, lerp(10, ax, k), lerp(4, 30, k), strokep(INK, 5.4))
            c.drawLine(8, -16, lerp(10, ax, k), lerp(4, 30, k), strokep(ESTHER['top_col'], 3.4))
            c.drawCircle(lerp(10, ax, k), lerp(4, 30, k), 3.6, fillp(shade(ESTHER['top_col'], -0.3)))
    return fn


# ------------------------------------------------------------------ Alaska backdrop (low winter sun, mountains, spruce)
PAL = dict(sky=['#7f9fcc', '#b7c8e3', '#f4dcc6'], far='#a2afcb', far2='#bcc6da', mid='#e9eef6', spruce='#28463a',
           snow0='#f7f9fc', snow1='#dee6f1', shadow='#b3c0da', lake='#d3e3ef', lake2='#b7cde0')


def land_bg(c, cam, T, hz=1000, seed=0.0, ground=True, mid_trees=True, sun=(780, None)):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH * 0.62, PAL['sky'])))
    with vlayer(c, cam, 0.05):
        sx, sy = sun[0], (hz - 150 if sun[1] is None else sun[1])
        glow(c, sx, sy, 520, '#ffe3b0', 0.6)
        c.drawCircle(sx, sy, 48, fillp('#fff4dc'))
    with vlayer(c, cam, 0.15):
        base = hz - 120
        ridge(c, -2600, 3800, base - 250, 300, 1.7 + seed, 1.3, '#ffffff', True, 3200, 2.5)
        ridge(c, -2600, 3800, base - 140, 280, 1.7 + seed, 1.3, PAL['far'], False, 3200)
        ridge(c, -2600, 3800, base - 40, 160, 4.1 + seed, 1.8, '#ffffff', True, 3200, 2.5)
        ridge(c, -2600, 3800, base + 30, 150, 4.1 + seed, 1.8, PAL['far2'], False, 3200)
    with vlayer(c, cam, 0.4):
        b2 = hz - 40
        ridge(c, -2600, 3800, b2, 70, 2.9 + seed, 1.1, PAL['mid'], True, 3200, 2.5)
        for i in range(60):
            xx = -1800 + i * 95 + 40 * hash01(i, 3 + seed)
            yy = ridge_y(xx, b2, 70, 2.9 + seed, 1.1) + 20 + 90 * hash01(i, 4 + seed)
            spruce(c, xx, yy, 60 + 40 * hash01(i, 5 + seed), '#3f5f58', 0.8)
    if mid_trees:
        with vlayer(c, cam, 0.7):
            for i in range(34):
                xx = -1400 + i * 120 + 60 * hash01(i, 6 + seed)
                spruce(c, xx, hz + 24 + 30 * hash01(i, 7 + seed), 170 + 110 * hash01(i, 8 + seed), '#2f5044', 1.0)
    if ground:
        with vlayer(c, cam, 1.0):
            c.drawRect(skia.Rect.MakeLTRB(-3000, hz, 5000, 5000),
                       fillp(None, 1, shader=lin(0, hz, 0, hz + 900, [PAL['snow1'], PAL['snow0'], PAL['snow0']])))
            c.drawLine(-3000, hz, 5000, hz, strokep(INK, 2.5, 0.3))
            for i in range(30):
                xx = -1500 + i * 210 + 90 * hash01(i, 9 + seed)
                yy = hz + 60 + 800 * hash01(i, 10 + seed)
                c.drawOval(skia.Rect.MakeXYWH(xx, yy, 140 + 120 * hash01(i, 2), 10 + 8 * hash01(i, 1)), fillp(PAL['shadow'], 0.35))


def lake(c, x, y, rx, ry, seed=0):
    p = smooth_path([(x + rx * math.cos(a) * (1 + 0.06 * math.sin(a * 3 + seed)), y + ry * math.sin(a) * (1 + 0.08 * math.cos(a * 2 + seed)))
                     for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], True, 0.5)
    c.drawPath(p, fillp(None, 1, shader=lin(0, y - ry, 0, y + ry, [PAL['lake2'], PAL['lake'], '#e8f1f8'])))
    c.drawPath(p, strokep('#ffffff', 10))
    c.drawPath(p, strokep(INK, 2, 0.25))
    c.save()
    c.clipPath(p, doAntiAlias=True)
    for k in range(6):
        xx = x - rx + (k + 0.5) * 2 * rx / 6
        c.drawOval(skia.Rect.MakeXYWH(xx - rx * 0.12, y - ry * 0.5 + ry * hash01(k, seed + 7), rx * 0.3, ry * 0.18), fillp('#ffffff', 0.55))
    for k in range(4):
        x0 = x - rx * 0.7 + k * rx * 0.4
        c.drawPath(poly([(x0, y - ry * 0.3), (x0 + rx * 0.08, y - ry * 0.05), (x0 + rx * 0.02, y + ry * 0.2), (x0 + rx * 0.12, y + ry * 0.45)], False),
                   strokep('#a9c2d6', 1.6, 0.7))
    c.drawPath(smooth_path([(x - rx * 0.6, y - ry * 0.55), (x, y - ry * 0.7), (x + rx * 0.5, y - ry * 0.5)], False), strokep('#ffffff', 5, 0.7))
    c.restore()


# ------------------------------------------------------------------ S1 / S11: the hook (sack falling to the lake) and the loop
TC0 = 0.9           # tc (seconds since the sack left the plane) at frame 0
TL = 3.8            # tc when the sack lands on the lake
HK_DOOR_Y = 430
HK_X0, HK_V, HK_K = 840.0, 130.0, 1.15
HK_LAND = (690.0, 1450.0)
HK_CAB = (170, 1170, 270)
HK_FAM = [(300, 1186, 122), (410, 1190, 128), (512, 1183, 100)]
PLANE_S = 0.85


def hk_door(tc):
    return HK_X0 - HK_V * tc, HK_DOOR_Y + 4 * math.sin(tc * 1.3)


def hk_sack(tc):
    if tc < 0:
        dx, dy = hk_door(tc)
        return dx - 2, dy - 18, 8 * math.sin(tc * 3)
    x = HK_X0 - HK_V * HK_K * (1 - math.exp(-min(tc, TL) / HK_K))
    u = clamp(tc / TL)
    y = HK_DOOR_Y - 18 + (HK_LAND[1] - HK_DOOR_Y + 18) * u ** 1.4
    if tc < TL:
        rot = 230 * tc + 8 * math.sin(tc * 5)
    else:
        rot = 78 + 14 * math.exp(-(tc - TL) * 7) * math.sin((tc - TL) * 30)
    return x, y, rot


def cam_hook(tc):
    keys = [(-2.3, (780.0, 800.0, 0.95)), (TC0, (527.0, 820.0, 1.12)), (2.9, (560.0, 950.0, 0.8)), (TL, (620.0, 1150.0, 1.05)), (4.6, (640.0, 1200.0, 1.12))]
    cx, cy, z = herm(keys, tc)
    cam = VCam(cx + 3 * math.sin(tc * 0.9), cy + 2 * math.sin(tc * 0.7), z)
    if TL <= tc < TL + 0.3:
        cam = shake_cam(cam, 0.5 * (1 - (tc - TL) / 0.3), tc, 3)
    return cam


def hook_family(c, tc, T):
    landed = tc >= TL
    for i, (x, g, h) in enumerate(HK_FAM):
        spec = FAM[i]
        out = 1.0     # already outside (she waits until they come out)
        dx = HK_CAB[0] - HK_CAB[2] * 0.26
        if out < 1:
            xx = lerp(dx + 10, x, ease_io(out))
            P = run_pose(xx, g, h, T * 9 + i, 0.5, 1, lean=4, expr='alert', facing=0.5, look=1.2)
            if out <= 0:
                continue
        else:
            jump = 0.0
            if landed:
                jump = abs(math.sin((tc - TL) * 7 + i)) * 7 * (h / 90) * (1 - ramp(tc, TL + 1.2, TL + 1.6))
            P = p_stand(x, g - jump, h, 1 if i < 2 else -1, expr='joy' if landed else 'alert', facing=0.25 if i < 2 else -0.25,
                        look=1.5 if not landed else 0.6, tilt=-4 if i < 2 else 4)
            P['f1'] = (P['f1'][0], g - jump)
            P['f2'] = (P['f2'][0], g - jump)
            P['gy'] = g
            if i == 1:
                both_up(P, T, 1.0, i)
            else:
                wave_up(P, T, -1 if i == 0 else 1, 1.0, i * 1.7)
        draw_fig(c, spec, P, T, mouth=0)


def hook_scene(c, cam, tc, T_anim=None):
    Ta = 100.0 + tc if T_anim is None else T_anim
    land_bg(c, cam, Ta, hz=1000, seed=0.0, mid_trees=True, sun=(1150, 760))
    with vlayer(c, cam, 1.0):
        # distant cabins with smoke along the far shore, the lake, spruce around it
        for k, (xx, yy, ww) in enumerate(((-260, 1060, 120), (1320, 1080, 130), (1720, 1050, 110))):
            cabin(c, xx, yy, ww, Ta, 0.0, 0.8, 0.8, seed=k + 3)
        lake(c, 1500, 1260, 300, 70, 2)
        lake(c, 640, 1420, 560, 170, 0)
        for k in range(16):
            xx = -500 + k * 150 + 40 * hash01(k, 21)
            if 0 < xx < 560:
                continue
            spruce(c, xx, 1130 + 40 * hash01(k, 22), 150 + 80 * hash01(k, 23), '#2a4a3e')
        cab_door = cabin(c, HK_CAB[0], HK_CAB[1], HK_CAB[2], Ta, door=1.0 if tc > -2.2 else 0.0, lit=0.85, smoke=1.0)
        spruce(c, 40, 1180, 260, '#24443a')
        hook_family(c, tc, Ta)
        # the plane (flying left, nose left), Esther in the door
        dx, dy = hk_door(tc)
        occ = occupant_esther('hold', Ta) if tc < 0 else occupant_esther('wave', Ta, ease_out(ramp(tc, 0.15, 0.6)))
        # the sack (behind the plane while still in the door)
        sx, sy, sr = hk_sack(tc)
        if tc >= TL:
            puff(c, sx, sy + 26, tc - TL, 1.3)
        plane(c, dx, dy, PLANE_S, Ta, -1, bank=2 * math.sin(tc * 0.8), occupant=occ)
        if tc < TL:
            # motion streaks behind the falling sack
            if tc > 0.05:
                for k in range(3):
                    c.drawLine(sx - 14 + k * 14, sy - 50 - k * 6, sx - 10 + k * 12, sy - 110 - 20 * k, strokep('#ffffff', 4, 0.5))
            sack(c, sx, sy, 48 + 32 * ease_out(ramp(tc, 0.0, 0.5)), sr, held=tc < 0)
        else:
            sack(c, sx, sy + 8, 80, sr)
            if tc < TL + 0.5:
                puff(c, sx, sy + 26, tc - TL + 0.25, 0.8)
        # foreground spruce, bottom corners (never over the family or the lake)
        spruce(c, -60, 1900, 520, '#1f3d33')
        spruce(c, 1180, 1940, 560, '#1f3d33')
    snowfall(c, Ta, 0.6)
    K.vvignette(c, 0.3)


def sh_hook(c, lt, dur, T):
    tc = T + TC0
    hook_scene(c, cam_hook(tc), tc)


def sh_loop(c, lt, dur, T):
    tc = T - TOTAL + TC0
    hook_scene(c, cam_hook(tc), tc)


# ------------------------------------------------------------------ S2/S3/S7c/S8a: inside the plane, door open
DOOR = (440, 470, 610, 840)          # x, y, w, h of the open door (world)


def door_view(c, T, lt, mode, fam_out=1.0, sack_out=None):
    """the view down through the open door: mountains on the horizon, snowy forest, frozen lake, the family's cabin"""
    x0, y0, w, h = DOOR
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, w, h), fillp(None, 1, shader=lin(0, y0, 0, y0 + 200, ['#9fb6d8', '#f0dcc8'])))
    scroll = 22 * T
    ridge(c, x0 - 400, x0 + w + 400, y0 + 175, 60, 1.2 - scroll * 0.0004, 1.5, '#ffffff', True, y0 + h, 2)
    ridge(c, x0 - 400, x0 + w + 400, y0 + 195, 40, 2.4 - scroll * 0.0008, 2.0, '#b9c4da', False, y0 + h)
    c.drawRect(skia.Rect.MakeLTRB(x0, y0 + 205, x0 + w, y0 + h), fillp(None, 1, shader=lin(0, y0 + 205, 0, y0 + h, ['#dfe7f2', '#f7f9fc'])))
    off = (scroll * 1.5) % 140
    for k in range(-1, 6):
        for j in range(4):
            yy = y0 + 240 + j * 50 + 30 * hash01(k, j)
            xx = x0 + k * 140 + off + 40 * hash01(k, j + 3) + j * 30
            spruce(c, xx, yy, 34 + 12 * j, '#2f5044', 0.8)
    lx = x0 + 200 + scroll * 0.6
    lake(c, lx, y0 + 560, 170, 58, 1)
    cx_ = x0 + 380 + scroll * 0.6
    door_pt = cabin(c, cx_, y0 + 440, 150, T, door=fam_out, lit=0.8, smoke=1.0, seed=5)
    if mode in ('drop', 'smile', 'aim'):
        for i in range(3):
            k = ramp(fam_out, i * 0.33, (i + 1) * 0.33)
            if k <= 0:
                continue
            xx = lerp(door_pt[0] + 6, cx_ + 84 - i * 52, ease_io(k))
            P = p_stand(xx, y0 + 470 + i * 4, 70 if i < 2 else 58, 1, expr='joy' if mode == 'smile' else 'alert', facing=0.2,
                        look=1.5)
            if k >= 1:
                if mode == 'smile':
                    both_up(P, T, 1.0, i)
                else:
                    wave_up(P, T, -1, 1.0, i)
            draw_fig(c, FAM[i], P, T, mouth=0)
    for i in range(14):
        yy = y0 + hash01(i, 71) * h
        xx = x0 + ((hash01(i, 72) * w - T * 900) % (w + 200)) - 100
        c.drawLine(xx, yy, xx + 120, yy, strokep('#ffffff', 2.5, 0.35))
    if sack_out is not None:
        sx, sy, sr = sack_out
        sack(c, sx, sy, 150, sr)


def pilot_silhouette(c, T):
    # seat back, shoulders and the back of a head in a dark cap: no face, no features
    draw(c, rrect(20, 640, 250, 520, 40), '#4a3a30', INK, 4)
    c.drawPath(smooth_path([(-20, 1000), (20, 760), (150, 700), (280, 770), (300, 1000)], True, 0.4), fillp('#1c1e26'))
    c.drawCircle(150 + 2 * math.sin(T * 0.8), 600, 78, fillp('#1c1e26'))
    c.drawPath(smooth_path([(76, 590), (90, 520), (150, 506), (212, 524), (226, 590)], True, 0.4), fillp('#2c303c'))
    c.drawArc(skia.Rect.MakeLTRB(72, 522, 228, 678), 200, 60, False, strokep('#f0d8b8', 5, 0.6))
    c.drawArc(skia.Rect.MakeLTRB(-4, 700, 296, 1000), 210, 40, False, strokep('#f0d8b8', 4, 0.4))


def esther_in_plane(c, T, mode, lt, rel=None):
    """Esther seated by the open door, facing it (right). Returns the sack position (or None once it has gone)"""
    h = 640
    u = h / 90.0
    hip = (290, 1300)
    if mode == 'drop':
        lean = 18 + 4 * math.sin(T * 1.3)
        expr = 'focus' if T < 5.62 else 'warm'
        P = sit_pose(hip[0], hip[1], h, 1, lean=lean, expr=expr, facing=0.55, nod=0.35, look=0.0)
    elif mode == 'smile':
        P = sit_pose(hip[0], hip[1], h, 1, lean=22, expr='warm', facing=0.6, nod=0.45)
    elif mode == 'aim':
        P = sit_pose(hip[0], hip[1], h, 1, lean=26, expr='aim', facing=0.6, nod=0.4, tilt=6)
    else:   # laugh
        P = sit_pose(hip[0], hip[1], h, 1, lean=lerp(8, 2, ramp(lt, 0, 0.6)), expr='laugh', facing=0.45,
                     tilt=-8 + 3 * math.sin(T * 8) * (1 - ramp(lt, 0.7, 1.0)))
    W = W_of(P)
    sack_pos = None
    if mode == 'drop':
        if rel is None or T < rel:
            hold = (560 + 4 * math.sin(T * 2), 1170 + 6 * math.sin(T * 1.7))
            P['hlw'] = (hold[0] - 48, hold[1] - 26)
            P['hrw'] = (hold[0] + 34, hold[1] - 40)
            sack_pos = (hold[0], hold[1], -6 + 4 * math.sin(T * 2))
        else:
            k = ease_io(ramp(T, rel + 0.15, rel + 0.6))
            P['hlw'] = (lerp(512, W(-4, -40)[0], k), lerp(1144, W(-4, -40)[1], k))
            wv = ease_io(ramp(T, rel + 0.2, rel + 0.6))
            P['hrw'] = (lerp(594, 640 + 14 * math.sin(T * 9), wv), lerp(1130, 1150 + 8 * math.sin(T * 9 + 1), wv))
        P['reach_l'] = P['reach_r'] = 1.12
        P['el'], P['er'] = (0.0, 1.0), (0.2, 1.0)
    elif mode == 'smile':
        P['hlw'] = W(-2, -40)
        P['hrw'] = (650 + 16 * math.sin(T * 9), 1130 + 8 * math.sin(T * 9 + 1))
        P['reach_r'] = 1.12
        P['el'], P['er'] = (0.0, 1.0), (0.2, 1.0)
    elif mode == 'aim':
        hold = (600 + 3 * math.sin(T * 3), 1120)
        P['hlw'] = (hold[0] - 46, hold[1] - 26)
        P['hrw'] = (hold[0] + 34, hold[1] - 40)
        P['reach_l'] = P['reach_r'] = 1.15
        P['el'], P['er'] = (0.0, 1.0), (0.2, 1.0)
        sack_pos = (hold[0], hold[1], -4)
    else:
        bounce = 6 * math.sin(T * 14) * (1 - ramp(lt, 0.7, 1.0))
        P['hlw'] = (W(-8, -30)[0], W(-8, -30)[1] + bounce)
        P['hrw'] = (W(16, -30)[0], W(16, -30)[1] + bounce)
        sack_pos = ((P['hlw'][0] + P['hrw'][0]) / 2 + 10, P['hlw'][1] + 6, 70)
    draw_fig(c, ESTHER, P, T, arms=False)
    if sack_pos:
        sack(c, sack_pos[0], sack_pos[1], 150, sack_pos[2], held=True)
    fig_arms(c, ESTHER, P)
    return sack_pos


def plane_interior(c, cam, T, mode, lt, fam_out=1.0, rel=None):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#24262d'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fillp(None, 1, shader=lin(0, 0, 0, 1400, ['#454a55', '#2a2d35'])))
        # windshield (front, upper left) with bright sky beyond the pilot
        ws = poly([(-400, 340), (330, 300), (360, 720), (-400, 780)])
        c.drawPath(ws, fillp(None, 1, shader=lin(0, 300, 0, 780, ['#a9c0e0', '#f2dcc6'])))
        c.save()
        c.clipPath(ws, doAntiAlias=True)
        ridge(c, -400, 400, 680, 60, 0.7 + T * 0.01, 2.0, '#ffffff', True, 800, 2)
        c.restore()
        c.drawPath(ws, strokep('#1a1c22', 18))
        for k in range(6):
            xx = -200 + k * 300
            c.drawLine(xx, -400, xx + 20, 2400, strokep('#3a3e48', 6, 0.6))
        # the door
        x0, y0, w, h = DOOR
        dr = rrect(x0, y0, w, h, 30)
        sack_out = None
        if mode == 'drop' and rel is not None and T >= rel:
            t = T - rel
            sack_out = (lerp(560, 640, ease_out(min(1, t / 0.25))), 1170 + 900 * t * t, -6 + 160 * t)
            if sack_out[1] > y0 + h + 120:
                sack_out = None
        c.save()
        c.clipPath(dr, doAntiAlias=True)
        door_view(c, T, lt, mode, fam_out, sack_out)
        c.restore()
        c.drawPath(dr, strokep('#15171c', 26))
        c.drawPath(rrect(x0 - 16, y0 - 16, w + 32, h + 32, 40), strokep('#5a606c', 6))
        draw(c, rrect(x0 - 30, y0 + h - 10, w + 60, 40, 12), '#3a3e48', INK, 4)
        pilot_silhouette(c, T)
        esther_in_plane(c, T, mode, lt, rel)
        # seat / floor panel in front of her legs
        c.drawPath(smooth_path([(-400, 1290), (200, 1270), (620, 1290), (1500, 1300), (1500, 2600), (-400, 2600)], True, 0.2),
                   fillp(None, 1, shader=lin(0, 1270, 0, 1900, ['#3a3530', '#1c1a18'])))
        c.drawPath(smooth_path([(-400, 1290), (200, 1270), (620, 1290), (1500, 1300)], False), strokep('#6a5a48', 6, 0.8))
        for k in range(8):
            c.drawLine(-300 + k * 220, 1320, -280 + k * 220, 1900, strokep('#2a2622', 4, 0.6))
    K.vvignette(c, 0.42)


def sh_drop(c, lt, dur, T):
    """line 2: inside the plane: Esther at the open door, sack in hand, eyes on the cabin below; the door opens, the family
    steps out, and she lets the sack go"""
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(560, 600, e), lerp(980, 960, e), lerp(1.0, 1.07, e)), 0.35, T, 1)
    fam = ease_io(ramp(T, 4.7, 5.7))
    plane_interior(c, cam, T, 'drop', lt, fam_out=fam, rel=5.95)


def sh_why(c, lt, dur, T):
    """line 3: close on Esther, smiling down at the waving family; slow push"""
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(600, 590, e), lerp(985, 975, e), lerp(1.3, 1.42, e)), 0.3, T, 2)
    plane_interior(c, cam, T, 'smile', lt + 3.0, fam_out=1.0)


def sh_aim(c, lt, dur, T):
    """line 7c: "Her aim?": Esther squinting down, sack held out at the door"""
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(520, 560, e), lerp(1000, 990, e), lerp(1.25, 1.45, e)), 0.3, T, 4)
    plane_interior(c, cam, T, 'aim', lt + 9.0, fam_out=0.0)


def sh_laugh(c, lt, dur, T):
    """line 8a: Esther laughs (sack on her lap), then starts the line"""
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(480, 500, e), lerp(980, 990, e), lerp(1.35, 1.22, e)), 0.3, T, 5)
    plane_interior(c, cam, T, 'laugh', lt, fam_out=0.0)


# ------------------------------------------------------------------ S4: memory (sepia): the homestead, a plane, a sack, gum
def homestead_bg(c, cam, T):
    land_bg(c, cam, T, hz=1060, seed=2.6, sun=(300, 820))
    with vlayer(c, cam, 1.0):
        for k in range(9):
            xx = 760 + k * 150 + 30 * hash01(k, 31)
            spruce(c, xx, 1120 + 25 * hash01(k, 32), 200 + 90 * hash01(k, 33), '#2a4a3e')
        cabin(c, 150, 1240, 330, T, door=1.0, lit=0.7, smoke=1.0, logcol='#7a5034', seed=7, old=True)


def sh_flash_wide(c, lt, dur, T):
    """line 4a: a little girl with her family outside the homestead cabin, all looking up; a small (different, unmarked)
    plane passes and drops a sack onto open snow well away from them"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(500, 600, e) + 3 * math.sin(T * 0.8), lerp(1010, 1040, e), lerp(1.12, 1.18, e))
    rel, tl = 11.0, 11.9
    px = -500 + 600 * (T - 8.9)

    def scene():
        homestead_bg(c, cam, T)
        with vlayer(c, cam, 1.0):
            sp = None
            if T >= rel:
                t = T - rel
                u = clamp(t / (tl - rel))
                sx = (-500 + 600 * (rel - 8.9)) + 180 * (1 - math.exp(-t / 0.5))
                sy = 470 + (1300 - 470) * u ** 1.4
                if T >= tl:
                    puff(c, sx, 1322, T - tl, 1.0)
                sp = (sx, sy if T < tl else 1306, 200 * min(t, tl - rel) if T < tl else 80)
            fly = 'wave' if T > rel else 'hold'
            occ = (lambda cc: None)
            plane(c, px, 450 + 6 * math.sin(T * 1.5), 0.75, T, 1, bank=-2, body=OLD_BODY, trim=OLD_TRIM, door_open=False,
                  pilot_wave=1.0 if T > rel - 0.2 else 0.0)
            if sp:
                sack(c, sp[0], sp[1], 70, sp[2])
            seen = ramp(T, 8.9, 9.4)
            joy = T > 9.5
            g = 1290
            for spec, x, h, d in ((PA, 230, 330, 1), (MA, 400, 310, 1), (GIRL, 560, 200, 1)):
                look = 1.6 if T < tl else 0.4
                P = p_stand(x, g, h, d, expr='joy' if joy else 'smile', facing=lerp(0.1, 0.5, seen), look=look * seen,
                            tilt=-5 * seen)
                if spec is GIRL:
                    hop = abs(math.sin(T * 6)) * 10 * ramp(T, 9.4, 9.6) * (1 - ramp(T, 11.8, 12.2))
                    P['y'] -= hop
                    P['f1'] = (P['f1'][0], g - hop)
                    P['f2'] = (P['f2'][0], g - hop)
                    if T > tl:
                        P['hr'] = (30, -50)       # points at the sack
                        P['er'] = (1.0, 0.0)
                        wave_up(P, T, -1, 1.0)
                    else:
                        both_up(P, T, ramp(T, 9.4, 9.8), 1.0)
                elif spec is PA:
                    wave_up(P, T, -1, ramp(T, 9.3, 9.8), 0.5)
                else:
                    P['hl'] = (-13, -30)
                    P['hr'] = (lerp(13, 16, seen), lerp(-30, -62, seen * 0.0))
                draw_fig(c, spec, P, T, mouth=0)
    sepia(c, scene, 0.78)
    K.vvignette(c, 0.5)
    tint(c, '#ffd9a0', 0.08)
    grain(c, T)


def newspaper(c, x, y, s, unroll=0.0, rot=0.0, gum=0.0):
    """rolled newspaper (grey squiggle lines, no masthead, no print) that opens to show a small plain gum pack"""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    lw = max(1.4, s * 0.02)
    if unroll < 0.05:
        draw(c, rrect(-0.5 * s, -0.11 * s, s, 0.22 * s, 0.1 * s), '#ece6d6', INK, lw)
        for k in range(3):
            c.drawLine(-0.36 * s + k * 0.3 * s, -0.11 * s, -0.3 * s + k * 0.3 * s, 0.11 * s, strokep('#9a9a9a', lw * 0.6))
        draw(c, oval(0.5 * s, 0, 0.06 * s, 0.11 * s), '#d8d2c2', INK, lw)
        c.drawLine(-0.05 * s, -0.12 * s, -0.05 * s, 0.12 * s, strokep('#c8453a', lw * 1.4))
    else:
        w = lerp(0.3, 1.0, unroll) * s
        h = 0.7 * s
        draw(c, rect(-w / 2, -h / 2, w, h), '#f0ebdd', INK, lw)
        for k in range(7):
            yy = -h / 2 + (k + 1) * h / 8.5
            if k == 0:
                c.drawLine(-w * 0.42, yy, w * 0.42, yy, strokep('#8a8a8a', lw * 1.8))
                continue
            xs = [-w * 0.42, -w * 0.05] if k > 1 else [-w * 0.42]
            for x0 in xs:
                p = smooth_path([(x0 + j * w * 0.06, yy + (j % 2) * 2) for j in range(7)], False, 0.5)
                c.drawPath(p, strokep('#a8a8a8', lw * 0.8))
        if gum > 0:
            pass
    c.restore()


def gum_pack(c, x, y, s, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    lw = max(1.4, s * 0.03)
    draw(c, rrect(-0.5 * s, -0.22 * s, s, 0.44 * s, 0.06 * s), '#f39ab8', INK, lw)
    c.drawRect(skia.Rect.MakeLTRB(-0.5 * s + lw, -0.06 * s, 0.5 * s - lw, 0.06 * s), fillp('#ffffff', 0.85))
    c.drawLine(0.32 * s, -0.22 * s, 0.32 * s, 0.22 * s, strokep('#d9709a', lw * 0.8))
    c.restore()


def sh_flash_paper(c, lt, dur, T):
    """line 4b-1: closer: the girl in her snowsuit; a rolled newspaper drops from the little plane (the pilot leaning out,
    waving) and lands in the snow beside her"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(540, 560, e), lerp(990, 980, e), lerp(1.0, 1.06, e))
    tl = 13.38

    def scene():
        land_bg(c, cam, T, hz=1060, seed=2.6, sun=(300, 820))
        with vlayer(c, cam, 1.0):
            for k in range(5):
                spruce(c, 640 + k * 170, 1140 + 20 * hash01(k, 41), 230 + 70 * hash01(k, 42), '#2a4a3e')
            plane(c, 980 - 160 * (T - 12.75), 330, 0.55, T, -1, bank=-6, body=OLD_BODY, trim=OLD_TRIM, door_open=False,
                  pilot_wave=1.0)
            u = clamp((T - 12.75) / (tl - 12.75))
            nx, ny = lerp(860, 760, u), lerp(360, 1418, u ** 1.5)
            if T >= tl:
                puff(c, 760, 1430, T - tl, 0.8)
                newspaper(c, 760, 1422, 110, 0, 8)
            else:
                newspaper(c, nx, ny, 110, 0, 300 * u)
            g = 1440
            P = p_stand(420, g, 420, 1, expr='beam', facing=0.45, look=1.6 if T < tl else 0.2, tilt=-6 if T < tl else 4)
            if T < tl:
                both_up(P, T, ramp(T, 12.8, 13.1), 0.5)
            else:
                P['hr'] = (30, -46)
                P['er'] = (1.0, 0.0)
                P['hl'] = (-22, -58 + 4 * math.sin(T * 9))
                P['el'] = (-1.0, 0.2)
            draw_fig(c, GIRL, P, T, mouth=0)
    sepia(c, scene, 0.78)
    K.vvignette(c, 0.5)
    tint(c, '#ffd9a0', 0.08)
    grain(c, T)


def sh_flash_gum(c, lt, dur, T):
    """line 4b-2: kneeling in the snow she unrolls it: a tiny plain gum pack, just for her. She hugs it and waves up at the
    plane, the pilot waving back from the window"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(540, 560, e) + 2 * math.sin(T), lerp(1000, 985, e), lerp(1.15, 1.28, e))

    def scene():
        land_bg(c, cam, T, hz=1060, seed=2.6, sun=(300, 820))
        with vlayer(c, cam, 1.0):
            for k in range(5):
                spruce(c, 700 + k * 170, 1150 + 20 * hash01(k, 41), 230 + 70 * hash01(k, 42), '#2a4a3e')
            ang = (T - 13.75) * 0.9
            plane(c, 760 + 170 * math.cos(ang + 2.0), 400 + 40 * math.sin(ang + 2.0), 0.42, T, 1 if math.sin(ang + 2.0) > 0 else -1,
                  bank=8, body=OLD_BODY, trim=OLD_TRIM, door_open=False, pilot_wave=1.0)
            g = 1320
            h = 480
            u = h / 90
            unroll = ease_io(ramp(T, 13.95, 14.45))
            lift = ease_io(ramp(T, 14.5, 14.85))
            hug = ease_io(ramp(T, 15.05, 15.4))
            P = p_kneel(500, g, h, 1, lean=lerp(10, 2, hug), expr='beam' if T > 14.45 else 'smile', facing=0.4,
                        nod=lerp(0.4, 0.0, max(lift, hug)), look=lerp(0.0, 1.6, hug), tilt=lerp(0, -6, hug))
            W = W_of(P)
            paper_c = W(16, -40)
            P['hlw'] = (paper_c[0] - lerp(18, 50, unroll), paper_c[1] + 4)
            P['hrw'] = (paper_c[0] + lerp(18, 50, unroll), paper_c[1] + 4)
            P['reach_l'] = P['reach_r'] = 1.1
            P['el'], P['er'] = (-0.2, 1.0), (0.4, 1.0)
            gum_at = None
            if lift > 0:
                chest = W(4, -46)
                up = (paper_c[0] + 10, paper_c[1] - 70)
                gp = (lerp(up[0], chest[0], hug), lerp(lerp(paper_c[1], up[1], lift), chest[1], hug))
                P['hrw'] = gp
                gum_at = gp
                if hug > 0:
                    P['hlw'] = (lerp(paper_c[0] - 50, W(-26, -78)[0] + 6 * math.sin(T * 9), hug),
                                lerp(paper_c[1] + 4, W(-26, -78)[1], hug))
                    P['el'] = (-1.0, 0.2)
            draw_fig(c, GIRL, P, T, arms=False, mouth=0)
            if hug < 0.5:
                newspaper(c, paper_c[0], paper_c[1], 160 * lerp(1, 0.9, unroll), unroll, -4)
            else:
                newspaper(c, paper_c[0] + 40, g - 6, 100, 1.0, -10)
            hands = fig_arms(c, GIRL, P)
            if gum_at is not None:
                hand_dot(c, GIRL, hands[1][0] + 4, hands[1][1] + 2, u)
                gum_pack(c, hands[1][0] + 4, hands[1][1] - 24, 58, -10 + 10 * hug)
                for k in range(5):
                    ph = (T * 1.3 + k / 5) % 1
                    a_ = math.radians(k * 72 + T * 40)
                    c.drawCircle(hands[1][0] + math.cos(a_) * (40 + 30 * ph), hands[1][1] - 6 + math.sin(a_) * (40 + 30 * ph),
                                 5 * (1 - ph), fillp('#fff2b0', 0.9 * (1 - ph) * lift))
            elif unroll > 0.6:
                gum_pack(c, paper_c[0] + 10, paper_c[1] - 4, 46 * ramp(unroll, 0.6, 1.0), 0)
    sepia(c, scene, 0.78)
    K.vvignette(c, 0.5)
    tint(c, '#ffd9a0', 0.08)
    grain(c, T)


# ------------------------------------------------------------------ S5: she heard about a family living off the land
def bare_cabin_scene(c, T, x, y, s, turn=0.0):
    """inside a soft circular vignette: three tired people outside a small bare cabin (no smoke) in grey-blue light"""
    c.drawRect(skia.Rect.MakeLTRB(x - 400 * s, y - 400 * s, x + 400 * s, y + 400 * s),
               fillp(None, 1, shader=lin(0, y - 300 * s, 0, y + 100 * s, ['#9aa8c0', '#d8dde8'])))
    ridge(c, x - 600 * s, x + 600 * s, y - 60 * s, 60 * s, 3.3, 2.5, '#eef2f8', True, y + 400 * s, 2)
    for k in range(8):
        spruce(c, x - 330 * s + k * 95 * s, y + 10 * s + 15 * s * hash01(k, 51), (130 + 60 * hash01(k, 52)) * s, '#3a5048', 0.7)
    c.drawRect(skia.Rect.MakeLTRB(x - 400 * s, y + 30 * s, x + 400 * s, y + 400 * s), fillp('#e6ebf2'))
    cabin(c, x - 120 * s, y + 60 * s, 230 * s, T, door=0.3, lit=0.15, smoke=0.0, logcol='#6a5040', seed=9)
    for i, (xx, hh) in enumerate(((x + 20 * s, 205 * s), (x + 120 * s, 215 * s), (x + 215 * s, 180 * s))):
        P = p_stand(xx, y + 110 * s, hh, -1 if turn > 0.5 else 1, expr='sadsoft', facing=lerp(0.15, -0.45, turn), nod=0.25,
                    tilt=-3 + 2 * i)
        P['hl'] = (-12, -32)
        P['hr'] = (12, -32)
        draw_fig(c, FAM[i], P, T, mouth=0)


def sh_heard(c, lt, dur, T):
    """line 5: grown-up Esther, head tilted, leaning in to listen, hand on her chest; beside her, a soft vignette of a family
    of three outside a bare cabin. The memory tint fades out."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(500, 570, e) + 2 * math.sin(T * 0.8), lerp(960, 930, e), lerp(1.0, 1.07, e))

    def scene():
        def bg():
            land_bg(c, cam, T, hz=1150, seed=0.9, sun=(900, 900))
        soft_blur(c, bg, 6)
        with vlayer(c, cam, 1.0):
            g = 1300
            h = 540
            P = p_stand(250, g, h, 1, rot=7, expr='listen', facing=0.55, tilt=6, nod=0.1)
            W = W_of(P)
            P['hlw'] = W(2, -46)
            P['hr'] = (22, -40)
            P['el'], P['er'] = (0.2, 1.0), (0.6, 0.6)
            draw_fig(c, ESTHER, P, T)
            # the vignette
            vx, vy, vr = 700, 760, 280
            a = ease_out(ramp(lt, 0.3, 1.1))
            c.saveLayerAlpha(None, int(255 * a))
            glow(c, vx, vy, vr * 1.25, '#ffffff', 0.6)
            clip = oval(vx, vy, vr, vr)
            c.save()
            c.clipPath(clip, doAntiAlias=True)
            bare_cabin_scene(c, T, vx, vy + 20, 1.0, turn=ease_io(ramp(T, 20.7, 21.2)))
            c.restore()
            c.drawPath(clip, strokep('#ffffff', 12, 0.9))
            c.drawPath(clip, strokep(INK, 2.5, 0.4))
            for k in range(3):
                r = 26 - k * 7
                c.drawCircle(vx - vr * 0.78 - k * 46, vy + vr * 0.72 + k * 40, r, fillp('#ffffff', 0.85))
            c.restore()
    sepia(c, scene, 0.78 * (1 - ease_io(ramp(lt, 0.0, 0.8))))
    K.vvignette(c, 0.32)


# ------------------------------------------------------------------ S6: the squirrel line: one tiny portion, three people
def cabin_room(c, cam, T, stove=1.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a1f18'))
    with vlayer(c, cam, 0.95):
        c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 1500), fillp('#5e4230'))
        for k in range(22):
            yy = -400 + k * 80
            c.drawLine(-400, yy, 1500, yy, strokep('#3e2a1e', 5))
            c.drawLine(-400, yy + 12, 1500, yy + 12, strokep('#7a5a40', 3, 0.5))
        # small window, cold blue light, snow on the sill
        draw(c, rect(120, 420, 260, 300), '#9fb8d8', '#4a3424', 14)
        c.drawLine(250, 420, 250, 720, strokep('#4a3424', 10))
        c.drawLine(120, 570, 380, 570, strokep('#4a3424', 10))
        c.drawPath(smooth_path([(120, 720), (180, 700), (250, 712), (330, 698), (380, 720)], True, 0.4), fillp('#ffffff'))
        c.drawPath(poly([(120, 720), (380, 720), (520, 1250), (40, 1250)]), fillp('#bcd4f0', 0.07))
        # wood stove at the right with a warm glow
        draw(c, rrect(820, 900, 220, 260, 20), '#2a2a2e', INK, 5)
        c.drawLine(930, 900, 930, 300, strokep('#2a2a2e', 34))
        fl = 0.8 + 0.2 * math.sin(T * 9) * math.sin(T * 5.3)
        draw(c, rrect(870, 990, 120, 90, 12), mix('#5a2a10', '#ffb050', 0.8 * fl * stove), INK, 4)
        glow(c, 930, 1040, 360, '#ff9a40', 0.25 * stove * fl)


def sh_table(c, lt, dur, T):
    """line 6a: a modest cabin table: one tiny portion on a single plate; three people, three forks reaching. Sad but gentle"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(540 + 2 * math.sin(T * 0.7), lerp(1090, 1120, e), lerp(1.18, 1.3, e))
    cabin_room(c, cam, T)
    with vlayer(c, cam, 1.0):
        reach = ease_io(ramp(lt, 0.3, 1.1))
        seats = [(FAM[1], 540, 1196, 500, 1, 0.0), (FAM[0], 250, 1262, 520, 1, 0.55), (FAM[2], 830, 1262, 470, -1, -0.55)]
        Ps = []
        for spec, x, hip, h, d, fc in seats:
            P = sit_pose(x, hip, h, d, lean=6 if fc else 0, expr='sadsoft', facing=fc, nod=0.35, look=0.0, nolegs=True)
            Ps.append(P)
            draw_fig(c, spec, P, T, arms=False, mouth=0)
        # table top + skirt in front of their laps
        top = poly([(170, 1150), (910, 1150), (1010, 1262), (70, 1262)])
        draw(c, top, None, INK, 4, shader=lin(0, 1150, 0, 1262, ['#9a6a40', '#b07a4a']))
        for k in range(5):
            c.drawLine(190 + k * 170, 1152, 110 + k * 210, 1260, strokep('#7a5232', 2.5, 0.5))
        draw(c, rect(70, 1262, 940, 46), '#7a5232', INK, 4)
        for x in (110, 970):
            c.drawLine(x, 1308, x, 1800, strokep('#6a4428', 22))
        # one plate, one tiny portion
        draw(c, oval(540, 1206, 92, 26), '#eef0f2', INK, 3)
        draw(c, oval(540, 1206, 64, 17), '#dfe3e8', None, 0)
        draw(c, oval(540, 1200, 13, 7), '#8a5a3a', INK, 2)
        for k in range(3):   # thin steam
            ph = (T * 0.4 + k / 3) % 1
            c.drawCircle(540 + 10 * math.sin(T * 2 + k), 1190 - ph * 90, 6 + 6 * ph, fillp('#ffffff', 0.2 * math.sin(ph * math.pi)))
        targets = [((548, 1190), (468, 1172)), ((478, 1208), (330, 1228)), ((602, 1208), (750, 1228))]
        for (spec, x, hip, h, d, fc), P, (fork_t, rest) in zip(seats, Ps, targets):
            W = W_of(P)
            rest_w = W(0, -30)
            ft = (lerp(rest_w[0] + d * 30, fork_t[0], reach), lerp(rest_w[1], fork_t[1], reach))
            if d > 0 and fc > 0:
                P['hrw'], P['hlw'] = ft, rest
            elif fc < 0:
                P['hlw'], P['hrw'] = ft, rest
            else:
                P['hrw'], P['hlw'] = ft, rest
            P['reach_l'] = P['reach_r'] = 1.15
            P['el'], P['er'] = (-0.3, 1.0), (0.3, 1.0)
            hands = fig_arms(c, spec, P)
            hk = 1 if 'hrw' in P and P['hrw'] == ft else -1
            hx, hy = hands[hk]
            ang = math.atan2(540 - hx, 1204 - hy)
            fx, fy = hx + math.sin(ang) * 46, hy + math.cos(ang) * 46
            c.drawLine(hx, hy, fx, fy, strokep('#9aa0a8', 4))
            for tk in (-1, 0, 1):
                c.drawLine(fx + math.cos(ang) * tk * 4, fy - math.sin(ang) * tk * 4,
                           fx + math.sin(ang) * 14 + math.cos(ang) * tk * 4, fy + math.cos(ang) * 14 - math.sin(ang) * tk * 4,
                           strokep('#9aa0a8', 2.2))
            hand_dot(c, spec, hx, hy, h / 90)
    K.vvignette(c, 0.5)


def sh_esther_sad(c, lt, dur, T):
    """line 6b: close on Esther, quietly sad, remembering (oval mouth while she speaks)"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(540 + 2 * math.sin(T * 0.8), lerp(1090, 1080, e), lerp(1.45, 1.55, e))

    def bg():
        land_bg(c, cam, T, hz=1150, seed=0.9, sun=(900, 900))
    soft_blur(c, bg, 8)
    with vlayer(c, cam, 1.0):
        P = p_stand(540, 1500, 600, 1, expr='sadtalk', facing=0.25, tilt=-4, nod=0.15)
        W = W_of(P)
        P['hlw'] = W(-5, -47)
        P['hrw'] = W(6, -45)
        P['el'], P['er'] = (-0.6, 0.8), (0.6, 0.8)
        draw_fig(c, ESTHER, P, T)
    K.vvignette(c, 0.36)


# ------------------------------------------------------------------ S7a: she starts: plane over that cabin, family runs out
def sh_started(c, lt, dur, T):
    """line 7a: the plane banks over the family's cabin; a sack drops onto open snow; the three run toward it, arms up;
    Esther waves down from the door"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(520, 600, e) + 2 * math.sin(T), lerp(950, 960, e), lerp(1.0, 1.05, e))
    land_bg(c, cam, T, hz=1100, seed=1.7, sun=(820, 860))
    rel, tl = 26.66, 27.4
    px = -260 + 1000 * (T - 25.8)
    with vlayer(c, cam, 1.0):
        for k in range(6):
            spruce(c, 700 + k * 160, 1150 + 20 * hash01(k, 61), 210 + 60 * hash01(k, 62), '#2a4a3e')
        dpt = cabin(c, 180, 1240, 300, T, door=1.0, lit=0.6, smoke=0.7, logcol='#6a5040', seed=9)
        occ = occupant_esther('hold', T) if T < rel else occupant_esther('wave', T, ease_out(ramp(T, rel + 0.1, rel + 0.5)))
        plane(c, px, 430 + 8 * math.sin(T * 2), 0.7, T, 1, bank=-10 + 6 * math.sin(T), occupant=occ)
        if T < rel:
            sack(c, px - 2, 430 - 14 + 8 * math.sin(T * 2), 40, 0, held=True)
        else:
            t = T - rel
            u = clamp(t / (tl - rel))
            sx = (-260 + 1000 * (rel - 25.8)) + 230 * (1 - math.exp(-t / 0.45))
            sy = 416 + (1318 - 416) * u ** 1.4
            if T >= tl:
                puff(c, sx, 1330, T - tl, 1.0)
                sack(c, sx, 1318, 64, 78)
            else:
                sack(c, sx, sy, 64, 220 * t)
        run = ease_in(ramp(T, 27.4, 27.98)) * 0.6 + 0.4 * ramp(T, 27.4, 27.98)
        for i, (x0, x1, h) in enumerate(((390, 560, 210), (520, 690, 220), (260, 430, 175))):
            x = lerp(x0, x1, run)
            g = 1270 + i * 6
            if T < 27.4:
                P = p_stand(x, g, h, 1, expr='alert', facing=0.3, look=1.5, tilt=-4)
                both_up(P, T, ramp(T, 25.9 + i * 0.1, 26.3 + i * 0.1), i)
            else:
                P = run_pose(x, g, h, T * 11 + i * 1.3, 0.9, 1, lean=8, expr='joy', facing=0.5)
                wave_up(P, T, -1, 1.0, i)
            draw_fig(c, FAM[i], P, T, mouth=0)
    snowfall(c, T, 0.5)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S7b: 42 this year: overhead of forest and lakes
def td_tree(c, x, y, r, seed):
    pts = []
    for k in range(14):
        a = k * math.pi / 7
        rr = r * (1.0 if k % 2 == 0 else 0.62) * (0.9 + 0.2 * hash01(k, seed))
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    c.drawPath(poly(pts), fillp('#2a4a3e'))
    c.drawPath(poly(pts), strokep(INK, 1.2, 0.4))
    c.drawCircle(x - r * 0.15, y - r * 0.15, r * 0.35, fillp('#f4f8ff', 0.85))


def td_cabin(c, x, y, s):
    c.drawRect(skia.Rect.MakeXYWH(x - s / 2 + 6, y - s * 0.35 + 8, s, s * 0.7), fillp('#8ea0bc', 0.5))
    draw(c, rect(x - s / 2, y - s * 0.35, s, s * 0.7), '#f6f8fc', INK, 2)
    c.drawLine(x - s / 2, y, x + s / 2, y, strokep('#b0bccf', 2))
    c.drawRect(skia.Rect.MakeXYWH(x + s * 0.2, y - s * 0.3, s * 0.12, s * 0.12), fillp('#7a7068'))


def td_plane(c, x, y, s, ang, shadow=False):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    col = '#000000' if shadow else PLANE_BODY
    a = 0.22 if shadow else 1.0
    fus = smooth_path([(0, -1.0 * s), (0.09 * s, -0.7 * s), (0.08 * s, 0.6 * s), (0, 0.95 * s), (-0.08 * s, 0.6 * s), (-0.09 * s, -0.7 * s)])
    c.drawPath(rrect(-1.0 * s, -0.5 * s, 2.0 * s, 0.24 * s, 0.1 * s), fillp(col, a))
    c.drawPath(rrect(-0.36 * s, 0.72 * s, 0.72 * s, 0.14 * s, 0.06 * s), fillp(col, a))
    c.drawPath(fus, fillp(col, a))
    if not shadow:
        for p in (rrect(-1.0 * s, -0.5 * s, 2.0 * s, 0.24 * s, 0.1 * s), rrect(-0.36 * s, 0.72 * s, 0.72 * s, 0.14 * s, 0.06 * s), fus):
            c.drawPath(p, strokep(INK, 2.4))
        c.drawRect(skia.Rect.MakeLTRB(-0.9 * s, -0.42 * s, 0.9 * s, -0.36 * s), fillp(PLANE_TRIM))
        c.drawOval(skia.Rect.MakeLTRB(-0.06 * s, -0.62 * s, 0.06 * s, -0.4 * s), fillp('#bfe0f0'))
        c.drawOval(skia.Rect.MakeLTRB(-0.3 * s, -1.08 * s, 0.3 * s, -0.98 * s), fillp('#ffffff', 0.4))
    c.restore()


MAP_DROPS = [0.3, 0.58, 0.86, 1.14, 1.42]


def map_path(t):
    return 470 + 170 * math.sin(t * 2.1), 2400 - 1600 * t


def sh_map(c, lt, dur, T):
    """line 7b: overhead of snowy forest and frozen lakes; the plane passes and plain sacks drop one after another onto the
    lakes beside little cabins (no numbers, no labels)"""
    t = lt
    pxy = map_path(t)
    cam = VCam(540, pxy[1] + 120, lerp(1.08, 1.0, ease_io(clamp(t / dur))))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#eef3f8'))
    with vlayer(c, cam, 1.0):
        y_lo, y_hi = cam.cy - 1100, cam.cy + 1100
        lakes = []
        for k, td in enumerate(MAP_DROPS):
            lx, ly = map_path(td)
            lakes.append((lx + (60 if k % 2 else -60), ly - 260))
        for k in range(-2, 40):
            yy = 2800 - k * 95
            if not (y_lo - 100 < yy < y_hi + 100):
                continue
            for j in range(9):
                xx = -60 + j * 140 + 70 * hash01(k, j) + (k % 2) * 60
                y2 = yy + 40 * hash01(j, k)
                if any(math.hypot((xx - lx) / 1.6, y2 - ly) < 140 for lx, ly in lakes):
                    continue
                td_tree(c, xx, y2, 34 + 14 * hash01(j, k + 7), k * 9 + j)
        for k, (lx, ly) in enumerate(lakes):
            lake(c, lx, ly, 190, 110, k + 3)
            td_cabin(c, lx + (230 if k % 2 == 0 else -230), ly - 40, 70)
            chimney_smoke(c, lx + (250 if k % 2 == 0 else -210), ly - 60, T, 0.5, 0.6, k)
        # drops: each sack leaves the plane and falls (shrinking toward its shadow) onto the lake
        for k, td in enumerate(MAP_DROPS):
            t0 = td - 0.32
            if t < t0:
                continue
            lx, ly = lakes[k]
            a = clamp((t - t0) / 0.3)
            rx, ry = map_path(t0)
            if a < 1:
                sx, sy = lerp(rx, lx, ease_out(a)), lerp(ry, ly, ease_out(a))
                c.drawOval(skia.Rect.MakeLTRB(lx - 22, ly - 12, lx + 22, ly + 12), fillp('#000000', 0.15 + 0.2 * a))
                sack(c, sx, sy, lerp(90, 52, a), 160 * a)
            else:
                puff(c, lx, ly + 10, t - t0 - 0.3, 0.7)
                sack(c, lx, ly, 52, 75)
        dx = map_path(t + 0.01)[0] - pxy[0]
        ang = math.degrees(math.atan2(dx, 16)) * 0.6
        td_plane(c, pxy[0] + 90, pxy[1] + 70, 170, ang, shadow=True)
        td_plane(c, pxy[0], pxy[1], 170, ang)
    snowfall(c, T, 0.4)
    K.vvignette(c, 0.32)


# ------------------------------------------------------------------ S8b: never hit a house, a building, person or dog
MT_G = 1250
MT_DROPS = [(32.9, 860), (33.85, 1690), (34.55, 2640), (35.35, 3420)]


def sh_misses(c, lt, dur, T):
    """line 8b: comic montage along one snowy strip: each sack lands on a target ring in open snow, safely beside a cabin, a
    shed, a waving neighbour and a dog (who trots over to sniff it, wagging)"""
    keys = [(31.75, (560.0,)), (33.3, (650.0,)), (33.5, (1480.0,)), (34.15, (1520.0,)), (34.35, (2310.0,)),
            (34.85, (2345.0,)), (35.05, (3245.0,)), (35.98, (3285.0,))]
    cx = keycam(keys, T)[0]
    cx_n = keycam(keys, T + 1 / 30)[0]
    speed = abs(cx_n - cx) * 30
    cam = VCam(cx, 960 + 3 * math.sin(T), 1.0)

    def scene():
        land_bg(c, cam, T, hz=1000, seed=3.4, sun=(700, 860))
        with vlayer(c, cam, 1.0):
            for k in range(14):
                xx = -200 + k * 290 + 60 * hash01(k, 81)
                spruce(c, xx, 1040 + 20 * hash01(k, 82), 200 + 80 * hash01(k, 83), '#2a4a3e')
            cabin(c, 400, MT_G, 380, T, door=0.0, lit=0.8, smoke=1.0, seed=11)
            shed(c, 1330, MT_G, 240, T)
            # the neighbour, waving
            hit = ramp(T, MT_DROPS[2][0], MT_DROPS[2][0] + 0.2)
            P = p_stand(2150, MT_G, 330, 1, expr='joy' if T > MT_DROPS[2][0] else 'alert', facing=0.4,
                        look=1.4 if T < MT_DROPS[2][0] else 0.2)
            both_up(P, T, 1.0, 0.3) if T > MT_DROPS[2][0] else wave_up(P, T, -1, 1.0)
            draw_fig(c, NEIGH, P, T, mouth=0)
            # the dog: trots over after the landing, sniffs, wags
            dt = MT_DROPS[3][0]
            k = ease_io(ramp(T, dt + 0.25, dt + 0.6))
            dog(c, lerp(3000, 3270, k), MT_G, 120, T, 1, wag=1.0, sniff=ease_io(ramp(T, dt + 0.55, dt + 0.75)),
                hop=abs(math.sin(T * 12)) * 8 * (0.2 < T - dt < 0.62))
            for tl, x in MT_DROPS:
                t = T - tl
                if t < -0.5:
                    continue
                if t < 0:
                    u = (t + 0.5) / 0.5
                    sy = lerp(cam.cy - 1100, MT_G - 30, u ** 1.6)
                    c.drawOval(skia.Rect.MakeLTRB(x - 40 * u, MT_G - 6, x + 40 * u, MT_G + 10), fillp('#000000', 0.15 * u))
                    for j in range(3):
                        c.drawLine(x - 12 + j * 12, sy - 60, x - 12 + j * 12, sy - 150, strokep('#ffffff', 4, 0.6))
                    sack(c, x, sy, 72, 30 * math.sin(T * 9))
                else:
                    puff(c, x, MT_G, t, 1.0)
                    sack(c, x, MT_G - 26, 72, 75 + 8 * math.exp(-t * 6) * math.sin(t * 30))
    blur_x(c, scene, min(40, speed * 0.02))
    snowfall(c, T, 0.5)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S9/S10: Dave Luce, 80
def luce_window(c, x, y, w, h):
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), fillp('#ffd98a'))
    c.drawRect(skia.Rect.MakeXYWH(x, y + h * 0.66, w, h * 0.34), fillp('#c0844a'))
    c.drawLine(x, y + h * 0.66, x + w, y + h * 0.66, strokep('#7a4a2a', 3))
    c.drawCircle(x + w * 0.3, y + h * 0.4, h * 0.14, fillp('#fff4c0'))
    c.drawLine(x + w * 0.3, y, x + w * 0.3, y + h * 0.26, strokep('#5a3a24', 2))
    draw(c, oval(x + w * 0.7, y + h * 0.64, w * 0.14, h * 0.05), '#ffffff', INK, 1.5)


def river(c, y, T):
    p = smooth_path([(-1200, y - 40), (-300, y - 70), (500, y - 30), (1300, y - 80), (2200, y - 40), (2200, y + 60), (1300, y + 20),
                     (500, y + 70), (-300, y + 30), (-1200, y + 60)], True, 0.4)
    c.drawPath(p, fillp(None, 1, shader=lin(0, y - 80, 0, y + 70, [PAL['lake2'], '#e6eff7'])))
    c.drawPath(p, strokep('#ffffff', 8))
    c.drawPath(p, strokep(INK, 2, 0.25))


def sh_dave_walk(c, lt, dur, T):
    """line 9: a cabin by a frozen river; Dave (80, grey beard) and his wife walk out across the snow to the sack"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(520, 580, e) + 2 * math.sin(T), lerp(950, 960, e), lerp(1.0, 1.06, e))
    land_bg(c, cam, T, hz=1000, seed=5.1, sun=(250, 840), mid_trees=False)
    with vlayer(c, cam, 1.0):
        river(c, 1070, T)
        for k in range(7):
            spruce(c, 620 + k * 150, 1140 + 20 * hash01(k, 91), 180 + 60 * hash01(k, 92), '#2a4a3e')
        cabin(c, 150, 1250, 320, T, door=1.0, lit=0.9, smoke=1.0, seed=13, interior=luce_window)
        plane(c, 820 + 150 * lt, 330 - 20 * lt, 0.42, T, 1, bank=-8, occupant=occupant_esther('wave', T, 1.0))
        sack(c, 830, 1300, 70, 78)
        walk = ease_io(clamp(lt / dur))
        for spec, x0, x1, h, ph, rot in ((CHRIS, 250, 420, 300, 0.7, 2), (DAVE, 360, 560, 320, 0.0, 7)):
            x = lerp(x0, x1, walk)
            P = run_pose(x, 1318 if spec is DAVE else 1300, h, T * 7 + ph, 0.32, 1, lean=rot, expr='content', facing=0.5,
                         nod=0.1)
            P['hl'] = (-6 + 6 * math.sin(T * 7 + ph), -31)
            P['hr'] = (8 - 6 * math.sin(T * 7 + ph), -31)
            draw_fig(c, spec, P, T, mouth=0)
    snowfall(c, T, 0.5)
    K.vvignette(c, 0.3)


def sh_dave(c, lt, dur, T):
    """line 10: Dave holds the sack to his chest, smiling at his wife, then looks up and raises a hand to the departing plane
    (mouth moves); warm window with a table behind them"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(580, 560, e) + 2 * math.sin(T * 0.8), lerp(1060, 1040, e), lerp(1.0, 1.07, e))
    land_bg(c, cam, T, hz=1000, seed=5.1, sun=(250, 840), mid_trees=False)
    with vlayer(c, cam, 1.0):
        # cabin wall close behind them
        c.drawRect(skia.Rect.MakeLTRB(-300, 420, 1500, 1400), fillp('#7e5236'))
        for k in range(14):
            yy = 440 + k * 70
            c.drawLine(-300, yy, 1500, yy, strokep('#5a3822', 5))
            c.drawLine(-300, yy + 12, 1500, yy + 12, strokep('#9a6a46', 3, 0.5))
        c.drawPath(poly([(-300, 470), (1500, 470), (1500, 330), (-300, 330)]), fillp('#4a3a30'))
        c.drawPath(smooth_path([(-300, 330), (300, 300), (900, 318), (1500, 300), (1500, 360), (-300, 380)], True, 0.3), fillp('#ffffff'))
        glow(c, 620, 820, 320, '#ffcf7a', 0.4)
        draw(c, rect(470, 640, 300, 330), '#ffd98a', '#4a3424', 14)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(470, 640, 300, 330))
        luce_window(c, 470, 640, 300, 330)
        c.restore()
        c.drawLine(620, 640, 620, 970, strokep('#4a3424', 10))
        c.drawLine(470, 805, 770, 805, strokep('#4a3424', 10))
        c.drawPath(smooth_path([(450, 970), (560, 950), (680, 962), (790, 970), (790, 995), (450, 995)], True, 0.4), fillp('#ffffff'))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1400, 1500, 2600), fillp(None, 1, shader=lin(0, 1400, 0, 1900, [PAL['snow1'], PAL['snow0']])))
        c.drawPath(smooth_path([(-300, 1410), (300, 1380), (800, 1400), (1500, 1380), (1500, 1430), (-300, 1440)], True, 0.4),
                   fillp('#ffffff'))
        # the plane, departing up-left
        plane(c, 230 - 120 * lt, 300 - 30 * lt, 0.3, T, -1, bank=6, occupant=occupant_esther('wave', T, 1.0))
        # both turn toward the departing plane (upper left) and look up; Christina (silent) waves too
        turn = ease_io(ramp(T, 37.95, 38.45))
        up = ease_io(ramp(T, 38.35, 38.85))
        Pc = p_stand(820, 1560, 580, -1, rot=lerp(0, 4, up), expr='warm' if up < 0.5 else 'joy', facing=lerp(-0.2, -0.55, turn),
                     look=1.6 * up, tilt=lerp(2, -6, up))
        Wc = W_of(Pc)
        wv = ease_io(ramp(T, 38.9, 39.3))
        Pc['hrw'] = Wc(6, -36)
        Pc['hlw'] = (lerp(Wc(-4, -36)[0], Wc(-25, -76)[0] + 6 * math.sin(T * 8 + 1), wv), lerp(Wc(-4, -36)[1], Wc(-25, -76)[1], wv))
        Pc['el'] = (lerp(-0.3, -1.0, wv), lerp(1.0, 0.2, wv))
        draw_fig(c, CHRIS, Pc, T, mouth=0)
        # Dave: sack held to his chest; turns toward the plane, looks up, raises his left hand toward it
        P = p_stand(380, 1560, 620, -1, rot=lerp(0, 6, up), expr='content', facing=lerp(0.15, -0.6, turn), look=1.7 * up,
                    tilt=lerp(0, -8, up), nod=0.1 * (1 - up))
        W = W_of(P)
        sackc = W(4, -42)
        P['hrw'] = (sackc[0] + 26, sackc[1] + 18)
        raise_ = ease_io(ramp(T, 38.6, 39.1))
        P['hlw'] = (lerp(sackc[0] - 34, W(-28, -80)[0] + 7 * math.sin(T * 8), raise_), lerp(sackc[1] + 10, W(-28, -80)[1], raise_))
        P['el'], P['er'] = (lerp(-0.3, -1.0, raise_), lerp(1.0, 0.2, raise_)), (0.4, 1.0)
        P['reach_l'] = 1.05
        draw_fig(c, DAVE, P, T, arms=False)
        sack(c, sackc[0], sackc[1], 150, -8, held=True)
        fig_arms(c, DAVE, P)
    snowfall(c, T, 0.4)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook in the upper band, inset from the right-edge UI, below the top 8%"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'A TURKEY', 'FROM THE SKY…'
    sz = 104
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 700 or sz <= 50:
            break
        sz -= 2
    cx, cy = 470, 290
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
        x, y = 300 - w / 2, 668
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
T_LOOP = 40.3
SHOTS = [
    (0.0, 3.45, sh_hook), (3.45, 6.45, sh_drop), (6.45, 7.42, sh_why), (7.42, 12.75, sh_flash_wide),
    (12.75, 13.75, sh_flash_paper), (13.75, 16.15, sh_flash_gum), (16.15, 21.68, sh_heard), (21.68, 23.95, sh_table),
    (23.95, 25.8, sh_esther_sad), (25.8, 27.98, sh_started), (27.98, 29.72, sh_map), (29.72, 30.68, sh_aim),
    (30.68, 31.75, sh_laugh), (31.75, 35.98, sh_misses), (35.98, 37.86, sh_dave_walk), (37.86, T_LOOP, sh_dave),
    (T_LOOP, 999, sh_loop),
]
CUTS = [s_[0] for s_ in SHOTS[1:]]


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


# ------------------------------------------------------------------ audio (code-made SFX; no crowd, no voices, no radio)
def sfx(n):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(2022)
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

    def env_at(pts):
        return np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])

    # --- small single-engine drone: firing pulses (~ 78 Hz), prop buzz, filtered noise. One continuous layer whose level
    # and tone follow the shots (same level at both loop ends).
    f0 = 78 + 2.5 * np.sin(2 * np.pi * tt / 3.1)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    pulse = sum(np.sin(k * ph) / k for k in range(1, 9))
    buzz = np.sign(np.sin(ph * 2.0)) * 0.25
    eng = norm(lp(pulse + buzz, 900) + 0.6 * norm(bp(np.random.default_rng(3).standard_normal(n), 120, 1600)))
    lvl = env_at([(0, 0.05), (3.0, 0.03), (3.4, 0.03), (3.5, 0.03), (7.35, 0.03), (7.5, 0.0), (9.0, 0.0), (10.2, 0.035),
                  (12.0, 0.01), (12.8, 0.015), (16.1, 0.012), (16.3, 0.0), (25.8, 0.0), (26.0, 0.045), (27.9, 0.03),
                  (28.0, 0.045), (29.7, 0.03), (29.75, 0.03), (31.7, 0.03), (31.8, 0.0), (35.98, 0.0), (36.1, 0.018),
                  (40.2, 0.008), (40.35, 0.03), (TOTAL, 0.05)])
    tone = env_at([(0, 0.0), (3.45, 0.0), (3.5, 1.0), (7.4, 1.0), (7.45, 0.0), (29.7, 0.0), (29.75, 1.0), (31.75, 1.0),
                   (31.8, 0.0), (TOTAL, 0.0)])
    eng_in = lp(eng, 380) * 1.6
    fx += (eng * (1 - tone) + eng_in * tone) * uniform_filter1d(lvl, int(0.05 * SR))
    # --- wind over snow: outdoors only (lower in the cabin room and the plane)
    wind = norm(bp(np.random.default_rng(7).standard_normal(n), 200, 1500))
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * tt / 5.3) * np.sin(2 * np.pi * tt / 2.9 + 1)
    wl = env_at([(0, 0.03), (3.4, 0.03), (3.5, 0.012), (7.4, 0.012), (7.5, 0.022), (21.6, 0.022), (21.7, 0.0), (23.9, 0.0),
                 (24.0, 0.02), (29.7, 0.02), (29.75, 0.012), (31.75, 0.012), (31.8, 0.025), (TOTAL, 0.03)])
    fx += wind * gust * uniform_filter1d(wl, int(0.1 * SR))

    def whoosh(d=0.6, g=0.04, lo=300, hi=3000, fall=True):
        t = t_(d)
        x = norm(bp(rng.standard_normal(len(t)), lo, hi))
        if fall:   # descending whistle
            x += 0.4 * np.sin(2 * np.pi * np.cumsum(900 - 500 * t / d) / SR)
        return norm(x) * np.sin(np.pi * t / d) ** 2 * g

    def thump(g=0.12):
        """soft snow thump: low thud + powdery crunch (never a crash)"""
        t = t_(0.5)
        x = np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 16) * 1.0
        x += lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 11) * 0.5
        x += bp(rng.standard_normal(len(t)), 2500, 7000) * np.exp(-t * 20) * 0.15
        return norm(x) * g

    def crunch(g=0.04):
        t = t_(0.14)
        x = bp(rng.standard_normal(len(t)), 900, 6000) * (np.abs(rng.standard_normal(len(t))) > 1.2) * np.exp(-t * 26)
        x += lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 40) * 0.6
        return norm(x) * g

    def crackle(d, dens=10, g=0.05):
        out = np.zeros(int(d * SR))
        for _ in range(int(d * dens)):
            i = rng.integers(0, len(out) - 400)
            k = np.arange(300)
            out[i:i + 300] += rng.standard_normal(300) * np.exp(-k / 40) * rng.uniform(0.2, 1.0)
        out += lp(rng.standard_normal(len(out)), 300) * 0.15
        return norm(out) * g

    # hook fall (continues across the loop seam: the release is TC0 s before frame 0)
    wh = whoosh(TL, 0.045, 300, 2600)
    K.place(fx, wh, -TC0)
    K.place(fx, wh, TOTAL - TC0)
    K.place(fx, thump(0.16), TL - TC0)
    # S2 release: sack leaves through the door
    K.place(fx, whoosh(0.5, 0.05, 500, 4000, False), 5.95)
    # memory: sack, newspaper
    K.place(fx, lp(whoosh(0.9, 0.03, 300, 2500), 2500), 11.0)
    K.place(fx, lp(thump(0.1), 2000), 11.9)
    K.place(fx, lp(whoosh(0.6, 0.02, 600, 3000), 3000), 12.8)
    K.place(fx, lp(thump(0.05), 2500), 13.38)
    K.place(fx, lp(crunch(0.03), 3000), 13.8)
    K.place(fx, fade(norm(bp(rng.standard_normal(int(0.5 * SR)), 1500, 6000)) * 0.012, 0.1, 0.2), 13.95)   # paper rustle
    # cabin room: stove crackle
    K.place(fx, fade(crackle(2.3, 12, 0.05), 0.2, 0.3), 21.68)
    # S7a drop + running in snow
    K.place(fx, whoosh(0.7, 0.04), 26.66)
    K.place(fx, thump(0.12), 27.4)
    for k in range(5):
        K.place(fx, crunch(0.035), 27.45 + k * 0.11)
    # S7b quick drops
    for td in MAP_DROPS:
        K.place(fx, whoosh(0.3, 0.02, 600, 3500, False), 27.98 + td - 0.32)
        K.place(fx, thump(0.06), 27.98 + td - 0.02)
    # S8b misses
    for tl, x in MT_DROPS:
        K.place(fx, whoosh(0.5, 0.04), tl - 0.5)
        K.place(fx, thump(0.13), tl)
    for k in range(4):
        K.place(fx, crunch(0.02), MT_DROPS[3][0] + 0.3 + k * 0.09)
    # S9 footsteps
    for k in range(8):
        K.place(fx, crunch(0.03), 36.05 + k * 0.23)
    # cut whooshes (not across the loop seam)
    for tc in CUTS:
        if tc in (T_LOOP, 3.45, 31.75, 27.98):
            continue
        K.place(fx, whoosh(0.3, 0.015, 500, 4000, False), tc - 0.15)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-2 suspense (track bars 16-18: hook + "We won't drop...") -> 2-8 tender (track bars 0-6: memory, family,
    # squirrel) -> 8-9 lift (track bar 20: "So she started...") -> 9-12 folk (track bars 28-31: aim joke, Dave) -> 12-13 the bar
    # just before track bar 16, so the loop back to bar 0 continues the track seamlessly into the suspense.
    segs = [(16 * B, 18 * B), (0.0, 6 * B), (20 * B, 21 * B), (28 * B, 31 * B), (15 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.2, fade_out=0.01)
    tt = np.arange(n) / K.SR
    # suspense sits ~8 dB quieter in the track: lift it (same lift at both loop ends); tender a touch lower under line 6
    g_db = np.interp(tt, [0, 3.2, 3.5, 7.3, 7.6, 21.5, 22.0, 25.5, 26.2, 29.5, 29.8, 31.7, 32.0, 40.0, 41.2, TOTAL],
                     [4.5, 4.5, -5, -5, 0, 0, -2, -2, 0, 0, -9, -9, 0, 0, 4.5, 4.5])
    mus = mus * (10 ** (g_db / 20))[:, None]
    st = K.mix(voice, sfx(n), mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-3.0)
    print('music splices (video s, track s):', spl)
    print(st)


# ------------------------------------------------------------------ QC helpers
def figcheck(t0=0.0, t1=None, step=1):
    """every frame: no hand on another figure's head, no two heads overlapping, no loose (not held) sack touching a
    person/dog box or a building, and the plane never overlapping a person"""
    global FIGLOG
    surf = skia.Surface(VW, VH)
    c = surf.getCanvas()
    bad = []
    for fi in range(int(t0 * K.FPS), int((TOTAL if t1 is None else t1) * K.FPS), step):
        T = fi / K.FPS
        FIGLOG = dict(heads=[], hands=[], bodies=[], sacks=[], planes=[], builds=[])
        frame(c, T)
        L = FIGLOG
        FIGLOG = None
        for (n, x, y, r) in L['hands']:
            for (m, hx, hy, R) in L['heads']:
                if m != n and math.hypot(x - hx, y - hy) < R + r:
                    bad.append((round(T, 2), 'hand %s on head %s' % (n, m)))
        H = L['heads']
        for i in range(len(H)):
            for j in range(i + 1, len(H)):
                if H[i][0] != H[j][0] and math.hypot(H[i][1] - H[j][1], H[i][2] - H[j][2]) < H[i][3] + H[j][3]:
                    bad.append((round(T, 2), 'heads %s/%s overlap' % (H[i][0], H[j][0])))
        for (sx, sy, sr, held) in L['sacks']:
            if held:
                continue
            for (n, x0, y0, x1, y1) in L['bodies']:
                m = 10
                if x0 - sr - m < sx < x1 + sr + m and y0 - sr - m < sy < y1 + sr + m:
                    bad.append((round(T, 2), 'sack near %s' % n))
            for (x0, y0, x1, y1) in L['builds']:
                if x0 - sr < sx < x1 + sr and y0 - sr < sy < y1 + sr:
                    bad.append((round(T, 2), 'sack on a building'))
        for (px0, py0, px1, py1) in L['planes']:
            for (n, x0, y0, x1, y1) in L['bodies']:
                if px0 < x1 and x0 < px1 and py0 < y1 and y0 < py1:
                    bad.append((round(T, 2), 'plane over %s' % n))
    return bad


QC_TIMES = [0.0, 1.0, 2.9, 3.44, 3.46, 4.6, 5.9, 6.2, 6.46, 7.0, 7.43, 9.5, 10.6, 11.6, 12.74, 12.76, 13.4, 13.76, 14.6,
            15.5, 16.16, 17.5, 20.0, 21.69, 23.0, 23.96, 25.0, 25.81, 26.6, 27.6, 27.99, 28.8, 29.73, 30.3, 30.69, 31.2,
            31.76, 33.0, 33.9, 34.6, 35.5, 35.99, 37.0, 37.87, 38.6, 39.6, 40.31, 41.5, 42.6, TOTAL - 1 / 30]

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
    elif mode == 'qc':
        outdir = os.path.join(STORY, 'qc')
        ps = K.stills(frame, QC_TIMES, outdir, 'qc')
        K.contact(ps, os.path.join(outdir, 'contact.png'), cols=6)
        print('\n'.join(ps))
    elif mode == 'figcheck':
        args = [float(a) for a in sys.argv[2:4]]
        bad = figcheck(*args, step=int(os.environ.get('OSA_STEP', '1')))
        print('figcheck issues:', len(bad))
        for b in bad[:400]:
            print(b)
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=int(os.environ.get('OSA_WORKERS', '2')), tmpdir=WORK)
        print('rendered', OUT_MP4)
