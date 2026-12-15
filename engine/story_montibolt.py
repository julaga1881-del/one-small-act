"""Short: "The Bolt" (2026-12-monti-bolt). Two-man bobsleigh, 1964 Winter Olympics, Innsbruck: a bolt on Great Britain's sled
(Tony Nash & Robin Dixon) breaks and they have no spare; their rival, Italy's Eugenio Monti, takes a bolt off his own sled and
sends a British bobsledder ("Go quickly, Mike.") up to the start with it. Nash & Dixon win gold, Monti bronze; Monti gets the
first Pierre de Coubertin fair-play medal and, four years later, two Olympic golds.
python3 story_montibolt.py audio | caps | still t1 t2 ... | qc | video
On-screen text is limited to: hook, "Based on a true story" and captions. No lettering anywhere: plain sleds (colour only),
no numbers, no flags, no rings/logos, no scoreboard or times, plain podium blocks, plain medal discs. No crowd or stands.
Period 1964: low open two-man bobs with a rounded cowl, leather helmets, goggles pushed up, wool sweaters.
Loop: the hook (S1) and the loop shot (S10) are both drawn from `hook_scene(tc)`, tc = time since the bolt snaps (tc = T in
S1, tc = T - TOTAL in S10), so the last frame flows straight into frame 0.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, ridge, ridge_y

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-monti-bolt')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-monti-bolt-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/7517cb9f-05b3-5dbb-87cc-170a2e65ec4e/scratchpad/montibolt/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 42.904 s (192 kHz mono). Speech runs re-measured in the wav (-36 dB, 10 ms hops):
# L1 0.21-3.78 (No spare 1.18 / Olympic 2.05 / slipping 2.89) | L2 4.08-11.92 (Britain's 6.52 / and Robin 7.62 / Then 8.97 /
# Italy's 10.12) | L3 12.21-15.76 (and a 12.87 / to the 13.48 / and they 14.48) | L4 16.17-19.98 (off his 17.32 / then told
# 18.32 / British 18.91) | L5 20.16-21.31 | L6 21.68-26.10 (Nash 22.73 / Monti? 24.66 / Bronze 25.52) | L7 26.49-28.41
# (Monti 27.31) | L8 laugh 28.59-29.12, 29.82-31.99 (because 30.90), 32.64-34.60 (the fastest 33.44) | L9 35.10-40.67
# (Pierre 36.0 / Four 38.19 / two 39.25 / of his 40.03) | L10 41.06-41.92, 42.32-42.83.
# Video = 13 bars at 72 BPM = 43.333 s: the music plan ends on the bar that leads back into bar 0 for the loop.
B = 10 / 3
TOTAL_TARGET = 13 * B
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 42.903833)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """explicit caption chunks (3-5 words) aligned to the measured phrase onsets in voiceover_full.wav"""
    N, M = 'NARRATOR', 'MONTI'
    rows = [
        ('Their bolt snapped.', 0.0, 1.12, N), ('No spare.', 1.12, 1.98, N), ('Olympic gold,', 1.98, 2.86, N),
        ('slipping away.', 2.86, 3.98, N),
        ('Innsbruck, 1964.', 4.02, 6.45, N), ("Britain's Tony Nash", 6.45, 7.60, N), ('and Robin Dixon.', 7.60, 8.88, N),
        ('Then their rival,', 8.88, 10.08, N), ("Italy's Eugenio Monti, said:", 10.08, 12.12, N),
        ('Get an Englishman', 12.12, 12.86, M), ('and a spanner', 12.86, 13.46, M), ('to the finish', 13.46, 14.45, M),
        ('and they can have my bolt.', 14.45, 16.05, M),
        ('He took a bolt', 16.05, 17.30, N), ('off his own sled,', 17.30, 18.28, N), ('then told a', 18.28, 18.90, N),
        ('British bobsledder:', 18.90, 20.08, N),
        ('Go quickly, Mike.', 20.08, 21.55, M),
        ('It got there in time.', 21.58, 22.68, N), ('Nash and Dixon won gold.', 22.68, 24.45, N), ('Monti?', 24.45, 25.40, N),
        ('Bronze.', 25.40, 26.38, N),
        ('Later,', 26.40, 27.22, N), ('Monti shrugged it off:', 27.22, 28.50, N),
        ("Nash didn't win", 29.72, 30.88, M), ('because I gave him the bolt.', 30.88, 32.50, M),
        ('He won because he had', 32.50, 33.42, M), ('the fastest time.', 33.42, 34.95, M),
        ('He got the first', 34.98, 35.96, N), ('Pierre de Coubertin', 35.96, 36.95, N), ('fair-play medal.', 36.95, 38.12, N),
        ('Four years later,', 38.12, 39.20, N), ('two Olympic golds', 39.20, 40.00, N), ('of his own.', 40.00, 40.95, N),
        ('All because,', 40.98, 42.22, N), ('one day...', 42.22, TOTAL, N),
    ]
    V.caps = [dict(text=t, start=a, end=min(b, TOTAL + 0.01), speaker=sp) for t, a, b, sp in rows]


LAUGH = (28.5, 29.7)


def check_caption_coverage():
    """every frame inside a measured VO speech run must have a caption on screen; returns uncovered times"""
    act = V.db > -40
    bad = []
    for fi in range(len(act)):
        if act[fi]:
            T = fi / K.FPS
            if LAUGH[0] <= T < LAUGH[1]:          # Monti's soft laugh before line 8: no words, exempt
                continue
            if not any(cp['start'] <= T < cp['end'] for cp in V.caps):
                bad.append(round(T, 2))
    return bad


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'MONTI': '#ffe0b0'}

# ------------------------------------------------------------------ cast (no lettering, no badges, no flags)
NASH = dict(name='nash', skin='#f1c8a4', hair='buzz', hair_col='#6b4a32', top='jumper', top_col='#ece3cc', pants='#3b3f4a',
            shoes='#2a2420', seed=31, hs=1.0, helmet='#8a5a34')
DIXON = dict(name='dixon', skin='#efc29c', hair='buzz', hair_col='#3a2a1e', top='jumper', top_col='#c9ad7e', pants='#40434c',
             shoes='#2a2420', seed=32, hs=1.0, helmet='#76492a')
MONTI = dict(name='monti', skin='#e2b088', hair='wavy', hair_col='#9c4426', top='jumper', top_col='#2c3346', pants='#2a2a30',
             shoes='#1e1a18', seed=33, hs=1.0, helmet='#3a2a22', tuft='#a84a28')
MIKE = dict(name='mike', skin='#f0c6a2', hair='buzz', hair_col='#7a5a3a', top='jumper', top_col='#62785c', pants='#3e3a34',
            shoes='#2a2420', seed=34, hs=1.0, beanie='#7a5a40')
SIORPAES = dict(name='siorpaes', skin='#e0ad86', hair='buzz', hair_col='#2a201a', top='jumper', top_col='#8f9fb2',
                pants='#3a3a40', shoes='#1e1a18', seed=35, helmet='#9a6a3c')
SECOND = [dict(name='s%d' % i, skin=sk, hair='buzz', hair_col='#2a201a', top='jumper', top_col=tc, pants='#33363e',
               shoes='#1e1a18', seed=36 + i, helmet=hc) for i, (sk, tc, hc) in
          enumerate([('#e4b18a', '#a8806a', '#5a3a26'), ('#dcaa82', '#8c9a7a', '#6a4430')])]
OFFICIAL = dict(name='official', skin='#e8bc98', hair='short', hair_col='#8a8580', top='suit', top_col='#3a3f4a',
                inner_col='#f2f2f2', tie='#6a2a2a', pants='#3a3f4a', shoes='#1a1a1a', seed=40, full_sleeve=True)
SLED_GB = '#2f5d8a'      # British sled: plain blue paint, no lettering
SLED_IT = '#b8352c'      # Monti's sled: plain red paint, no lettering
STEEL = '#9aa3ab'

SPK = {'monti': 'MONTI'}
rig.EXPR['focus'] = (6, 0.3, 'dot', 'flat')
rig.EXPR['shocked'] = (14, 2.2, 'wide', 'o')
rig.EXPR['dismay'] = (18, 0.8, 'dot', 'frown')
rig.EXPR['hopeful'] = (12, 1.0, 'soft', 'smile0')
rig.EXPR['overjoyed'] = (-4, 1.0, 'happy', 'grin')
rig.EXPR['warm'] = (6, 0.5, 'soft', 'smile')
rig.EXPR['calm'] = (2, 0.3, 'dot', 'smile')
rig.EXPR['urgent'] = (14, 1.0, 'dot', 'flat')
rig.EXPR['puzzled'] = (10, 1.0, 'dot', 'flat')
rig.EXPR['listen'] = (4, 1.0, 'dot', 'smile')
rig.EXPR['determined'] = (-14, -0.4, 'dot', 'flat')
rig.EXPR['grateful'] = (10, 0.8, 'happy', 'smile')
rig.EXPR['proud'] = (-2, 0.8, 'happy', 'smile')

L5 = (20.0, 21.5)


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    if L5[0] <= T <= L5[1]:
        return {4: 3}.get(m, m)       # urgent-but-kind line: ovals only
    return m                          # calm / laughing lines: friendly shapes allowed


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


FIGLOG = None      # set to a dict by `figcheck` to collect heads/hands in screen space


def _scr(c, x, y, r):
    m = c.getTotalMatrix()
    p = m.mapXY(x, y)
    sc = math.hypot(m.getScaleX(), m.getSkewY())
    return (p.x(), p.y(), r * sc)


def hand_dot(c, spec, x, y, u):
    c.drawCircle(x, y, 3.0 * u, fillp(spec['skin']))
    c.drawCircle(x, y, 3.0 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))


def joined_arm(c, spec, sx, sy, tx, ty, u, pref, L=13.2, hand=True):
    """one joined stroke shoulder -> elbow -> mitten; wool sweaters get a full sleeve to the wrist"""
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, L * u, L * u, pref)
    sw = clamp(u * 1.05, 2.2, 5.0)
    if spec.get('top') in ('jumper', 'suit'):
        wx, wy = lerp(ex, hx, 0.8), lerp(ey, hy, 0.8)
        pth = poly([(sx, sy), (ex, ey), (wx, wy)], False)
        c.drawPath(pth, strokep(INK, 5.0 * u + sw * 1.4))
        c.drawPath(pth, strokep(spec['top_col'], 5.0 * u))
        c.drawPath(poly([(wx, wy), (hx, hy)], False), strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
        # knitted cuff
        c.drawCircle(wx, wy, 2.7 * u, fillp(shade(spec['top_col'], -0.15)))
        c.drawCircle(wx, wy, 2.7 * u, strokep(INK, sw * 0.6))
    else:
        c.drawPath(poly([(lerp(sx, ex, 0.3), lerp(sy, ey, 0.3)), (ex, ey), (hx, hy)], False),
                   strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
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
    """leather helmet with goggles pushed up (or a plain knitted cap) on a posed figure's head"""
    if not (spec.get('helmet') or spec.get('beanie')) or P.get('nohat'):
        return
    u = P['h'] / 90.0
    R = 15.5 * u
    sw = clamp(u * 1.05, 2.2, 5.0)
    fx = P.get('facing', 0.0) * 4.2 * u
    c.save()
    c.translate(P['x'], P['y'])
    c.rotate(P.get('rot', 0.0))
    c.translate(0, 24 * u - 72 * u)
    c.rotate(P.get('tilt', 0.0))
    if spec.get('beanie'):
        col = spec['beanie']
        p = skia.Path()
        p.moveTo(-R * 1.04, -R * 0.42)
        p.cubicTo(-R * 1.1, -R * 1.45, R * 1.1, -R * 1.45, R * 1.04, -R * 0.42)
        p.close()
        draw(c, p, col, INK, sw)
        draw(c, rrect(-R * 1.08, -R * 0.62, R * 2.16, R * 0.3, R * 0.12), shade(col, -0.15), INK, sw * 0.8)
        for k in range(-5, 6):
            c.drawLine(k * R * 0.18, -R * 0.6, k * R * 0.18, -R * 0.34, strokep(shade(col, -0.35), u * 0.5))
        c.restore()
        return
    col = spec['helmet']
    # ear flaps (behind the dome edge), chin strap under the jaw
    for s in (-1, 1):
        flap = rrect(s * R * 0.98 - R * 0.2 - fx * 0.25, -R * 0.55, R * 0.4, R * 0.95, R * 0.18)
        draw(c, flap, shade(col, -0.08), INK, sw * 0.8)
    c.drawArc(skia.Rect.MakeLTRB(-R * 0.98 - fx * 0.25, -R * 0.1, R * 0.98 - fx * 0.25, R * 1.08), 15, 150, False,
              strokep(shade(col, -0.25), u * 1.1))
    dome = skia.Path()
    dome.moveTo(-R * 1.06, -R * 0.5)
    dome.cubicTo(-R * 1.12, -R * 1.42, R * 1.12, -R * 1.42, R * 1.06, -R * 0.5)
    dome.cubicTo(R * 0.6, -R * 0.66, -R * 0.6, -R * 0.66, -R * 1.06, -R * 0.5)
    dome.close()
    if spec.get('tuft'):       # red-brown tuft poking out under the front edge
        tc = spec['tuft']
        tx = fx * 0.9 + R * 0.15
        tp = smooth_path([(tx - R * 0.42, -R * 0.62), (tx - R * 0.2, -R * 0.36), (tx + R * 0.05, -R * 0.5),
                          (tx + R * 0.32, -R * 0.3), (tx + R * 0.45, -R * 0.62)], True, 0.5)
        draw(c, tp, tc, INK, sw * 0.7)
    draw(c, dome, col, INK, sw)
    # stitched seams + sheen
    c.drawPath(smooth_path([(fx * 0.4, -R * 1.18), (fx * 0.6, -R * 0.9), (fx * 0.7, -R * 0.62)], False),
               strokep(shade(col, -0.3), u * 0.6))
    c.drawArc(skia.Rect.MakeLTRB(-R * 0.75, -R * 1.2, R * 0.45, -R * 0.6), 200, 60, False, strokep(shade(col, 0.35), u * 1.2, 0.7))
    # goggles pushed up on the helmet
    gy = -R * 0.98
    c.drawLine(-R * 1.0, gy + R * 0.05, R * 1.0, gy + R * 0.05, strokep('#3a3a3a', u * 1.6))
    for s in (-1, 1):
        gx = fx * 0.7 + s * R * 0.34
        c.drawCircle(gx, gy, R * 0.24, fillp('#6c6f70'))
        c.drawCircle(gx, gy, R * 0.17, fillp(None, 1, shader=rad(gx - R * 0.05, gy - R * 0.05, R * 0.2, ['#e8f6ff', '#8fb8d0'])))
        c.drawCircle(gx, gy, R * 0.24, strokep(INK, sw * 0.6))
        c.drawCircle(gx - R * 0.06, gy - R * 0.06, R * 0.05, fillp('#ffffff', 0.9))
    c.drawLine(fx * 0.7 - R * 0.1, gy, fx * 0.7 + R * 0.1, gy, strokep('#6c6f70', u * 1.2))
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
        headgear(c, spec, P)
        if FIGLOG is not None:
            hx_, hy_ = W_of(P)(0, -72)
            FIGLOG['heads'].append((spec['name'],) + _scr(c, hx_, hy_, 15.5 * u * 1.1))
        if after_body:
            after_body(c, u)
    if body and P.get('legs_front'):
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
    """on one knee: front foot planted forward (d), back knee on the ground"""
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
             el=(0.0, 1.0), er=(0.0, 1.0), expr='urgent')
    for s, fx, fy in legs:
        P['f1' if s < 0 else 'f2'] = (x + s * 2.5 * u + d * fx, hy + fy)
    a_ = math.sin(ph)
    sw_ = 0.4 + 0.6 * amp
    P['hl'] = (d * (-1 - 15 * a_ * sw_), -41 + 6 * abs(math.cos(ph)) * sw_)
    P['hr'] = (d * (-1 + 15 * a_ * sw_), -41 + 6 * abs(math.cos(ph)) * sw_)
    P.update(kw)
    return P


