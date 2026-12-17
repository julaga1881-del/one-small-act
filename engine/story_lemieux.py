"""Short: "The Turnaround" (2026-12-lemieux-rescue). Finn class, 1988 Seoul Olympics (sailing off Pusan): Canada's Larry
Lemieux, racing for a medal in huge waves, turns back for Singapore's 470 crew after their capsize, pulls Joseph Chan aboard,
stays by Chan's teammate (clinging to the upturned hull) until a plain motor boat comes, sails on (11th overall, no medal) and
later gets a sportsmanship medal from the Olympic president.
python3 story_lemieux.py audio | caps | still t1 t2 ... | qc | figcheck [t0 t1] | overlap | video
On-screen text is limited to: hook, "Based on a true story" and captions. No lettering anywhere: plain white sails (no
numbers, no insignia), plain hulls, no flags, no rings, no scoreboard, plain medal disc, plain grey motor boat (no markings).
Non-graphic: nobody under water; Chan is head-and-shoulders above the waves in a life jacket; Siew holds the upturned hull.
Loop: the hook (S1) and the loop tail are both drawn from `hook_scene(tc)` (tc = T at the start, T - TOTAL at the end), so the
last frame flows straight into frame 0.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person
import shortkit as K
from shortkit import VCam, vlayer, VW, VH
from sets import glow

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-lemieux-rescue')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-lemieux-rescue-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/c2790f90-283d-561b-be9a-d5683f01ba17/scratchpad/lemieux/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 42.396 s (192 kHz mono). Speech runs re-measured in the wav (-36 dB, 10 ms hops):
# L1 0.23-1.01 / 1.12-1.96 / 2.12-3.68 | L2 3.98-5.02 (Seoul Olympics) / 5.18-6.15 (1988) / 6.64-9.07 (was 8.02) / 9.79-10.73
# | L3 11.05-11.58 / 11.85-12.43 | L4 12.77-15.03 (Joseph 13.85) / 15.29-16.90 / 17.06-18.66 / 18.97-19.91 | L5 20.31-22.16
# (he 21.2) / 22.83-23.91 / 24.45-25.10 / 25.61-26.26 | L6 26.56-28.06 (of 27.27) / 28.45-29.49 / 29.94-30.39 | L7 30.79-32.42
# (winning 31.82) / 32.75-34.33 | L8 34.71-37.26 (gave 36.0) / 37.51-38.36 | L9 38.85-39.75 / 40.10-40.72 / 41.12-42.36.
# Video = 13 bars at 72 BPM = 43.333 s: the music plan ends on the bar that leads back into bar 0 for the loop.
B = 10 / 3
TOTAL_TARGET = 42.6          # VO ends 42.40; short tail, music fades over the last ~0.3 s
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 42.39575)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """explicit caption chunks (3-5 words) aligned to the measured phrase onsets in voiceover_full.wav"""
    N, L, C = 'NARRATOR', 'LEMIEUX', 'CHAN'
    rows = [
        ('Huge waves.', 0.12, 1.08, N), ('A boat flipped.', 1.08, 2.06, N), ('One sailor,', 2.06, 2.95, N),
        ('swept away.', 2.95, 3.92, N),
        ('Seoul Olympics,', 3.92, 5.12, N), ('1988.', 5.12, 6.55, N), ("Canada's Larry Lemieux", 6.55, 8.02, N),
        ('was racing for a medal...', 8.02, 9.7, N), ('and turned around.', 9.7, 10.98, N),
        ('Hold on!', 10.98, 11.8, L), ("I've got you!", 11.8, 12.68, L),
        ("He pulled Singapore's", 12.7, 13.85, N), ('Joseph Chan aboard,', 13.85, 15.2, N),
        ("then stayed by Chan's teammate,", 15.2, 17.0, N), ('clinging to their upturned boat,', 17.0, 18.9, N),
        ('until help came.', 18.9, 20.2, N),
        ('Only then did', 20.2, 21.2, N), ('he sail on.', 21.2, 22.5, N), ('Eleventh overall.', 22.5, 24.3, N),
        ('No medal.', 24.3, 25.45, N), ('His reason?', 25.45, 26.45, N),
        ('The first rule', 26.45, 27.27, L), ('of sailing is,', 27.27, 28.35, L), ('you see someone in trouble,', 28.35, 29.85, L),
        ('you help him.', 29.85, 30.7, L),
        ('To give up his', 30.7, 31.82, C), ('winning position,', 31.82, 32.66, C), ('turn around and help us...', 32.66, 34.6, C),
        ('The Olympic president', 34.6, 36.0, N), ('gave him a special medal,', 36.0, 37.42, N), ('for sportsmanship.', 37.42, 38.75, N),
        ('All because,', 38.75, 40.02, N), ('out there,', 40.02, 41.0, N), ('in the middle', 41.0, 41.75, N),
        ('of a race...', 41.75, TOTAL + 0.01, N),
    ]
    V.caps = [dict(text=t, start=a, end=min(b, TOTAL + 0.01), speaker=sp) for t, a, b, sp in rows]


def check_caption_coverage():
    """every frame inside a measured VO speech run must have a caption on screen; returns uncovered times"""
    act = V.db > -40
    bad = []
    for fi in range(len(act)):
        if act[fi]:
            T = fi / K.FPS
            if not any(cp['start'] <= T < cp['end'] for cp in V.caps):
                bad.append(round(T, 2))
    return bad


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'LEMIEUX': '#ffd9c0', 'CHAN': '#cfe8ff'}

# ------------------------------------------------------------------ cast (no lettering, no badges, no flags)
LEMIEUX = dict(name='lemieux', skin='#f0c4a0', hair='short', hair_col='#6a4a30', top='jumper', top_col='#2c3846',
               pants='#2c3846', shoes='#22262c', seed=51, hs=1.0, pfd='#d8462e')
LEMIEUX_DRY = dict(LEMIEUX, top='jumper', top_col='#3f5f80', pants='#3a3f48', pfd=None)
LEMIEUX_SUIT = dict(LEMIEUX, top='suit', top_col='#2e3e56', inner_col='#f2f2f2', tie='#6a3a2a', pants='#2e3e56',
                    shoes='#1a1a1a', pfd=None, full_sleeve=True)
CHAN = dict(name='chan', skin='#e3b48a', hair='short', hair_col='#1e1814', top='jumper', top_col='#4a5d78', pants='#3a3f48',
            shoes='#22262c', seed=52, hs=1.0, pfd='#f2b630')
CHAN_DRY = dict(CHAN, top='jumper', top_col='#7f9a80', pfd=None, hair_grey=True)
SIEW = dict(name='siew', skin='#dca97e', hair='buzz', hair_col='#1a1410', top='jumper', top_col='#56664c', pants='#3a3f48',
            shoes='#22262c', seed=53, hs=1.0, pfd='#ef8a2c')
CREW = dict(name='crew', skin='#e6b892', hair='short', hair_col='#4a3a2a', top='jumper', top_col='#6b6f5a', pants='#3a3a3a',
            shoes='#222222', seed=54, hs=1.0, pfd='#e9772a')
CREW2 = dict(CREW, name='crew2', skin='#d9a27a', hair='buzz', hair_col='#2a2018', top_col='#5a6470', seed=55)
OFFICIAL = dict(name='official', skin='#e8bc98', hair='short', hair_col='#8a8580', top='suit', top_col='#3a3f4a',
                inner_col='#f2f2f2', tie='#5a2a3a', pants='#3a3f4a', shoes='#1a1a1a', seed=56, full_sleeve=True)

SPK = {'lemieux': 'LEMIEUX', 'chan': 'CHAN'}
rig.EXPR['alarm'] = (16, 1.6, 'wide', 'flat')
rig.EXPR['focus'] = (-8, 0.0, 'dot', 'flat')
rig.EXPR['focus_side'] = (-8, 0.0, 'side', 'flat')
rig.EXPR['alarm_side'] = (16, 1.4, 'side', 'flat')
rig.EXPR['concerned_side'] = (12, 0.6, 'side', 'flat')
rig.EXPR['urgent_side'] = (14, 1.2, 'side', 'flat')
rig.EXPR['determined_side'] = (-14, -0.4, 'side', 'flat')
rig.EXPR['urgent'] = (14, 1.2, 'dot', 'flat')
rig.EXPR['strain'] = (-16, -0.6, 'squint', 'flat')
rig.EXPR['concerned'] = (12, 0.6, 'dot', 'flat')
rig.EXPR['relief'] = (12, 0.6, 'soft', 'smile0')
rig.EXPR['hopeful'] = (12, 1.0, 'soft', 'smile0')
rig.EXPR['wistful'] = (12, 0.2, 'dot', 'flat')
rig.EXPR['calm'] = (2, 0.4, 'dot', 'smile')
rig.EXPR['warm'] = (8, 0.5, 'soft', 'smile')
rig.EXPR['humble'] = (6, 0.4, 'soft', 'smile')
rig.EXPR['humble_side'] = (6, 0.4, 'side', 'smile')
rig.EXPR['smile_side'] = (0, 0.3, 'side', 'smile')

L3 = (10.9, 12.7)
L7 = (30.6, 34.6)


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    if L3[0] <= T <= L3[1] or L7[0] <= T <= L7[1]:
        return {4: 3}.get(m, m)       # shout over the wind / emotional line: ovals only
    return m


# ------------------------------------------------------------------ posed figure (side view, any rotation) - from story_montibolt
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
DRAW = 'all'       # 'all' | 'mboat' (motor boat only) | 'figs' (story figures only) - for the overlap-mask check


def _scr(c, x, y, r):
    m = c.getTotalMatrix()
    p = m.mapXY(x, y)
    sc = math.hypot(m.getScaleX(), m.getSkewY())
    return (p.x(), p.y(), r * sc)


def hand_dot(c, spec, x, y, u):
    c.drawCircle(x, y, 3.0 * u, fillp(spec['skin']))
    c.drawCircle(x, y, 3.0 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))


def joined_arm(c, spec, sx, sy, tx, ty, u, pref, L=13.2, hand=True):
    """one joined stroke shoulder -> elbow -> mitten; sweaters/wetsuits get a full sleeve to the wrist"""
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, L * u, L * u, pref)
    sw = clamp(u * 1.05, 2.2, 5.0)
    if spec.get('top') in ('jumper', 'suit'):
        wx, wy = lerp(ex, hx, 0.8), lerp(ey, hy, 0.8)
        pth = poly([(sx, sy), (ex, ey), (wx, wy)], False)
        c.drawPath(pth, strokep(INK, 5.0 * u + sw * 1.4))
        c.drawPath(pth, strokep(spec['top_col'], 5.0 * u))
        c.drawPath(poly([(wx, wy), (hx, hy)], False), strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
        c.drawCircle(wx, wy, 2.5 * u, fillp(shade(spec['top_col'], -0.15)))
        c.drawCircle(wx, wy, 2.5 * u, strokep(INK, sw * 0.6))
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
    c.drawOval(skia.Rect.MakeLTRB(x0 + 3 * u, P['gy'] - 2.6 * u, x1 + 3 * u, P['gy'] + 2.6 * u), fillp('#3a2a1a', 0.25))


def life_jacket(c, spec, P):
    """plain foam vest over the torso (no logos, no text)"""
    col = spec.get('pfd')
    if not col:
        return
    u = P['h'] / 90.0
    c.save()
    c.translate(P['x'], P['y'])
    c.rotate(P.get('rot', 0.0))
    c.translate(0, 24 * u)
    body = smooth_path([(0, -58.5 * u), (11 * u, -55 * u), (14.5 * u, -42 * u), (13 * u, -27 * u),
                        (0, -22 * u), (-13 * u, -27 * u), (-14.5 * u, -42 * u), (-11 * u, -55 * u)], True, 0.5)
    c.save()
    c.clipPath(body, doAntiAlias=True)
    vest = poly([(-16 * u, -58 * u), (-4 * u, -59 * u), (-1.5 * u, -47 * u), (1.5 * u, -47 * u), (4 * u, -59 * u),
                 (16 * u, -58 * u), (16 * u, -27.5 * u), (-16 * u, -27.5 * u)])
    c.drawPath(vest, fillp(None, 1, shader=lin(-15 * u, -58 * u, 15 * u, -24 * u, [shade(col, 0.15), col, shade(col, -0.2)])))
    c.drawPath(vest, strokep(INK, clamp(u * 0.9, 1.6, 4.0)))
    for k in (-8, 8):
        c.drawLine(k * u, -52 * u, k * 1.1 * u, -29 * u, strokep(shade(col, -0.3), u * 0.7))
    c.drawLine(-16 * u, -36 * u, 16 * u, -36 * u, strokep('#2a2a2a', u * 1.6))
    draw(c, rrect(-2.2 * u, -37.6 * u, 4.4 * u, 3.2 * u, 0.8 * u), '#3a3a3a', INK, u * 0.4)
    c.restore()
    c.drawPath(body, strokep(INK, clamp(u * 1.05, 2.2, 5.0)))
    c.restore()


def draw_fig(c, spec, P, T, arms=True, body=True, mouth=None, after_body=None):
    if DRAW not in ('all', 'figs') or (DRAW == 'figs' and spec['name'] in ('crew', 'crew2')):
        return None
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
                  mouth=mouth_of(spec, T) if mouth is None else mouth, sweat=P.get('sweat', False),
                  noblink=P.get('noblink', False))
        c.save()
        c.translate(P['x'], P['y'])
        c.rotate(rot)
        draw_person(c, spec, 0, 24 * u, P['h'], st, T)
        c.restore()
        life_jacket(c, spec, P)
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


def draw_fig_mirror(c, spec, P, T, **kw):
    """draw a posed figure mirrored about its own x, so the rig's 'side' eyes look LEFT (P is given un-mirrored, facing
    left; world targets are mapped through the mirror)"""
    x0 = P['x']
    Q = dict(P)
    mx_ = lambda q: (2 * x0 - q[0], q[1])
    for k in ('hlw', 'hrw', 'f1', 'f2'):
        if Q.get(k) is not None:
            Q[k] = mx_(Q[k])
    # the mirror swaps which shoulder is nearer each target: swap the hands so arms never cross
    Q['hlw'], Q['hrw'] = Q.get('hrw'), Q.get('hlw')
    if 'el' in Q or 'er' in Q:
        Q['el'], Q['er'] = P.get('er', (0.6, 0.7)), P.get('el', (-0.6, 0.7))
    Q['facing'] = -P.get('facing', 0.0)
    Q['rot'] = -P.get('rot', 0.0)
    for k in ('k1', 'k2'):
        if k in Q:
            Q[k] = (-Q[k][0], Q[k][1])
    c.save()
    c.translate(x0, 0)
    c.scale(-1, 1)
    c.translate(-x0, 0)
    r = draw_fig(c, spec, Q, T, **kw)
    c.restore()
    return r


def crew_fig(c, spec, P, T, **kw):
    """motor-boat crew: drawn in the 'mboat' layer of the overlap check (they are part of the arriving boat)"""
    global DRAW
    if DRAW != 'all':
        return None
    keep = DRAW
    DRAW = 'all'
    r = draw_fig(c, spec, P, T, **kw)
    DRAW = keep
    return r


def p_stand(x, g, h, d=1, rot=0.0, **kw):
    u = h / 90.0
    P = dict(h=h, x=x, y=g - 24.2 * u, rot=rot * d, hipw=3.0, f1=(x - 3.5 * u, g), f2=(x + 3.5 * u, g), k1=(d, 0.0),
             k2=(d, 0.0), facing=0.5 * d, gy=g, hl=(-15, -31), hr=(15, -31), el=(-0.6, 0.7), er=(0.6, 0.7))
    P.update(kw)
    return P


def sit_pose(x, hip_y, h, d=1, lean=0.0, **kw):
    """seated (legs folded forward/down - hidden by a hull side or drawn over a seat edge)"""
    u = h / 90.0
    P = dict(h=h, x=x, y=hip_y, rot=lean * d, hipw=2.0, f1=(x + d * 14 * u, hip_y + 14 * u), f2=(x + d * 15 * u, hip_y + 15 * u),
             k1=(d, -1.0), k2=(d, -1.0), facing=0.5 * d, gy=None, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def swim_pose(x, chest_y, h, T, d=1, rot=0.0, seed=0, **kw):
    """in the water: chest at the surface (life jacket), legs treading below (hidden by the water front)"""
    u = h / 90.0
    hip_y = chest_y + 16 * u
    k = math.sin(T * 3.1 + seed)
    P = dict(h=h, x=x, y=hip_y, rot=rot, hipw=2.5, f1=(x - 6 * u + 4 * u * k, hip_y + 22 * u),
             f2=(x + 6 * u - 4 * u * k, hip_y + 22 * u), k1=(d, 0.0), k2=(d, 0.0), facing=0.5 * d, gy=None,
             hl=(-15, -40), hr=(15, -40))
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


def dissolve(c, a, fn):
    if a <= 0:
        return
    if a >= 1:
        fn()
        return
    c.saveLayerAlpha(None, int(255 * a))
    fn()
    c.restore()


def ALL():
    return DRAW == 'all'


# ------------------------------------------------------------------ storm sea
STORM = dict(sky=['#323c46', '#4d5a64', '#7e8b90'], far='#6a7f86', near='#1f3a45', cap='#eef4f2', cloud='#3a4550')
CALM = dict(sky=['#4f6272', '#7a8c96', '#b4bec0'], far='#8a9ca0', near='#34525c', cap='#f2f6f4', cloud='#6a7880')


def surf(x, T, base, A=14.0, k=1.0):
    return (base + A * math.sin(x * 0.009 * k - T * 1.9) + 0.45 * A * math.sin(x * 0.021 * k + T * 1.3 + 1.0)
            + 0.25 * A * math.sin(x * 0.043 * k - T * 2.7 + 2.0))


def surf_slope(x, T, base, A=14.0, k=1.0):
    return math.degrees(math.atan((surf(x + 6, T, base, A, k) - surf(x - 6, T, base, A, k)) / 12))


def sky_storm(c, cam, T, hz, pal=STORM, depth=0.25):
    if not ALL():
        return
    with vlayer(c, cam, depth):
        c.drawRect(skia.Rect.MakeLTRB(-3000, hz - 4000, 4000, hz + 4000),
                   fillp(None, 1, shader=lin(0, hz - 1300, 0, hz, pal['sky'], [0, 0.6, 1])))
        for k in range(9):
            x = (hash01(k, 1) * 2600 + T * (14 + 10 * hash01(k, 2))) % 2600 - 900
            y = hz - 900 + 650 * hash01(k, 3)
            w = 420 + 380 * hash01(k, 4)
            for j in range(5):
                c.drawOval(skia.Rect.MakeXYWH(x + j * w * 0.18, y - 40 * hash01(k * 5 + j, 5), w * 0.42, 120 + 60 * hash01(k + j, 6)),
                           fillp(pal['cloud'], 0.55))
        c.drawRect(skia.Rect.MakeLTRB(-3000, hz - 120, 4000, hz + 4), fillp(None, 1, shader=lin(0, hz - 120, 0, hz, [
            hexc(pal['sky'][2], 0), hexc('#c9d2d2', 0.45)])))


def water_shader(hz, pal):
    return lin(0, hz, 0, hz + 1300, [pal['far'], pal['near']])


def ridge_rows(c, T, y0, y1, n, A0, A1, pal, hz, scroll=0.0, x0=-1500, x1=2600, foam=1.0, seed=0):
    """rows of swell ridges, back to front: each a filled wave band (lighter crest, darker trough) with foam on the peaks;
    a slow modulation along each row groups the swells into sets so some crests stand up much higher than others"""
    for r in range(n):
        f = r / max(1, n - 1)
        y = y0 + (y1 - y0) * f ** 1.5
        A = lerp(A0, A1, f ** 1.2)
        wlen = lerp(0.7, 2.8, f) * (0.85 + 0.3 * hash01(r, 7 + int(seed)))
        col = mix(pal['far'], pal['near'], clamp((y - hz) / 1300))
        ph = r * 1.7 + seed
        sp = -T * (1.0 + 0.6 * f) - scroll * T * 0.002 * (0.4 + f)
        step = 22
        pts = []
        for x in range(int(x0), int(x1) + step, step):
            q = x * 0.010 / wlen
            mod = 0.45 + 0.55 * max(0.0, math.sin(x * 0.0019 / wlen + ph * 0.6 - T * 0.25)) ** 1.5
            v = (0.7 * math.sin(q + sp + ph) + 0.3 * math.sin(q * 2.1 - sp * 0.6 + ph * 2)) * mod
            v = v + 0.25 * max(0.0, v) ** 2          # sharper crests, flatter troughs
            pts.append((x, y - A * v))
        body = poly([(x0, y + 3000)] + pts + [(x1, y + 3000)])
        c.drawPath(body, fillp(None, 1, shader=lin(0, y - A * 1.2, 0, y + A * 1.5 + 60,
                                                    [shade(col, 0.2), col, shade(col, -0.14)])))
        c.drawPath(poly(pts, False), strokep(shade(col, 0.35), 1.5 + 3 * f, 0.5))
        if foam > 0:
            for i in range(1, len(pts) - 1):
                if pts[i][1] < pts[i - 1][1] and pts[i][1] <= pts[i + 1][1] and pts[i][1] < y - A * 0.38:
                    x, yy = pts[i]
                    big = clamp((y - yy) / (A + 1e-6))
                    for j in range(5):
                        c.drawCircle(x + (j - 2) * (4 + 14 * f) * (0.6 + big) + 3 * math.sin(T * 3 + i), yy + 2 - 4 * (j % 2) * big,
                                     (2 + 10 * f) * (0.5 + 0.6 * big) * (0.7 + 0.3 * hash01(i + j, r)), fillp(pal['cap'], 0.85 * foam))
                    c.drawPath(smooth_path([(x - 40 * f - 12, yy + 8 + 6 * f), (x, yy + 2), (x + 40 * f + 12, yy + 10 + 6 * f)], False),
                               strokep(pal['cap'], 2 + 3 * f, 0.55 * foam))


def sea_storm(c, cam, T, hz, pal=STORM, rough=1.0, scroll=0.0, y_near=1500, A_near=70):
    """open water from the horizon down: rows of swell ridges with wind-blown whitecaps"""
    if not ALL():
        return
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-3000, hz, 4000, hz + 4000), fillp(None, 1, shader=water_shader(hz, pal)))
        c.drawLine(-3000, hz, 4000, hz, strokep('#c8d2d2', 3, 0.5))
        ridge_rows(c, T, hz + 4, y_near, 12, 2.0, A_near * rough, pal, hz, scroll, foam=rough)


def water_front(c, T, base, x0, x1, hz, pal=STORM, A=14.0, k=1.0, off=6.0, depth=900, foam=1.0, rows=True):
    """opaque water band whose top follows surf(): hides everything below the waterline (hull bottoms, swimmers' bodies);
    nearer swell ridges continue below it"""
    n = int((x1 - x0) / 20) + 2
    pts = [(x0 + i * 20, surf(x0 + i * 20, T, base, A, k) + off) for i in range(n)]
    pth = poly([(x0, base + depth)] + pts + [(x1, base + depth)])
    col = mix(pal['far'], pal['near'], clamp((base - hz) / 1300))
    c.drawPath(pth, fillp(None, 1, shader=lin(0, base - A, 0, base + 160, [shade(col, 0.14), col, shade(col, -0.1)])))
    if foam > 0:
        c.drawPath(smooth_path(pts, False), strokep('#e8f0ee', 5, 0.6 * foam))
        for i in range(0, len(pts), 3):
            x, y = pts[i]
            c.drawCircle(x + 4 * math.sin(T * 3 + i), y + 2, 3 + 5 * hash01(i, 5), fillp('#eef4f2', 0.55 * foam))
    if rows and depth > 200:
        ridge_rows(c, T, base + 80, base + depth - 100, 5, A * 1.6, A * 3.4, pal, hz, x0=x0, x1=x1, foam=foam, seed=3.3)


def foam_ring(c, x, y, w, T, a=0.8):
    for k in range(7):
        ang = k / 7 * 2 * math.pi + T * 0.8
        c.drawOval(skia.Rect.MakeXYWH(x + math.cos(ang) * w * 0.55 - 14, y + math.sin(ang) * 5 - 5, 28, 10),
                   fillp('#f2f6f4', a * (0.5 + 0.5 * math.sin(T * 3 + k))))


def big_swell(c, T, base, H, peak_x, width, pal=STORM):
    """one big grey-green swell standing up behind the action, foam spilling off its crest"""
    xs = np.linspace(peak_x - width * 2.6, peak_x + width * 2.6, 60)
    def hgt(x):
        return H * math.exp(-((x - peak_x) / width) ** 2) * (1 + 0.06 * math.sin(T * 2 + x * 0.01))
    pts = [(x, base - hgt(x) + 6 * math.sin(x * 0.02 + T * 1.5)) for x in xs]
    body = poly([(xs[0], base + 400)] + pts + [(xs[-1], base + 400)])
    col = mix(pal['far'], pal['near'], 0.32)
    c.drawPath(body, fillp(None, 1, shader=lin(0, base - H, 0, base + 120, [shade(col, 0.3), col, shade(col, -0.1)])))
    c.save()
    c.clipPath(body, doAntiAlias=True)
    for k in range(18):
        fx = peak_x + (hash01(k, 21) - 0.5) * width * 2.4
        ty = base - hgt(fx) * (0.55 + 0.35 * hash01(k, 22))
        dr = 20 * math.sin(T * 1.2 + k)
        c.drawPath(smooth_path([(fx + dr, base + 60), (fx + 30 + dr, (base + ty) / 2), (fx - 10 + dr, ty)], False),
                   strokep('#ffffff', 3 + 3 * hash01(k, 23), 0.14))
    c.restore()
    for i, (x, y) in enumerate(pts):
        p_ = hgt(x) / H
        if p_ < 0.25:
            continue
        r = (8 + 20 * p_) * (1 + 0.2 * math.sin(T * 4 + i))
        c.drawCircle(x, y + 4, r, fillp('#f2f7f6', 0.85 * p_))
    for k in range(16):
        ph = (T * 1.2 + hash01(k, 24)) % 1.0
        sx = peak_x + (hash01(k, 25) - 0.5) * width * 1.6
        sy = base - hgt(sx) - 10 - 90 * ph
        c.drawCircle(sx - 70 * ph, sy, 3 + 6 * hash01(k, 26), fillp('#ffffff', 0.7 * (1 - ph)))


def fg_wave(c, T, base, H, x0=-600, x1=1700, peak_x=600, pal=STORM, ph=0.0):
    """big grey-green swell rising in the foreground with a foaming crest (drawn last, low in frame)"""
    def prof(x):
        return 0.35 + 0.65 * math.exp(-((x - peak_x) / 700) ** 2)
    xs = np.linspace(x0, x1, 70)
    pts = [(x, base - H * prof(x) + 14 * math.sin(x * 0.011 + T * 1.6 + ph)) for x in xs]
    body = poly([(x0, base + 900)] + pts + [(x1, base + 900)])
    c.drawPath(body, fillp(None, 1, shader=lin(0, base - H, 0, base + 500, [shade(pal['far'], 0.1), pal['near'], shade(pal['near'], -0.3)])))
    c.save()
    c.clipPath(body, doAntiAlias=True)
    for k in range(26):
        fx = x0 + (x1 - x0) * hash01(k, 31)
        fy = base + 300
        ty = base - H * prof(fx) * (0.4 + 0.5 * hash01(k, 32))
        dr = 30 * math.sin(T * 1.3 + k)
        c.drawPath(smooth_path([(fx, fy), (fx + 40 + dr, (fy + ty) / 2), (fx - 10 + dr, ty)], False),
                   strokep('#ffffff', 3 + 4 * hash01(k, 33), 0.13))
    c.restore()
    for k, (x, y) in enumerate(pts):
        p_ = prof(x)
        r = (12 + 22 * p_) * (1 + 0.18 * math.sin(T * 4 + k))
        c.drawCircle(x, y + 6, r, fillp('#f2f7f6', 0.8 * p_))
    for k in range(22):
        phs = (T * 1.4 + hash01(k, 42)) % 1.0
        sx = x0 + (x1 - x0) * hash01(k, 43)
        sy = base - H * prof(sx) - 20 - 150 * phs
        c.drawCircle(sx - 90 * phs, sy, (3 + 7 * hash01(k, 44)), fillp('#ffffff', 0.75 * (1 - phs) * prof(sx)))


def spray_rain(c, T, a=1.0, n=60, seed=0):
    """screen-space wind-blown spray streaks"""
    for i in range(n):
        sp = 900 + 700 * hash01(i, 11 + seed)
        x = (hash01(i, 13 + seed) * 1400 - T * sp) % 1400 - 160
        y = (hash01(i, 14 + seed) * 2100 + T * sp * 0.35) % 2100 - 90
        L = 30 + 50 * hash01(i, 15 + seed)
        c.drawLine(x, y, x + L, y - L * 0.35, strokep('#e8f0f2', 1.6 + 1.6 * hash01(i, 16 + seed), (0.18 + 0.2 * hash01(i, 17)) * a))


def splash(c, x, y, s, age, dur=0.8):
    if age < 0 or age > dur:
        return
    e = age / dur
    for k in range(18):
        ang = math.radians(200 + 140 * hash01(k, 71))
        v = (0.5 + 0.7 * hash01(k, 72)) * s
        px = x + math.cos(ang) * v * e * 1.4
        py = y + math.sin(ang) * v * e * 1.6 + 2.2 * s * e * e
        c.drawCircle(px, py, (4 + 8 * hash01(k, 73)) * (1 - 0.6 * e), fillp('#f4f8f8', 0.9 * (1 - e)))


# ------------------------------------------------------------------ boats (metres -> px via s; local x forward, y down, 0 = waterline)
FINN_FB = 0.42
FINN_HULL = '#f3f1ea'
FINN_STRIPE = '#7a8894'


def bpt(x, wl, s, d, pitch, lx, ly, fx=None):
    sx = (fx if fx is not None else d) * s
    return (x + rotv(lx * sx, ly * s, pitch)[0], wl + rotv(lx * sx, ly * s, pitch)[1])


def _btf(c, x, wl, s, d, pitch, fx=None):
    c.translate(x, wl)
    c.rotate(pitch)
    c.scale((fx if fx is not None else d) * s, s)


def finn_rig(c, x, wl, s, T, d=1, pitch=0.0, mode='drive', fx=None, ease=1.0, flap=0.0):
    """single mast, ONE plain white sail (no numbers/insignia). mode: drive | luff | down (furled on the boom)"""
    if not ALL():
        return
    c.save()
    _btf(c, x, wl, s, d, pitch, fx)
    k = 1.0 / s
    mx, top = 0.75, -FINN_FB - 6.3
    bh = -FINN_FB - 0.85
    if mode == 'down':
        c.drawPath(poly([(mx, -FINN_FB), (mx - 0.08, top)], False), strokep('#8a8f94', 4.5 * k / max(abs(fx or d), 0.3) ** 0, 1))
        c.drawLine(mx, bh, mx - 3.4, bh + 0.05, strokep('#7a7f84', 4 * k))
        c.drawPath(smooth_path([(mx - 0.1, bh - 0.08), (mx - 1.6, bh - 0.14), (mx - 3.2, bh - 0.06)], False),
                   strokep('#eeeae0', 14 * k))
        c.drawPath(smooth_path([(mx - 0.1, bh - 0.08), (mx - 1.6, bh - 0.14), (mx - 3.2, bh - 0.06)], False),
                   strokep(INK, 1.2 * k, 0.4))
        c.restore()
        return
    clx = mx - 3.7 * ease
    rip = flap * 0.18
    leech = [(mx - 0.1, top)]
    for i in range(1, 8):
        f = i / 8
        bx = lerp(mx - 0.1, clx, f) - (0.55 * ease) * math.sin(math.pi * f) + rip * math.sin(T * 26 + i * 1.9) * math.sin(math.pi * f)
        leech.append((bx, lerp(top, bh, f ** 1.05)))
    leech.append((clx, bh))
    sail = poly([(mx, -FINN_FB - 0.75)] + [(mx - 0.06 * (1 - f), lerp(-FINN_FB - 0.75, top, f)) for f in (0.33, 0.66)] + leech[::1] +
                [(clx, bh), (mx, bh)], True)
    sail = smooth_path([(mx, bh)] + [(mx - 0.06 * f, lerp(bh, top, f)) for f in (0.3, 0.6, 0.9)] + leech + [(lerp(clx, mx, 0.5), bh + 0.03)], True, 0.25)
    c.drawPath(sail, fillp(None, 1, shader=lin(mx, top, clx, bh, ['#ffffff', '#ecebe4', '#d9d8d0'])))
    for f in (0.25, 0.45, 0.65, 0.82):
        y = lerp(top, bh, f)
        c.drawLine(mx - 0.05, y, lerp(mx - 0.1, clx, f) - 0.4 * ease * math.sin(math.pi * f) + 0.02, y + 0.05,
                   strokep('#c8c6bc', 1.2 * k, 0.6))
    c.drawPath(sail, strokep(INK, 2.6 * k))
    c.drawLine(mx, -FINN_FB, mx - 0.08, top - 0.15, strokep('#5c6066', 5.0 * k))
    c.drawLine(mx, bh, clx, bh + 0.02, strokep('#5c6066', 4.0 * k))
    c.restore()


def finn_hull(c, x, wl, s, T, d=1, pitch=0.0, fx=None, col=FINN_HULL, spray=0.0, tiller=True):
    if not ALL():
        return
    c.save()
    _btf(c, x, wl, s, d, pitch, fx)
    k = 1.0 / s
    hull = smooth_path([(-2.25, -0.40), (-1.0, -0.42), (0.6, -0.47), (2.25, -0.6), (2.05, -0.05), (1.5, 0.18),
                        (0.0, 0.26), (-1.6, 0.2), (-2.22, 0.08)], True, 0.28)
    c.drawPath(hull, fillp(None, 1, shader=lin(0, -0.6, 0, 0.3, [col, shade(col, -0.08), shade(col, -0.25)])))
    c.drawPath(smooth_path([(-2.2, -0.33), (0.6, -0.40), (2.18, -0.53)], False), strokep(FINN_STRIPE, 4.0 * k))
    c.drawPath(hull, strokep(INK, 3.0 * k))
    c.drawLine(-2.25, -0.38, -2.2, 0.06, strokep(INK, 2.0 * k, 0.6))
    if tiller:
        c.drawPath(poly([(-2.27, -0.3), (-2.42, -0.3), (-2.48, 0.5), (-2.3, 0.55)]), fillp('#d9d2c0'))
        c.drawPath(poly([(-2.27, -0.3), (-2.42, -0.3), (-2.48, 0.5), (-2.3, 0.55)]), strokep(INK, 2.0 * k))
    c.restore()
    if spray > 0:
        bx, by = bpt(x, wl, s, d, pitch, 2.1, -0.1, fx)
        for i in range(14):
            ph = (T * 2.2 + hash01(i, 81)) % 1.0
            dd = fx if fx is not None else d
            px = bx + dd * (-0.2 + 0.9 * ph) * s * 0.6 * (0.5 + hash01(i, 82))
            py = by - (1.2 * ph - 1.6 * ph * ph) * s * 0.7 * (0.5 + hash01(i, 83))
            c.drawCircle(px, py, (0.03 + 0.05 * hash01(i, 84)) * s, fillp('#f4f8f8', spray * 0.85 * (1 - ph)))


def finn(c, x, wl, s, T, d=1, pitch=0.0, mode='drive', fx=None, ease=1.0, flap=0.0, spray=0.0, figs=None):
    finn_rig(c, x, wl, s, T, d, pitch, mode, fx, ease, flap)
    if figs:
        figs()
    finn_hull(c, x, wl, s, T, d, pitch, fx, spray=spray)


def capsized_470(c, x, wl, s, T, rock=0.0):
    """two-person dinghy over on its side, bottom up: white hull, centreboard sticking up, mast + both plain sails lying
    flat on the water behind it (no numbers, no insignia)"""
    if not ALL():
        return
    c.save()
    c.translate(x, wl)
    c.rotate(rock)
    c.scale(s, s)
    k = 1.0 / s
    # sails lying on the water, going away behind the hull (partly awash)
    main = poly([(0.3, -0.05), (2.9, -0.62), (3.8, -0.36), (1.5, 0.02)])
    jib = poly([(-0.4, -0.04), (0.9, -0.36), (1.2, -0.1)])
    for p_ in (main, jib):
        c.drawPath(p_, fillp('#e9ece8', 0.88))
        c.drawPath(p_, strokep(INK, 2.0 * k, 0.7))
    for i in range(5):
        y = -0.08 - 0.1 * i
        c.drawLine(0.9 + 0.5 * i, y, 1.6 + 0.6 * i + 0.2 * math.sin(T * 2 + i), y + 0.02, strokep('#7a9aa0', 2.4 * k, 0.5))
    c.drawLine(0.2, -0.06, 3.1, -0.66, strokep('#5c6066', 4.0 * k))
    # upturned hull
    hull = smooth_path([(-2.35, 0.04), (-2.28, -0.32), (-1.3, -0.6), (0.3, -0.72), (1.8, -0.6), (2.36, -0.3), (2.42, 0.04)],
                       True, 0.35)
    c.drawPath(hull, fillp(None, 1, shader=lin(0, -0.75, 0, 0.05, ['#ffffff', '#e6e6e0', '#b8bcbc'])))
    c.drawPath(smooth_path([(-2.3, -0.1), (0.0, -0.13), (2.4, -0.1)], False), strokep('#5a6670', 5.0 * k))
    c.drawPath(smooth_path([(-1.7, -0.5), (0.3, -0.64), (1.6, -0.54)], False), strokep('#ffffff', 3.0 * k, 0.8))
    c.drawPath(hull, strokep(INK, 3.0 * k))
    # centreboard sticking up out of the hull
    cb = poly([(0.02, -0.68), (0.42, -0.7), (0.66, -1.72), (0.3, -1.76)])
    c.drawPath(cb, fillp(None, 1, shader=lin(0, -1.7, 0.6, -0.7, ['#f0ece0', '#cfc8b4'])))
    c.drawPath(cb, strokep(INK, 2.6 * k))
    # rudder blade at the stern, lying sideways
    rd = poly([(-2.3, -0.18), (-2.72, -0.42), (-2.78, -0.3), (-2.34, -0.06)])
    c.drawPath(rd, fillp('#d9d2c0'))
    c.drawPath(rd, strokep(INK, 2.0 * k))
    c.restore()


def cap_pt(x, wl, s, rock, lx, ly):
    vx, vy = rotv(lx * s, ly * s, rock)
    return x + vx, wl + vy


MB_GREY = '#8d969c'


def motor_boat(c, x, wl, s, T, d=1, pitch=0.0, crew=None, run=1.0):
    """plain grey open motor boat with a small console and an outboard (no markings, no flags, no numbers)"""
    if DRAW == 'figs':
        return
    c.save()
    _btf(c, x, wl, s, d, pitch)
    k = 1.0 / s
    # console + windscreen
    draw(c, rrect(-0.6, -1.25, 0.7, 0.75, 0.08), '#a7afb4', INK, 2.4 * k)
    c.drawPath(poly([(0.05, -1.25), (0.25, -1.55), (0.33, -1.55), (0.12, -1.25)]), fillp('#cfe2ea', 0.7))
    c.drawPath(poly([(0.05, -1.25), (0.25, -1.55), (0.33, -1.55), (0.12, -1.25)]), strokep(INK, 1.8 * k))
    # outboard engine at the stern
    draw(c, rrect(-2.75, -1.1, 0.42, 0.55, 0.12), '#4a4e52', INK, 2.4 * k)
    c.drawLine(-2.55, -0.6, -2.55, 0.35, strokep('#3a3e42', 6 * k))
    c.restore()
    if crew:
        crew()
    if DRAW == 'figs':
        return
    c.save()
    _btf(c, x, wl, s, d, pitch)
    hull = smooth_path([(-2.4, -0.72), (0.5, -0.74), (2.2, -0.92), (2.45, -0.8), (1.9, -0.05), (0.8, 0.22), (-2.4, 0.18)], True, 0.2)
    c.drawPath(hull, fillp(None, 1, shader=lin(0, -0.9, 0, 0.25, [shade(MB_GREY, 0.15), MB_GREY, shade(MB_GREY, -0.3)])))
    c.drawPath(smooth_path([(-2.38, -0.6), (0.6, -0.62), (2.3, -0.8)], False), strokep(shade(MB_GREY, -0.35), 6 * k))
    c.drawPath(hull, strokep(INK, 3 * k))
    # fender rings (plain)
    for fx_ in (-1.4, 0.0):
        c.drawCircle(fx_, -0.45, 0.13, strokep('#e9e4d6', 5 * k))
    c.restore()
    if run > 0:
        sx, sy = bpt(x, wl, s, d, pitch, -2.6, 0.1)
        for i in range(16):
            ph = (T * 2.5 + hash01(i, 91)) % 1.0
            c.drawCircle(sx - d * ph * s * 1.6 * (0.5 + hash01(i, 92)), sy - 0.2 * s * math.sin(math.pi * ph),
                         (0.05 + 0.08 * hash01(i, 93)) * s, fillp('#f2f6f4', 0.8 * run * (1 - ph)))
        bx, by = bpt(x, wl, s, d, pitch, 2.0, -0.1)
        for i in range(10):
            ph = (T * 2.0 + hash01(i, 94)) % 1.0
            c.drawCircle(bx + d * ph * s * 0.5, by - 0.5 * s * (ph - ph * ph) * 2, 0.06 * s, fillp('#f2f6f4', 0.8 * run * (1 - ph)))


def plain_buoy(c, x, y, r, T):
    c.drawPath(poly([(x - r, y), (x - r * 0.7, y - r * 1.9), (x + r * 0.7, y - r * 1.9), (x + r, y)]), fillp('#e8742a'))
    c.drawPath(poly([(x - r, y), (x - r * 0.7, y - r * 1.9), (x + r * 0.7, y - r * 1.9), (x + r, y)]), strokep(INK, max(1.2, r * 0.15)))


def far_sail(c, x, y, s, T, seed=0):
    """tiny distant single-sail dinghy (plain white)"""
    x += 2 * math.sin(T * 1.3 + seed)
    y += 2 * math.sin(T * 1.9 + seed)
    c.drawPath(poly([(x, y - 0.2 * s), (x - 0.15 * s, y - 6.0 * s), (x - 3.2 * s, y - 0.9 * s)]), fillp('#f6f6f2'))
    c.drawPath(poly([(x, y - 0.2 * s), (x - 0.15 * s, y - 6.0 * s), (x - 3.2 * s, y - 0.9 * s)]), strokep(INK, max(1.0, s * 0.15), 0.8))
    c.drawPath(poly([(x - 2.6 * s, y - 0.4 * s), (x + 1.8 * s, y - 0.5 * s), (x + 1.5 * s, y + 0.2 * s), (x - 2.4 * s, y + 0.2 * s)]),
               fillp('#e8e6e0'))


# ------------------------------------------------------------------ S1 / loop: the capsize (t=0 composition)
HK_HZ = 640
HK_WL = 1075
HK_HULL_X = 760
HK_S = 100.0
HK_A = 24.0
HK_CROW = 95          # Chan's row is further off (higher in frame, smaller) than the hull


def chan_x(tc):
    return 150 - 6.0 * tc


def hook_scene(c, cam, tc, T_anim=None):
    T = tc
    sky_storm(c, cam, T, HK_HZ)
    sea_storm(c, cam, T, HK_HZ)
    with vlayer(c, cam, 1.0):
        if ALL():
            # Lemieux's Finn in the background (racing past, right), two specks of the fleet further off
            far_sail(c, 990 + 4 * tc, HK_HZ + 4, 5, T, 1)
            far_sail(c, 1060 + 4 * tc, HK_HZ + 2, 4, T, 2)
            fwl = HK_HZ + 46 + 3 * math.sin(T * 1.7)
            finn(c, 800 + 10 * tc, fwl, 17, T, 1, pitch=-3 + 2 * math.sin(T * 1.5), spray=0.6)
        if ALL():
            big_swell(c, T, HK_WL - 40, 175, 820 + 30 * math.sin(T * 0.4), 400)
        hx = HK_HULL_X
        wl = surf(hx, T, HK_WL, HK_A)
        rock = surf_slope(hx, T, HK_WL, HK_A) * 0.6 + 2 * math.sin(T * 1.1)
        # Chan, swept a few boat-lengths away (a row further off): head and shoulders up, one arm reaching back toward the boat
        cx_ = chan_x(tc)
        cw = surf(cx_, T, HK_WL - HK_CROW, HK_A)
        Pc = swim_pose(cx_, cw + 6, 176, T, d=1, rot=5 * math.sin(T * 1.4), seed=2, expr='urgent', facing=0.55, noblink=True)
        Wc = W_of(Pc)
        sh = Wc(11.5, -52)
        Pc['hrw'] = (sh[0] + 50 + 4 * math.sin(T * 2.2), sh[1] - 12 + 5 * math.sin(T * 2.2))
        Pc['er'] = (0.3, 1.0)
        Pc['hl'] = (-17, -36)
        draw_fig(c, CHAN, Pc, T, mouth=0)
        if ALL():
            water_front(c, T, HK_WL - HK_CROW, -800, 1900, HK_HZ, A=HK_A, off=10, depth=500, rows=False)
            foam_ring(c, cx_, cw + 8, 100, T)
        # the capsized 470 + Siew clinging to it with both hands, looking back toward Chan
        capsized_470(c, hx, wl, HK_S, T, rock)
        sx = hx - 1.05 * HK_S
        sw = surf(sx, T, HK_WL, HK_A)
        Ps = swim_pose(sx, sw + 4, 220, T, d=-1, rot=-4 + 3 * math.sin(T * 1.3), seed=1, expr='urgent', facing=-0.45, noblink=True)
        g1 = cap_pt(hx, wl, HK_S, rock, -1.75, -0.26)
        g2 = cap_pt(hx, wl, HK_S, rock, -0.75, -0.34)
        Ps['hlw'] = (g1[0], g1[1] + 2)
        Ps['hrw'] = (g2[0], g2[1] + 2)
        Ps['el'], Ps['er'] = (-0.3, 1.0), (0.3, 1.0)
        draw_fig(c, SIEW, Ps, T, mouth=0)
        if ALL():
            water_front(c, T, HK_WL, -800, 1900, HK_HZ, A=HK_A, off=10)
            foam_ring(c, sx, sw + 10, 130, T)
            fg_wave(c, T, 1930, 400, peak_x=300 + 40 * math.sin(T * 0.5), ph=0.0)
    if ALL():
        spray_rain(c, T, 1.0)
        K.vvignette(c, 0.42)


def cam_hook(tc):
    if tc <= 0:
        e = ease_in(clamp((tc + 1.0) / 1.0))
        cam = VCam(lerp(600, 545, e) + 3 * math.sin(tc * 1.1), lerp(1000, 975, e), lerp(1.0, 1.08, e))
    else:
        k = ease_io(clamp(tc / 3.9))
        cam = VCam(lerp(545, 470, k) + 3 * math.sin(tc * 1.1), lerp(975, 975, k), lerp(1.08, 1.16, k))
    return shake_cam(cam, 0.5, tc, 2)


def sh_hook(c, lt, dur, T):
    hook_scene(c, cam_hook(T), T)


def sh_loop(c, lt, dur, T):
    """line 9 tail: dissolve from the lone sail into the capsize, which runs on straight into frame 0"""
    tc = T - TOTAL
    if lt < 0.4:
        sh_lone(c, T - 38.75, 3.0, T)
        dissolve(c, ease_io(lt / 0.4), lambda: hook_scene(c, cam_hook(tc), tc))
        return
    hook_scene(c, cam_hook(tc), tc)


# ------------------------------------------------------------------ S2: Lemieux racing hard (side-on), push in on his face
RC_HZ = 820
RC_WL = 1180
RC_S = 110.0


def lemieux_hike(x, wl, s, T, d=1, pitch=0.0, fx=None, lean=-24.0, expr='focus', look=0.0):
    hx, hy = bpt(x, wl, s, d, pitch, -1.25, -FINN_FB + 0.02, fx)
    dd = (fx if fx is not None else d)
    dd = 1 if dd >= 0 else -1
    h = 1.75 * s
    P = sit_pose(hx, hy, h, dd, lean=lean + pitch * dd, expr=expr, facing=0.55 * dd, look=look)
    till = bpt(x, wl, s, d, pitch, -1.5, -FINN_FB - 0.35, fx)
    sheet = bpt(x, wl, s, d, pitch, -0.55, -FINN_FB - 0.55, fx)
    P['hlw'], P['hrw'] = (till, sheet) if dd > 0 else (sheet, till)
    P['el'], P['er'] = (0.0, 1.0), (0.0, 1.0)
    P['noblink'] = True
    P['_gear'] = dict(till=till, sheet=sheet, stern=bpt(x, wl, s, d, pitch, -2.25, -FINN_FB - 0.05, fx),
                      boom=bpt(x, wl, s, d, pitch, -0.9, -FINN_FB - 0.85, fx), block=bpt(x, wl, s, d, pitch, -0.45, -FINN_FB, fx),
                      s=s)
    return P


def hike_gear(c, P, spec, hands=None):
    """tiller + tiller extension to his aft hand and the mainsheet (boom -> hand -> deck block) so his hands hold gear;
    `hands` = draw_fig's return (actual hand positions), so the gear meets the mittens even when a target is out of reach"""
    if not ALL() or '_gear' not in P:
        return
    G = dict(P['_gear'])
    if hands:
        aft = -1 if P['hlw'] == G['till'] else 1
        G['till'], G['sheet'] = hands[aft], hands[-aft]
    k = G['s'] / 100.0
    c.drawLine(*G['stern'], *G['till'], strokep('#8a6a44', max(2.0, 5 * k)))
    c.drawLine(*G['stern'], *G['till'], strokep(INK, max(0.8, 1.2 * k), 0.6))
    c.drawPath(poly([G['boom'], G['sheet'], G['block']], False), strokep('#e8e2d0', max(1.4, 3 * k)))
    c.drawPath(poly([G['boom'], G['sheet'], G['block']], False), strokep(INK, max(0.6, 0.8 * k), 0.5))
    hand_dot(c, spec, *G['till'], P['h'] / 90.0)
    hand_dot(c, spec, *G['sheet'], P['h'] / 90.0)


def race_world(c, cam, T, xb, wl, pitch, P_expr='focus'):
    sky_storm(c, cam, T, RC_HZ)
    sea_storm(c, cam, T, RC_HZ, scroll=160)
    with vlayer(c, cam, 1.0):
        if ALL():
            for i, (fx_, sz) in enumerate([(1000, 7), (1120, 6), (1230, 6), (1330, 5)]):
                far_sail(c, fx_ + T * 6, RC_HZ + 8 + 3 * i, sz, T, i)
            plain_buoy(c, 1420 + T * 2, RC_HZ + 24, 8, T)

        def figs():
            P = lemieux_hike(xb, wl, RC_S, T, 1, pitch, expr=P_expr)
            hk = draw_fig(c, LEMIEUX, P, T, mouth=0)
            hike_gear(c, P, LEMIEUX, hk)
        finn(c, xb, wl, RC_S, T, 1, pitch, 'drive', spray=1.0, figs=figs)
        if ALL():
            water_front(c, T, RC_WL, -1500, 2600, RC_HZ, off=14)


def sh_race(c, lt, dur, T):
    """line 2a: Lemieux hiking hard in his Finn, the fleet ahead; slow push in to his face"""
    xb = 470 + 6 * math.sin(T * 0.7)
    wl = surf(xb, T, RC_WL, A=10)
    pitch = surf_slope(xb, T, RC_WL, A=10) * 0.7
    e = ease_io(clamp(lt / dur))
    P = lemieux_hike(xb, wl, RC_S, T, 1, pitch)
    hx, hy = W_of(P)(0, -72)
    cam = VCam(lerp(560, hx + 60, e), lerp(880, hy + 60, e), lerp(1.0, 1.75, e))
    cam = shake_cam(cam, 0.3, T, 4)
    race_world(c, cam, T, xb, wl, pitch)
    spray_rain(c, T, 0.8, 40, 3)
    K.vvignette(c, 0.38)


# ------------------------------------------------------------------ S3: over his shoulder - far off, the capsized boat and a raised arm
def sh_look(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(600, 500, e), lerp(1000, 1010, e), lerp(1.0, 1.14, e))
    hz = 1000
    sky_storm(c, cam, T, hz)
    sea_storm(c, cam, T, hz, scroll=60)
    with vlayer(c, cam, 1.0):
        if ALL():
            # far off on the left: the upturned hull and a tiny raised arm in the swell (lighter patch of sea)
            glow(c, 230, hz + 40, 260, '#dfe8e6', 0.35)
            capsized_470(c, 270, hz + 40 + 3 * math.sin(T * 1.6), 27, T, 3 * math.sin(T * 1.2))
            ax = 140
            ay = hz + 46 + 3 * math.sin(T * 1.9 + 1)
            c.drawOval(skia.Rect.MakeXYWH(ax - 13, ay - 4, 26, 11), fillp(CHAN['pfd']))
            c.drawCircle(ax, ay - 12, 9.5, fillp(CHAN['skin']))
            c.drawCircle(ax, ay - 12, 9.5, strokep(INK, 2.0))
            c.drawLine(ax + 7, ay - 4, ax + 16 + 3 * math.sin(T * 5), ay - 34, strokep(INK, 3.2))
            c.drawCircle(ax + 16 + 3 * math.sin(T * 5), ay - 34, 3.2, fillp(CHAN['skin']))
            water_front(c, T, hz + 46, -800, 1900, hz, A=4, k=2.2, off=2, foam=0.4, rows=False)
        # Lemieux, big, in profile on the right, looking left across the water
        sees = ease_io(ramp(T, 8.35, 8.75))
        P = sit_pose(720, 1520, 780, 1, lean=lerp(-4, -12, sees), expr='alarm_side' if sees > 0.5 else 'focus_side', facing=0.9, noblink=True,
                     tilt=2 * math.sin(T * 1.3))
        P['hl'] = (-12, -30)
        P['hr'] = (12, -28)
        c.save()
        c.translate(720, 0)
        c.scale(-1, 1)
        c.translate(-720, 0)
        draw_fig(c, LEMIEUX, P, T, mouth=0)      # mirrored: looking left across the water
        c.restore()
        if ALL():
            # gunwale / side deck across the bottom of the frame (he sits inside the boat)
            y0 = 1450 + 6 * math.sin(T * 1.6)
            c.drawPath(poly([(-400, y0), (1600, y0 - 30), (1600, 2600), (-400, 2600)]), fillp(None, 1, shader=lin(0, y0, 0, y0 + 300, [FINN_HULL, shade(FINN_HULL, -0.2)])))
            c.drawLine(-400, y0, 1600, y0 - 30, strokep(INK, 5))
            c.drawLine(-400, y0 + 26, 1600, y0 - 4, strokep(FINN_STRIPE, 10))
    spray_rain(c, T, 0.7, 40, 5)
    K.vvignette(c, 0.4)


# ------------------------------------------------------------------ S4: he hauls the tiller - the Finn swings round (big arc, spray)
def sh_turn(c, lt, dur, T):
    """line 2c: he pushes the tiller hard - the Finn carves a U-turn away from the fleet: we see the bow swing round
    (the hull foreshortens as it points away, then comes back the other way), a white wake arc and spray behind/below it"""
    def state(t):
        ang = math.pi * ease_io(ramp(t, 9.8, 10.8))
        return ang, 480 + 170 * math.sin(ang * 0.5) * 2 * math.cos(ang * 0.5) * 0 + 150 * math.sin(ang), 1185 - 95 * math.sin(ang)
    ang, x, wl0 = state(T)
    fx = math.cos(ang)
    dd = 1 if fx >= 0 else -1
    fxc = dd * max(abs(fx), 0.3)
    s = 92.0 * (1 - 0.15 * math.sin(ang))
    e = clamp(lt / dur)
    cam = shake_cam(VCam(lerp(540, 560, e), lerp(980, 960, e), lerp(1.2, 1.3, e)), 0.3, T, 6)
    sky_storm(c, cam, T, 800)
    sea_storm(c, cam, T, 800, scroll=80)
    with vlayer(c, cam, 1.0):
        wl = surf(x, T, wl0, A=14)
        pitch = surf_slope(x, T, wl0, A=14) * 0.5 - 6 * math.sin(ang) * dd
        if ALL():
            for i, (fx_, sz) in enumerate([(960, 6), (1060, 5), (1150, 5)]):
                far_sail(c, fx_ + T * 14, 808 + 3 * i, sz, T, i)
            # wake arc on the water behind the boat (older = fainter), spray kicked out low behind the stern
            for k in range(40):
                tk = T - 0.03 * k
                if tk < 9.6:
                    break
                ak, xk, wk = state(tk)
                yk = surf(xk, tk, wk, A=14) + 6
                age = T - tk
                r = 10 + 26 * math.sin(ak) + 8 * hash01(k, 3)
                c.drawOval(skia.Rect.MakeXYWH(xk - r * 1.6, yk - r * 0.35, r * 3.2, r * 0.8), fillp('#eef4f2', 0.7 * math.exp(-age * 1.6)))
            kick = math.sin(ang) ** 0.7 if ang > 0 else 0.0
            sx_, sy_ = bpt(x, wl, s, dd, pitch, -2.2, 0.0, fxc)
            for k in range(22):
                ph = (T * 2.4 + hash01(k, 64)) % 1.0
                px = sx_ - dd * (20 + 120 * ph) * (0.5 + hash01(k, 65))
                py = sy_ - 60 * kick * math.sin(math.pi * ph) * (0.4 + hash01(k, 66))
                c.drawCircle(px, py, (6 + 14 * hash01(k, 67)) * (1 - 0.5 * ph), fillp('#f4f8f8', 0.85 * kick * (1 - ph)))

        def figs():
            P = lemieux_hike(x, wl, s, T, 1, pitch, fx=fxc, lean=-24 + 10 * math.sin(ang), expr='determined')
            hk = draw_fig(c, LEMIEUX, P, T, mouth=0)
            hike_gear(c, P, LEMIEUX, hk)
        luff = abs(fx) < 0.6
        finn(c, x, wl, s, T, 1, pitch, 'luff' if luff else 'drive', fx=fxc, ease=max(0.35, abs(fx)), flap=1 - abs(fx),
             spray=1.0, figs=figs)
        if ALL():
            water_front(c, T, 1185, -1500, 2600, 800, A=14, off=14)
    spray_rain(c, T, 0.8, 40, 7)
    K.vvignette(c, 0.38)


# ------------------------------------------------------------------ S5-S6: side-on rescue - reach, hands lock, haul aboard
RS_HZ = 760
RS_WL = 1180
RS_S = 150.0
RS_X = 808          # Finn centre (bow right, stern at ~470)


def rescue_scene(c, cam, T):
    """the Finn alongside Chan; Lemieux leans out, turned toward him, reaching; hands lock; he hauls Chan up over the stern
    quarter into the cockpit; Chan slumps safely, Lemieux turned to him"""
    sky_storm(c, cam, T, RS_HZ)
    sea_storm(c, cam, T, RS_HZ, scroll=20)
    lock = ease_io(ramp(T, 12.75, 13.15))
    pull = ease_io(ramp(T, 13.15, 14.35))
    settle = ease_io(ramp(T, 14.35, 14.9))
    with vlayer(c, cam, 1.0):
        wl = surf(RS_X, T, RS_WL, A=12)
        pitch = surf_slope(RS_X, T, RS_WL, A=12) * 0.4
        h = 1.75 * RS_S
        u = h / 90.0
        deck = bpt(RS_X, wl, RS_S, 1, pitch, -1.2, -FINN_FB)[1]
        # Lemieux: kneeling in the cockpit, leaning out over the stern quarter toward Chan -> leaning back to haul
        lx = lerp(612, 650, pull) + 20 * settle
        lrot = lerp(-36, -38, lock)
        lrot = lerp(lrot, 8, pull)
        lrot = lerp(lrot, -6, settle)
        PL = dict(h=h, x=lx, y=deck - 6, rot=lrot, hipw=2.0, f1=(lx - 14 * u, deck + 16 * u), f2=(lx - 12 * u, deck + 18 * u),
                  k1=(-1, 1.0), k2=(-1, 1.0), facing=-0.55, gy=None,
                  expr='urgent' if T < 12.75 else ('strain' if T < 14.4 else 'determined'), tilt=0.0, noblink=True)
        # Chan: in the water left of the stern -> up over the quarter -> sitting in the cockpit, turned to Lemieux
        cwl = surf(400, T, RS_WL, A=12)
        c0 = (400 + 3 * math.sin(T * 1.7), cwl + 6 + 16 * u)
        c1 = (482, deck + 14)
        c2 = (520, deck - 4)
        if pull < 1:
            cx_ = lerp(c0[0], c1[0], pull)
            cy_ = lerp(c0[1], c1[1], pull) - 30 * math.sin(math.pi * pull)
        else:
            cx_, cy_ = c1
        cx_ = lerp(cx_, c2[0], settle)
        cy_ = lerp(cy_, c2[1], settle)
        crot = lerp(4 * math.sin(T * 1.4), 26, pull)
        crot = lerp(crot, 10, settle)
        PC = dict(h=h, x=cx_, y=cy_, rot=crot, hipw=2.5, facing=0.5, gy=None,
                  expr='alarm' if T < 13.1 else ('alarm' if T < 14.5 else 'relief'),
                  f1=(cx_ - 6 * u + 4 * u * math.sin(T * 3), cy_ + 22 * u), f2=(cx_ + 6 * u - 4 * u * math.sin(T * 3), cy_ + 22 * u),
                  k1=(1, 0.0), k2=(1, 0.0))
        if settle > 0:
            PC['f1'] = (lerp(PC['f1'][0], cx_ + 14 * u, settle), lerp(PC['f1'][1], cy_ + 16 * u, settle))
            PC['f2'] = (lerp(PC['f2'][0], cx_ + 15 * u, settle), lerp(PC['f2'][1], cy_ + 18 * u, settle))
        WL_, WC = W_of(PL), W_of(PC)
        # meeting point of the hands: just above the stern corner
        m_reach = (468 + 3 * math.sin(T * 2.3), deck - 34 + 4 * math.sin(T * 2.9))
        # Chan's right hand: up to the meeting point (reaching back from line 3), then locked in Lemieux's grip
        ch_r0 = WC(17, -78)
        reach_c = ease_io(ramp(T, 11.3, 12.0))
        ch_r = (lerp(ch_r0[0], m_reach[0] - 4, reach_c), lerp(ch_r0[1], m_reach[1] + 4, reach_c))
        if T >= 12.75:
            ch_r = (lerp(m_reach[0] - 4, WL_(-13, -40)[0] - 22, pull), lerp(m_reach[1] + 4, WL_(-13, -40)[1] + 8, pull))
            ch_r = (lerp(ch_r[0], WC(13, -34)[0], settle), lerp(ch_r[1], WC(13, -34)[1], settle))
        PC['hrw'] = ch_r
        PC['er'] = (0.6, 0.6)
        PC['hl'] = (-16 + 3 * math.sin(T * 3.7), -42) if pull < 0.5 else (-10, -32)
        # Lemieux: left hand reaching (line 3) then both hands gripping Chan's wrist/forearm; after: hand on Chan's back
        lr_rest = WL_(-12, -30)
        PL['hlw'] = (ch_r[0] + 8, ch_r[1] - 2)
        grip2 = (lerp(ch_r[0] + 22, ch_r[0] + 30, pull), ch_r[1] + 6)
        brace = bpt(RS_X, wl, RS_S, 1, pitch, -1.05, -FINN_FB - 0.02)
        PL['hrw'] = (lerp(brace[0], grip2[0], lock), lerp(brace[1], grip2[1], lock))
        if settle > 0:
            back = WC(14, -46)
            PL['hlw'] = (lerp(PL['hlw'][0], back[0] + 10, settle), lerp(PL['hlw'][1], back[1] + 8, settle))
            knee = WL_(-10, -26)
            PL['hrw'] = (lerp(PL['hrw'][0], knee[0], settle), lerp(PL['hrw'][1], knee[1], settle))
        PL['el'], PL['er'] = (0.2, 1.0), (0.2, 1.0)
        finn_rig(c, RS_X, wl, RS_S, T, 1, pitch, 'luff', ease=0.38, flap=1.0)
        draw_fig(c, LEMIEUX, PL, T, arms=False)
        draw_fig(c, CHAN, PC, T, mouth=0)
        finn_hull(c, RS_X, wl, RS_S, T, 1, pitch, tiller=True)
        if ALL():
            water_front(c, T, RS_WL, -1500, 2600, RS_HZ, A=12, off=10)
            if pull < 0.6:
                foam_ring(c, c0[0], cwl + 10, 150, T, 0.8 * (1 - pull / 0.6))
            splash(c, 430, cwl, 90, T - 13.55, 0.9)
        fig_arms(c, LEMIEUX, PL)
    spray_rain(c, T, 0.6, 34, 9)
    K.vvignette(c, 0.38)


def sh_reach(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(540, 520, e), lerp(1040, 1050, e), lerp(1.55, 1.68, e)), 0.35, T, 8)
    rescue_scene(c, cam, T)