def sit_pose(x, hip_y, h, d=1, lean=0.0, **kw):
    """seated in a bob (legs hidden inside the cowl)"""
    P = dict(h=h, x=x, y=hip_y, rot=lean * d, hipw=2.0, f1=(x + d * h * 0.2, hip_y), f2=(x + d * h * 0.22, hip_y),
             k1=(d, -1.0), k2=(d, -1.0), facing=0.5 * d, gy=None, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


# ------------------------------------------------------------------ small helpers
def soft_blur(c, fn, r):
    """blur with clamped edges (no dark fringe at the frame edges)"""
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(r, r, skia.TileMode.kClamp, None, skia.IRect.MakeWH(VW, VH)))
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


def snowfall(c, T, a=1.0, n=70, wind=40.0, seed=0):
    """light falling snow, screen space"""
    for i in range(n):
        r = 2.0 + 4.5 * hash01(i, 11 + seed)
        sp = 60 + 90 * hash01(i, 12 + seed)
        x = (hash01(i, 13 + seed) * 1180 + T * wind * (0.6 + r / 6) + 18 * math.sin(T * 0.9 + i)) % 1180 - 50
        y = (hash01(i, 14 + seed) * 2000 + T * sp * (0.5 + r / 8)) % 2000 - 40
        c.drawCircle(x, y, r, fillp('#ffffff', (0.45 + 0.4 * hash01(i, 15 + seed)) * a))


def dissolve(c, a, fn):
    if a <= 0:
        return
    if a >= 1:
        fn()
        return
    c.saveLayerAlpha(None, int(255 * a))
    fn()
    c.restore()


# ------------------------------------------------------------------ props (metres -> px via s)
def bolt_shape(c, x, y, s, part='whole', rot=0.0):
    """plain hex bolt, vertical, (x, y) = top of the head; part: whole | top (head + upper shank) | stub (lower shank)"""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    lw = max(1.6, 0.012 * s)
    hw, hh, sw_, L = 0.13 * s, 0.075 * s, 0.06 * s, 0.38 * s
    brk = 0.2 * s
    if part in ('whole', 'top'):
        y1 = L if part == 'whole' else brk
        shank = rect(-sw_ / 2, hh - 1, sw_, y1 - hh + 1)
        draw(c, shank, '#a7afb6', INK, lw)
        for k in range(int((y1 - hh) / (0.028 * s))):
            yy = hh + 0.03 * s + k * 0.028 * s
            if yy < y1 - 0.01 * s:
                c.drawLine(-sw_ / 2, yy, sw_ / 2, yy + 0.012 * s, strokep('#6f777e', max(1.0, 0.007 * s)))
        if part == 'top':      # jagged break
            c.drawPath(poly([(-sw_ / 2, y1), (-sw_ * 0.15, y1 + 0.02 * s), (sw_ * 0.1, y1 - 0.01 * s), (sw_ / 2, y1 + 0.015 * s)],
                            False), strokep(INK, lw))
        head = poly([(-hw / 2, hh), (-hw / 2, hh * 0.25), (-hw * 0.38, 0), (hw * 0.38, 0), (hw / 2, hh * 0.25), (hw / 2, hh)])
        draw(c, head, '#b9c1c8', INK, lw)
        c.drawLine(-hw * 0.17, hh * 0.15, -hw * 0.17, hh, strokep('#7d868e', lw * 0.8))
        c.drawLine(hw * 0.17, hh * 0.15, hw * 0.17, hh, strokep('#7d868e', lw * 0.8))
        c.drawLine(-hw * 0.38, hh * 0.3, -hw * 0.25, hh * 0.3, strokep('#ffffff', lw, 0.8))
    if part == 'stub':
        draw(c, rect(-sw_ / 2, brk + 0.02 * s, sw_, L - brk - 0.02 * s), '#a7afb6', INK, lw)
        c.drawPath(poly([(-sw_ / 2, brk + 0.03 * s), (-sw_ * 0.1, brk + 0.005 * s), (sw_ * 0.2, brk + 0.03 * s),
                         (sw_ / 2, brk + 0.015 * s)], False), strokep(INK, lw))
    c.restore()


def spanner(c, x, y, s, ang):
    """plain open-ended spanner; (x, y) = the jaw end, rotated by ang (deg)"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    lw = max(1.6, 0.01 * s)
    draw(c, rrect(0.02 * s, -0.022 * s, 0.26 * s, 0.044 * s, 0.02 * s), '#8e979f', INK, lw)
    jaw = skia.Path()
    jaw.addCircle(0, 0, 0.055 * s)
    cut = skia.Path()
    cut.addRect(skia.Rect.MakeLTRB(-0.08 * s, -0.022 * s, 0.0, 0.022 * s))
    jaw = skia.Op(jaw, cut, skia.PathOp.kDifference_PathOp) or jaw
    draw(c, jaw, '#a3acb4', INK, lw)
    c.drawLine(0.06 * s, -0.01 * s, 0.24 * s, -0.01 * s, strokep('#ffffff', lw * 0.8, 0.6))
    c.restore()


def bobsled(c, x, gy, s, d=1, col=SLED_GB, bolt='ok', bolt_dy=0.0, riders=None, tilt=0.0, spray=0.0, T=0.0):
    """1964 open two-man bob, side view. (x, gy) = ground under the middle; s = px per metre; d = +1 nose right.
    bolt: 'ok' | 'none' | 'stub' (upper half gone). riders: callable(c) drawn inside the cowl (before the body side).
    Returns world positions of the bolt head top and the break point."""
    c.save()
    c.translate(x, gy)
    c.rotate(tilt)
    c.scale(d, 1)
    m = lambda v: v * s
    lw = max(2.0, 0.012 * s)
    # runners + struts (steel)
    for (a, b) in ((-1.30, -0.45), (0.45, 1.18)):
        rp = smooth_path([(m(a), m(-0.035)), (m(b - 0.08), m(-0.035)), (m(b + 0.06), m(-0.11)), (m(b + 0.1), m(-0.16)),
                          (m(b + 0.06), m(-0.16)), (m(b - 0.06), m(-0.07)), (m(a), m(0.0))], True, 0.25)
        draw(c, rp, STEEL, INK, lw)
        for sx_ in (a + 0.18, b - 0.2):
            draw(c, rect(m(sx_ - 0.03), m(-0.22), m(0.06), m(0.2)), '#7b848c', INK, lw * 0.8)
    # rear bolt bracket: upper tab off the tail, lower tab on a post from the runner
    draw(c, rect(m(-1.36), m(-0.12), m(0.05), m(0.1)), '#7b848c', INK, lw * 0.8)
    draw(c, rect(m(-1.56), m(-0.34), m(0.24), m(0.045)), '#868f97', INK, lw * 0.8)
    draw(c, rect(m(-1.56), m(-0.115), m(0.26), m(0.045)), '#868f97', INK, lw * 0.8)
    bx = -1.46
    if bolt == 'ok':
        bolt_shape(c, m(bx), m(-0.415 - bolt_dy), s)
        draw(c, rect(m(bx - 0.06), m(-0.07), m(0.12), m(0.045)), '#9aa3ab', INK, lw * 0.8)      # nut
    elif bolt == 'stub':
        bolt_shape(c, m(bx), m(-0.415), s, 'stub')
        draw(c, rect(m(bx - 0.06), m(-0.07), m(0.12), m(0.045)), '#9aa3ab', INK, lw * 0.8)
    # riders sit inside (body side drawn over their legs/hips)
    if riders:
        c.save()
        c.scale(d, 1)
        riders(c)
        c.restore()
    # body
    body = smooth_path([(m(-1.36), m(-0.24)), (m(0.9), m(-0.22)), (m(1.3), m(-0.3)), (m(1.42), m(-0.45)),
                        (m(1.28), m(-0.64)), (m(0.85), m(-0.74)), (m(0.42), m(-0.66)), (m(0.2), m(-0.56)),
                        (m(-1.3), m(-0.56)), (m(-1.38), m(-0.5))], True, 0.35)
    draw(c, body, None, INK, lw, shader=lin(0, m(-0.74), 0, m(-0.22), [shade(col, 0.25), col, shade(col, -0.25)]))
    c.drawPath(body, strokep(INK, lw))
    # cockpit rim, plain side stripe, cowl sheen, steering-rope loop, push bar
    c.drawPath(smooth_path([(m(0.22), m(-0.56)), (m(-0.4), m(-0.585)), (m(-1.28), m(-0.56))], False),
               strokep(shade(col, -0.45), m(0.035)))
    c.drawPath(smooth_path([(m(-1.3), m(-0.36)), (m(0.3), m(-0.37)), (m(1.2), m(-0.42))], False),
               strokep(shade(col, 0.45), m(0.03), 0.8))
    c.drawPath(smooth_path([(m(0.55), m(-0.67)), (m(0.9), m(-0.71)), (m(1.18), m(-0.6))], False),
               strokep('#ffffff', m(0.025), 0.55))
    draw(c, rrect(m(-1.47), m(-0.86), m(0.06), m(0.36), m(0.03)), '#5b5f63', INK, lw * 0.8)
    draw(c, rrect(m(-1.52), m(-0.88), m(0.2), m(0.06), m(0.03)), '#4a3a2a', INK, lw * 0.8)
    c.restore()
    if spray > 0:
        for k in range(14):
            ph = (T * 3.0 + hash01(k, 21)) % 1.0
            px_ = x - d * (m(1.2) + ph * m(1.3)) + m(0.2) * (hash01(k, 22) - 0.5)
            py_ = gy - m(0.05) - ph * m(0.35) * hash01(k, 23)
            c.drawCircle(px_, py_, m(0.03 + 0.05 * hash01(k, 24)) * (1 - ph * 0.5), fillp('#ffffff', 0.8 * spray * (1 - ph)))
    head_top = (x + d * m(bx) * math.cos(math.radians(tilt)), gy + m(-0.415))
    return head_top


def bolt_world(x, gy, s, d=1):
    """world position of the bolt head top on an untilted sled"""
    return x + d * (-1.46) * s, gy - 0.415 * s


def toolbox(c, x, y, s, open_=0.0, tilt=0.0):
    """small plain wooden toolbox; (x, y) = bottom centre; open_ 0..1 lifts the lid to show it empty"""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    lw = max(2.0, 0.012 * s)
    w, h = 0.42 * s, 0.18 * s
    if open_ > 0.01:        # dark empty inside, seen from slightly above
        depth = 0.12 * s * open_
        draw(c, poly([(-w / 2, -h), (w / 2, -h), (w / 2 - 0.04 * s, -h - depth), (-w / 2 + 0.04 * s, -h - depth)]),
             '#3a2416', INK, lw)
        lid_a = -110 * open_
        c.save()
        c.translate(-w / 2 + 0.04 * s, -h - depth)
        c.rotate(lid_a)
        draw(c, rect(0, -0.03 * s, w - 0.08 * s, 0.03 * s), '#b07a44', INK, lw)
        c.restore()
    else:
        draw(c, rect(-w / 2, -h - 0.03 * s, w, 0.03 * s), '#b07a44', INK, lw)
    draw(c, rect(-w / 2, -h, w, h), '#a86e3c', INK, lw)
    for k in (1, 2):
        c.drawLine(-w / 2, -h + k * h / 3, w / 2, -h + k * h / 3, strokep('#8a5630', lw * 0.6))
    c.restore()


def medal_on(c, P, cols, swing=0.0):
    """plain medal discs (no text) on ribbons round the neck of posed figure P"""
    W = W_of(P)
    u = P['h'] / 90.0
    n = len(cols)
    for i, col in enumerate(cols):
        off = (i - (n - 1) / 2) * 9
        dx, dy = W(off + swing, -42 + abs(off) * 0.15)
        for sx in (-4.5, 4.5):
            a = W(sx, -57)
            c.drawLine(a[0], a[1], dx, dy - 3.6 * u, strokep('#b8282a' if i % 2 == 0 else '#2a4a8a', 1.4 * u))
        c.drawCircle(dx, dy, 4.0 * u, fillp(None, 1, shader=rad(dx - 1.2 * u, dy - 1.2 * u, 4.6 * u,
                                                                [shade(col, 0.45), col, shade(col, -0.2)])))
        c.drawCircle(dx, dy, 4.0 * u, strokep(INK, max(1.6, 0.7 * u)))
        c.drawCircle(dx, dy, 2.6 * u, strokep(shade(col, -0.18), 0.5 * u))
        c.drawCircle(dx - 1.3 * u, dy - 1.4 * u, 0.8 * u, fillp('#ffffff', 0.85))


GOLD, SILVER, BRONZE = '#e8b830', '#c4cad0', '#c07a3a'


# ------------------------------------------------------------------ alpine set (snowy mountains, pines, no stands, no signs)
def pine(c, x, y, h, col='#2f5a48', snow=1.0, seed=0):
    sw = max(1.5, h * 0.012)
    c.drawRect(skia.Rect.MakeLTRB(x - h * 0.035, y - h * 0.16, x + h * 0.035, y), fillp('#4a3426'))
    for k in range(4):
        yb = y - h * 0.1 - k * h * 0.21
        yt = yb - h * 0.36
        w = h * 0.34 * (1 - k * 0.2)
        p = smooth_path([(x, yt), (x + w * 0.5, yb - h * 0.12), (x + w, yb), (x + w * 0.4, yb - h * 0.04), (x, yb + h * 0.01),
                         (x - w * 0.4, yb - h * 0.04), (x - w, yb), (x - w * 0.5, yb - h * 0.12)], True, 0.2)
        draw(c, p, shade(col, -0.05 * k), INK, sw, sa=0.6)
        if snow > 0:
            sp = smooth_path([(x - w * 0.95, yb - h * 0.005), (x - w * 0.5, yb - h * 0.07), (x - w * 0.1, yb - h * 0.02),
                              (x + w * 0.35, yb - h * 0.06), (x + w * 0.95, yb - h * 0.005), (x + w * 0.4, yb - h * 0.025),
                              (x - w * 0.4, yb - h * 0.03)], True, 0.4)
            c.drawPath(sp, fillp('#f6fbff', 0.95 * snow))
    c.drawCircle(x, y - h * 0.97, h * 0.03, fillp('#f6fbff', snow))


PAL = {
    'day': dict(sky=['#8fc0ea', '#c8e2f6', '#eef6fb'], far='#9db1c9', far2='#b9c9dc', mid='#e9f1f8', pine='#2f5a48',
                snow0='#f7fbff', snow1='#dce9f4', shadow='#a9c0dc'),
    'top': dict(sky=['#6fa9e2', '#b4d6f3', '#e6f2fb'], far='#8ea6c4', far2='#a8bdd6', mid='#e4eef7', pine='#2a5242',
                snow0='#f5faff', snow1='#d6e5f3', shadow='#9fb8d8'),
    'gold': dict(sky=['#e8946a', '#f6c48e', '#fde6c2'], far='#8b7aa2', far2='#a892b2', mid='#f4e3d6', pine='#3a5a48',
                 snow0='#fff4e8', snow1='#f0dccb', shadow='#c9a8b8'),
}


def alpine_bg(c, cam, T, hz=1000, var='day', run=True, ground=True, seed=0):
    pal = PAL[var]
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH * 0.6, pal['sky'])))
    if var == 'gold':
        glow(c, 820, 420, 520, '#fff2c8', 0.55)
    with vlayer(c, cam, 0.15):
        base = hz - 140
        if var == 'gold':     # 1968: different, more jagged range
            ridge(c, -2600, 3800, base - 300, 320, 7.3 + seed, 2.1, '#ffffff', True, 3000, 2.5)
            ridge(c, -2600, 3800, base - 190, 300, 7.3 + seed, 2.1, pal['far'], False, 3000)
        else:
            ridge(c, -2600, 3800, base - 260, 300, 1.7 + seed, 1.3, '#ffffff', True, 3000, 2.5)
            ridge(c, -2600, 3800, base - 150, 280, 1.7 + seed, 1.3, pal['far'], False, 3000)
        ridge(c, -2600, 3800, base - 40, 160, 4.1 + seed, 1.8, '#ffffff', True, 3000, 2.5)
        ridge(c, -2600, 3800, base + 30, 150, 4.1 + seed, 1.8, pal['far2'], False, 3000)
    with vlayer(c, cam, 0.4):
        b2 = hz - 60
        ridge(c, -2600, 3800, b2, 90, 2.9 + seed, 1.1, pal['mid'], True, 3000, 2.5)
        for i in range(46):
            xx = -1800 + i * 120 + 50 * hash01(i, 3 + seed)
            yy = ridge_y(xx, b2, 90, 2.9 + seed, 1.1) + 30 + 140 * hash01(i, 4 + seed)
            pine(c, xx, yy, 70 + 40 * hash01(i, 5 + seed), shade(pal['pine'], 0.15), 1.0)
        if run:   # the bob run snaking down the far slope: a pale ice channel with snow walls (no structures)
            pts = [(-900, b2 - 40), (-500, b2 + 20), (-150, b2 + 10), (200, b2 + 90), (600, b2 + 70), (900, b2 + 150),
                   (1300, b2 + 140), (1800, b2 + 230)]
            p = smooth_path(pts, False, 0.5)
            c.drawPath(p, strokep('#ffffff', 34))
            c.drawPath(p, strokep('#bfe0f0', 22))
            c.drawPath(p, strokep('#e8f6ff', 6, 0.8))
            c.drawPath(p, strokep(INK, 1.5, 0.35))
    with vlayer(c, cam, 0.7):
        for i in range(30):
            xx = -1400 + i * 150 + 70 * hash01(i, 6 + seed)
            pine(c, xx, hz + 30 + 30 * hash01(i, 7 + seed), 190 + 110 * hash01(i, 8 + seed), pal['pine'], 1.0, i)
    if ground:
        with vlayer(c, cam, 1.0):
            c.drawRect(skia.Rect.MakeLTRB(-3000, hz, 5000, 4000),
                       fillp(None, 1, shader=lin(0, hz, 0, hz + 900, [pal['snow1'], pal['snow0'], pal['snow0']])))
            c.drawLine(-3000, hz, 5000, hz, strokep(INK, 2.5, 0.3))
            for i in range(26):
                xx = -1500 + i * 230 + 90 * hash01(i, 9 + seed)
                yy = hz + 60 + 700 * hash01(i, 10 + seed)
                c.drawOval(skia.Rect.MakeXYWH(xx, yy, 140 + 120 * hash01(i, 2), 10 + 8 * hash01(i, 1)), fillp(pal['shadow'], 0.35))


def blur_x(c, fn, rx):
    if rx < 0.5:
        fn()
        return
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(rx, 0.5, skia.TileMode.kClamp, None, skia.IRect.MakeWH(VW, VH)))
    c.saveLayer(None, p)
    fn()
    c.restore()


def speed_lines(c, T, a=1.0, d=1, y0=300, y1=1700, n=26, seed=0):
    for i in range(n):
        y = y0 + (y1 - y0) * hash01(i, 31 + seed)
        L = 160 + 380 * hash01(i, 32 + seed)
        x = (hash01(i, 33 + seed) * 1600 - d * T * 2600) % 1600 - 260
        c.drawLine(x, y, x + L, y, strokep('#ffffff', 3 + 4 * hash01(i, 34 + seed), 0.55 * a))


# ------------------------------------------------------------------ S1 / S6b / S10: the British sled (the loop composition)
HK_SLED = (250, 1270, 230)       # x, gy, px per metre (nose left)
HK_G = 1300
HK_H = 340
HK_DIX = 700
HK_NASH = 850
SNAP = -0.10                     # the crack starts 3 frames before frame 0 (so frame 0 shows it splitting)


def piece_pos(tc):
    """the snapped top half (head + upper shank): flies, lands in the snow, is scooped up by Dixon"""
    bx, by = bolt_world(*HK_SLED, d=-1)
    t = tc - SNAP
    if t < 0.48:
        x = bx + 95 * t
        y = by - 160 * t + 1250 * t * t
        y = min(y, HK_G - 14)
        return x, y, 520 * t
    return bx + 95 * 0.48, HK_G - 14, 90.0


def dixon_hook_pose(tc, T, mode='snap'):
    u = HK_H / 90.0
    bx, by = bolt_world(*HK_SLED, d=-1)
    if mode == 'fit':
        P = p_kneel(HK_DIX, HK_G, HK_H, -1, lean=18, expr='determined', facing=-0.5, nod=0.2)
        P['hlw'] = (bx + 0.26 * HK_SLED[2] * (0.55 + 0.45 * math.cos(T * 9)), by + 0.04 * HK_SLED[2])
        P['hrw'] = (bx + 20, by + 0.27 * HK_SLED[2])
        P['reach_l'] = P['reach_r'] = 1.15
        return P, None
    held = None
    if tc < SNAP:
        P = p_kneel(HK_DIX, HK_G, HK_H, -1, lean=14, expr='focus', facing=-0.5, nod=0.2)
        P['hlw'] = (bx + 6, by + 9)
        P['hrw'] = W_of(P)(-10, -31)
    else:
        t = tc - SNAP
        rec = ease_out(ramp(t, 0.0, 0.25))
        dip = ease_io(ramp(t, 0.55, 0.9)) * (1 - ease_io(ramp(t, 1.0, 1.5)))
        lean = lerp(14, 4, rec) + 38 * dip
        expr = 'shocked' if tc < 2.0 else 'dismay'
        P = p_kneel(HK_DIX, HK_G, HK_H, -1, lean=lean, expr=expr, facing=-0.5,
                    nod=0.05 + 0.4 * dip + 0.35 * ease_io(ramp(tc, 1.6, 2.4)))
        W = W_of(P)
        chest_a, chest_b = W(-10, -50), W(-4, -56)
        px, py, _ = piece_pos(tc)
        if t < 0.55:
            knee = W(-10, -31)
            ha = (lerp(bx + 6, chest_a[0], rec), lerp(by + 9, chest_a[1], rec))
            hb = (lerp(knee[0], chest_b[0], rec), lerp(knee[1], chest_b[1], rec))
        elif t < 1.0:
            k = ease_io(ramp(t, 0.55, 0.88))
            ha = (lerp(chest_a[0], px, k), lerp(chest_a[1], py, k))
            hb = W(-8, -32)
            if t > 0.88:
                held = ha
        else:
            k = ease_io(ramp(t, 1.0, 1.5))
            hold = W(-21, -47)
            ha = (lerp(px, hold[0], k), lerp(py, hold[1], k))
            hb = W(-14, -38)
            held = ha
        P['hlw'], P['hrw'] = ha, hb
    P['reach_l'] = P['reach_r'] = 1.15
    P['el'], P['er'] = (0.3, 1.0), (0.4, 1.0)
    return P, held


def nash_hook_pose(tc, T, mode='snap'):
    u = HK_H / 90.0
    if mode == 'fit':
        P = p_stand(HK_NASH, HK_G, HK_H, -1, rot=8, expr='determined', facing=-0.5, nod=0.15)
        P['hl'] = (-20, -44)
        P['hr'] = (-8, -40)
        return P, 0.0
    if tc < SNAP:
        P = p_stand(HK_NASH, HK_G, HK_H, -1, rot=6, expr='focus', facing=-0.5, nod=0.3)
        op = 0.0
    else:
        t = tc - SNAP
        op = ease_io(ramp(t, 1.15, 1.5))
        shake = math.sin(ramp(t, 1.55, 2.6) * math.pi * 4) * 7 * (1 - ramp(t, 2.3, 2.6))
        expr = 'shocked' if tc < 2.0 else 'dismay'
        P = p_stand(HK_NASH, HK_G, HK_H, -1, rot=lerp(6, -2, ease_out(ramp(t, 0, 0.25))), expr=expr, facing=-0.5,
                    nod=0.1 + 0.3 * ramp(tc, 2.0, 2.8), tilt=shake)
    return P, op


def hook_scene(c, cam, tc, var='day', mode='snap', T_anim=None):
    """the British sled at rest on flat snow; mode 'snap' (tc = time since the bolt snaps) or 'fit' (new bolt going in)"""
    Ta = 100.0 + tc if T_anim is None else T_anim
    alpine_bg(c, cam, Ta, hz=1010, var=var, seed=0 if var == 'day' else 1.3)
    sx, sgy, ss = HK_SLED
    bx, by = bolt_world(sx, sgy, ss, -1)
    with vlayer(c, cam, 1.0):
        if mode == 'fit':
            bobsled(c, sx, sgy, ss, -1, SLED_GB, 'ok', bolt_dy=0.0)
        elif tc < SNAP:
            jit = (math.sin(tc * 90) * 1.2 if tc > SNAP - 0.35 else 0.0)
            bobsled(c, sx + jit * 0, sgy, ss, -1, SLED_GB, 'ok')
            if tc > SNAP - 0.35:            # creak: hairline crack appears
                k = ramp(tc, SNAP - 0.35, SNAP)
                cy_ = by + 0.2 * ss
                c.drawLine(bx - 0.03 * ss, cy_, bx - 0.03 * ss + 0.06 * ss * k, cy_ + 3, strokep(INK, 2.2))
        else:
            bobsled(c, sx, sgy, ss, -1, SLED_GB, 'stub')
        # Nash (behind-right) with the toolbox, then Dixon kneeling at the tail
        Pn, op = nash_hook_pose(tc, Ta, mode)
        draw_fig(c, NASH, Pn, Ta, arms=False, mouth=0)
        W = W_of(Pn)
        u = HK_H / 90.0
        if mode == 'fit':
            fig_arms(c, NASH, Pn)
        else:
            bxx, byy = W(-17, -36)
            toolbox(c, bxx, byy, ss, op, -8 * op + (Pn.get('tilt', 0) * 0.3))
            Pn['hlw'] = (bxx - 0.2 * ss, byy - 0.1 * ss)
            Pn['hrw'] = (bxx + 0.2 * ss, byy - 0.1 * ss)
            Pn['el'], Pn['er'] = (-0.3, 1.0), (0.5, 1.0)
            fig_arms(c, NASH, Pn)
        Pd, held = dixon_hook_pose(tc, Ta, mode)
        # the snapped half lying in the snow (before it is picked up)
        if mode == 'snap' and tc >= SNAP and held is None:
            px, py, rot = piece_pos(tc)
            bolt_shape(c, px, py - 0.1 * ss, ss, 'top', rot)
        draw_fig(c, DIXON, Pd, Ta, arms=False, mouth=0)
        hands = fig_arms(c, DIXON, Pd)
        if mode == 'fit':
            hx, hy = hands[-1]
            f = 0.55 + 0.45 * math.cos(Ta * 9)
            c.save()
            c.translate(bx, by + 0.04 * ss)
            c.scale(f, 1)
            spanner(c, 0, 0, ss, 0)
            c.restore()
            hand_dot(c, DIXON, hx, hy, u)
        if held is not None:
            bolt_shape(c, held[0], held[1] - 0.08 * ss, ss * 0.95, 'top', 90 + 10 * math.sin(Ta * 2))
            hand_dot(c, DIXON, held[0] + 2, held[1] + 4, u)
        # the crack flash
        if mode == 'snap' and SNAP <= tc < SNAP + 0.3:
            k = (tc - SNAP) / 0.3
            cx_, cy_ = bx, by + 0.2 * ss
            for i in range(10):
                ang = i * 36 + 13
                r0, r1 = 10 + 30 * k, 40 + 110 * (1 - k * 0.5)
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                c.drawLine(cx_ + ca * r0, cy_ + sa * r0, cx_ + ca * r1, cy_ + sa * r1, strokep('#fff6c8', 5, 0.9 * (1 - k)))
            glow(c, cx_, cy_, 120, '#ffffff', 0.85 * (1 - k))
    snowfall(c, Ta, 0.8)
    K.vvignette(c, 0.42 if mode == 'snap' else 0.3)


def cam_hook(tc):
    if tc <= 0:
        e = ease_in(clamp((tc + 2.6) / 2.6))
        return VCam(lerp(700, 680, e) + 2 * math.sin(tc * 1.1), lerp(1040, 1086, e), lerp(1.42, 1.73, e))
    k1 = ease_out(clamp(tc / 0.5))
    k2 = ease_io(clamp((tc - 0.5) / 3.45))
    cx = lerp(lerp(680, 685, k1), 640, k2) + 2 * math.sin(tc * 1.3)
    cy = lerp(lerp(1086, 1075, k1), 1030, k2)
    z = lerp(lerp(1.73, 1.6, k1), 1.32, k2)
    return shake_cam(VCam(cx, cy, z), 0.6 * (1 - ramp(tc, 0, 0.35)) if tc < 0.35 else 0.0, tc, 2)


def sh_hook(c, lt, dur, T):
    hook_scene(c, cam_hook(T), T)


def sh_loop(c, lt, dur, T):
    tc = T - TOTAL
    if lt < 0.4:
        sh_golds(c, T - 39.45, 1.3, T)
        dissolve(c, ease_io(lt / 0.4), lambda: hook_scene(c, cam_hook(tc), tc))
        return
    hook_scene(c, cam_hook(tc), tc)


def sh_fit(c, lt, dur, T):
    """line 6 montage: at the top of the run, the new bolt goes into the British sled (spanner turning)"""
    e = ease_out(clamp(lt / dur))
    cam = VCam(lerp(690, 670, e), lerp(1080, 1100, e), lerp(1.55, 1.8, e))
    hook_scene(c, cam, lt, var='top', mode='fit', T_anim=T)


# ------------------------------------------------------------------ S2-S3: the finish area (wide), Monti sees, walks over
FA_G = 1300
FA_H = 340
GB2 = (420, 1238, 200)        # British sled, nose left, behind the pair
IT2 = (1840, 1238, 200)       # Monti's sled


def pair_slumped(c, T, hope=0.0, look_right=0.0):
    """Nash and Dixon standing in front of their sled: slumped (dismay) -> hopeful, turning toward Monti"""
    u = FA_H / 90.0
    expr = 'hopeful' if hope > 0.5 else 'dismay'
    fn = lerp(-0.35, 0.5, look_right)
    Pn = p_stand(320, FA_G, FA_H, 1 if look_right > 0.5 else -1, rot=0, expr=expr, facing=fn,
                 nod=lerp(0.6, 0.05, max(hope, look_right * 0.6)), tilt=lerp(-6, 0, look_right))
    Pn['hl'] = (-13, -27)
    Pn['hr'] = (13, -27)
    Pn['el'], Pn['er'] = (-0.3, 0.8), (0.3, 0.8)
    draw_fig(c, NASH, Pn, T, mouth=0)
    Pd = p_stand(570, FA_G, FA_H, 1 if look_right > 0.5 else -1, rot=lerp(-4, 3, look_right), expr=expr,
                 facing=lerp(-0.3, 0.5, look_right), nod=lerp(0.45, 0.05, max(hope, look_right * 0.6)))
    W = W_of(Pd)
    hold = W(lerp(-6, 6, look_right), -44)
    Pd['hlw'] = hold
    Pd['hr'] = (12, -30)
    Pd['el'], Pd['er'] = (-0.2, 1.0), (0.3, 0.8)
    draw_fig(c, DIXON, Pd, T, arms=False, mouth=0)
    hands = fig_arms(c, DIXON, Pd)
    hx, hy = hands[-1]
    bolt_shape(c, hx, hy - 0.08 * 200, 200 * 0.95, 'top', 90 + 6 * math.sin(T * 1.5))
    hand_dot(c, DIXON, hx + 2, hy + 4, u)


def finish_world(c, cam, T, monti=None, gb_x=None):
    alpine_bg(c, cam, T, hz=1020)
    with vlayer(c, cam, 1.0):
        bobsled(c, GB2[0] if gb_x is None else gb_x, GB2[1], GB2[2], -1, SLED_GB, 'stub')
        bobsled(c, IT2[0], IT2[1], IT2[2], -1, SLED_IT, 'ok')
        if monti:
            monti(c)


def sh_finish(c, lt, dur, T):
    """line 2: whip-pan into the finish area: Nash & Dixon slumped by their sled; pan right to Monti, who turns and sees"""
    if lt < 0.45:
        e = ease_out(lt / 0.45)
        cam = VCam(lerp(-700, 450, e), 1040, 1.3)
        blur = 70 * (1 - e)
    elif lt < 4.75:
        e = ease_io((lt - 0.45) / 4.3)
        cam = VCam(lerp(450, 455, e), lerp(1040, 1045, e), lerp(1.3, 1.42, e))
        blur = 0
    elif lt < 5.95:
        e = ease_io((lt - 4.75) / 1.2)
        cam = VCam(lerp(455, 1500, e), lerp(1045, 1050, e), lerp(1.42, 1.38, e))
        blur = 26 * math.sin(math.pi * e)
    else:
        e = ease_io(clamp((lt - 5.95) / 2.2))
        cam = VCam(lerp(1500, 1480, e), lerp(1050, 1062, e), lerp(1.38, 1.62, e))
        blur = 0
    cam = VCam(cam.cx + 3 * math.sin(T * 0.9), cam.cy + 2 * math.sin(T * 0.7), cam.z)
    turn = ease_io(ramp(T, 10.15, 10.6))

    def monti(c_):
        u = FA_H / 90.0
        P = p_stand(1450, FA_G, FA_H, -1 if turn > 0.5 else 1, rot=0, expr='calm' if T < 10.2 else ('puzzled' if T < 11.1 else 'warm'),
                    facing=lerp(0.45, -0.55, turn), nod=0.0, look=0.0)
        adj = 1 - ease_io(ramp(T, 9.6, 10.2))       # adjusting his goggles, then lowers his hands
        P['hl'] = (lerp(-12, -9, adj), lerp(-30, -78, adj))
        P['hr'] = (lerp(13, 9, adj), lerp(-30, -78, adj))
        P['el'], P['er'] = (-1.0, 0.2), (1.0, 0.2)
        draw_fig(c_, MONTI, P, T, mouth=0)

    def scene():
        finish_world(c, cam, T, monti)
        with vlayer(c, cam, 1.0):
            pair_slumped(c, T)
    blur_x(c, scene, blur)
    snowfall(c, T, 0.8)
    K.vvignette(c, 0.3)


def sh_offer(c, lt, dur, T):
    """line 3: Monti walks over, turned toward the British pair, open hand back toward his own sled, confident smile.
    Mouth moves. Slow push-in."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(590, 585, e) + 3 * math.sin(T * 0.8), lerp(1045, 1050, e), lerp(1.36, 1.46, e))
    alpine_bg(c, cam, T, hz=1020)
    u = FA_H / 90.0
    walk = clamp(lt / 1.15)
    mx = lerp(915, 800, ease_out(walk))
    hope = ease_io(ramp(T, 14.5, 14.9))
    with vlayer(c, cam, 1.0):
        bobsled(c, GB2[0], GB2[1], GB2[2], -1, SLED_GB, 'stub')
        bobsled(c, 1010, 1205, 175, -1, SLED_IT, 'ok')
        pair_slumped(c, T, hope=hope, look_right=ease_io(ramp(lt, 0.1, 0.6)))
        if walk < 1:
            P = run_pose(mx, FA_G, FA_H, lt * 8.5, 0.45, -1, lean=3, expr='calm', facing=-0.55)
            P['hl'] = (-6 + 8 * math.sin(lt * 8.5), -31)
            P['hr'] = (6 - 8 * math.sin(lt * 8.5), -31)
        else:
            g1 = ease_io(ramp(lt, 1.3, 1.8)) * (1 - ease_io(ramp(lt, 3.3, 3.8)))
            P = p_stand(mx, FA_G, FA_H, -1, rot=10, expr='calm', facing=-0.55, tilt=-3 * g1)
            # one open hand toward the British pair, the other back toward his own red sled
            P['hlw'] = W_of(P)(-24, -46 + 4 * math.sin(T * 3) * g1)
            P['hrw'] = W_of(P)(lerp(14, 27, g1), lerp(-31, -38, g1))
            P['el'], P['er'] = (-0.4, 1.0), (0.6, 0.6)
        draw_fig(c, MONTI, P, T)
    snowfall(c, T, 0.8)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S4a: Monti takes the bolt off his own sled