def sh_haul(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(520, 545, e), lerp(1050, 1040, e), lerp(1.68, 1.5, e)), 0.25, T, 10)
    rescue_scene(c, cam, T)


# ------------------------------------------------------------------ S7: holding station by Siew until a plain motor boat comes
ST_HZ = 640
ST_WL = 1000
ST_S = 90.0
ST_HULL_X = 430
ST_FINN_X = 866
MB_T0, MB_T1 = 16.6, 18.3


def mb_x(T):
    return lerp(-800, -150, ease_out(ramp(T, MB_T0, MB_T1)))


def stay_scene(c, cam, T):
    sky_storm(c, cam, T, ST_HZ, pal=STORM)
    sea_storm(c, cam, T, ST_HZ, rough=0.9)
    arrive = ease_io(ramp(T, 18.0, 18.6))
    reach = ease_io(ramp(T, 18.5, 19.2))       # crew leans over and reaches down; Siew reaches back
    with vlayer(c, cam, 1.0):
        if ALL():
            far_sail(c, 1150 + T * 3, ST_HZ + 6, 4, T, 3)
        h = 1.75 * ST_S
        u = h / 90.0
        fwl = surf(ST_FINN_X, T, ST_WL, A=9)
        fp = surf_slope(ST_FINN_X, T, ST_WL, A=9) * 0.5
        deck = bpt(ST_FINN_X, fwl, ST_S, 1, fp, -1.8, -FINN_FB)[1]
        hwl = surf(ST_HULL_X, T, ST_WL, A=9)
        rock = surf_slope(ST_HULL_X, T, ST_WL, A=9) * 0.5
        sx = ST_HULL_X - 2.35 * ST_S - 42
        sw = surf(sx, T, ST_WL, A=9)
        mx = mb_x(T)
        mwl = surf(mx, T, ST_WL, A=9)
        run = 1 - 0.8 * arrive
        meet = (sx - 46 + 2 * math.sin(T * 2.1), sw - 22 + 3 * math.sin(T * 2.6))

        def crew():
            P1 = sit_pose(mx + 0.45 * ST_S, mwl - 0.75 * ST_S + 4, h, 1, lean=4, expr='focus', facing=0.5, noblink=True)
            P1['hlw'] = bpt(mx, mwl, ST_S, 1, 0, 0.0, -1.2)
            P1['hrw'] = bpt(mx, mwl, ST_S, 1, 0, 0.1, -1.25)
            crew_fig(c, CREW2, P1, T, mouth=0)
            P2 = sit_pose(mx + 1.75 * ST_S, mwl - 0.82 * ST_S, h, 1, lean=lerp(8, 44, reach), expr='concerned', facing=0.6,
                          noblink=True)
            W2 = W_of(P2)
            rest = W2(15, -32)
            tgt = (meet[0] - 14, meet[1] - 4)
            P2['hrw'] = (lerp(rest[0], tgt[0], reach), lerp(rest[1], tgt[1], reach))
            P2['hlw'] = bpt(mx, mwl, ST_S, 1, 0, 1.6, -0.9)
            P2['er'] = (0.5, 0.9)
            crew_fig(c, CREW, P2, T, mouth=0)
        capsized_470(c, ST_HULL_X, hwl, ST_S, T, rock)

        def finn_figs():
            # Chan sitting in the cockpit, turned toward Siew and leaning his way
            PC = sit_pose(ST_FINN_X - 0.85 * ST_S, deck + 2, h, -1, lean=14, expr='concerned_side', facing=-0.8, noblink=True)
            WC = W_of(PC)
            PC['hlw'] = WC(-17, -36)
            PC['hrw'] = bpt(ST_FINN_X, fwl, ST_S, 1, fp, -0.6, -FINN_FB - 0.02)
            draw_fig_mirror(c, CHAN, PC, T, mouth=0)
            # Lemieux at the stern end, turned toward Siew, leaning out, hand steadying the 470's hull
            PL = sit_pose(ST_FINN_X - 1.75 * ST_S, deck - 2, h, -1, lean=26 + 3 * math.sin(T * 1.2), expr='determined_side',
                          facing=-0.7, noblink=True)
            PL['hlw'] = cap_pt(ST_HULL_X, hwl, ST_S, rock, 2.25, -0.32)
            PL['hrw'] = bpt(ST_FINN_X, fwl, ST_S, 1, fp, -2.0, -FINN_FB - 0.3)
            PL['el'], PL['er'] = (-0.2, 1.0), (0.2, 1.0)
            draw_fig_mirror(c, LEMIEUX, PL, T, mouth=0)
        finn(c, ST_FINN_X, fwl, ST_S, T, 1, fp, 'luff', ease=0.35, flap=0.8, figs=finn_figs)
        # Siew in the water at the hull's left end, clinging with both hands (flat, alert); reaches back when the crew reaches
        look_boat = ease_io(ramp(T, 17.6, 18.1))
        end_x = cap_pt(ST_HULL_X, hwl, ST_S, rock, -2.35, -0.1)[0]
        g1 = cap_pt(ST_HULL_X, hwl, ST_S, rock, -2.0, -0.28)
        g2 = cap_pt(ST_HULL_X, hwl, ST_S, rock, -2.25, -0.16)
        Ps = swim_pose(sx, sw + 4, h, T, d=1, rot=4, seed=3, noblink=True)
        Ps['hrw'] = g1
        Ps['hlw'] = (lerp(g2[0], meet[0], reach), lerp(g2[1], meet[1], reach))
        Ps['er'] = (0.2, 1.0)
        Ps['el'] = (0.0, 1.0)
        if look_boat > 0.5:
            Ps['facing'] = -0.6
            Ps['expr'] = 'urgent_side'
            draw_fig_mirror(c, SIEW, Ps, T, mouth=0)
        else:
            Ps['facing'] = 0.6
            Ps['expr'] = 'urgent'
            draw_fig(c, SIEW, Ps, T, mouth=0)
        motor_boat(c, mx, mwl, ST_S, T, 1, surf_slope(mx, T, ST_WL, A=9) * 0.4, crew=crew, run=run)
        if ALL():
            water_front(c, T, ST_WL, -1500, 2600, ST_HZ, A=9, off=8)
            foam_ring(c, sx, sw + 8, 80, T, 0.7)
    if ALL():
        spray_rain(c, T, 0.45, 30, 11)
        K.vvignette(c, 0.38)