IT4 = (330, 1270, 230)


def sh_unbolt(c, lt, dur, T):
    """line 4a: KINDNESS: Monti kneels at the tail of his own sled, leaning in, spanner on the rear bolt; it comes free and
    he lifts it out"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(735, 720, e) + 2 * math.sin(T), lerp(1095, 1090, e), lerp(1.62, 1.8, e))
    alpine_bg(c, cam, T, hz=1010)
    sx, sgy, ss = IT4
    bx, by = bolt_world(sx, sgy, ss, -1)
    u = HK_H / 90.0
    free = ramp(lt, 1.5, 1.85)
    rise = 0.07 * ease_io(ramp(lt, 0.15, 1.5))
    up = ease_io(ramp(lt, 1.85, 2.25))
    with vlayer(c, cam, 1.0):
        bobsled(c, sx, sgy, ss, -1, SLED_IT, 'ok' if free <= 0 else 'none', bolt_dy=rise)
        if free > 0:      # empty nut sits on the lower tab
            draw(c, rect(bx - 0.06 * ss, sgy - 0.07 * ss, 0.12 * ss, 0.045 * ss), '#9aa3ab', INK, 2.4)
        P = p_kneel(800, HK_G, HK_H, -1, lean=lerp(27, 6, up), expr='focus' if lt < 1.85 else 'warm', facing=-0.5,
                    nod=lerp(0.25, 0.1, up))
        W = W_of(P)
        head_y = by - rise * ss
        f = 0.55 + 0.45 * math.cos(T * 10)
        sp_end = (bx + 0.28 * ss * f, head_y + 0.04 * ss)
        if lt < 1.5:
            P['hrw'] = sp_end
            P['hlw'] = (bx + 0.03 * ss, head_y + 0.33 * ss)
        else:
            k = ease_io(ramp(lt, 1.5, 1.85))
            hold = W(-19, -46)
            pick = (bx, head_y + 0.03 * ss)
            P['hlw'] = (lerp(pick[0], hold[0], up), lerp(pick[1], hold[1], up)) if lt > 1.85 else \
                (lerp(bx + 0.03 * ss, pick[0], k), lerp(head_y + 0.33 * ss, pick[1], k))
            P['hrw'] = (lerp(sp_end[0], W(-8, -30)[0], k), lerp(sp_end[1], W(-8, -30)[1], k))
        P['reach_l'] = P['reach_r'] = 1.15
        P['el'], P['er'] = (0.3, 1.0), (0.4, 1.0)
        draw_fig(c, MONTI, P, T, arms=False, mouth=0)
        hands = fig_arms(c, MONTI, P)
        if lt < 1.5:
            c.save()
            c.translate(bx, head_y + 0.04 * ss)
            c.scale(f, 1)
            spanner(c, 0, 0, ss, 0)
            c.restore()
            hand_dot(c, MONTI, *hands[1], u)
        else:
            hx, hy = hands[1]
            spanner(c, hx, hy, ss * 0.9, 160)
            hand_dot(c, MONTI, hx, hy, u)
        if free > 0:
            hx, hy = hands[-1]
            bolt_shape(c, hx, hy - 0.1 * ss, ss * 0.95, 'whole', 0 if lt < 1.85 else 90 * up)
            hand_dot(c, MONTI, hx + 2, hy + 4, u)
    snowfall(c, T, 0.8)
    K.vvignette(c, 0.32)


# ------------------------------------------------------------------ S4b-S5: bolt pressed into Mike's palm; "Go quickly"
def sh_handover(c, lt, dur, T):
    """lines 4b-5: KINDNESS: Monti, leaning in, presses the bolt into the British man's palm with both hands; then a hand on
    his shoulder and a nod up the mountain; the man turns to run"""
    if lt < 0.2:
        cam = VCam(560, 1075, 1.55)
    elif lt < 1.15:
        e = ease_io((lt - 0.2) / 0.95)
        cam = VCam(lerp(560, 562, e), lerp(1075, 1140, e), lerp(1.55, 2.15, e))
    elif lt < 1.85:
        e = ease_io((lt - 1.15) / 0.7)
        cam = VCam(lerp(562, 570, e), lerp(1140, 1065, e), lerp(2.15, 1.55, e))
    else:
        e = ease_io(clamp((lt - 1.85) / (dur - 1.85)))
        cam = VCam(lerp(570, 590, e), lerp(1065, 1050, e), lerp(1.55, 1.45, e))
    cam = VCam(cam.cx + 2 * math.sin(T * 0.9), cam.cy + 2 * math.sin(T * 0.7), cam.z)
    alpine_bg(c, cam, T, hz=1020, seed=0.6)
    u = HK_H / 90.0
    g = 1300
    step = ease_io(ramp(T, 19.65, 20.0))
    go = ease_io(ramp(T, 20.95, 21.45))
    give = ease_io(ramp(T, 18.45, 18.9))
    press = ease_io(ramp(T, 18.95, 19.3)) * (1 - ease_io(ramp(T, 19.55, 19.8)))
    shoulder = ease_io(ramp(T, 19.8, 20.1)) * (1 - ease_io(ramp(T, 21.0, 21.3)))
    point = ease_io(ramp(T, 20.2, 20.5)) * (1 - ease_io(ramp(T, 21.2, 21.45)))      # nod up the mountain
    mid = (562, g - 41 * u)
    with vlayer(c, cam, 1.0):
        # Mike (right, turned toward Monti, leaning in) - then turning uphill to run
        mkx = 690 + 90 * go
        if go < 0.05:
            Pm = p_stand(mkx, g, HK_H, -1, rot=lerp(4, 9, give) - 5 * shoulder,
                         expr='urgent' if T < 19.3 else ('hopeful' if T < 20.3 else 'determined'),
                         facing=-0.5, nod=0.15 * give)
        else:
            Pm = run_pose(mkx, g, HK_H, (T - 20.95) * 12, 0.3 + 0.7 * go, 1, lean=8, expr='determined', facing=0.55)
        Wm = W_of(Pm)
        bolt_in_mike = T >= 19.3
        if T < 19.65:
            Pm['hlw'] = (lerp(Wm(-14, -31)[0], mid[0] + 4, give), lerp(Wm(-14, -31)[1], mid[1] + 9, give))
        elif go < 0.05:
            k = ease_io(ramp(T, 19.65, 20.0))
            Pm['hlw'] = (lerp(mid[0] + 4, Wm(1, -38)[0], k), lerp(mid[1] + 9, Wm(1, -38)[1], k))
        else:
            Pm['hl'] = (-4, -42)
        Pm['el'], Pm['er'] = (-0.3, 1.0), (0.4, 1.0)
        # Monti (left, turned toward Mike, leaning in)
        mox = 430 + 40 * step
        Pt = p_stand(mox, g, HK_H, 1, rot=lerp(4, 10, give) + 6 * shoulder, expr='warm', facing=0.55,
                     nod=0.12 * give * (1 - point), tilt=8 * point * (0.6 + 0.4 * math.sin(T * 9)), look=1.6 * point)
        Wt = W_of(Pt)
        if T < 19.65:
            Pt['hrw'] = (lerp(Wt(14, -31)[0], mid[0] - 4, give), lerp(Wt(14, -31)[1], mid[1] + 2, give))
            Pt['hlw'] = (lerp(Wt(-13, -30)[0], mid[0] + 1, press), lerp(Wt(-13, -30)[1], mid[1] - 10, press))
        else:
            near_sh = W_of(Pm)(-12, -50)
            rest = Wt(13, -31)
            Pt['hrw'] = (lerp(rest[0], near_sh[0], shoulder), lerp(rest[1], near_sh[1], shoulder))
            Pt['hlw'] = Wt(-12, -30)
        Pt['el'], Pt['er'] = (0.2, 1.0), (0.3, 1.0)
        Pt['reach_l'] = Pt['reach_r'] = 1.12
        draw_fig(c, MIKE, Pm, T, arms=False, mouth=0)
        draw_fig(c, MONTI, Pt, T, arms=False)
        hm = fig_arms(c, MIKE, Pm)
        ht = fig_arms(c, MONTI, Pt)
        if bolt_in_mike:
            hx, hy = hm[-1]
            bolt_shape(c, hx, hy - 0.1 * 230, 230 * 0.9, 'whole', 0)
            hand_dot(c, MIKE, hx + 2, hy + 4, u)
        else:
            hx, hy = ht[1]
            bolt_shape(c, hx, hy - 0.1 * 230, 230 * 0.9, 'whole', 0)
            hand_dot(c, MONTI, hx, hy + 3, u)
        if press > 0.05:
            hand_dot(c, MONTI, *ht[-1], u)
    snowfall(c, T, 0.8)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S6a: Mike runs uphill beside the run (side-on)
SLOPE = 0.34


def slope_y(x):
    return 1480 - SLOPE * (x - 300)


def sh_runup(c, lt, dur, T):
    """line 6a: the British man sprints up beside the run, snow kicking up, the ice channel curving above. Tracking shot."""
    mx = 260 + 470 * lt
    gy = slope_y(mx)
    cam = shake_cam(VCam(mx + 70, gy - 230, 1.3), 0.25, T, 5)
    alpine_bg(c, cam, T, hz=900, ground=False, seed=2.2)
    with vlayer(c, cam, 1.0):
        # the ice channel running up the slope behind him: snow wall, glassy ice, a far lip
        x0, x1 = mx - 1400, mx + 1400
        lip = lambda x: slope_y(x) - 190
        band = poly([(x0, lip(x0)), (x1, lip(x1)), (x1, slope_y(x1) - 70), (x0, slope_y(x0) - 70)])
        c.drawPath(band, fillp(None, 1, shader=lin(0, lip(mx) - 40, 0, slope_y(mx) - 60, ['#cde9f6', '#9fcfe6'])))
        for k in range(5):
            xx = mx - 900 + k * 420 - (lt * 300) % 420
            c.drawLine(xx, lip(xx) + 30, xx + 260, lip(xx + 260) + 50, strokep('#ffffff', 5, 0.6))
        c.drawPath(poly([(x0, lip(x0)), (x1, lip(x1)), (x1, lip(x1) - 34), (x0, lip(x0) - 34)]), fillp('#ffffff'))
        c.drawLine(x0, lip(x0) - 34, x1, lip(x1) - 34, strokep(INK, 2.5, 0.4))
        # near snow bank (the path he runs on)
        c.drawPath(poly([(x0, slope_y(x0) - 70), (x1, slope_y(x1) - 70), (x1, 4000), (x0, 4000)]),
                   fillp(None, 1, shader=lin(0, gy - 70, 0, gy + 500, ['#ffffff', '#e2edf7'])))
        c.drawLine(x0, slope_y(x0) - 70, x1, slope_y(x1) - 70, strokep(INK, 2.5, 0.35))
        for i in range(30):
            xx = mx - 1400 + i * 110 + 50 * hash01(i, 41)
            c.drawOval(skia.Rect.MakeXYWH(xx, slope_y(xx) + 40 + 300 * hash01(i, 42), 90, 9), fillp('#b9cde3', 0.4))
        ph = lt * 13.5
        P = run_pose(mx, gy, HK_H, ph, 1.0, 1, lean=16, expr='determined', facing=0.6, nod=0.1)
        for key in ('f1', 'f2'):
            fx, fy = P[key]
            P[key] = (fx, fy + (slope_y(fx) - gy))
        P['hl'] = (P['hl'][0], P['hl'][1])
        draw_fig(c, MIKE, P, T, mouth=2 if (T * 6) % 1 < 0.5 else 1)
        Wp = W_of(P)
        hx, hy = Wp(*P['hl'])
        # snow kicked up behind the feet
        for k in range(10):
            age = (lt * 3 + hash01(k, 43)) % 1.0
            fx = mx - 30 - age * 120 - 40 * hash01(k, 44)
            fy = slope_y(fx) - 10 - 80 * age * (1 - age) * 2
            c.drawCircle(fx, fy, 6 + 10 * hash01(k, 45), fillp('#ffffff', 0.85 * (1 - age)))
    snowfall(c, T, 0.6, wind=-160)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S6c: the bob streaks down an icy curve
def riders_gb(T, tuck=1.0, arms_up=0.0, s=200, front=None, back=None, expr='determined'):
    front = front or NASH
    back = back or DIXON

    def fn(c):
        h = 1.62 * s
        for spec, lx in ((back, -0.72), (front, 0.18)):
            P = sit_pose(lx * s, -0.36 * s, h, 1, lean=lerp(4, 26, tuck), expr=expr, facing=0.55, nod=0.15 * tuck,
                         gy=None)
            W = W_of(P)
            if arms_up > 0:
                P['hl'] = (lerp(10, -29, arms_up), lerp(-40, -71, arms_up) + 2 * math.sin(T * 7))
                P['hr'] = (lerp(18, 29, arms_up), lerp(-40, -71, arms_up) + 2 * math.sin(T * 7 + 1))
                P['el'], P['er'] = (-1.0, 0.3), (1.0, 0.3)
            else:
                P['hl'] = (18, -36)
                P['hr'] = (22, -38)
            P['legs_front'] = False
            P['f1'] = (W(16, -26)[0], W(16, -26)[1])
            P['f2'] = (W(18, -26)[0], W(18, -26)[1])
            draw_fig(c, spec, P, T, mouth=0)
    return fn


def sh_race(c, lt, dur, T):
    """line 6c: Nash & Dixon tucked in their bob, streaking through a banked icy curve; motion lines and spray"""
    u_ = clamp(lt / dur)
    sx = -150 + 1500 * u_
    sy = 1240 - 170 * math.sin(math.pi * clamp(u_ * 1.1))
    tilt = -math.degrees(math.atan2(-170 * math.pi * math.cos(math.pi * clamp(u_ * 1.1)) * 1.1, 1500)) * 0.8
    cam = shake_cam(VCam(sx * 0.7 + 180, 1080, 1.25), 0.5, T, 7)

    def bg():
        alpine_bg(c, cam, T, hz=760, ground=False, run=False, seed=3.1)
        with vlayer(c, cam, 1.0):
            # banked ice wall of the curve
            pts = [(x, 1240 - 170 * math.sin(math.pi * clamp((x + 150) / 1500 * 1.1)) - 130) for x in range(-1200, 2601, 100)]
            top = [(x, y - 230) for x, y in pts]
            wall = poly(top + [(x, y + 420) for x, y in reversed(pts)])
            c.drawPath(wall, fillp(None, 1, shader=lin(0, 800, 0, 1500, ['#e8f6ff', '#a9d6ec', '#7fb8d6'])))
            c.drawPath(poly(top + [(x, y - 40) for x, y in reversed(top)]), fillp('#ffffff'))
            c.drawPath(poly(top, False), strokep(INK, 3, 0.4))
            for k in range(8):
                xx = -800 + k * 420
                c.drawLine(xx, 1100, xx + 300, 1060, strokep('#ffffff', 6, 0.5))
            c.drawRect(skia.Rect.MakeLTRB(-2000, 1420, 4000, 4000), fillp('#f4f9ff'))
            c.drawLine(-2000, 1420, 4000, 1420, strokep(INK, 2.5, 0.3))
    blur_x(c, bg, 10)
    with vlayer(c, cam, 1.0):
        bobsled(c, sx, sy, 200, 1, SLED_GB, 'ok', riders=riders_gb(T), tilt=tilt, spray=1.0, T=T)
    speed_lines(c, T, 0.9, 1)
    snowfall(c, T, 0.5, wind=-900)
    K.vvignette(c, 0.32)


# ------------------------------------------------------------------ S6d: plain podium (no numbers), Monti steps up
PD_G = 1290


def sh_podium(c, lt, dur, T):
    """line 6d: three plain blocks: Nash & Dixon overjoyed on the tallest (each raises only his OUTER arm, away from his
    neighbour); Monti waits on the snow beside the low block and steps up on "Bronze.", grinning. All six stay in frame:
    a gentle push only (no pan)."""
    e = ease_io(clamp((T - 23.95) / 2.45))
    cam = VCam(538 + 2 * math.sin(T), lerp(1000, 1010, e) + 2 * math.sin(T * 0.8), lerp(1.03, 1.12, e))
    alpine_bg(c, cam, T, hz=1000, seed=0.4)
    h = 270
    u = h / 90.0
    blocks = [(185, 1150, 220, '#c9965e'), (500, 1085, 220, '#d6a468'), (860, 1185, 220, '#be8c58')]
    with vlayer(c, cam, 1.0):
        for bx_, top, w, col in blocks:
            draw(c, rect(bx_ - w / 2, top, w, PD_G - top), col, INK, 4)
            c.drawRect(skia.Rect.MakeLTRB(bx_ - w / 2 + 3, top + 3, bx_ + w / 2 - 3, top + 22), fillp('#ffffff', 0.85))
            c.drawLine(bx_ + w / 2 - 30, top + 30, bx_ + w / 2 - 30, PD_G - 10, strokep(shade(col, -0.2), 6, 0.6))
        # silver pair (plain), clapping politely in front of their own chests
        for i, (spec, x) in enumerate(((SECOND[0], 135), (SECOND[1], 240))):
            P = p_stand(x, 1150, h, 1, expr='smile', facing=0.35)
            clap = 0.5 + 0.5 * math.sin(T * 11 + i)
            P['hl'] = (2 - 3 * clap, -44)
            P['hr'] = (8 + 3 * clap, -44)
            P['el'], P['er'] = (-1.0, 0.6), (1.0, 0.6)
            draw_fig(c, spec, P, T, arms=False, mouth=0)
            medal_on(c, P, [SILVER])
            fig_arms(c, spec, P)
        # gold: Nash (left) raises his left arm, Dixon (right) his right arm - outward only; inner hands stay low
        for spec, x, sd in ((NASH, 430, -1), (DIXON, 570, 1)):
            P = p_stand(x, 1085, h, -sd, expr='overjoyed', facing=-0.25 * sd, tilt=-3 * sd * math.sin(T * 3))
            jump = abs(math.sin(T * 5.5 + (0 if sd < 0 else 1))) * 6 * u * (1 - ramp(T, 25.0, 25.6))
            P['y'] -= jump
            P['f1'] = (P['f1'][0], P['f1'][1] - jump)
            P['f2'] = (P['f2'][0], P['f2'][1] - jump)
            up = (sd * 30, -72 + 3 * math.sin(T * 6 + sd))
            low = (-sd * 12, -32)
            if sd < 0:
                P['hl'], P['hr'] = up, low
            else:
                P['hl'], P['hr'] = low, up
            P['el'], P['er'] = (-1.0, 0.3), (1.0, 0.3)
            draw_fig(c, spec, P, T, arms=False, mouth=0)
            medal_on(c, P, [GOLD], 1.5 * math.sin(T * 5))
            fig_arms(c, spec, P)
        # bronze: Monti's partner already up; Monti waits on the snow beside the low block, steps up on "Bronze."
        P = p_stand(905, 1185, h, -1, expr='happy', facing=-0.35)
        P['hl'] = (-13, -30)
        P['hr'] = (13, -30)
        draw_fig(c, SIORPAES, P, T, arms=False, mouth=0)
        medal_on(c, P, [BRONZE])
        fig_arms(c, SIORPAES, P)
        k = ease_io(ramp(T, 25.0, 25.45))
        mxx = lerp(680, 800, k)
        g = lerp(PD_G, 1185, k) - math.sin(math.pi * k) * 40
        P = p_stand(mxx, g, h, 1, expr='happy' if T > 25.4 else 'warm', facing=0.35)
        if 0 < k < 1:
            P['f2'] = (mxx + 6 * u, g - 8 * u * math.sin(math.pi * k))
        wave = ease_io(ramp(T, 25.5, 25.8))
        P['hl'] = (lerp(-13, -29, wave) + 2 * math.sin(T * 8) * wave, lerp(-30, -70, wave))
        P['hr'] = (13, -30)
        P['el'] = (-1.0, 0.2)
        draw_fig(c, MONTI, P, T, arms=False, mouth=0)
        if T > 25.4:
            medal_on(c, P, [BRONZE], 2 * math.sin(T * 4))
        fig_arms(c, MONTI, P)
    snowfall(c, T, 0.7)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S7-S8: Monti shrugs it off (Nash soft in the background)
def interview_bg(c, cam, T, nash_hand=0.0):
    def bg():
        alpine_bg(c, cam, T, hz=1040, seed=0.9)
        with vlayer(c, cam, 1.0):
            P = p_stand(200, 1300, 260, 1, expr='grateful' if nash_hand > 0.3 else 'smile', facing=0.4,
                        tilt=3 * nash_hand)
            P['hl'] = (-13, -30)
            P['hr'] = (lerp(13, 18, nash_hand), lerp(-30, -84, nash_hand) + 3 * math.sin(T * 6) * nash_hand)
            P['er'] = (1.0, 0.1)
            draw_fig(c, NASH, P, T, mouth=0)
            medal_on(c, P, [GOLD])
    soft_blur(c, bg, 7)


def monti_close(c, cam, T, mode):
    h = 600
    u = h / 90.0
    x, g = 560, 1560
    with vlayer(c, cam, 1.0):
        if mode == 'turn':
            turn = ease_io(ramp(T, 26.75, 27.25))
            P = p_stand(x, g, h, -1 if turn > 0.5 else 1, expr='listen' if turn > 0.6 else 'warm',
                        facing=lerp(0.15, -0.55, turn), tilt=lerp(0, -4, turn), look=0.4 * turn)
            P['hl'] = (-13, -30)
            P['hr'] = (13, -30)
        else:
            shrug = math.sin(math.pi * ramp(T, 28.55, 29.55))
            wave = ease_io(ramp(T, 29.75, 30.1)) * (1 - ease_io(ramp(T, 31.9, 32.25)))
            point = ease_io(ramp(T, 32.45, 32.85))
            nod = 0.18 * max(0, math.sin((T - 32.9) * 5)) * point
            expr = 'laugh' if T < 29.6 else ('happy' if T < 32.4 else 'warm')
            P = p_stand(x, g, h, -1, expr=expr, facing=lerp(-0.55, -0.6, point), tilt=-5 * shrug + 3 * point, nod=nod,
                        rot=2 * point)
            P['y'] -= 3 * u * shrug
            P['f1'] = (P['f1'][0], g)
            P['f2'] = (P['f2'][0], g)
            if T < 29.75:
                P['hl'] = (lerp(-13, -24, shrug), lerp(-30, -44, shrug))
                P['hr'] = (lerp(13, 24, shrug), lerp(-30, -44, shrug))
                P['el'], P['er'] = (-1.0, 0.6), (1.0, 0.6)
            elif point < 0.02:
                P['hl'] = (lerp(-13, -20 + 6 * math.sin(T * 9), wave), lerp(-30, -56, wave))
                P['hr'] = (13, -30)
                P['el'] = (-0.6, 0.8)
            else:
                P['hl'] = (lerp(-13, -30, point), lerp(-30, -64, point))
                P['hr'] = (13, -30)
                P['el'] = (-0.2, 1.0)
        draw_fig(c, MONTI, P, T, arms=False)
        medal_on(c, P, [BRONZE], 1.2 * math.sin(T * 2))
        fig_arms(c, MONTI, P)


def sh_turn(c, lt, dur, T):
    """line 7: Monti, bronze medal on his chest, turns to camera-left as if asked a question. Slight push."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(560, 580, e) + 2 * math.sin(T), lerp(1180, 1160, e), lerp(1.0, 1.07, e))
    interview_bg(c, cam, T)
    monti_close(c, cam, T, 'turn')
    snowfall(c, T, 0.5)
    K.vvignette(c, 0.3)


def sh_shrug(c, lt, dur, T):
    """line 8: Monti laughs, shrugs, waves the idea away, then points back toward Nash (soft, background) with a warm nod;
    Nash raises a hand in thanks. Mouth moves."""
    if T < 32.2:
        e = ease_io(clamp((T - 28.5) / 3.7))
        cam = VCam(lerp(580, 600, e), lerp(1160, 1150, e), lerp(1.07, 1.1, e))
    elif T < 33.0:
        e = ease_io((T - 32.2) / 0.8)
        cam = VCam(lerp(600, 470, e), lerp(1150, 1120, e), lerp(1.1, 1.0, e))
    else:
        e = ease_io(clamp((T - 33.0) / 1.9))
        cam = VCam(lerp(470, 455, e), lerp(1120, 1110, e), lerp(1.0, 1.04, e))
    cam = VCam(cam.cx + 2 * math.sin(T * 0.9), cam.cy + 2 * math.sin(T * 0.6), cam.z)
    interview_bg(c, cam, T, nash_hand=ease_io(ramp(T, 33.1, 33.5)))
    monti_close(c, cam, T, 'shrug')
    snowfall(c, T, 0.5)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ S9a: indoor hall, the fair-play medal (plain disc)
def hall_bg(c, cam):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e9d6b4'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-900, -600, 2000, 1500), fillp(None, 1, shader=lin(0, 200, 0, 1500, ['#b98a5a', '#9a6c42'])))
        for k in range(-6, 16):
            xx = k * 140
            c.drawLine(xx, -600, xx, 1500, strokep('#7e5634', 5, 0.6))
        c.drawRect(skia.Rect.MakeLTRB(-900, 1080, 2000, 1110), fillp('#6e4a2c'))
        c.drawRect(skia.Rect.MakeLTRB(60, 180, 1020, 1080), fillp('#7c2228'))
        for k in range(11):
            xx = 60 + k * 96
            c.drawLine(xx, 180, xx + 8, 1080, strokep('#5e1a1e', 9, 0.7))
        c.drawRect(skia.Rect.MakeLTRB(40, 150, 1040, 205), fillp('#c99a3a'))
        for xx in (-220, 1300):
            glow(c, xx, 420, 260, '#fff0c8', 0.6)
            draw(c, rrect(xx - 40, 380, 80, 90, 20), '#f6e2a8', INK, 3)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, 1480, 2000, 3000), fillp(None, 1, shader=lin(0, 1480, 0, 2000, ['#a8784a', '#8a5e38'])))
        for k in range(12):
            c.drawLine(-900, 1480 + k * k * 6, 2000, 1480 + k * k * 6, strokep('#6e4a2c', 2, 0.6))
        glow(c, 540, 700, 900, '#fff2d0', 0.25)