def sh_stay(c, lt, dur, T):
    k1 = ease_io(ramp(T, 15.2, 17.0))
    k2 = ease_io(ramp(T, 16.6, 18.4))
    cx = lerp(lerp(470, 480, k1), 330, k2)
    cy = lerp(950, 935, k2)
    z = lerp(lerp(1.48, 1.5, k1), 1.05, k2)
    stay_scene(c, VCam(cx + 2 * math.sin(T), cy, z), T)


# ------------------------------------------------------------------ S8: alone again, sailing on far behind the fleet
def sh_sailon(c, lt, dur, T):
    e = clamp(lt / dur)
    hz = 860
    cam = VCam(lerp(420, 470, e), lerp(1030, 1000, e), lerp(1.55, 1.4, e))
    sky_storm(c, cam, T, hz, pal=CALM)
    sea_storm(c, cam, T, hz, pal=CALM, rough=0.6, scroll=120)
    with vlayer(c, cam, 1.0):
        if ALL():
            for i, (fx_, sz) in enumerate([(1060, 4), (1110, 3.5), (1170, 3.5), (1220, 3)]):
                far_sail(c, fx_ + T * 3, hz + 4 + 2 * i, sz, T, i)
        s = 92.0
        xb = 470
        wl = surf(xb, T, 1210, A=8)
        pitch = surf_slope(xb, T, 1210, A=8) * 0.6

        def figs():
            P = lemieux_hike(xb, wl, s, T, 1, pitch, lean=-20, expr='wistful')
            hk = draw_fig(c, LEMIEUX, P, T, mouth=0)
            hike_gear(c, P, LEMIEUX, hk)
        finn(c, xb, wl, s, T, 1, pitch, 'drive', spray=0.7, figs=figs)
        if ALL():
            water_front(c, T, 1210, -1500, 2600, hz, pal=CALM, A=8, off=12)
    K.vvignette(c, 0.36)


# ------------------------------------------------------------------ S9-S10: calm evening pontoon - no medal; "His reason?"; line 6
SUNSET = dict(sky=['#5d5a86', '#d98a6a', '#f6c98a'], far='#c69a8a', near='#3e4a66')


def pontoon_world(c, cam, T, look_up=0.0, talk=False, gest=0.0):
    with vlayer(c, cam, 0.3):
        c.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, 4000), fillp(None, 1, shader=lin(0, 200, 0, 980, SUNSET['sky'])))
        glow(c, 250, 930, 260, '#ffe2a0', 0.7)
        c.drawCircle(250, 950, 70, fillp('#ffe9b0', 0.95))
        for k in range(5):
            x = -300 + k * 360 + 70 * hash01(k, 3)
            y = 420 + 300 * hash01(k, 4)
            draw(c, rrect(x, y, 260 + 160 * hash01(k, 5), 26, 13), '#e6a07a', None, 0, fa=0.5)
    with vlayer(c, cam, 1.0):
        hz = 980
        c.drawRect(skia.Rect.MakeLTRB(-3000, hz, 4000, 4000), fillp(None, 1, shader=lin(0, hz, 0, 1700, [SUNSET['far'], SUNSET['near']])))
        for r in range(10):
            f = (r + 0.5) / 10
            y = hz + 700 * f ** 1.5
            for k in range(10):
                x = -800 + ((k * 300 + hash01(k + r * 13, 2) * 200 + T * (8 + 12 * f)) % 3000)
                c.drawLine(x, y, x + 50 + 120 * f, y, strokep('#f0c0a0', 2 + 3 * f, 0.3))
        for k in range(50):
            ph = (T * 0.8 + hash01(k, 7)) % 1.0
            f = hash01(k, 8)
            y = hz + 8 + 600 * f ** 1.5
            x = 250 + (hash01(k, 9) - 0.5) * (40 + 380 * f)
            c.drawLine(x - 8 - 20 * f, y, x + 8 + 20 * f, y, strokep('#ffe0a0', 2 + 3 * f, 0.8 * math.sin(ph * math.pi)))
        # his Finn tied up alongside, sail down (behind the pontoon)
        fwl = 1185 + 3 * math.sin(T * 1.2)
        finn(c, 760, fwl, 70, T, -1, 1.0 * math.sin(T * 0.9), 'down')
        c.drawLine(*bpt(760, fwl, 70, -1, 0, 2.2, -0.55), 640, 1236, strokep('#d8c8a0', 3))
        # pontoon: plank deck + front face + posts
        top, face = 1236, 1316
        c.drawRect(skia.Rect.MakeLTRB(-900, top - 30, 700, top), fillp('#b88a5c'))
        for k in range(-20, 30):
            c.drawLine(k * 42, top - 30, k * 42 - 6, top, strokep('#8a6440', 2, 0.6))
        c.drawRect(skia.Rect.MakeLTRB(-900, top, 700, face), fillp(None, 1, shader=lin(0, top, 0, face, ['#9a6e46', '#6e4c30'])))
        c.drawLine(-900, top, 700, top, strokep(INK, 4))
        c.drawLine(700, top - 30, 700, face, strokep(INK, 4))
        for px in (-200, 160, 520):
            c.drawRect(skia.Rect.MakeLTRB(px, face, px + 34, 1600), fillp('#5a3e28'))
        c.drawLine(-900, face, 700, face, strokep(INK, 4))
        # Lemieux (dry, plain jacket) sitting on the edge, legs over the side
        h = 380
        u = h / 90.0
        P = sit_pose(400, top - 8, h, -1, lean=lerp(8, 2, look_up), facing=lerp(-0.35, -0.15, look_up),
                     nod=lerp(0.55, 0.0, look_up), expr='wistful' if look_up < 0.5 else ('calm' if not talk else 'calm'))
        P['f1'] = (400 - 8 * u, face + 6 * u)
        P['f2'] = (400 + 2 * u, face + 8 * u)
        P['k1'] = P['k2'] = (-1, -0.2)
        P['legs_front'] = True
        W = W_of(P)
        if talk:
            P['facing'] = -0.5
            P['expr'] = 'calm'
            g1, g2 = rig.gesture(T, 3, 0.6)
            up = gest
            P['hlw'] = (lerp(W(-13, -30)[0], W(-24, -44)[0] + g1, up), lerp(W(-13, -30)[1], W(-24, -44)[1] + g2, up))
            P['hrw'] = (lerp(W(13, -28)[0], W(20, -42)[0], up), lerp(W(13, -28)[1], W(20, -42)[1], up))
            P['el'], P['er'] = (-0.6, 1.0), (0.6, 1.0)
        else:
            P['hlw'] = W(-15, -24)
            P['hrw'] = W(14, -24)
        draw_fig(c, LEMIEUX_DRY, P, T)
    K.vvignette(c, 0.32)
    tint(c, '#ffb070', 0.05)