def plain_medal(c, x, y, r):
    c.drawCircle(x, y, r, fillp(None, 1, shader=rad(x - r * 0.3, y - r * 0.3, r * 1.2, ['#fff0b0', '#d9a83a', '#a8782a'])))
    c.drawCircle(x, y, r, strokep(INK, max(2, r * 0.12)))
    c.drawCircle(x, y, r * 0.7, strokep('#b8862e', max(1.5, r * 0.07)))
    c.drawCircle(x - r * 0.35, y - r * 0.35, r * 0.16, fillp('#ffffff', 0.85))


def sh_hall(c, lt, dur, T):
    """line 9a: an official hands Monti a plain round medal; Monti, leaning in, takes it with both hands; polite applause"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(530, 550, e) + 2 * math.sin(T * 0.8), lerp(1235, 1215, e), lerp(1.32, 1.45, e))
    hall_bg(c, cam)
    h = 430
    u = h / 90.0
    g = 1480
    take = ease_io(ramp(T, 35.55, 36.25))
    hold = ease_io(ramp(T, 36.45, 36.95))
    mid = (535, g - 50 * u)
    with vlayer(c, cam, 1.0):
        Po = p_stand(370, g, h, 1, rot=lerp(6, 2, hold), expr='smile', facing=0.45)
        Wo = W_of(Po)
        rest = Wo(13, -31)
        give = ease_io(ramp(T, 35.0, 35.5)) * (1 - hold)
        Po['hrw'] = (lerp(rest[0], mid[0] - 10, give), lerp(rest[1], mid[1] + 4, give))
        Po['hl'] = (-13, -30)
        draw_fig(c, OFFICIAL, Po, T, mouth=0)
        Pm = p_stand(700, g, h, -1, rot=lerp(4, 9, take) - 6 * hold, expr='warm' if T < 36.9 else 'grateful', facing=-0.5,
                     nod=0.25 * take * (1 - hold) + 0.1, nohat=True)
        Wm = W_of(Pm)
        chest = Wm(-6, -44)
        a = (mid[0] + 8, mid[1] + 6)
        b = (mid[0] + 12, mid[1] - 8)
        Pm['hlw'] = (lerp(lerp(Wm(-13, -30)[0], a[0], take), chest[0] - 6, hold), lerp(lerp(Wm(-13, -30)[1], a[1], take), chest[1] + 6, hold))
        Pm['hrw'] = (lerp(lerp(Wm(13, -30)[0], b[0], take), chest[0] + 8, hold), lerp(lerp(Wm(13, -30)[1], b[1], take), chest[1] - 4, hold))
        Pm['el'], Pm['er'] = (-0.2, 1.0), (0.3, 1.0)
        draw_fig(c, dict(MONTI, helmet=None, tuft=None), Pm, T, arms=False, mouth=0)
        hm = fig_arms(c, MONTI, Pm)
        if T < 36.2:
            mx_, my_ = lerp(Wo(13, -31)[0], mid[0], give), lerp(Wo(13, -31)[1], mid[1] - 2, give)
        else:
            mx_, my_ = (hm[-1][0] + hm[1][0]) / 2, (hm[-1][1] + hm[1][1]) / 2 - 2 * u
        if T > 34.95:
            plain_medal(c, mx_, my_, 5.2 * u)
        hand_dot(c, MONTI, *hm[-1], u)
    K.vvignette(c, 0.35)
    tint(c, '#fff0d0', 0.05)


# ------------------------------------------------------------------ S9b-c: 1968, two golds of his own
def sh_1968(c, lt, dur, T):
    """line 9b: a different, golden-lit mountain: Monti's red bob glides over a plain red line on the ice, both men's arms
    up (no lettering, no dates)"""
    u_ = ease_out(clamp(lt / dur))
    sx = lerp(300, 700, u_)
    cam = VCam(lerp(480, 640, u_), lerp(1090, 1075, u_), lerp(1.25, 1.32, u_))
    alpine_bg(c, cam, T, hz=1000, var='gold', run=False, seed=5.0)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-2000, 1130, 4000, 1300), fillp(None, 1, shader=lin(0, 1130, 0, 1300, ['#f8e8dc', '#e6cfc4'])))
        c.drawRect(skia.Rect.MakeLTRB(-2000, 1100, 4000, 1135), fillp('#ffffff'))
        c.drawLine(-2000, 1100, 4000, 1100, strokep(INK, 2.5, 0.35))
        draw(c, poly([(500, 1300), (520, 1300), (470, 1130), (455, 1130)]), '#c8302a', None, 0)
        up = 1.0
        bobsled(c, sx, 1270, 200, 1, SLED_IT, 'ok', riders=riders_gb(T, tuck=1 - up, arms_up=up, front=MONTI,
                                                                       back=SIORPAES, expr='overjoyed' if up > 0.4 else 'determined'),
                spray=1 - u_, T=T)
    for k in range(18):
        x = (hash01(k, 51) * 1080 + T * 30) % 1080
        y = 300 + 900 * hash01(k, 52)
        a = 0.5 + 0.5 * math.sin(T * 6 + k)
        c.drawCircle(x, y, 3 + 3 * a, fillp('#fff6d0', 0.6 * a))
    K.vvignette(c, 0.3)


def sh_golds(c, lt, dur, T):
    """line 9c: Monti beaming, two plain gold discs on his chest; push-in"""
    e = ease_io(clamp(lt / 1.75))
    cam = VCam(540 + 2 * math.sin(T), lerp(1160, 1120, e), lerp(1.0, 1.12, e))

    def bg():
        alpine_bg(c, cam, T, hz=1040, var='gold', run=False, seed=5.0)
    soft_blur(c, bg, 6)
    h = 600
    u = h / 90.0
    with vlayer(c, cam, 1.0):
        P = p_stand(540, 1560, h, 1, expr='overjoyed', facing=0.1, tilt=3 * math.sin(T * 2))
        up = ease_out(ramp(lt, 0.1, 0.5))
        P['hl'] = (lerp(-13, -22, up), lerp(-30, -70, up))
        P['hr'] = (lerp(13, 22, up), lerp(-30, -70, up))
        P['el'], P['er'] = (-1.0, 0.3), (1.0, 0.3)
        draw_fig(c, MONTI, P, T, arms=False, mouth=0)
        medal_on(c, P, [GOLD, GOLD], 1.5 * math.sin(T * 3))
        fig_arms(c, MONTI, P)
    for k in range(22):
        x = (hash01(k, 61) * 1080 + T * 20) % 1080
        y = 250 + 1000 * hash01(k, 62)
        a = 0.5 + 0.5 * math.sin(T * 5 + k * 1.7)
        c.drawCircle(x, y, 3 + 4 * a, fillp('#fff6d0', 0.7 * a))
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook in the upper band, left/centre, inset from the right-edge UI, below the top 8%"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'THEIR BOLT', 'SNAPPED…'
    sz = 104
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 680 or sz <= 50:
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
        x, y = 470 - w / 2, 480
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
T_LOOP = 40.75
SHOTS = [
    (0.0, 3.98, sh_hook), (3.98, 12.12, sh_finish), (12.12, 16.05, sh_offer), (16.05, 18.35, sh_unbolt),
    (18.35, 21.6, sh_handover), (21.6, 22.66, sh_runup), (22.66, 23.2, sh_fit), (23.2, 23.95, sh_race),
    (23.95, 26.42, sh_podium), (26.42, 28.5, sh_turn), (28.5, 34.95, sh_shrug), (34.95, 38.15, sh_hall),
    (38.15, 39.45, sh_1968), (39.45, T_LOOP, sh_golds), (T_LOOP, 999, sh_loop),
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


# ------------------------------------------------------------------ audio (code-made SFX; no crowd, no PA, no timing beeps)
def sfx(n):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(1964)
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

    def tink(g=0.2, f0=2650.0):
        """sharp metal snap: inharmonic ring + click"""
        t = t_(0.6)
        x = sum(np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * dcy) * w for r, dcy, w in
                ((1.0, 9, 1.0), (2.41, 14, 0.6), (3.87, 22, 0.4), (0.53, 7, 0.3)))
        x += bp(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-t * 120) * 2.0
        x[:24] *= np.linspace(0, 1, 24)
        return norm(x) * g

    def clink(g=0.05, f0=3300.0):
        t = t_(0.18)
        x = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 40) + 0.5 * np.sin(2 * np.pi * f0 * 1.7 * t) * np.exp(-t * 60)
        return norm(x) * g

    def crunch(g=0.05):
        t = t_(0.14)
        x = bp(rng.standard_normal(len(t)), 900, 6000) * (np.abs(rng.standard_normal(len(t))) > 1.2) * np.exp(-t * 26)
        x += lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 40) * 0.6
        return norm(x) * g

    def heartbeat(g=0.16):
        t = t_(0.5)
        b1 = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22)
        b2 = np.sin(2 * np.pi * 48 * t) * np.exp(-np.clip(t - 0.18, 0, None) * 26) * (t > 0.18)
        return norm(b1 + 0.7 * b2) * g

    def scrape(d=0.22, g=0.04):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 2500, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 70 * t))
        x += np.sin(2 * np.pi * np.cumsum(1800 + 400 * t / d) / SR) * 0.3
        return fade(norm(x) * g, 0.02, 0.06)

    def ratchet(d=0.3, g=0.035):
        out = np.zeros(int(d * SR))
        for k in range(int(d / 0.028)):
            tk = t_(0.02)
            K.place(out, bp(rng.standard_normal(len(tk)), 3000, 8000) * np.exp(-tk * 300) * g, k * 0.028)
        return out

    def whoosh(d=0.3, g=0.03, lo=500, hi=4500):
        t = t_(d)
        return norm(bp(rng.standard_normal(len(t)), lo, hi)) * np.sin(np.pi * t / d) ** 2 * g

    def claps(d, rate=9.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        for _ in range(int(d * rate)):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    # --- mountain wind: continuous, same level at both loop ends; lower indoors
    wind = norm(bp(np.random.default_rng(7).standard_normal(n), 180, 1400))
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * tt / 5.3) * np.sin(2 * np.pi * tt / 2.9 + 1)
    wl = env_at([(0, 0.035), (3.9, 0.035), (4.1, 0.025), (21.5, 0.025), (21.6, 0.04), (24.0, 0.04), (24.1, 0.022),
                 (34.8, 0.022), (35.0, 0.0), (38.1, 0.0), (38.3, 0.02), (40.6, 0.02), (40.9, 0.035), (TOTAL, 0.035)])
    fx += wind * gust * uniform_filter1d(wl, int(0.1 * SR))
    # --- the snap (frame 0 = 3 frames after the crack starts): tink + clatter of the half landing in the snow
    K.place(fx, tink(0.22), 0.0)
    K.place(fx, tink(0.06, 1900.0), 0.06)
    K.place(fx, crunch(0.06), 0.36)
    K.place(fx, clink(0.03), 0.38)
    K.place(fx, crunch(0.03), 0.47)
    # creak at the end of the loop (just before the snap)
    t = t_(0.3)
    creak = np.sin(2 * np.pi * np.cumsum(420 + 260 * t / 0.3 + 30 * np.sin(2 * np.pi * 37 * t)) / SR) * (t / 0.3) ** 2
    K.place(fx, fade(creak * 0.03, 0.05, 0.0), TOTAL - 0.4)
    # toolbox lid: wooden clack (empty)
    t = t_(0.1)
    K.place(fx, (np.sin(2 * np.pi * 240 * t) * np.exp(-t * 60) + bp(rng.standard_normal(len(t)), 800, 3000) * np.exp(-t * 90))
            * 0.05, 1.12)
    # --- heartbeat under the hook and the loop landing
    for t0 in (0.15, 0.95, 1.75):
        K.place(fx, heartbeat(0.13), t0)
    for t0 in (TOTAL - 1.75, TOTAL - 0.95):
        K.place(fx, heartbeat(0.12), t0)
    # --- footsteps crunching in snow: Monti turning (L2) and walking over (L3), stepping in (L4-5)
    for k, t0 in enumerate([10.2, 10.45, 12.15, 12.42, 12.68, 12.95, 13.22, 19.7, 19.95]):
        K.place(fx, crunch(0.045), t0)
    K.place(fx, crunch(0.03), 16.1)
    # --- spanner on metal: ratchet/scrape while the bolt turns, metal clink as it comes free; into Mike's palm
    for k in range(5):
        K.place(fx, ratchet(0.22, 0.03), 16.25 + k * 0.27)
        K.place(fx, scrape(0.12, 0.018), 16.3 + k * 0.27)
    K.place(fx, clink(0.04), 17.58)
    K.place(fx, scrape(0.25, 0.02), 17.6)
    K.place(fx, clink(0.025, 2600.0), 19.3)
    # --- running uphill: fast crunches + breath
    for k in range(int(1.0 / 0.115)):
        K.place(fx, crunch(0.06), 21.62 + k * 0.115)
    for k in range(4):
        t = t_(0.2)
        K.place(fx, fade(norm(bp(rng.standard_normal(len(t)), 500, 2500)) * 0.02, 0.05, 0.12), 21.7 + k * 0.24)
    # --- fit: quick spanner turns at the top
    K.place(fx, ratchet(0.3, 0.035), 22.72)
    K.place(fx, clink(0.03), 23.05)
    # --- runner hiss/rumble + whoosh through the curve
    t = t_(0.95)
    hiss = norm(bp(rng.standard_normal(len(t)), 2500, 9000)) * 0.6 + norm(lp(rng.standard_normal(len(t)), 160)) * 0.6
    K.place(fx, fade(norm(hiss) * 0.07, 0.08, 0.3), 23.15)
    K.place(fx, whoosh(0.6, 0.06, 300, 3000), 23.3)
    # 1968 glide over the line: softer hiss
    t = t_(1.0)
    K.place(fx, fade(norm(bp(rng.standard_normal(len(t)), 2500, 9000)) * 0.03, 0.1, 0.7), 38.12)
    # --- hall: light room tone + a little polite applause (indoor ceremony only)
    room = norm(bp(np.random.default_rng(8).standard_normal(n), 150, 900)) * 0.006
    rl = np.where((tt >= 34.95) & (tt < 38.15), 1.0, 0.0)
    fx += room * uniform_filter1d(rl, int(0.1 * SR))
    K.place(fx, fade(claps(1.9, 9, 0.04), 0.3, 0.7), 36.2)
    # --- cut whooshes (not into/out of the loop seam)
    for tc in CUTS:
        if tc in (T_LOOP, 3.98, 23.2):
            continue
        K.place(fx, whoosh(0.3, 0.02), tc - 0.15)
    K.place(fx, whoosh(0.45, 0.035), 3.98)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-4 suspense (track bars 16-20: lines 1-3) + suspense bar again (track 19-20) -> 5-8 lift (track 20-23:
    # lines 4-6) -> 8-12 folk (track 28-32: lines 7-9, swell on 9) -> 12-13 the bar just before track bar 16 (line 10), so the
    # loop back to bar 0 continues the track seamlessly into the suspense.
    segs = [(16 * B, 20 * B), (19 * B, 20 * B), (20 * B, 23 * B), (28 * B, 32 * B), (15 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.2, fade_out=0.01)
    tt = np.arange(n) / K.SR
    # suspense sits quieter in the track: lift it (same lift at both loop ends); swell on line 9
    g_db = np.interp(tt, [0, 15.5, 17.0, 34.8, 35.5, 40.2, 41.0, TOTAL], [4.5, 4.5, 0, 0, 2.5, 2.5, 4.5, 4.5])
    mus = mus * (10 ** (g_db / 20))[:, None]
    st = K.mix(voice, sfx(n), mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-3.0)
    print('music splices (video s, track s):', spl)
    print(st)


def figcheck(t0=0.0, t1=None):
    """every frame: no hand on another figure's head (circle incl. helmet flaps) and no two heads overlapping"""
    global FIGLOG
    surf = skia.Surface(VW, VH)
    c = surf.getCanvas()
    bad = []
    for fi in range(int(t0 * K.FPS), int((TOTAL if t1 is None else t1) * K.FPS)):
        T = fi / K.FPS
        FIGLOG = dict(heads=[], hands=[])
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
    return bad


QC_TIMES = [0.0, 0.5, 1.4, 2.0, 3.0, 5.6, 8.0, 10.6, 11.6, 14.0, 17.0, 18.0, 19.1, 20.7, 22.1, 22.9, 23.6, 24.4, 25.9,
            27.4, 29.0, 31.0, 33.6, 36.0, 37.6, 38.8, 40.0, 40.9, 42.0, TOTAL - 1 / 30]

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
        bad = figcheck(*[float(a) for a in sys.argv[2:4]])
        print('hand/head overlaps:', len(bad))
        for b in bad[:60]:
            print(b)
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=int(os.environ.get('OSA_WORKERS', '2')), tmpdir=WORK)
        print('rendered', OUT_MP4)