def sh_pontoon(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(470, 430, e), lerp(1050, 1060, e), lerp(1.0, 1.1, e))
    look = ease_io(ramp(T, 25.35, 25.95))
    if lt < 0.5:
        sh_sailon(c, T - 20.2, 2.3, T)
        dissolve(c, ease_io(lt / 0.5), lambda: pontoon_world(c, cam, T, look))
        return
    pontoon_world(c, cam, T, look)


def sh_reason(c, lt, dur, T):
    """line 6: calm, matter-of-fact - easy smile, turned 3/4 toward an off-screen listener, open palm (a small shrug)"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(420, 410, e) + 2 * math.sin(T * 0.7), lerp(1070, 1080, e), lerp(1.32, 1.55, e))
    gest = 0.5 + 0.5 * ease_io(ramp(T, 27.0, 27.6)) - 0.35 * ease_io(ramp(T, 28.3, 28.8)) + 0.35 * ease_io(ramp(T, 29.3, 29.8))
    pontoon_world(c, cam, T, 1.0, talk=True, gest=clamp(gest))


# ------------------------------------------------------------------ S11: Chan, years later - calm interview-style shot (no text)
def sh_chan(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(600, 610, e), lerp(1000, 990, e), lerp(1.3, 1.5, e))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e6d6ba'))
    with vlayer(c, cam, 0.85):
        c.drawRect(skia.Rect.MakeLTRB(-900, -600, 2000, 1500), fillp(None, 1, shader=lin(0, 0, 0, 1500, ['#ecdcc0', '#d8c4a2'])))
        # window: calm sea and sky
        wx, wy, ww, wh = 60, 520, 430, 560
        c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh * 0.55), fillp(None, 1, shader=lin(0, wy, 0, wy + wh * 0.55, ['#9cc4dc', '#dbe8ee'])))
        c.drawRect(skia.Rect.MakeXYWH(wx, wy + wh * 0.55, ww, wh * 0.45), fillp(None, 1, shader=lin(0, wy + wh * 0.55, 0, wy + wh, ['#6a9ab4', '#3e6e8a'])))
        for k in range(8):
            y = wy + wh * 0.6 + k * 26
            x = wx + (k * 97 + T * 6) % (ww - 80)
            c.drawLine(x, y, x + 50, y, strokep('#d8eaf2', 3, 0.5))
        c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), strokep('#f4efe4', 22))
        c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokep('#f4efe4', 12))
        c.drawRect(skia.Rect.MakeXYWH(wx - 11, wy - 11, ww + 22, wh + 22), strokep(INK, 3))
        # lamp + plant (plain)
        glow(c, 930, 640, 300, '#fff0c0', 0.55)
        draw(c, poly([(880, 560), (980, 560), (1000, 650), (860, 650)]), '#f2e2b8', INK, 3)
        c.drawLine(930, 650, 930, 1240, strokep('#5a4a3a', 6))
        draw(c, rrect(880, 1240, 100, 20, 8), '#5a4a3a', INK, 3)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, 1330, 2000, 3000), fillp(None, 1, shader=lin(0, 1330, 0, 1900, ['#a07a56', '#7e5c3e'])))
        # armchair
        draw(c, rrect(470, 900, 300, 380, 50), '#8a5a4a', INK, 4)
        draw(c, rrect(440, 1130, 360, 150, 30), '#9a6a58', INK, 4)
        for x_ in (470, 770):
            c.drawLine(x_, 1280, x_ - 10, 1340, strokep('#4a3428', 10))
        h = 440
        u = h / 90.0
        seat = 1150
        P = sit_pose(640, seat, h, -1, lean=4, expr='warm', facing=-0.5, tilt=2 * math.sin(T * 0.9))
        P['f1'] = (640 - 26 * u, seat + 30 * u)
        P['f2'] = (640 - 22 * u, seat + 31 * u)
        P['k1'] = P['k2'] = (-1, -0.3)
        P['legs_front'] = True
        W = W_of(P)
        heart = ease_io(ramp(T, 31.0, 31.5)) * (1 - ease_io(ramp(T, 32.6, 33.1)))
        openh = ease_io(ramp(T, 32.8, 33.3))
        rest_l, rest_r = W(-10, -26), W(12, -26)
        hrt = W(4, -44)
        P['hrw'] = (lerp(rest_r[0], hrt[0], heart), lerp(rest_r[1], hrt[1], heart))
        g1, g2 = rig.gesture(T, 5, 0.6)
        opn = W(-26, -40)
        P['hlw'] = (lerp(rest_l[0], opn[0] + g1, openh), lerp(rest_l[1], opn[1] + g2, openh))
        P['el'], P['er'] = (-0.5, 1.0), (0.3, 1.0)
        draw_fig(c, CHAN_DRY, P, T)
        # armrest in front of his hip
        draw(c, rrect(700, 1110, 110, 60, 24), '#9a6a58', INK, 4)
    K.vvignette(c, 0.3)
    tint(c, '#fff0d0', 0.04)


# ------------------------------------------------------------------ S12: plain indoor hall - the sportsmanship medal (plain disc)
def hall_bg(c, cam):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e9d6b4'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-900, -600, 2000, 1500), fillp(None, 1, shader=lin(0, 200, 0, 1500, ['#b98a5a', '#9a6c42'])))
        for k in range(-6, 16):
            xx = k * 140
            c.drawLine(xx, -600, xx, 1500, strokep('#7e5634', 5, 0.6))
        c.drawRect(skia.Rect.MakeLTRB(-900, 1080, 2000, 1110), fillp('#6e4a2c'))
        c.drawRect(skia.Rect.MakeLTRB(60, 180, 1020, 1080), fillp('#2e4a6a'))
        for k in range(11):
            xx = 60 + k * 96
            c.drawLine(xx, 180, xx + 8, 1080, strokep('#22384f', 9, 0.7))
        c.drawRect(skia.Rect.MakeLTRB(40, 150, 1040, 205), fillp('#c99a3a'))
        for xx in (-220, 1300):
            glow(c, xx, 420, 260, '#fff0c8', 0.6)
            draw(c, rrect(xx - 40, 380, 80, 90, 20), '#f6e2a8', INK, 3)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, 1480, 2000, 3000), fillp(None, 1, shader=lin(0, 1480, 0, 2000, ['#a8784a', '#8a5e38'])))
        for k in range(12):
            c.drawLine(-900, 1480 + k * k * 6, 2000, 1480 + k * k * 6, strokep('#6e4a2c', 2, 0.6))
        glow(c, 540, 700, 900, '#fff2d0', 0.25)


def plain_disc(c, x, y, r, ang=0.0):
    """plain flat silver-grey disc on a short plain ribbon loop (no text, no rings, no relief)"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    rib = '#2e4a7a'
    c.drawPath(poly([(-r * 0.55, -r * 2.6), (-r * 0.15, -r * 0.8), (r * 0.15, -r * 0.8), (r * 0.55, -r * 2.6)]), fillp(rib))
    c.drawPath(poly([(-r * 0.55, -r * 2.6), (-r * 0.15, -r * 0.8), (r * 0.15, -r * 0.8), (r * 0.55, -r * 2.6)]),
               strokep(INK, max(1.2, r * 0.08)))
    c.drawCircle(0, 0, r, fillp(None, 1, shader=lin(-r, -r, r, r, ['#e6e9ec', '#b9bfc5', '#9aa1a8'])))
    c.drawCircle(0, 0, r, strokep(INK, max(1.6, r * 0.1)))
    c.drawCircle(0, 0, r * 0.78, strokep('#a3aab1', max(1.0, r * 0.05)))
    c.drawLine(-r * 0.5, -r * 0.45, -r * 0.1, -r * 0.7, strokep('#ffffff', max(1.0, r * 0.12), 0.8))
    c.restore()


def sh_hall(c, lt, dur, T):
    """line 8: side-on, the two men turned to each other. The silent official leans in and hands Lemieux a plain flat
    silver-grey disc on a short ribbon; Lemieux leans in and takes it with both hands; then they shake hands."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(530, 545, e) + 2 * math.sin(T * 0.8), lerp(1225, 1210, e), lerp(1.38, 1.5, e))
    hall_bg(c, cam)
    h = 430
    u = h / 90.0
    g = 1480
    offer = ease_io(ramp(T, 35.4, 36.0))        # official leans in, disc out
    take = ease_io(ramp(T, 36.0, 36.6))         # Lemieux's two hands close on it
    back = ease_io(ramp(T, 36.6, 37.1))         # official's hand returns; Lemieux brings it to his chest
    shake = ease_io(ramp(T, 37.2, 37.7))        # handshake through the end of the shot
    mid = (545, g - 46 * u)
    with vlayer(c, cam, 1.0):
        # official (left, facing right): holds the disc in front of him, leans in to give it, then offers his hand
        Po = p_stand(415, g, h, 1, rot=2 + 5 * offer * (1 - back) + 3 * shake, expr='smile_side', facing=0.8, noblink=True)
        Wo = W_of(Po)
        o_hold_r, o_hold_l = Wo(8, -33), Wo(3, -31)
        pr = (lerp(o_hold_r[0], mid[0] - 6, offer), lerp(o_hold_r[1], mid[1] - 16, offer))
        pr = (lerp(pr[0], Wo(6, -31)[0], back), lerp(pr[1], Wo(6, -31)[1], back))
        hs = (mid[0] + 3 * math.sin(T * 9) * shake, mid[1] + 10 + 5 * math.sin(T * 9) * shake)
        Po['hrw'] = (lerp(pr[0], hs[0] - 7, shake), lerp(pr[1], hs[1], shake))
        Po['hlw'] = (lerp(o_hold_l[0], Wo(-2, -30)[0], offer), lerp(o_hold_l[1], Wo(-2, -30)[1], offer))
        Po['el'], Po['er'] = (0.4, 1.0), (0.2, 1.0)
        draw_fig(c, OFFICIAL, Po, T, mouth=0)
        # Lemieux (right, facing left; mirrored so his eyes look at the official): hands clasped in front, then both hands
        # onto the disc, then the disc held at his chest in one hand while the other shakes hands
        Pm = p_stand(675, g, h, -1, rot=2 + 5 * take * (1 - back) + 3 * shake, expr='humble_side', facing=-0.8,
                     nod=0.2 * take * (1 - back) + 0.06, noblink=True)
        Wm = W_of(Pm)
        clasp = Wm(-4, -31)
        chest = Wm(-3, -42)
        disc_pt = (mid[0] + 2, mid[1] - 16 + 4.2 * u)
        a_l = (lerp(clasp[0], disc_pt[0] + 8, take), lerp(clasp[1], disc_pt[1] + 6, take))
        a_l = (lerp(a_l[0], chest[0], back), lerp(a_l[1], chest[1] + 10, back))
        near = (lerp(a_l[0], hs[0] + 7, shake), lerp(a_l[1], hs[1], shake))
        a_r = (lerp(clasp[0] + 6, disc_pt[0] + 10, take), lerp(clasp[1] + 2, disc_pt[1] - 6, take))
        far = (lerp(a_r[0], chest[0] + 2, back), lerp(a_r[1], chest[1] - 2, back))
        Pm['hlw'], Pm['hrw'] = near, far
        Pm['el'], Pm['er'] = (-0.3, 1.0), (0.3, 1.0)
        draw_fig_mirror(c, LEMIEUX_SUIT, Pm, T, mouth=0)
        if ALL():
            if T < 36.3:
                dx, dy = pr[0], pr[1] + 5.6 * u          # hanging from the official's hand by its ribbon
            else:
                dx, dy = far[0], far[1] + 5.0 * u        # held by its ribbon in Lemieux's hand
            plain_disc(c, dx, dy, 4.6 * u, 4 * math.sin(T * 2.5))
            hand_dot(c, LEMIEUX_SUIT if T >= 36.3 else OFFICIAL, dx, dy - 5.0 * u if T >= 36.3 else dy - 5.6 * u, u)
    K.vvignette(c, 0.35)
    tint(c, '#fff0d0', 0.05)


# ------------------------------------------------------------------ S13: line 9 - a lone sail racing in the wind, push into a crest
def sh_lone(c, lt, dur, T):
    e = ease_in(clamp(lt / 3.0))
    hz = 860
    cam = VCam(lerp(520, 560, e), lerp(980, 1080, e), lerp(1.0, 1.3, e))
    sky_storm(c, cam, T, hz)
    sea_storm(c, cam, T, hz, scroll=60)
    with vlayer(c, cam, 1.0):
        s = 44.0
        xb = 330 + 40 * lt
        wl = surf(xb, T, 1040, A=6)
        pitch = surf_slope(xb, T, 1040, A=6) * 0.6

        def figs():
            P = lemieux_hike(xb, wl, s, T, 1, pitch, expr='focus')
            hk = draw_fig(c, LEMIEUX, P, T, mouth=0)
            hike_gear(c, P, LEMIEUX, hk)
        finn(c, xb, wl, s, T, 1, pitch, 'drive', spray=0.8, figs=figs)
        if ALL():
            water_front(c, T, 1040, -1500, 2600, hz, A=6, off=8)
            fg_wave(c, T, 1720, lerp(260, 380, e), peak_x=640, ph=1.0)
    spray_rain(c, T, 0.8, 50, 13)
    K.vvignette(c, 0.4)


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook in the upper band, left/centre, inset from the right-edge UI, below the top 8%"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'HE TURNED AROUND', 'MID-RACE…'
    sz = 96
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 760 or sz <= 50:
            break
        sz -= 2
    cx, cy = 480, 285
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.04 * math.exp(-T * 6)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    Wd = max(w1, w2) + 64
    draw(c, rrect(-Wd / 2, -sz * 1.12, Wd, sz * 2.24, 28), '#000000', None, 0, fa=0.5 * a)
    draw_text(c, l1, 0, -sz * 0.1, f, '#ffffff', 'center', '#0b0b0b', 11, a, a)
    draw_text(c, l2, 0, sz * 0.92, f, '#ffd23a', 'center', '#0b0b0b', 11, a, a)
    c.restore()


def draw_caption_chain(c, T):
    """shortkit's lower-third caption, but a chunk that follows straight on from the previous one appears at full opacity
    on its first frame (shortkit fades each chunk in from 0, which left one blank frame at every chunk boundary)"""
    for i, cp in enumerate(V.caps):
        if cp['start'] <= T < cp['end']:
            chained = i > 0 and abs(V.caps[i - 1]['end'] - cp['start']) < 0.05
            one = dict(cp, start=cp['start'] - (1.0 if chained else 1.0 / K.FPS))
            K.draw_caption(c, [one], T, COLORS, maxw=716)
            return


def draw_true_story(c, T, dur=3.0, text='Based on a true story'):
    if T < dur:
        a = 1 - ramp(T, dur - 0.4, dur)
        f = font(FONT_UI, 30)
        w = f.measureText(text)
        x, y = 480 - w / 2, 480
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
T_LOOP = 41.6
SHOTS = [
    (0.0, 3.92, sh_hook), (3.92, 7.95, sh_race), (7.95, 9.6, sh_look), (9.6, 10.95, sh_turn), (10.95, 12.7, sh_reach),
    (12.7, 15.2, sh_haul), (15.2, 20.2, sh_stay), (20.2, 22.5, sh_sailon), (22.5, 26.45, sh_pontoon),
    (26.45, 30.68, sh_reason), (30.68, 34.6, sh_chan), (34.6, 38.75, sh_hall), (38.75, T_LOOP, sh_lone),
    (T_LOOP, 999, sh_loop),
]
CUTS = [s_[0] for s_ in SHOTS[1:]]


def frame(c, T, overlays=True):
    for a, b, fn in SHOTS:
        if a <= T < b:
            break
    b = min(b, TOTAL)
    c.save()
    fn(c, T - a, b - a, T)
    c.restore()
    if overlays and DRAW == 'all':
        draw_true_story(c, T)
        draw_hook(c, T)
        draw_caption_chain(c, T)


# ------------------------------------------------------------------ audio (code-made SFX: wind, waves, sail flap, motor boat)
def sfx(n, voice):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(1988)
    fx = np.zeros(n)
    amb = np.zeros(n)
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

    def crash(d=1.6, g=0.08):
        t = t_(d)
        x = lp(rng.standard_normal(len(t)), 1800) * 0.7 + bp(rng.standard_normal(len(t)), 1500, 6000) * 0.5
        e = np.minimum(1, t / 0.12) * np.exp(-t * 2.2)
        return norm(x * e) * g

    def slap(g=0.05):
        t = t_(0.35)
        x = lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 14) + bp(rng.standard_normal(len(t)), 1200, 5000) * np.exp(-t * 25) * 0.5
        return norm(x) * g

    def thump(g=0.06):
        t = t_(0.3)
        x = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18) + lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 30) * 0.5
        return norm(x) * g

    def flap(d, g=0.03, rate=14.0):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 300, 3000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t + 2 * np.sin(2 * np.pi * 1.3 * t)))) ** 2
        return fade(norm(lp(x, 2500)) * g, 0.1, 0.2)

    def whoosh(d=0.3, g=0.03, lo=500, hi=4500):
        t = t_(d)
        return norm(bp(rng.standard_normal(len(t)), lo, hi)) * np.sin(np.pi * t / d) ** 2 * g

    def gull(g=0.018):
        t = t_(0.5)
        f = 1500 + 700 * np.exp(-t * 8) - 300 * t
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.5) ** 1.5
        x += 0.3 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * np.sin(np.pi * t / 0.5) ** 2
        return norm(x) * g

    def claps(d, rate=9.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        for _ in range(int(d * rate)):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    # --- storm wind + sea wash: continuous, same level at both loop ends; calmer at the pontoon, off indoors
    wind = norm(bp(np.random.default_rng(7).standard_normal(n), 200, 1600)) * 0.8 + norm(bp(np.random.default_rng(8).standard_normal(n), 1500, 5000)) * 0.25
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * tt / 4.7) * np.sin(2 * np.pi * tt / 2.3 + 1)
    wl = env_at([(0, 0.05), (20.2, 0.05), (20.3, 0.03), (22.4, 0.03), (22.9, 0.006), (30.5, 0.006), (30.7, 0.0), (38.7, 0.0),
                 (38.9, 0.04), (41.6, 0.05), (TOTAL, 0.05)])
    amb += wind * gust * uniform_filter1d(wl, int(0.1 * SR))
    sea = norm(lp(np.random.default_rng(9).standard_normal(n), 700))
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 3.1) ** 2
    sl = env_at([(0, 0.06), (22.4, 0.05), (22.9, 0.015), (30.5, 0.015), (30.7, 0.0), (38.7, 0.0), (38.9, 0.05), (TOTAL, 0.06)])
    amb += sea * swell * uniform_filter1d(sl, int(0.1 * SR))
    # --- wave crashes (storm shots), a splash/crash right on frame 0 and on the loop tail
    for t0 in (0.0, 2.6, 5.4, 8.3, 11.9, 15.9, 18.4, 39.4, 41.8):
        K.place(amb, crash(1.4, 0.07), t0)
    for t0 in (1.3, 4.2, 6.9, 10.1, 16.8, 21.0):
        K.place(amb, slap(0.04), t0)
    # --- sail flapping: the 470's sail in the water (hook), the Finn luffing in the turn, the rescue and holding station
    K.place(amb, flap(1.1, 0.03, 16), 9.75)
    K.place(amb, flap(1.6, 0.022, 13), 11.0)
    K.place(amb, flap(2.2, 0.02, 12), 15.3)
    K.place(amb, flap(1.0, 0.015, 15), 41.5)
    # --- hull alongside (thump), the haul: splash + wet thud into the cockpit (no gasping)
    K.place(fx, thump(0.05), 11.1)
    K.place(fx, slap(0.06), 13.55)
    K.place(fx, crash(0.6, 0.03), 13.6)
    K.place(fx, thump(0.05), 14.35)
    # --- motor boat: small outboard approaching from the left, easing down as it arrives
    t = t_(4.0)
    f0 = 95 + 15 * np.clip((t - 2.2) / 0.6, 0, 1) * -1
    ph = np.cumsum(f0) / SR
    eng = sum(np.sign(np.sin(2 * np.pi * k * ph)) / k for k in (1, 2, 3)) * 0.6 + bp(rng.standard_normal(len(t)), 300, 2000) * 0.4
    eng = lp(eng, 1400) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t))
    env = np.interp(t, [0, 1.6, 2.4, 3.0, 3.8, 4.0], [0, 0.8, 1.0, 0.55, 0.45, 0.0])
    K.place(fx, norm(eng * env) * 0.05, 16.3)
    # --- pontoon: water lapping + gulls; indoor room tone + polite applause (ceremony only)
    lap = norm(bp(np.random.default_rng(10).standard_normal(n), 200, 1200)) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 1.7) ** 4)
    ll = env_at([(0, 0), (22.5, 0), (23.0, 0.012), (30.4, 0.012), (30.7, 0), (TOTAL, 0)])
    amb += lap * ll
    for t0 in (23.4, 25.9, 28.9):
        K.place(amb, gull(0.014), t0)
    room = norm(bp(np.random.default_rng(11).standard_normal(n), 150, 900)) * 0.005
    rl = np.where((tt >= 30.68) & (tt < 38.75), 1.0, 0.0)
    amb += room * uniform_filter1d(rl, int(0.1 * SR))
    K.place(fx, fade(claps(1.9, 9, 0.035), 0.3, 0.7), 36.3)
    # --- cut whooshes (not into/out of the loop seam or the dissolves)
    for tc in CUTS:
        if tc in (T_LOOP, 22.5, 3.92):
            continue
        K.place(fx, whoosh(0.3, 0.015), tc - 0.15)
    K.place(fx, whoosh(0.45, 0.03), 3.92)
    # --- duck the ambience ~7 dB under the voice so every line stays clearly on top
    p8 = np.exp(-2 * np.pi * 6 / SR)
    venv = lfilter([1 - p8], [1, -p8], lfilter([1 - p8], [1, -p8], np.abs(voice)))
    act = (venv > 0.01).astype(float)
    aa, ar = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.5 * SR))
    g = np.maximum(lfilter([1 - aa], [1, -aa], act), lfilter([1 - ar], [1, -ar], act))
    amb *= 1 - (1 - 10 ** (-7 / 20)) * np.clip(g, 0, 1)
    return fx + amb


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-4 suspense (track bars 16-20: lines 1-3, storm) -> 4-6 lift (track 20-22: line 4, the haul + help) ->
    # 6-10 tender (track 3-7: lines 5-7) -> 10-12 resolve (track 40-42: line 8, the medal) -> 12-13 track bar 15, the bar just
    # before track bar 16, so the loop back to bar 0 continues the track seamlessly into the suspense.
    segs = [(16 * B, 20 * B), (20 * B, 22 * B), (3 * B, 7 * B), (40 * B, 42 * B), (15 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.2, fade_out=0.35)
    tt = np.arange(n) / K.SR
    # suspense sits ~8 dB quieter in the track: lift it under the storm; the last bar eases down toward that level for the loop
    g_db = np.interp(tt, [0, 12.6, 13.6, 33.0, 34.0, 39.6, 40.4, TOTAL], [5.0, 5.0, 0, 0, 1.0, 1.0, -1.5, -1.5])
    mus = mus * (10 ** (g_db / 20))[:, None]
    st = K.mix(voice, sfx(n, voice), mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-3.0, duck_db=10.0)
    print('music splices (video s, track s):', spl)
    print(st)


def figcheck(t0=0.0, t1=None, step=1):
    """every frame: no hand on another figure's head and no two heads overlapping"""
    global FIGLOG
    surf_ = skia.Surface(VW, VH)
    c = surf_.getCanvas()
    bad = []
    for fi in range(int(t0 * K.FPS), int((TOTAL if t1 is None else t1) * K.FPS), step):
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


def face_check(limit=0.70):
    """faces must stay above `limit` of the frame height (captions sit lower) and inside the frame (no edge slicing)"""
    global FIGLOG
    surf_ = skia.Surface(VW, VH)
    c = surf_.getCanvas()
    bad = []
    for fi in range(0, NF):
        T = fi / K.FPS
        FIGLOG = dict(heads=[], hands=[])
        frame(c, T, overlays=False)
        L = FIGLOG
        FIGLOG = None
        for (n, x, y, r) in L['heads']:
            if x + r < 0 or x - r > VW:
                continue                      # wholly off-screen (boat still arriving) - not sliced
            if y + r * 0.6 > limit * VH:
                bad.append((round(T, 2), n, 'face low', round(y)))
            if x - r < 0 or x + r > VW or y - r < 0:
                bad.append((round(T, 2), n, 'head at frame edge', round(x), round(y)))
    return bad


def overlap_check(t0=15.2, t1=20.2):
    """render motor-boat-only and figures-only alpha masks per frame of the holding-station shot; report any frame where
    they touch, and the smallest pixel gap"""
    global DRAW
    from scipy.ndimage import binary_dilation
    surf_ = skia.Surface(VW, VH)
    c = surf_.getCanvas()
    bad, gaps = [], []
    for fi in range(int(t0 * K.FPS), int(t1 * K.FPS)):
        T = fi / K.FPS
        masks = []
        for mode in ('mboat', 'figs'):
            DRAW = mode
            c.clear(skia.Color(0, 0, 0, 0))
            frame(c, T, overlays=False)
            masks.append(surf_.makeImageSnapshot().toarray()[:, :, 3] > 8)
        DRAW = 'all'
        tm, fm = masks
        if not tm.any() or not fm.any():
            continue
        if (tm & fm).any():
            bad.append((round(T, 2), int((tm & fm).sum())))
        g = 0
        d = fm.copy()
        while g < 80 and not (d & tm).any():
            d = binary_dilation(d, iterations=2)
            g += 2
        gaps.append((round(T, 2), g))
    DRAW = 'all'
    return bad, gaps


QC_TIMES = [0.0, 1.0, 2.0, 3.0, 3.6, 5.0, 7.5, 8.2, 9.2, 10.1, 10.6, 11.5, 12.4, 13.0, 13.8, 14.6, 15.8, 17.5, 18.6, 19.6,
            21.2, 22.7, 24.0, 25.9, 27.5, 29.6, 31.2, 33.4, 35.3, 36.4, 37.9, 39.5, 41.2, 41.9, 42.6, TOTAL - 1 / 30]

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
    elif mode == 'faces':
        bad = face_check()
        print('face problems:', len(bad))
        for b in bad[:80]:
            print(b)
    elif mode == 'overlap':
        bad, gaps = overlap_check()
        print('motor boat / figure overlaps:', bad or 'none')
        print('min gap px:', min(g for _, g in gaps) if gaps else None, 'frames checked:', len(gaps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=int(os.environ.get('OSA_WORKERS', '2')), tmpdir=WORK)
        print('rendered', OUT_MP4)
