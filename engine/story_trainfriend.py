"""Short: "The Train Friend" (2026-12-train-friend). Da Nang, Vietnam, 2 Dec 2026, around noon: a motorcyclist (Nguyen Dinh
Dinh) hits a level-crossing barrier and lies unconscious on the tracks as a train comes; a grandfather taking his grandson to
school (Than Nhon) runs in and drags him clear before the train passes, then turns him over and sees it is an old friend he
had not seen in years. Dinh thanks him from hospital; Nhon receives the Order of Bravery: "Others in my position would have
done the same."
python3 story_trainfriend.py audio | still t1 t2 ... | video | caps | overlap
On-screen text is limited to: hook, "Based on a true story" and captions. No lettering anywhere: plain crossbuck, plain red
lamps, red/white barrier arms, no train numbers or logos, no plates, no hospital signs, plain medal. No ages. Non-graphic:
Dinh lies still on his side, no blood, no shoe on the tracks; hospital = a white bandage only.
Layout rule (PLAYBOOK 2026-12-11): the train only ever occupies the track band and never overlaps a figure; `overlap` mode
renders train-only and figure-only masks for every frame and asserts they never touch (and keep a gap while it passes).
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
STORY = os.path.join(REPO, 'stories', '2026-12-train-friend')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-train-friend-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/9e7a986b-b360-58c0-8841-c8193075774d/scratchpad/trainfriend/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 38.978 s (192 kHz mono); speech runs re-measured in the wav (-34 dB, 10 ms hops):
# L1 0.23-3.17 (train 0.23 / A man 1.23 / on the tracks 2.25) | L2 3.49-9.39 (Vietnam 3.49 / crashed 4.52 / A grandpa 6.60 /
# to school 8.46) | L3 9.77-12.21 (to think 11.05) | L4 12.56-14.39 + 14.83-16.52 (the train roars past) | L5 17.29-18.62
# L6 19.07-22.10 (it was 19.80 / when I 20.93) | L7 22.50-25.38 | L8 25.77-27.61 | L9 28.11-31.44 (its Order 29.44 / He says
# 30.87) | L10 31.74-34.23 | L11 34.73-35.33 (Maybe.) + 36.41-38.93 (But that day 36.41 / he was 37.51).
# Tail so the video is 40.0 s = 48 beats at 72 BPM (12 bars): the music plan ends on the bar that leads back into bar 0.
B = 10 / 3
TOTAL_TARGET = 48 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 38.978229)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """explicit caption chunks aligned to the measured phrase onsets in voiceover_full.wav"""
    N, H, D = 'NARRATOR', 'NHON', 'DINH'
    rows = [
        ('A train is coming.', 0.16, 1.18, N), ('A man lies blacked out', 1.18, 2.21, N), ('on the tracks.', 2.21, 3.40, N),
        ('In Vietnam,', 3.43, 4.47, N), ("he'd crashed into the barrier.", 4.47, 6.52, N),
        ('A grandpa taking his grandson', 6.54, 8.43, N), ('to school sees him.', 8.43, 9.62, N),
        ("There wasn't really time", 9.70, 11.01, H), ('to think about anything else.', 11.01, 12.46, H),
        ('He runs in', 12.50, 13.18, N), ('and drags him clear.', 13.18, 14.62, N), ('The train roars past.', 14.78, 16.85, N),
        ('Then he turns him over.', 17.22, 18.92, N),
        ('I did not know', 19.01, 19.78, H), ('it was Mr Dinh', 19.78, 20.88, H), ('when I pulled him out.', 20.88, 22.36, H),
        ('An old friend', 22.44, 23.36, N), ("he hadn't seen in a few years.", 23.36, 25.62, N),
        ('I thanked the friend', 25.70, 26.84, D), ('who saved me.', 26.84, 27.92, D),
        ('Vietnam gave Nhon', 28.05, 29.42, N), ('its Order of Bravery.', 29.42, 30.80, N), ('He says:', 30.80, 31.66, N),
        ('Others in my position', 31.68, 33.06, H), ('would have done the same.', 33.06, 34.50, H),
        ('Maybe.', 34.66, 35.80, N), ('But that day,', 36.34, 37.42, N), ('he was the one who saw...', 37.42, 39.30, N),
    ]
    V.caps = [dict(text=t, start=a, end=min(b, TOTAL - 0.05), speaker=sp) for t, a, b, sp in rows]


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
COLORS = {'NARRATOR': '#ffffff', 'NHON': '#cfe6ff', 'DINH': '#ffe0b8'}

# ------------------------------------------------------------------ cast (older men around 60, no ages anywhere)
NHON = dict(name='nhon', skin='#d6a27a', hair='short', hair_col='#8c8782', top='tee', top_col='#a9cdea', pants='#7a6a52',
            shoes='#3a2e24', seed=91, hs=1.0)
DINH = dict(name='dinh', skin='#c48e66', hair='short', hair_col='#6c6864', top='tee', top_col='#7a3b30', pants='#3a3a40',
            shoes='#2a2420', seed=92, hs=1.0, stubble=True)
BOY = dict(name='boy', skin='#e0b08a', hair='short', hair_col='#1c1612', top='tee', top_col='#f4f4f0', pants='#24365e',
           shoes='#2a2a2a', seed=93, hs=0.9, kid=True)
OFFICIAL = dict(name='official', skin='#d4a07a', hair='short', hair_col='#222020', top='suit', top_col='#3a3f4a',
                inner_col='#f2f2f2', pants='#3a3f4a', shoes='#1a1a1a', seed=94, full_sleeve=True)
GUESTS = [dict(name='g%d' % i, skin=sk, hair=hs_, hair_col=hc, top='tee', top_col=tc, pants=pc, shoes='#222222', seed=95 + i)
          for i, (sk, hs_, hc, tc, pc) in enumerate([('#d8a47c', 'short', '#2a2420', '#e8e2d2', '#3a3a40'),
                                                     ('#c99470', 'bun', '#1c1612', '#c84a4a', '#2f2f38'),
                                                     ('#e0b08a', 'short', '#5a5550', '#f4f4f0', '#4a4a52'),
                                                     ('#b98660', 'long', '#1c1612', '#e8c04a', '#3a3a40')])]
BIKE_N = '#b8322c'      # Nhon's motorbike (no plate)
BIKE_D = '#2e5e9a'      # Dinh's motorbike (no plate)

SPK = {'nhon': 'NHON', 'dinh': 'DINH'}
rig.EXPR['out'] = (4, 0, 'closed', 'flat')
rig.EXPR['alarm'] = (16, 2.0, 'wide', 'o')
rig.EXPR['urgent'] = (14, 1.0, 'dot', 'flat')
rig.EXPR['strain'] = (-14, -0.4, 'squint', 'teeth')
rig.EXPR['worried'] = (20, 1.0, 'dot', 'flat')
rig.EXPR['stunned'] = (14, 2.0, 'wide', 'o')
rig.EXPR['tender'] = (12, 0.5, 'soft', 'flat')
rig.EXPR['moved'] = (16, 0.6, 'soft', 'smile0')
rig.EXPR['weaksmile'] = (12, 0.3, 'soft', 'smile0')
rig.EXPR['shy'] = (10, 0.5, 'soft', 'smile')
rig.EXPR['humble'] = (8, 0.5, 'soft', 'smile')
rig.EXPR['relief'] = (10, 0.6, 'soft', 'smile0')
rig.EXPR['warm'] = (6, 0.5, 'soft', 'smile')
rig.EXPR['calm'] = (2, 0.3, 'dot', 'smile0')
rig.EXPR['alert'] = (8, 0.8, 'dot', 'flat')

L10 = (31.6, 34.5)


def mouth_of(spec, T):
    spk = SPK.get(spec['name'])
    if not spk:
        return 0
    m = V.mouth(spk, T)
    if spk == 'DINH' or L10[0] <= T <= L10[1]:
        return min(m, 2)              # weak / gentle lines: small ovals only
    return {4: 3}.get(m, m)           # ovals only on urgent / stunned lines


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
    pth = poly(pts, False)
    c.drawPath(pth, strokep(INK, 4.8 * u + sw * 1.6))
    c.drawPath(pth, strokep(shade(spec['pants'], -0.12) if back else spec['pants'], 4.8 * u))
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


def hand_dot(c, spec, x, y, u):
    c.drawCircle(x, y, 3.0 * u, fillp(spec['skin']))
    c.drawCircle(x, y, 3.0 * u, strokep(INK, clamp(u * 1.05, 2.2, 5.0) * 0.8))


def fig_arms(c, spec, P, sides=(-1, 1), reach=1.0):
    """joined arms (short sleeve on the shoulder, shoulder -> elbow -> mitten as one stroke)"""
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
        if spec.get('top') == 'tee':
            mx, my = lerp(sx, ex, 0.45), lerp(sy, ey, 0.45)
            sl = poly([(sx, sy), (mx, my)], False)
            c.drawPath(sl, strokep(INK, 5.6 * u + sw * 1.2))
            c.drawPath(sl, strokep(spec['top_col'], 5.6 * u))
        c.drawPath(poly([(lerp(sx, ex, 0.3), lerp(sy, ey, 0.3)), (ex, ey), (hx, hy)], False), strokep(INK, arm_w))
        if not P.get('nohand_' + key):
            hand_dot(c, spec, hx, hy, u)
        out[s] = (hx, hy)
    return out


def fig_shadow(c, P, legs):
    if P.get('gy') is None:
        return
    u = P['h'] / 90.0
    W = W_of(P)
    xs = [P['x'], W(0, -72)[0]] + [pts[2][0] for _, pts in legs]
    x0, x1 = min(xs) - 8 * u, max(xs) + 8 * u
    sk = P.get('shadow_skew', 6 * u)        # hard midday sun, a little from the left: short shadow pooled to the right
    c.drawOval(skia.Rect.MakeLTRB(x0 + sk, P['gy'] - 3.0 * u, x1 + sk, P['gy'] + 3.0 * u), fillp('#3a2a18', 0.3))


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
        if after_body:
            after_body(c, u)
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
        if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or a is None or b is None or callable(a):
            P[key] = a if k < 0.5 else b
        elif isinstance(a, tuple) and isinstance(b, tuple):
            P[key] = tuple(lerp(p, q, k) for p, q in zip(a, b))
        else:
            P[key] = lerp(a, b, k)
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


def p_crouch(x, g, h, d=1, lean=-12.0, step=0.0, **kw):
    """low backward-dragging crouch: knees bent forward (d), body leaning back (away from d); step 0..1 walks the feet"""
    u = h / 90.0
    a = math.sin(step * math.pi * 2)
    P = dict(h=h, x=x, y=g - 17.0 * u, rot=lean * d, hipw=2.5, f1=(x - d * (7 + 5 * a) * u, g), f2=(x + d * (9 - 5 * a) * u, g),
             k1=(d, -0.4), k2=(d, -0.4), facing=0.55 * d, gy=g, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def p_ride(x, gy, h, d=1, seat=0.78, s_m=1.0, **kw):
    """sitting astride a motorbike seat: hip `seat` m above the ground (s_m = px per m), feet on the pegs, knees forward"""
    u = h / 90.0
    hy = gy - seat * s_m
    P = dict(h=h, x=x, y=hy, rot=0.0, hipw=2.0, f1=(x + d * 9 * u, gy - 0.26 * s_m), f2=(x + d * 11 * u, gy - 0.26 * s_m),
             k1=(d, -0.6), k2=(d, -0.6), facing=0.5 * d, gy=None, legs_front=True, hl=(-15, -31), hr=(15, -31))
    P.update(kw)
    return P


def p_side(x, g, h, head=-1, roll=0.0, **kw):
    """lying on his side across the ground, head toward `head` (-1 left / +1 right), eyes closed. x = hip"""
    u = h / 90.0
    r = 90.0 * head
    P = dict(h=h, x=x, y=g - 12.5 * u, rot=r, hipw=2.5, facing=0.0 + roll, tilt=0.0, expr='out', gy=None, noblink=True,
             hl=(-13, -36), hr=(-12, -27), el=(0.4, -1.0), er=(0.6, 0.6))
    W = W_of(P)
    P['f1'] = W(-4, 2)
    P['f2'] = W(5, -1)
    P['k1'] = rotv(0.3, -1.0, r) if head < 0 else rotv(-0.3, -1.0, r)
    P['k2'] = rotv(1.0, -0.3, r)
    P['f1'] = (P['f1'][0], min(P['f1'][1], g - 2 * u))
    P['f2'] = (P['f2'][0], min(P['f2'][1], g - 2 * u))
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


def screen_glow(c, x, y, r, col, a):
    if a <= 0 or r <= 0:
        return
    p = skia.Paint(AntiAlias=True)
    p.setShader(rad(x, y, r, [hexc(col, a), hexc(col, a * 0.35), hexc(col, 0)], [0, 0.35, 1]))
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)


def shake_cam(cam, amt, T, seed=0):
    if amt <= 0:
        return cam
    return VCam(cam.cx + amt * (7 * math.sin(T * 37 + seed) + 4 * math.sin(T * 61)),
                cam.cy + amt * (6 * math.sin(T * 43 + 1) + 3 * math.sin(T * 71 + seed)), cam.z)


def sun_flare(c, x, y, a=1.0, T=0.0):
    """white-hot midday sun with soft rings (screen space)"""
    if a <= 0:
        return
    glow(c, x, y, 900, '#fffbe6', 0.5 * a)
    glow(c, x, y, 360, '#ffffff', 0.7 * a)
    c.drawCircle(x, y, 80, fillp('#ffffff', a))
    for k in range(12):
        ang = k * 30 + T * 6
        r0, r1 = 105, 210 + 40 * math.sin(T * 2 + k)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        c.drawLine(x + ca * r0, y + sa * r0, x + ca * r1, y + sa * r1, strokep('#fffbe6', 9, 0.3 * a))
    dx, dy = 540 - x, 1150 - y
    for f, r, col, al in ((0.45, 40, '#ffe6a0', 0.16), (0.75, 70, '#bfe8ff', 0.1), (1.1, 26, '#ffd0a0', 0.18)):
        c.drawCircle(x + dx * f, y + dy * f, r, fillp(col, al * a))


def heat_grade(c, a=1.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, [hexc('#fff3d0', 0.18 * a), hexc('#fff0c0', 0.0),
                                                                                 hexc('#ffd890', 0.08 * a)])))


def lamp_on(T, side):
    """alternating crossing lamps, 1 s cycle (TOTAL is a whole number of cycles, so the loop matches)"""
    ph = (T % 1.0) < 0.5
    return ph if side < 0 else not ph


# ------------------------------------------------------------------ props (side view sprites, metres -> px via s)
def motorbike(c, x, gy, s, d=1, T=0.0, col=BIKE_N, spin=0.0, lamp=False, kick=1.0):
    """small step-through motorbike, side view; (x, gy) = ground under the engine; s = px per metre. No plate, no text."""
    c.save()
    c.translate(x, gy)
    c.scale(s * d, s)
    lw = 2.6 / s
    ink = lambda p, col_, w=1.0: draw(c, p, col_, INK, lw * w)
    for wx in (-0.62, 0.62):
        c.drawCircle(wx, -0.29, 0.29, fillp('#1e1e20'))
        c.drawCircle(wx, -0.29, 0.29, strokep(INK, lw))
        c.drawCircle(wx, -0.29, 0.17, fillp('#9aa0a6'))
        c.drawCircle(wx, -0.29, 0.05, fillp('#3a3a3a'))
        for k in range(4):
            a = spin + k * math.pi / 4
            c.drawLine(wx - 0.16 * math.cos(a), -0.29 - 0.16 * math.sin(a), wx + 0.16 * math.cos(a), -0.29 + 0.16 * math.sin(a),
                       strokep('#5a5e62', lw * 0.6))
    # rear body + seat
    ink(smooth_path_([(-0.85, -0.52), (-0.70, -0.70), (-0.10, -0.70), (0.05, -0.55), (-0.15, -0.40), (-0.60, -0.38)]), col)
    ink(rrect(-0.80, -0.82, 0.86, 0.13, 0.06), '#2a2624')
    c.drawCircle(-0.86, -0.60, 0.05, fillp('#e0342c'))                    # tail lamp
    # engine + underbone
    ink(rrect(-0.20, -0.42, 0.40, 0.22, 0.06), '#6a6e72')
    c.drawLine(-0.62, -0.29, -0.05, -0.30, strokep('#3a3a3a', lw * 1.6))
    ink(poly([(0.0, -0.50), (0.42, -0.70), (0.48, -0.58), (0.10, -0.38)]), shade(col, -0.15))
    # leg shield + front
    ink(smooth_path_([(0.36, -0.95), (0.50, -0.92), (0.46, -0.55), (0.30, -0.32), (0.22, -0.40), (0.34, -0.62)]), shade(col, 0.1))
    c.drawLine(0.62, -0.29, 0.47, -1.02, strokep('#4a4e52', lw * 1.8))     # fork
    ink(smooth_path_([(0.42, -0.45), (0.62, -0.62), (0.82, -0.45), (0.62, -0.50)]), col)   # mudguard
    c.drawLine(0.40, -1.08, 0.58, -1.04, strokep('#2a2a2a', lw * 2.2))     # handlebar
    ink(oval(0.62, -0.98, 0.09, 0.07), '#f6f2e0' if not lamp else '#fffbe0')
    # kickstand
    if kick > 0:
        c.drawLine(-0.10, -0.24, -0.22, 0.0, strokep('#3a3a3a', lw * 1.4))
    c.restore()


def smooth_path_(pts):
    from sets import smooth_path
    return smooth_path(pts, True, 0.35)


def bucket_hat(c, x, y, h, rot=0.0, tilt=0.0, col='#c9b27a', head_dx=0.0):
    """soft cotton hat on an upright rig head whose feet-origin is (x, y) (before figure rotation); rot = figure rotation"""
    u = h / 90.0
    R = 15.5 * u
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.translate(head_dx * u, -72 * u)
    c.rotate(tilt)
    sw = max(2.2, u * 1.0)
    crown = skia.Path()
    crown.moveTo(-R * 0.92, -R * 0.42)
    crown.cubicTo(-R * 0.95, -R * 1.38, R * 0.95, -R * 1.38, R * 0.92, -R * 0.42)
    crown.close()
    draw(c, crown, col, INK, sw)
    brim = skia.Path()
    brim.moveTo(-R * 1.32, -R * 0.22)
    brim.cubicTo(-R * 1.0, -R * 0.56, R * 1.0, -R * 0.56, R * 1.32, -R * 0.22)
    brim.cubicTo(R * 0.9, -R * 0.36, -R * 0.9, -R * 0.36, -R * 1.32, -R * 0.22)
    brim.close()
    draw(c, brim, shade(col, -0.12), INK, sw)
    c.drawLine(-R * 0.9, -R * 0.55, R * 0.9, -R * 0.55, strokep(shade(col, -0.3), u * 1.4))
    c.restore()


def hat_on(c, P, col='#c9b27a'):
    """bucket hat on a posed figure P (draw_fig coordinates)"""
    u = P['h'] / 90.0
    c.save()
    c.translate(P['x'], P['y'])
    c.rotate(P.get('rot', 0.0))
    bucket_hat(c, 0, 24 * u, P['h'], 0.0, P.get('tilt', 0.0), col)
    c.restore()


def backpack(c, P, col='#2f6fb0'):
    """small plain school backpack on the boy's back (behind the body, drawn before him)"""
    u = P['h'] / 90.0
    d = 1 if P.get('facing', 0.0) >= 0 else -1
    W = W_of(P)
    x, y = W(-d * 13, -42)
    c.save()
    c.translate(x, y)
    c.rotate(P.get('rot', 0.0))
    draw(c, rrect(-7 * u, -12 * u, 14 * u, 22 * u, 4 * u), col, INK, max(2.0, u))
    draw(c, rrect(-5 * u, 0, 10 * u, 8 * u, 2 * u), shade(col, -0.15), INK, max(1.6, u * 0.7))
    c.restore()


# ------------------------------------------------------------------ 3D level crossing (pinhole over the ground plane)
class Proj:
    """pinhole camera: X lateral (m, + = right of the near rail side), Y up, Z along the track (away from camera)"""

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

    def g(self, X, Z):
        """screen ground point + px-per-metre at (X, Z)"""
        x, y = self.p(X, 0.0, Z)
        return x, y, self.s(X, Z)


P_M = Proj(-5.0, 9.0, -6.0, 0.0, 1300, 400)       # master: high, CCTV-like, beside the crossing (run / drag / pass)
P_H = Proj(-2.6, 1.8, 1.0, 5.0, 1100, 720)       # hook / loop: low beside the rails, looking up the line

RAIL_X = 0.72
TRAIN_X = 1.45          # train body half width
ROAD_Z = (4.0, 9.0)
BAR_X = -3.4            # near barrier line (post at the far end of the road, arm down toward the camera)
DRAW = 'all'            # 'all' | 'train' | 'figs' (overlap check renders masks)
TRAIN_L = 180.0


def LZ(T):
    """distance of the train front along the track (m) at video time T; equal at T=0 and T=TOTAL (loop)"""
    if T < 9.6:
        return 52.0 - 1.6 * T
    if T < 12.45:
        return lerp(36.6, 25.0, (T - 9.6) / 2.85)
    if T < 14.62:
        k = (T - 12.45) / 2.17
        return lerp(25.0, 9.0, k)
    if T < 17.2:
        return 9.0 - 92.0 * (T - 14.62)
    return 999.0


def ground_scene(c, P, T, far_only=False):
    """sky, haze, far tree line, paddy fields, the road across the track; harsh noon light"""
    if DRAW != 'all':
        return
    hy = P.hy
    c.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, hy + 2), fillp(None, 1, shader=lin(0, hy - 1400, 0, hy,
                                                                                        ['#7fb6dc', '#b9daea', '#eef3ea'])))
    # distant hills + tree line (at the horizon)
    pts = [(-3000, hy + 2)]
    for k in range(61):
        x = -3000 + k * 120
        pts.append((x, hy - 34 - 26 * (0.5 + 0.5 * math.sin(x * 0.004 + 1.3)) - 12 * math.sin(x * 0.011)))
    pts.append((4200, hy + 2))
    c.drawPath(poly(pts), fillp('#a9c0c0'))
    for k in range(-60, 90):
        x = k * 50 + 20 * hash01(k, 4)
        r = 10 + 14 * hash01(k, 5)
        c.drawCircle(x, hy - r * 0.5, r, fillp('#6f8f5c'))
    for k in range(-14, 22):      # coconut palms on the skyline
        x = k * 230 + 90 * hash01(k, 7)
        hgt = 50 + 40 * hash01(k, 8)
        c.drawLine(x, hy, x + 6, hy - hgt, strokep('#5e7350', 3))
        for j in range(5):
            a = math.radians(-160 + j * 35)
            c.drawLine(x + 6, hy - hgt, x + 6 + 22 * math.cos(a), hy - hgt + 22 * math.sin(a) + 8, strokep('#5e7f4e', 4))
    c.drawRect(skia.Rect.MakeLTRB(-3000, hy - 4, 4000, hy + 6), fillp('#e8eee2', 0.7))
    # paddy fields
    c.drawRect(skia.Rect.MakeLTRB(-3000, hy, 4000, 6000), fillp(None, 1, shader=lin(0, hy, 0, hy + 900, ['#c9d18e', '#a6bd5c',
                                                                                                         '#94b04c'])))
    D = lambda pth, col, a=1.0: pth is not None and c.drawPath(pth, fillp(col, a))
    for X in (-30, -18, -11, -7.5, 6.5, 10, 16, 26):       # dikes running away from the camera
        D(P.quad(X - 0.25, X + 0.25, P.Z + 1, 600), '#c4c08a', 0.9)
    for Z in (18, 30, 46, 70, 110, 170):                     # cross dikes
        D(P.quad(-60, -4.2, Z, Z + 0.5 + Z * 0.01), '#c4c08a', 0.9)
        D(P.quad(4.2, 60, Z, Z + 0.5 + Z * 0.01), '#c4c08a', 0.9)
    # rice rows (light strokes)
    for k in range(40):
        Z = 8 + k * 4.5
        if Z < P.Z + 2:
            continue
        for X0, X1 in ((-40, -4.5), (4.5, 40)):
            a = P.p(X0, 0, Z)
            b = P.p(X1, 0, Z)
            c.drawLine(a[0], a[1], b[0], b[1], strokep('#86a548', max(0.8, 0.03 * P.s(0, Z)), 0.5))
    # dusty verges along the track + the road
    D(P.quad(-4.2, 4.2, P.Z + 0.5, 700), '#c8b99a')
    D(P.quad(-200, 200, ROAD_Z[0], ROAD_Z[1]), '#8f8c86')
    D(P.quad(-200, 200, ROAD_Z[0], ROAD_Z[0] + 0.12), '#8f887c')
    D(P.quad(-200, 200, ROAD_Z[1] - 0.12, ROAD_Z[1]), '#8f887c')
    for X in (-60, -40, -25, -14, -8, 6, 12, 22, 40):        # worn tyre tracks
        D(P.quad(X, X + 6, 5.6, 5.9), '#a49a88', 0.5)
        D(P.quad(X + 2, X + 8, 7.1, 7.4), '#a49a88', 0.5)


def track(c, P, T, glint=1.0):
    if DRAW != 'all':
        return
    D = lambda pth, col, a=1.0: pth is not None and c.drawPath(pth, fillp(col, a))
    zn = P.Z + 0.4
    D(P.quad(-1.9, 1.9, zn, 900), '#9a948b')
    D(P.quad(-1.9, -1.75, zn, 900), '#86807a')
    D(P.quad(1.75, 1.9, zn, 900), '#86807a')
    # ballast speckle near the camera
    for k in range(260):
        X = -1.85 + 3.7 * hash01(k, 11)
        Z = zn + 40 * hash01(k, 12) ** 1.5
        if ROAD_Z[0] < Z < ROAD_Z[1]:
            continue
        if P.zc(X, Z) < 0.5:
            continue
        x, y = P.p(X, 0.0, Z)
        c.drawCircle(x, y, max(0.7, 0.04 * P.s(X, Z)), fillp(['#7e7870', '#b4aea4', '#6e6a64'][k % 3], 0.8))
    # concrete sleepers
    z = math.floor(zn / 0.62) * 0.62
    sl = []
    while z < 260:
        if not (ROAD_Z[0] - 0.1 < z < ROAD_Z[1]):
            sl.append(z)
        z += 0.62 if z < 60 else 1.24
    for z in reversed(sl):
        D(P.quad(-1.3, 1.3, z, z + 0.24, 0.06), '#c6c0b4')
        D(P.quad(-1.3, 1.3, z, z + 0.05, 0.06), '#8e887e')
    # crossing panels between the rails
    D(P.quad(-1.4, 1.4, ROAD_Z[0], ROAD_Z[1], 0.02), '#a29d95')
    for Zp in (5.25, 6.5, 7.75):
        D(P.quad(-1.4, 1.4, Zp, Zp + 0.04, 0.02), '#86807a')
    # rails
    for X in (-RAIL_X, RAIL_X):
        D(P.quad(X - 0.045, X + 0.045, zn, 900, 0.16), '#6e655c')
        D(P.quad(X - 0.02, X + 0.02, zn, 900, 0.165), '#eceae4', 0.9 * glint)


def telegraph(c, P):
    if DRAW != 'all':
        return
    tops = []
    for k in range(12):
        Z = 14 + k * 26
        X = -4.6
        if P.zc(X, Z) < 1:
            continue
        x0, y0 = P.p(X, 0, Z)
        x1, y1 = P.p(X, 6.5, Z)
        w = max(1.2, 0.18 * P.s(X, Z))
        c.drawLine(x0, y0, x1, y1, strokep('#6a6258', w))
        xa, ya = P.p(X - 0.6, 6.2, Z)
        xb, yb = P.p(X + 0.6, 6.2, Z)
        c.drawLine(xa, ya, xb, yb, strokep('#6a6258', w * 0.7))
        tops.append(((xa, ya), (xb, yb)))
    for (a0, b0), (a1, b1) in zip(tops, tops[1:]):
        c.drawLine(a0[0], a0[1], a1[0], a1[1], strokep('#4a4440', 1.2, 0.7))
        c.drawLine(b0[0], b0[1], b1[0], b1[1], strokep('#4a4440', 1.2, 0.7))


def bushes(c, P, T, side=0):
    """banana plants / shrubs beside the line (static scenery)"""
    if DRAW != 'all':
        return
    items = []
    for k in range(18):
        sgn = -1 if k % 2 else 1
        X = sgn * (5.2 + 4.0 * hash01(k, 21))
        Z = 12 + k * 9 + 6 * hash01(k, 22)
        if sgn < 0 and Z < 12:
            continue
        items.append((P.zc(X, Z), X, Z, k))
    for zc, X, Z, k in sorted(items, reverse=True):
        if zc < 2:
            continue
        x, y = P.p(X, 0, Z)
        s = P.s(X, Z)
        h = (1.6 + 1.2 * hash01(k, 23)) * s
        col = ['#5f8f45', '#6c9a4a', '#4f7f3c'][k % 3]
        if k % 3 == 0:          # banana plant
            c.drawLine(x, y, x, y - h * 0.55, strokep('#7a8a4a', max(1.5, 0.12 * s)))
            for j in range(5):
                a = math.radians(-150 + j * 30 + 4 * math.sin(T * 1.3 + k + j))
                L = h * 0.55
                p = skia.Path()
                p.moveTo(x, y - h * 0.55)
                p.quadTo(x + math.cos(a) * L * 0.6, y - h * 0.55 + math.sin(a) * L * 0.6 - L * 0.25,
                         x + math.cos(a) * L, y - h * 0.55 + math.sin(a) * L + L * 0.25)
                c.drawPath(p, strokep(col, max(2, 0.28 * s)))
        else:
            for j in range(4):
                c.drawCircle(x + (j - 1.5) * 0.35 * s, y - h * 0.3 - 0.2 * s * (j % 2), h * 0.3, fillp(shade(col, 0.06 * j)))


def lamp_post(c, P, X, Z, T, facing=1):
    """crossing post: plain white crossbuck (no lettering) + two alternating red lamps"""
    if DRAW != 'all':
        return
    x0, y0 = P.p(X, 0, Z)
    x1, y1 = P.p(X, 3.1, Z)
    s = P.s(X, Z)
    c.drawLine(x0, y0, x1, y1, strokep(INK, 0.12 * s + 3))
    c.drawLine(x0, y0, x1, y1, strokep('#e8e4dc', 0.12 * s))
    for k in range(4):
        ya = lerp(y0, y1, 0.1 + k * 0.2)
        c.drawLine(x0 - 0.06 * s, ya, x0 + 0.06 * s, ya - 0.08 * s, strokep('#d23a30', 0.06 * s))
    # crossbuck
    cx, cy = P.p(X, 2.75, Z)
    for ang in (35, -35):
        c.save()
        c.translate(cx, cy)
        c.rotate(ang)
        draw(c, rrect(-0.62 * s, -0.09 * s, 1.24 * s, 0.18 * s, 0.03 * s), '#f4f2ec', '#c8322a', max(1.5, 0.035 * s))
        c.restore()
    # lamp housing
    lx, ly = P.p(X, 2.05, Z)
    draw(c, rrect(lx - 0.5 * s, ly - 0.05 * s, 1.0 * s, 0.1 * s, 0.03 * s), '#2a2a2c', INK, max(1, 0.02 * s))
    for sd in (-1, 1):
        px = lx + sd * 0.36 * s
        on = lamp_on(T, sd * facing)
        draw(c, oval(px, ly, 0.17 * s, 0.17 * s), '#1a1a1c', INK, max(1, 0.02 * s))
        c.drawCircle(px, ly, 0.12 * s, fillp('#ff3a2a' if on else '#5a1a16'))
        if on:
            screen_glow(c, px, ly, 0.9 * s, '#ff5a3a', 0.55)
            c.drawCircle(px - 0.03 * s, ly - 0.03 * s, 0.05 * s, fillp('#ffd0c0', 0.9))


def barrier(c, P, X, Zpost, Zend, T, wob=0.0, Y=1.0):
    """counterweighted post + red/white arm (plain stripes) lying from Zpost toward Zend; wob = vertical wobble (m)"""
    if DRAW != 'all':
        return
    s0 = P.s(X, Zpost)
    x0, y0 = P.p(X, 0, Zpost)
    x1, y1 = P.p(X, 1.15, Zpost)
    draw(c, rrect(x0 - 0.16 * s0, y1, 0.32 * s0, y0 - y1, 0.05 * s0), '#d8d4cc', INK, max(1.5, 0.03 * s0))
    draw(c, rrect(x1 - 0.22 * s0, y1 - 0.1 * s0, 0.44 * s0, 0.3 * s0, 0.06 * s0), '#3a3a3c', INK, max(1.5, 0.03 * s0))
    n = 12
    for k in range(n):
        za, zb = lerp(Zpost, Zend, k / n), lerp(Zpost, Zend, (k + 1) / n)
        ya_, yb_ = Y + wob * (k / n) ** 1.5, Y + wob * ((k + 1) / n) ** 1.5
        a, b = P.p(X, ya_, za), P.p(X, yb_, zb)
        w = 0.09 * P.s(X, (za + zb) / 2)
        c.drawLine(a[0], a[1], b[0], b[1], strokep(INK, w + 3, cap='butt'))
        c.drawLine(a[0], a[1], b[0], b[1], strokep('#e8322a' if k % 2 == 0 else '#f6f4f0', w, cap='butt'))
    # small reflectors along the arm
    for k in range(1, 6):
        zz = lerp(Zpost, Zend, k / 6)
        x, y = P.p(X, Y + wob * (k / 6) ** 1.5 - 0.06, zz)
        c.drawCircle(x, y, max(1.0, 0.025 * P.s(X, zz)), fillp('#ff6a4a'))


def train_draw(c, P, lz, T, speed=0.0, sparks=0.0, light=1.0):
    """plain blue/cream diesel train on the track band only: X in [-1.45, 1.45]. No numbers, no logos."""
    if DRAW == 'figs' or lz > 400:
        return
    D = lambda pth, col, a=1.0: pth is not None and c.drawPath(pth, fillp(col, a))
    z0, z1 = lz, lz + TRAIN_L
    Xs = -TRAIN_X
    # roof, side, under-frame
    D(P.quad(-TRAIN_X + 0.15, TRAIN_X - 0.15, z0 + 0.4, z1, 3.95), '#8c9298')
    D(P.wall(Xs, 0.25, 3.9, z0, z1), '#2d5c9c')
    D(P.wall(Xs, 0.25, 0.75, z0, z1), '#1d2c40')
    D(P.wall(Xs, 1.15, 1.45, z0, z1), '#f2e8c8')          # cream band
    D(P.wall(Xs, 3.55, 3.9, z0, z1), '#d9d2bc')
    D(P.wall(-1.3, 0.0, 0.3, z0 + 1.2, z1), '#141414')
    if DRAW == 'all':
        # carriage gaps, windows, doors (ghosted copies along the track = motion blur when moving fast)
        reps = 1 if speed < 5 else 5
        for r in range(reps):
            off = r * min(1.6, speed * 0.012)
            al = 1.0 if reps == 1 else 0.33
            zz = z0 + 18.0
            while zz < z1 and zz < 420:
                if P.zc(Xs, zz + 22) > 0.4:
                    D(P.wall(Xs, 0.25, 3.9, zz - 0.25 + off, zz + 0.25 + off), '#1a2433', al)
                    k = 0
                    while k < 11 and zz + 3.4 + k * 1.75 + off < z1:
                        wz = zz + 2.2 + k * 1.75 + off
                        if (k == 0 or k == 10):
                            D(P.wall(Xs, 0.9, 3.2, wz, wz + 0.9), '#24436e', al)
                        else:
                            D(P.wall(Xs, 2.0, 3.05, wz, wz + 1.15), '#1a2733', al)
                            D(P.wall(Xs, 2.75, 3.0, wz + 0.1, wz + 0.5), '#8fb6d0', al * 0.5)
                        k += 1
                zz += 23.0
            # loco side: grilles + one cab window
            if P.zc(Xs, z0 + 18) > 0.4:
                for g in range(4):
                    D(P.wall(Xs, 1.8, 3.1, z0 + 4 + g * 3 + off, z0 + 5.6 + g * 3 + off), '#22477a', al)
                D(P.wall(Xs, 2.3, 3.2, z0 + 0.8 + off, z0 + 2.2 + off), '#1a2733', al)
    # front face (when ahead of the camera)
    fr = P.front(-TRAIN_X, TRAIN_X, 0.25, 3.9, z0)
    if fr is not None:
        c.drawPath(fr, fillp('#2f60a2'))
        if DRAW == 'all':
            D(P.front(-TRAIN_X, TRAIN_X, 1.15, 1.45, z0), '#f2e8c8')
            D(P.front(-1.1, 1.1, 2.55, 3.45, z0), '#1c2836')
            D(P.front(-1.0, -0.2, 2.65, 3.35, z0), '#3a5a78', 0.6)
            D(P.front(-TRAIN_X, TRAIN_X, 0.25, 0.75, z0), '#1d2c40')
            D(P.front(-0.9, 0.9, 0.0, 0.3, z0 + 0.2), '#e0b030')     # plain yellow buffer beam (no lettering)
            c.drawPath(fr, strokep(INK, max(1.2, 0.03 * P.s(0, z0))))
    # headlights (also in mask mode, they are part of the train)
    if z0 > P.Z + 0.5 and light > 0:
        s = P.s(0, z0)
        for X, Y, r in ((0.0, 3.68, 0.17), (-0.95, 0.95, 0.13), (0.95, 0.95, 0.13)):
            x, y = P.p(X, Y, z0)
            if DRAW == 'all':
                screen_glow(c, x, y, max(40, 2.4 * s) * light, '#fff6d8', 0.55 * light)
            c.drawCircle(x, y, max(2.5, r * s), fillp('#fffbe8'))
    if sparks > 0 and DRAW == 'all' and z0 > P.Z + 1:
        for X in (-0.72, 0.72):
            x, y = P.p(X, 0.15, z0 + 0.8)
            s = P.s(X, z0)
            for k in range(14):
                ph = (T * 3.1 + hash01(k, 31)) % 1.0
                ang = math.radians(200 + 140 * hash01(k, 32) + (X > 0) * 0)
                L = (0.4 + 1.2 * ph) * s * sparks
                c.drawLine(x, y, x + math.cos(ang) * L * (-1 if X < 0 else 1), y - abs(math.sin(ang)) * L * 0.5 + L * ph * 0.3,
                           strokep('#ffc04a', max(1.0, 0.03 * s), 0.9 * (1 - ph)))
            screen_glow(c, x, y, 0.8 * s * sparks, '#ffb040', 0.5)


def tipped_bike(c, P, X, Z, T):
    """Dinh's motorbike tipped over on the road by the near barrier (plain, no plate)"""
    if DRAW != 'all':
        return
    x, y, s = P.g(X, Z)
    c.save()
    c.translate(x, y)
    c.rotate(-8)
    c.scale(1.0, 0.62)
    c.drawOval(skia.Rect.MakeLTRB(-1.0 * s, -0.08 * s, 1.0 * s, 0.12 * s), fillp('#3a2a18', 0.3))
    motorbike(c, 0, 0.1 * s, s, -1, T, BIKE_D, spin=T * 2.0, kick=0)
    c.restore()


def crossing(c, P, cam, T, lz, figs=(), speed=0.0, sparks=0.0, wob=0.0, extra_back=None):
    """the whole level-crossing scene through projection P, 2D camera `cam`. figs: [(X, Z, fn(c))] drawn depth-sorted;
    figures on the track side of the near barrier line are drawn before the near barrier."""
    with vlayer(c, cam, 1.0):
        ground_scene(c, P, T)
        track(c, P, T)
        telegraph(c, P)
        bushes(c, P, T)
        # far-side crossing post + barrier (beyond the track)
        lamp_post(c, P, 4.0, ROAD_Z[1] + 0.9, T, -1)
        barrier(c, P, 3.3, ROAD_Z[0] - 0.2, ROAD_Z[1] - 0.4, T)
        if extra_back:
            extra_back(c)
        train_draw(c, P, lz, T, speed, sparks)
        # near side: lamp post + barrier post at the far edge of the road, arm down toward the camera
        lamp_post(c, P, -4.3, ROAD_Z[1] + 0.5, T, 1)
        back = sorted([f for f in figs if f[0] > BAR_X], key=lambda f: -P.zc(f[0], f[1]))
        front = sorted([f for f in figs if f[0] <= BAR_X], key=lambda f: -P.zc(f[0], f[1]))
        if DRAW != 'train':
            for f in back:
                f[2](c)
        barrier(c, P, BAR_X, ROAD_Z[1] + 0.3, ROAD_Z[0] + 1.0, T, wob)
        tipped_bike(c, P, -4.5, 7.2, T)
        if DRAW != 'train':
            for f in front:
                f[2](c)


# ------------------------------------------------------------------ figures placed in the 3D crossing
DINH_X0, DINH_Z0 = -0.95, 6.3           # hip on the rails at t=0 (head toward the camera side, legs across the near rail)
DINH_X1, DINH_Z1 = -3.25, 3.1           # hip after the drag (well clear of the track band)
H_M = 1.68                               # adult height in metres


def dinh_lying(P, X, Z, T, roll=0.0, raise_=0.0, expr='out'):
    """returns a draw fn: Dinh on his side across the ground at (X, Z) (hip), head toward -X; raise_ lifts his shoulders"""
    def fn(c):
        x, y, s = P.g(X, Z)
        h = H_M * s
        Pd = p_side(x, y, h, head=-1, roll=roll, expr=expr)
        Pd['rot'] = -90 + 38 * raise_
        Pd['y'] = y - (12.5 - 2 * raise_) * h / 90.0
        W = W_of(Pd)
        Pd['f1'] = (W(-4, 2)[0], min(W(-4, 2)[1], y - 2 * h / 90))
        Pd['f2'] = (W(5, -1)[0], min(W(5, -1)[1], y - 2 * h / 90))
        c.drawOval(skia.Rect.MakeLTRB(x - 0.95 * s, y - 0.12 * s, x + 0.7 * s, y + 0.14 * s), fillp('#3a2a18', 0.3))
        draw_fig(c, DINH, Pd, T, mouth=0)
    return fn


# ------------------------------------------------------------------ shot 1: the hook (and the loop landing)
def cam_hook(lt):
    """lt = 0 is the exact loop landing framing; slow ominous push-in from Dinh toward the train"""
    e = ease_io(clamp(lt / 3.4))
    return VCam(lerp(760, 700, e) + 3 * math.sin(lt * 1.1), lerp(885, 850, e) + 2 * math.sin(lt * 0.9), lerp(1.1, 1.32, e))


def hook_view(c, cam, T, lz):
    crossing(c, P_H, cam, T, lz, figs=[(DINH_X0, DINH_Z0, dinh_lying(P_H, DINH_X0, DINH_Z0, T))])
    if DRAW == 'all':
        heat_grade(c, 1.0)
        K.vvignette(c, 0.3)


def sh_hook(c, lt, dur, T):
    hook_view(c, cam_hook(lt), T, LZ(T))
    if DRAW == 'all':
        sun_flare(c, 930, 120, 0.55, T)


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook in the upper band, inset from the right-edge UI"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'A TRAIN', 'WAS COMING…'
    sz = 100
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 700 or sz <= 50:
            break
        sz -= 2
    cx, cy = 460, 270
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
        x, y = 460 - w / 2, 455
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ the motorbike group (side view, any scale)
BK = 0.62               # bike sprite scale vs. the cartoon people (rig legs are short: seat ~ 26u)
HAT = '#c9b27a'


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


def bike_group(c, x, gy, s, T, d=1, nhon=None, boy=None, spin=0.0, kick=0.0, lamp=False):
    """Nhon's motorbike with the grandson on the back seat (and Nhon riding when `nhon` is a dict of pose overrides).
    s = px per metre for the people; returns Nhon's pose (or None)."""
    sb = s * BK
    motorbike(c, x, gy, sb, d, T, BIKE_N, spin, lamp, kick)
    out = None
    if boy is not None:
        hb = 1.45 * s
        Pb = p_ride(x - d * 0.46 * sb, gy, hb, d, seat=0.86, s_m=sb, expr='alarm', facing=0.45 * d)
        Pb['f1'] = (x - d * 0.18 * sb, gy - 0.22 * sb)
        Pb['f2'] = (x - d * 0.12 * sb, gy - 0.22 * sb)
        Pb.update(boy)
        backpack(c, Pb)
        draw_fig(c, BOY, Pb, T, mouth=0)
    if nhon is not None:
        Pn = p_ride(x + d * 0.02 * sb, gy, H_M * s, d, seat=0.84, s_m=sb, expr='calm', facing=0.5 * d)
        Pn['f1'] = (x + d * 0.30 * sb, gy - 0.20 * sb)
        Pn['f2'] = (x + d * 0.36 * sb, gy - 0.20 * sb)
        Pn['hlw'] = (x + d * 0.42 * sb, gy - 1.06 * sb)
        Pn['hrw'] = (x + d * 0.50 * sb, gy - 1.04 * sb)
        Pn['el'] = (d * 0.2, 1.0)
        Pn['er'] = (d * 0.2, 1.0)
        Pn.update(nhon)
        draw_fig(c, NHON, Pn, T)
        hat_on(c, Pn)
        out = Pn
    return out


# ------------------------------------------------------------------ shots 3-4 in the master view (run, drag, pass)
BIKE_X, BIKE_Z = -6.9, 6.7
NHON_STOP = (-6.4, 6.1)                  # where Nhon steps off the bike
DRAG_T0, DRAG_T1 = 12.62, 14.30          # video time of the drag (Dinh fully clear at DRAG_T1)


def boy_fig(P, T, expr='alarm', hands=1.0):
    """grandson on the parked bike behind the barrier (hands to his mouth while alarmed)"""
    def fn(c):
        x, y, s = P.g(BIKE_X, BIKE_Z)
        mouth_h = dict(hl=(lerp(-14, -4, hands), lerp(-30, -61, hands)), hr=(lerp(14, 4, hands), lerp(-30, -61, hands)),
                       el=(-1.0, 0.6), er=(1.0, 0.6), expr=expr, nod=0.0, facing=0.55)
        bike_group(c, x, y, s, T, 1, None, mouth_h, kick=1.0)
    return fn


def nhon_run_pose(P, T):
    """Nhon's path from the bike, under the barrier arm, to Dinh's head (world X, Z) + pose kind"""
    lt = T - 9.6
    if lt < 0.35:
        return NHON_STOP[0], NHON_STOP[1], 'step', lt
    k = clamp((lt - 0.35) / 2.25)
    X = lerp(NHON_STOP[0], DINH_X0 - 1.55, ease_in(clamp(k * 1.3)) * 0.35 + 0.65 * k)
    Z = lerp(NHON_STOP[1], DINH_Z0 + 0.05, k)
    return X, Z, 'run', lt


def nhon_runner(P, T):
    X, Z, kind, lt = nhon_run_pose(P, T)

    def fn(c):
        x, y, s = P.g(X, Z)
        h = H_M * s
        if kind == 'step':
            Pn = p_stand(x, y, h, 1, expr='alarm', facing=0.6, hl=(-10, -40), hr=(20, -44))
        else:
            duck = math.sin(math.pi * clamp((X - (BAR_X - 0.9)) / 1.6)) if BAR_X - 0.9 < X < BAR_X + 0.7 else 0.0
            ph = lt * 13.0
            Pn = run_pose(x, y, h, ph, 1.0, 1, lean=12 + 30 * duck, expr='urgent')
            Pn['y'] += 6 * duck * h / 90.0
            reach = ramp(lt, 1.6, 2.7)
            Pn['hr'] = (lerp(Pn['hr'][0], 26, reach), lerp(Pn['hr'][1], -46, reach))
            Pn['nod'] = 0.3 * duck
            Pn['mouth'] = None
        draw_fig(c, NHON, Pn, T)
        hat_on(c, Pn)
    return X, Z, fn


def drag_k(T):
    return ease_io(clamp((T - DRAG_T0) / (DRAG_T1 - DRAG_T0)))


def dinh_at(T):
    k = drag_k(T)
    return lerp(DINH_X0, DINH_X1, k), lerp(DINH_Z0, DINH_Z1, k)


def dinh_pose(x, y, h, raise_, T):
    """Dinh on the ground at hip (x, y): raise_ 0 = lying on his side (head left), 1 = upper body lifted and leaning back
    against his rescuer (as in a two-handed drag), legs out along the ground, head lolling, eyes closed"""
    u = h / 90.0
    r = lerp(-90.0, -52.0, raise_)
    P = dict(h=h, x=x, y=y - lerp(12.5, 7.0, raise_) * u, rot=r, hipw=2.5, facing=lerp(0.0, 0.3, raise_),
             tilt=lerp(0.0, 26.0, raise_) + 3 * raise_ * math.sin(T * 5), expr='out', gy=None, noblink=True,
             el=(0.4, -1.0), er=(0.6, 0.6))
    W = W_of(P)
    lyf1, lyf2 = W(-4, 2), W(5, -1)
    P['f1'] = (lerp(lyf1[0], x + 24 * u, raise_), min(lerp(lyf1[1], y - 2 * u, raise_), y - 2 * u))
    P['f2'] = (lerp(lyf2[0], x + 27 * u, raise_), min(lerp(lyf2[1], y - 2 * u, raise_), y - 3 * u))
    P['k1'] = (0.0, -1.0)
    P['k2'] = (0.3, -1.0)
    P['hl'] = (-13, -36)
    P['hr'] = (-12, -27)
    if raise_ > 0:
        P['hlw'] = (lerp(W(-13, -36)[0], x - 4 * u, raise_), lerp(W(-13, -36)[1], y - 2 * u, raise_))
        P['hrw'] = (lerp(W(-12, -27)[0], x + 7 * u, raise_), lerp(W(-12, -27)[1], y - 2 * u, raise_))
    return P


def drag_pair(P, T, settle=0.0, shield=0.0):
    """KINDNESS: Nhon behind Dinh, turned toward him and bent over him, both hands gripping under his arms across his chest,
    stepping backward and dragging him side-on toward the lower-left; afterwards he lowers him and kneels at his head,
    leaning over him with a hand on his shoulder (settle / shield) as the train passes"""
    Xd, Zd = dinh_at(T)
    k = drag_k(T)
    moving = 0.0 < k < 1.0
    raise_ = ease_io(ramp(T, DRAG_T0 - 0.4, DRAG_T0)) * (1 - 0.85 * ease_io(ramp(T, DRAG_T1, DRAG_T1 + 0.45)))

    def fn(c):
        x, y, s = P.g(Xd, Zd)
        h = H_M * s
        u = h / 90.0
        Pd = dinh_pose(x, y, h, raise_, T)
        Wd = W_of(Pd)
        chest_a = Wd(-12, -45)          # near-side armpit
        chest_b = Wd(11, -47)           # far-side armpit
        sh = Wd(0, -52)
        head = Wd(0, -72)
        step = (T - DRAG_T0) * 1.9 if moving else 0.0
        hold = raise_ > 0.35
        if hold:
            hx = sh[0] - 21 * u
            Pn = p_crouch(hx, y + 1 * u, h, 1, lean=-6, step=step, expr='strain' if moving else 'urgent', facing=0.55,
                          nod=0.25)
            a_ = math.sin(step * math.pi * 2)
            Pn['f1'] = (hx - (13 + 4 * a_) * u, y + 1 * u)       # planted feet behind him, knees bent, sitting back
            Pn['f2'] = (hx - (1 - 4 * a_) * u, y + 1 * u)
            Pn['k1'] = (1.0, -0.6)
            Pn['k2'] = (1.0, -0.6)
            Pn['hlw'] = (chest_b[0], chest_b[1])
            Pn['hrw'] = (chest_a[0], chest_a[1])
            Pn['el'] = (-0.3, 1.0)
            Pn['er'] = (0.3, 1.0)
        else:
            # kneeling at his head, turned toward him, leaning over him: one hand on his shoulder, the other on his arm
            hx = head[0] - 16 * u
            Pn = p_kneel(hx, y + 1 * u, h, 1, lean=lerp(14, 24, shield), expr='worried', facing=0.55, nod=0.35)
            Pn['hlw'] = Wd(-6, -50)
            Pn['hrw'] = Wd(-10, -40)
            Pn['el'] = (0.2, 1.0)
            Pn['er'] = (0.3, 1.0)
        Pn['reach_l'] = Pn['reach_r'] = 1.12
        # order: Nhon's body, then Dinh (in front of him), then Nhon's arms + hands on top
        draw_fig(c, NHON, Pn, T, arms=False)
        hat_on(c, Pn)
        c.drawOval(skia.Rect.MakeLTRB(x - 1.0 * s, y - 0.12 * s, x + 0.7 * s, y + 0.14 * s), fillp('#3a2a18', 0.3))
        draw_fig(c, DINH, Pd, T, mouth=0)
        fig_arms(c, NHON, Pn)
    return Xd, Zd, fn


def cam_follow(P, X, Z, z, dy=-0.7, dx=0.0):
    x, y = P.p(X + dx, dy if False else 0.0, Z)
    return x, y - 0.75 * P.s(X, Z)


def sh_run(c, lt, dur, T):
    """line 3: Nhon jumps off, ducks under the barrier arm and sprints for Dinh; the grandson stays on the bike, hands to
    his mouth; the train is noticeably bigger up the line. Handheld tracking shot."""
    X, Z, fnN = nhon_runner(P_M, T)
    e = ease_io(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(785, 815, e), lerp(1225, 1215, e), lerp(1.25, 1.33, e)), 0.3, T, 3)
    figs = [(DINH_X0, DINH_Z0, dinh_lying(P_M, DINH_X0, DINH_Z0, T)), (BIKE_X, BIKE_Z, boy_fig(P_M, T, 'alarm', 1.0)),
            (X, Z, fnN)]
    crossing(c, P_M, cam, T, LZ(T), figs)
    if DRAW == 'all':
        heat_grade(c, 1.0)
        K.vvignette(c, 0.3)


def sh_drag(c, lt, dur, T):
    """line 4a: the drag, side-on and moving toward the lower-left; brakes screech, sparks far up the line"""
    Xd, Zd, fn = drag_pair(P_M, T)
    e = ease_io(clamp(lt / dur))
    gx, gy, _ = P_M.g(Xd, Zd)
    cam = shake_cam(VCam(gx - 40 + 20 * e, gy - 150 + 40 * e, lerp(2.0, 1.85, e)), 0.3 + 0.4 * e, T, 5)
    figs = [(BIKE_X, BIKE_Z, boy_fig(P_M, T, 'alarm', 1.0)), (Xd, Zd, fn)]
    crossing(c, P_M, cam, T, LZ(T), figs, sparks=ramp(T, 13.0, 13.4))
    if DRAW == 'all':
        heat_grade(c, 1.0)
        K.vvignette(c, 0.3)


def dust_lines(c, T, a=1.0):
    """wind / dust streaks blowing off the passing train toward the lower-left (screen space)"""
    for k in range(26):
        ph = (T * (1.3 + 0.6 * hash01(k, 41)) + hash01(k, 42)) % 1.0
        x = 1100 - ph * 900 + 300 * hash01(k, 43)
        y = 300 + 1200 * hash01(k, 44) + ph * 260
        L = 60 + 120 * hash01(k, 45)
        c.drawLine(x, y, x - L, y + L * 0.28, strokep('#fff8e8', 3, 0.45 * a * math.sin(ph * math.pi)))
    for k in range(18):
        ph = (T * 0.7 + hash01(k, 46)) % 1.0
        x = 900 - ph * 700 + 260 * hash01(k, 47)
        y = 1200 + 500 * hash01(k, 48)
        c.drawCircle(x, y, 30 + 50 * ph, fillp('#d8c8a8', 0.18 * a * math.sin(ph * math.pi)))


def sh_pass(c, lt, dur, T):
    """line 4b: on "[pause]" a breath of silence, then the train ROARS past along the track band; the two men sit in the
    lower-left foreground, fully clear, with a strip of open ground between them and the train"""
    roar = ramp(lt, 0.1, 0.4) * (1 - ramp(lt, 2.0, 2.4))
    settle = ramp(lt, 0.0, 0.3)
    shield = ramp(lt, 0.1, 0.5)
    Xd, Zd, fn = drag_pair(P_M, T, settle, shield)
    e = ease_out(clamp(lt / dur))
    cam = shake_cam(VCam(lerp(860, 880, e), lerp(1520, 1490, e), lerp(1.45, 1.38, e)), 0.9 * roar, T, 7)
    figs = [(Xd, Zd, fn)]
    lz = LZ(T)
    crossing(c, P_M, cam, T, lz, figs, speed=92.0 if lz < 9 else 0.0)
    if DRAW == 'all':
        dust_lines(c, T, roar)
        heat_grade(c, 1.0)
        K.vvignette(c, 0.3 + 0.1 * roar)


# ------------------------------------------------------------------ 2D side-view sets
def sky_band(c, cam, hy, warm=0.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH * 0.6, [mix('#86bde0', '#f0d8a8', warm * 0.3),
                                                                                    '#c4e0ee', '#eef3ea'])))
    with vlayer(c, cam, 0.3):
        pts = [(-1500, hy + 10)]
        for k in range(41):
            x = -1500 + k * 100
            pts.append((x, hy - 40 - 30 * (0.5 + 0.5 * math.sin(x * 0.0035 + 2.0)) - 10 * math.sin(x * 0.012)))
        pts.append((2600, hy + 10))
        c.drawPath(poly(pts), fillp('#a9c0c0'))
        for k in range(-30, 50):
            x = k * 55 + 20 * hash01(k, 3)
            r = 14 + 16 * hash01(k, 6)
            c.drawCircle(x, hy - r * 0.4, r, fillp('#6f8f5c'))


def palm_tree(c, x, y, h, T, seed=0):
    lean = (hash01(seed, 3) - 0.5) * 0.4
    tx, ty = x + h * lean * 0.6, y - h
    p = skia.Path()
    p.moveTo(x, y)
    p.quadTo(x + h * lean * 0.1, y - h * 0.5, tx, ty)
    c.drawPath(p, strokep(INK, 0.06 * h + 5))
    c.drawPath(p, strokep('#a77b4f', 0.06 * h))
    for k in range(7):
        ang = math.radians(-170 + k * 28 + 5 * math.sin(T * 1.1 + k + seed))
        L = h * 0.42
        ex, ey = tx + math.cos(ang) * L, ty + math.sin(ang) * L * 0.55 + L * 0.3
        leaf = skia.Path()
        leaf.moveTo(tx, ty)
        leaf.quadTo((tx + ex) / 2, (ty + ey) / 2 - L * 0.16, ex, ey)
        leaf.quadTo((tx + ex) / 2, (ty + ey) / 2 + L * 0.04, tx, ty)
        draw(c, leaf, shade('#4f8a45', 0.1 * hash01(seed, k)), INK, 3)


def village_house(c, x, g, w, h, wall='#f0d27a', roof='#b5523a', door='#3f78a8'):
    """plain one-storey village house (no signs, no numbers)"""
    draw(c, rect(x, g - h, w, h), wall, INK, 4)
    p = poly([(x - 30, g - h), (x + w / 2, g - h - h * 0.55), (x + w + 30, g - h)])
    draw(c, p, roof, INK, 4)
    for k in range(1, 7):
        yy = g - h - h * 0.55 * k / 7
        half = (w / 2 + 30) * (1 - k / 7)
        c.drawLine(x + w / 2 - half, yy, x + w / 2 + half, yy, strokep(shade(roof, -0.2), 2))
    draw(c, rect(x + w * 0.12, g - h * 0.72, w * 0.22, h * 0.72), door, INK, 4)
    draw(c, rect(x + w * 0.55, g - h * 0.68, w * 0.3, h * 0.34), '#5a7a8a', INK, 4)
    for k in range(1, 4):
        xx = x + w * 0.55 + w * 0.3 * k / 4
        c.drawLine(xx, g - h * 0.68, xx, g - h * 0.34, strokep(INK, 3))


def road_side_bg(c, cam, T, hy=820, road_top=1240, houses=True):
    """rural road beside the crossing, side view: sky, hills, paddy, houses + palms, the road (foreground)"""
    sky_band(c, cam, hy)
    with vlayer(c, cam, 0.55):
        c.drawRect(skia.Rect.MakeLTRB(-1500, hy, 2600, 2400), fillp(None, 1, shader=lin(0, hy, 0, hy + 500, ['#c9d18e', '#a6bd5c'])))
        for k in range(6):
            yy = hy + 40 + k * 60
            c.drawLine(-1500, yy, 2600, yy, strokep('#c4c08a', 4, 0.8))
        if houses:
            village_house(c, -420, hy + 120, 300, 170)
            village_house(c, 1220, hy + 110, 260, 150, '#f2e2c0', '#a8483a', '#7a5a3a')
            for k, x in enumerate((-150, 120, 980, 1560)):
                palm_tree(c, x, hy + 130, 320 + 60 * hash01(k, 9), T, k + 3)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1500, road_top - 40, 2600, road_top), fillp('#c8b99a'))
        c.drawRect(skia.Rect.MakeLTRB(-1500, road_top, 2600, 3400), fillp(None, 1, shader=lin(0, road_top, 0, road_top + 800,
                                                                                            ['#9a968e', '#8a8680'])))
        c.drawRect(skia.Rect.MakeLTRB(-1500, road_top, 2600, road_top + 10), fillp('#7a766e'))
        for k in range(-20, 40):
            c.drawLine(k * 140, road_top + 300, k * 140 + 70, road_top + 300, strokep('#c8c4b8', 6, 0.5))


def lamp_post2(c, x, g, s, T, on=True):
    """crossing post in 2D (s = px per metre): plain crossbuck, two alternating red lamps"""
    top = g - 3.1 * s
    c.drawLine(x, g, x, top, strokep(INK, 0.12 * s + 5))
    c.drawLine(x, g, x, top, strokep('#e8e4dc', 0.12 * s))
    for k in range(5):
        ya = g - (0.3 + k * 0.5) * s
        c.drawLine(x - 0.06 * s, ya, x + 0.06 * s, ya - 0.08 * s, strokep('#d23a30', 0.06 * s))
    cx, cy = x, g - 2.75 * s
    for ang in (35, -35):
        c.save()
        c.translate(cx, cy)
        c.rotate(ang)
        draw(c, rrect(-0.62 * s, -0.09 * s, 1.24 * s, 0.18 * s, 0.03 * s), '#f4f2ec', '#c8322a', max(2, 0.035 * s))
        c.restore()
    ly = g - 2.05 * s
    draw(c, rrect(x - 0.5 * s, ly - 0.05 * s, 1.0 * s, 0.1 * s, 0.03 * s), '#2a2a2c', INK, 3)
    for sd in (-1, 1):
        px = x + sd * 0.36 * s
        lit = on and lamp_on(T, sd)
        draw(c, oval(px, ly, 0.17 * s, 0.17 * s), '#1a1a1c', INK, 3)
        c.drawCircle(px, ly, 0.12 * s, fillp('#ff3a2a' if lit else '#5a1a16'))
        if lit:
            screen_glow(c, px, ly, 1.0 * s, '#ff5a3a', 0.6)
            c.drawCircle(px - 0.03 * s, ly - 0.03 * s, 0.05 * s, fillp('#ffd0c0', 0.9))


def barrier2(c, x, y, L, s, ang=0.0, d=1):
    """2D barrier: post at (x, ground y), arm pivoting at the post top, length L px, angle ang (deg, + = tip up)"""
    top = y - 1.15 * s
    draw(c, rrect(x - 0.16 * s, top, 0.32 * s, 1.15 * s, 0.05 * s), '#d8d4cc', INK, 4)
    c.save()
    c.translate(x, top + 0.1 * s)
    c.rotate(-ang * d)
    n = 10
    w = 0.12 * s
    draw(c, rrect(-0.5 * s * d if d > 0 else 0, -0.12 * s, 0.5 * s, 0.24 * s, 0.05 * s), '#3a3a3c', INK, 3)
    for k in range(n):
        xa, xb = d * L * k / n, d * L * (k + 1) / n
        c.drawLine(xa, 0, xb, 0, strokep(INK, w + 6, cap='butt'))
        c.drawLine(xa, 0, xb, 0, strokep('#e8322a' if k % 2 == 0 else '#f6f4f0', w, cap='butt'))
    c.restore()
    draw(c, oval(x, top + 0.1 * s, 0.1 * s, 0.1 * s), '#5a5a5c', INK, 3)


def rails2(c, cam, y, T, depth=1.0, x0=-1500, x1=2600, sc=1.0):
    """track seen side-on in the mid-ground: ballast band, sleepers, two rails (horizontal)"""
    with vlayer(c, cam, depth):
        c.drawRect(skia.Rect.MakeLTRB(x0, y - 40 * sc, x1, y + 70 * sc), fillp('#9a948b'))
        for k in range(int((x1 - x0) / (60 * sc))):
            xx = x0 + k * 60 * sc
            c.drawRect(skia.Rect.MakeLTRB(xx, y - 18 * sc, xx + 26 * sc, y + 50 * sc), fillp('#c6c0b4'))
        for yy in (y - 6 * sc, y + 34 * sc):
            c.drawRect(skia.Rect.MakeLTRB(x0, yy - 6 * sc, x1, yy + 6 * sc), fillp('#6e655c'))
            c.drawRect(skia.Rect.MakeLTRB(x0, yy - 6 * sc, x1, yy - 2 * sc), fillp('#eceae4'))


# ------------------------------------------------------------------ shot 2a: the barrier insert
def sh_barrier(c, lt, dur, T):
    """line 2a: the barrier arm still wobbling after the hit, lamps flashing, sun flare; his motorbike on its side, front
    wheel still spinning; beyond the arm, the man on the rails"""
    whip = 1 - ease_out(ramp(lt, 0.0, 0.3))
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(560, 600, e) + 700 * whip, lerp(980, 1000, e), lerp(1.0, 1.12, e))

    def scene():
        road_side_bg(c, cam, T, hy=800, road_top=1180, houses=False)
        rails2(c, cam, 1010, T, 0.8)
        with vlayer(c, cam, 0.8):
            Pd = p_side(640, 1040, 190, head=-1, expr='out')
            Pd['f1'] = (Pd['f1'][0], 1040 - 4)
            Pd['f2'] = (Pd['f2'][0], 1040 - 6)
            c.drawOval(skia.Rect.MakeLTRB(540, 1030, 760, 1048), fillp('#3a2a18', 0.3))
            draw_fig(c, DINH, Pd, T, mouth=0)
            lamp_post2(c, 960, 1170, 120, T)
        with vlayer(c, cam, 1.0):
            wob = 7.0 * math.exp(-lt * 1.6) * math.sin(lt * 15.0 + 0.6) + 1.0
            barrier2(c, 120, 1330, 1100, 170, wob, 1)
            # the motorbike on its side in the foreground, front wheel spinning
            c.save()
            c.translate(250, 1600)
            c.rotate(-6)
            c.scale(1.0, 0.7)
            c.drawOval(skia.Rect.MakeLTRB(-330, -20, 330, 40), fillp('#3a2a18', 0.3))
            motorbike(c, 0, 20, 300, 1, T, BIKE_D, spin=T * 9, kick=0)
            c.restore()
        heat_grade(c, 1.0)
        sun_flare(c, 840, 300, 0.8, T)
        K.vvignette(c, 0.3)
    if whip > 0.02:
        p = skia.Paint()
        p.setImageFilter(skia.ImageFilters.Blur(70 * whip, 0.1, skia.TileMode.kClamp, None, skia.IRect.MakeWH(VW, VH)))
        c.saveLayer(None, p)
        scene()
        c.restore()
    else:
        scene()


# ------------------------------------------------------------------ shot 2b: grandpa and grandson ride up, he sees him
ARR_STOP = 1.25         # local: bike stops at the barrier
ARR_LOOK = 1.55         # local: his head turns toward the tracks
ARR_SNAP = 2.05         # local: snap-zoom onto his face


def arrive_scene(c, cam, T, lt, look_k=None, alarm_k=None):
    road_side_bg(c, cam, T, hy=820, road_top=1240)
    with vlayer(c, cam, 1.0):
        lamp_post2(c, 930, 1250, 150, T)
        k = clamp(lt / ARR_STOP)
        x = lerp(-260, 420, 1 - (1 - k) ** 2.2)
        s = 330.0
        spin = -((1 - (1 - k) ** 2.2) * 680 / 50.0)
        look = ease_io(ramp(lt, ARR_LOOK, ARR_LOOK + 0.35)) if look_k is None else look_k
        alarm = ease_out(ramp(lt, ARR_LOOK + 0.2, ARR_LOOK + 0.45)) if alarm_k is None else alarm_k
        boy_alarm = ramp(lt, ARR_LOOK + 0.5, ARR_LOOK + 0.8)
        nh = dict(facing=lerp(0.5, 0.95, look), tilt=lerp(0, -6, look), expr='alert' if alarm < 0.5 else 'alarm', mouth=0,
                  look=0.4 * alarm)
        by = dict(expr='alert' if boy_alarm < 0.5 else 'alarm', facing=lerp(0.4, 0.8, boy_alarm),
                  hl=(lerp(9, -4, boy_alarm), lerp(-34, -61, boy_alarm)), hr=(lerp(12, 4, boy_alarm), lerp(-36, -61, boy_alarm)),
                  el=(-1.0, 0.6), er=(1.0, 0.6))
        bike_group(c, x, 1300, s, T, 1, nh, by, spin=spin, kick=0, lamp=True)
        barrier2(c, 1180, 1380, 560, 190, 0.0, -1)
    heat_grade(c, 0.9)
    sun_flare(c, 900, 260, 0.45, T)
    K.vvignette(c, 0.3)


def cam_arrive(lt):
    snap = ease_out(ramp(lt, ARR_SNAP, ARR_SNAP + 0.22))
    e = ease_io(clamp(lt / ARR_SNAP))
    face = (lerp(560, 455, snap), lerp(1050, 830, snap))
    return VCam(lerp(lerp(470, 560, e), face[0], snap) + 3 * math.sin(lt * 1.2), lerp(1060, face[1], snap), lerp(lerp(1.05, 1.12, e), 2.7, snap))


def sh_arrive(c, lt, dur, T):
    arrive_scene(c, cam_arrive(lt), T, lt)


# ------------------------------------------------------------------ close-ups after the train has gone
def crossing_close_bg(c, cam, T, dust=0.0, lamps=False):
    road_side_bg(c, cam, T, hy=760, road_top=1220, houses=False)
    rails2(c, cam, 1080, T, 0.8)
    with vlayer(c, cam, 0.8):
        lamp_post2(c, 1060, 1180, 120, T, lamps)
        barrier2(c, 1130, 1250, 640, 150, 0.0, -1)
    if dust > 0:
        with vlayer(c, cam, 0.9):
            for k in range(14):
                ph = (T * 0.25 + hash01(k, 51)) % 1.0
                x = -200 + 1500 * hash01(k, 52) - ph * 160
                y = 1000 + 120 * hash01(k, 53) - ph * 80
                c.drawCircle(x, y, 60 + 120 * ph, fillp('#e2d6bc', 0.22 * dust * math.sin(ph * math.pi)))


def bandage_on(c, P):
    """simple white head bandage on a posed figure (draw_fig coordinates)"""
    u = P['h'] / 90.0
    R = 15.5 * u
    c.save()
    c.translate(P['x'], P['y'])
    c.rotate(P.get('rot', 0.0))
    c.translate(0, (24 - 72) * u + P.get('nod', 0.0) * 1.2 * u)
    c.rotate(P.get('tilt', 0.0))
    head = oval(0, 0, R + 0.4 * u, R + 0.4 * u)
    c.save()
    c.clipPath(head, doAntiAlias=True)
    band = skia.Path()
    band.addRect(skia.Rect.MakeLTRB(-R * 1.2, -R * 0.78, R * 1.2, -R * 0.42))
    c.drawPath(band, fillp('#fbfbf8'))
    c.drawLine(-R * 1.2, -R * 0.78, R * 1.2, -R * 0.78, strokep(INK, u * 0.8))
    c.drawLine(-R * 1.2, -R * 0.42, R * 1.2, -R * 0.42, strokep(INK, u * 0.8))
    for k in range(-3, 4):
        c.drawLine(k * R * 0.3, -R * 0.74, k * R * 0.3 + R * 0.12, -R * 0.46, strokep('#dcdcd6', u * 0.5))
    c.restore()
    c.restore()


def sh_turn(c, lt, dur, T):
    """line 5: quiet. The train is gone (empty track, settling dust). Nhon kneels behind Dinh and gently rolls him from his
    side onto his back, one hand on his shoulder. Slow push-in over Nhon's shoulder."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(520, 560, e), lerp(1160, 1130, e), lerp(1.25, 1.45, e))
    crossing_close_bg(c, cam, T, dust=1.0 - 0.6 * e)
    roll = ease_io(ramp(lt, 0.35, 1.5))
    with vlayer(c, cam, 1.0):
        g = 1420
        hN, hD = 520, 500
        uN, uD = hN / 90.0, hD / 90.0
        # Nhon kneeling behind Dinh (further back = a little higher), leaning over him
        Pn = p_kneel(470, g - 40, hN, 1, lean=lerp(16, 26, roll), expr='worried', facing=0.6, nod=0.4)
        # Dinh on his side, head to the right, facing camera -> rolled onto his back (face up)
        Pd = p_side(520, g, hD, head=1, expr='out')
        Pd['facing'] = lerp(0.0, -0.8, roll)
        Pd['tilt'] = lerp(0.0, -20.0, roll)
        Pd['rot'] = 90 - 6 * roll
        W = W_of(Pd)
        Pd['f1'] = (W(-4, 2)[0], g - 2 * uD)
        Pd['f2'] = (W(5, -1)[0], g - 3 * uD)
        Pd['hl'] = (lerp(-13, 13, roll), -36)
        Pd['hr'] = (lerp(-12, 14, roll), -27)
        Wd = W_of(Pd)
        Pn['hlw'] = Wd(lerp(11, 6, roll), -50)
        Pn['hrw'] = Wd(lerp(10, 3, roll), -32)
        Pn['el'] = (0.2, 1.0)
        Pn['er'] = (0.4, 1.0)
        Pn['reach_l'] = Pn['reach_r'] = 1.12
        draw_fig(c, NHON, Pn, T, arms=False)
        hat_on(c, Pn)
        c.drawOval(skia.Rect.MakeLTRB(330, g - 10, 760, g + 14), fillp('#3a2a18', 0.3))
        draw_fig(c, DINH, Pd, T, mouth=0)
        fig_arms(c, NHON, Pn)
    heat_grade(c, 0.8)
    K.vvignette(c, 0.4)


def recog_figs(c, T, lt, stun_k, hand_k, cradle=0.0):
    """the recognition close-up (screen coords at zoom 1): Dinh on his back along the bottom, head left, face up, eyes closed;
    Nhon kneeling just behind him, turned toward him and leaning over his face"""
    hD, hN = 900, 1100
    uD, uN = hD / 90.0, hN / 90.0
    hx, hy = 340, 1060                       # Dinh's head centre
    Pd = dict(h=hD, x=hx + 48 * uD, y=hy, rot=-90.0, hipw=2.5, facing=0.55, tilt=34 + 4 * cradle, expr='out', gy=None,
              noblink=True, el=(0.0, 1.0), er=(0.0, 1.0))
    Pd['f1'] = (Pd['x'] + 27 * uD, hy + 10 * uD)
    Pd['f2'] = (Pd['x'] + 30 * uD, hy + 6 * uD)
    Pd['k1'] = (0.3, -1.0)
    Pd['k2'] = (0.3, -1.0)
    lean = 24 - 4 * cradle
    rot = -lean
    hdx, hdy = rotv(0, -48 * uN, rot)
    head_t = (575, 590)
    hip = (head_t[0] - hdx, head_t[1] - hdy)
    # kneeling just behind Dinh: shins/feet tucked behind his body (hidden by it), nothing tangles under the caption
    Pn = dict(h=hN, x=hip[0], y=hip[1], rot=rot, hipw=2.0, f2=(hip[0] - 4 * uN, hip[1] + 4 * uN), k2=(-0.3, -1.0),
              f1=(hip[0] + 4 * uN, hip[1] + 4 * uN), k1=(0.3, -1.0), facing=-0.6, nod=0.55, gy=None,
              tilt=6 - 3 * stun_k * (1 - hand_k))
    if hand_k >= 0.5:
        Pn['expr'] = 'moved' if cradle < 0.5 else 'tender'
    elif stun_k > 0.3:
        Pn['expr'] = 'stunned'
    else:
        Pn['expr'] = 'worried'
    WN = W_of(Pn)
    Wd = W_of(Pd)
    chin = WN(-2, -57)
    rest = WN(8, -34)
    shoulder = Wd(10, -55)
    near = (lerp(lerp(rest[0], chin[0], stun_k), shoulder[0], hand_k), lerp(lerp(rest[1], chin[1], stun_k), shoulder[1], hand_k))
    Pn['hrw'] = near
    Pn['hlw'] = Wd(-4, -40)                 # far hand on the ground behind him (hidden by his body)
    Pn['el'] = (-0.6, 1.0)
    Pn['er'] = (1.0, 0.4)
    Pn['reach_l'] = Pn['reach_r'] = 1.15
    draw_fig(c, NHON, Pn, T, arms=False)
    hat_on(c, Pn)
    fig_arms(c, NHON, Pn, sides=(-1,))
    draw_fig(c, DINH, Pd, T, mouth=0, arms=False)   # his arms lie along his sides, hidden
    fig_arms(c, NHON, Pn, sides=(1,))
    return Pn, Pd


def sh_recog(c, lt, dur, T):
    """line 6, the emotional peak: close on Nhon's face as he recognises his old friend; stunned, a hand to his chin, then it
    rests on Dinh's chest; Dinh's face peaceful, eyes closed, no blood. Slow push-in. Nhon speaks (ovals only)."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(545, 540, e) + 2 * math.sin(T * 0.7), lerp(945, 935, e), lerp(1.16, 1.3, e))
    crossing_close_bg(c, cam, T, dust=0.3)
    stun = ease_out(ramp(lt, 0.0, 0.45))
    hand = ease_io(ramp(lt, 1.35, 2.1))
    with vlayer(c, cam, 1.0):
        recog_figs(c, T, lt, stun, hand)
    heat_grade(c, 0.6)
    tint(c, '#ffe9c0', 0.06)
    K.vvignette(c, 0.45)


def sh_memory(c, lt, dur, T):
    """line 7: a warm memory flash (sepia vignette): on a village path Dinh, a bag on his shoulder, waves goodbye and walks
    off down the road while Nhon waves back; then back at the crossing, Nhon cradling his friend's head. Gentle drift."""
    MEM_END = 0.0                       # memory flash cut (reviewer): hold the tender crossing shot instead
    if lt < MEM_END:
        e = lt / MEM_END
        cam = VCam(lerp(520, 600, e), 1030, 1.05)
        road_side_bg(c, cam, T, hy=820, road_top=1240)
        with vlayer(c, cam, 1.0):
            walk = ease_in(ramp(lt, 0.7, MEM_END)) * 0.6 + 0.4 * ramp(lt, 0.7, MEM_END)
            xd = lerp(600, 1050, walk)
            wave_d = math.sin(T * 9) * 6 * (1 - ramp(lt, 1.3, 1.6))
            Pd = p_stand(xd, 1330, 460, 1, expr='warm', facing=lerp(-0.6, 0.6, ramp(lt, 0.9, 1.2)))
            if walk > 0.02:
                Pd['f1'] = (xd - 10 + 14 * math.sin(lt * 8), 1330)
                Pd['f2'] = (xd + 10 - 14 * math.sin(lt * 8), 1330)
            Pd['hl'] = (-12 + wave_d * 0.0, -78 + wave_d) if lt < 1.3 else (-15, -31)
            Pd['hr'] = (9, -50)
            # bag over the shoulder: strap + bag at the hip
            draw_fig(c, DINH, Pd, T, mouth=0)
            W = W_of(Pd)
            a, b = W(-8, -54), W(12, -30)
            c.drawLine(a[0], a[1], b[0], b[1], strokep('#5a3a22', 7))
            draw(c, rrect(b[0] - 30, b[1] - 18, 70, 52, 10), '#8a6a3a', INK, 4)
            wave_n = math.sin(T * 8 + 1) * 6
            Pn = p_stand(260, 1330, 470, 1, expr='warm', facing=0.6, hr=(14, -80 + wave_n), hl=(-15, -31))
            draw_fig(c, NHON, Pn, T, mouth=0)
            hat_on(c, Pn)
        # sepia memory grade + soft vignette
        p = skia.Paint()
        p.setColor(hexc('#d9b98a', 0.35))
        p.setBlendMode(skia.BlendMode.kColor)
        c.drawRect(skia.Rect.MakeWH(VW, VH), p)
        tint(c, '#fff4e0', 0.12)
        K.vvignette(c, 0.7)
        a = ramp(lt, 0.0, 0.3) * (1 - ramp(lt, MEM_END - 0.35, MEM_END))
        tint(c, '#fffaf0', 0.7 * (1 - a))
        return
    lt2 = lt - MEM_END
    e = ease_io(clamp(lt2 / (dur - MEM_END)))
    cam = VCam(lerp(560, 530, e) + 2 * math.sin(T * 0.6), lerp(945, 940, e), lerp(1.3, 1.38, e))
    crossing_close_bg(c, cam, T, dust=0.15)
    with vlayer(c, cam, 1.0):
        recog_figs(c, T, 3.0, 0.0, 1.0, cradle=1.0)
    heat_grade(c, 0.5)
    tint(c, '#ffe9c0', 0.08)
    K.vvignette(c, 0.45)


# ------------------------------------------------------------------ shot 8: Dinh alone in a hospital bed
FLOOR = 1640
BED_X = 600
HB = 800
UB = HB / 90.0
D_BED = (600, 1640)


def room_bg(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#d7e9e4'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, -400, 2000, FLOOR), fillp(None, 1, shader=lin(0, 200, 0, FLOOR, ['#e6f0ea', '#d2e4dc'])))
        c.drawRect(skia.Rect.MakeLTRB(-900, FLOOR - 70, 2000, FLOOR), fillp('#bcd3cc'))
        c.drawRect(skia.Rect.MakeLTRB(-900, FLOOR, 2000, 2800), fillp(None, 1, shader=lin(0, FLOOR, 0, 2200, ['#c9c0ae', '#b2a894'])))
        # window with soft daylight and a palm outside (no signage)
        wx, wy, ww, wh = 760, 420, 420, 600
        draw(c, rrect(wx - 16, wy - 16, ww + 32, wh + 32, 8), '#f4f4ef', INK, 3)
        c.drawRect(skia.Rect.MakeLTRB(wx, wy, wx + ww, wy + wh), fillp(None, 1, shader=lin(0, wy, 0, wy + wh, ['#a9d8f0', '#e6f4f6'])))
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(wx, wy, wx + ww, wy + wh))
        palm_tree(c, wx + 300, wy + wh + 40, 520, T, 5)
        c.restore()
        c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokep('#f4f4ef', 10))
        c.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, strokep('#f4f4ef', 10))
        glow(c, wx + ww / 2, wy + wh / 2, 700, '#fff6dc', 0.35)
        # light rays across the room
        for k in range(3):
            p = poly([(wx + 40 + k * 120, wy + 20), (wx + 140 + k * 120, wy + 20), (wx - 600 + k * 160, FLOOR + 200),
                      (wx - 760 + k * 160, FLOOR + 200)])
            c.drawPath(p, fillp('#fffbe8', 0.12))


def bed_back(c):
    x = BED_X
    draw(c, rrect(x - 250, 930, 500, 560, 22), '#c8ccd0', INK, 3)
    c.drawRect(skia.Rect.MakeLTRB(x - 230, 950, x + 230, 965), fillp('#e2e5e8'))
    draw(c, rrect(x - 175, 1030, 350, 230, 80), '#ffffff', INK, 3)
    c.drawPath(smooth_path_open([(x - 120, 1080), (x, 1060), (x + 120, 1080)]), strokep('#dfe4e8', 4))


def smooth_path_open(pts):
    from sets import smooth_path
    return smooth_path(pts, False)


def bed_front(c, T):
    x = BED_X
    blanket = smooth_path_([(x - 300, 1600), (x - 296, 1440), (x - 230, 1405), (x - 60, 1396 + 2 * math.sin(T * 2.1)),
                            (x + 90, 1392), (x + 240, 1404), (x + 300, 1440), (x + 304, 1600)])
    draw(c, blanket, '#9cc3d8', INK, 3)
    c.drawPath(smooth_path_open([(x - 220, 1470), (x - 60, 1452), (x + 120, 1462)]), strokep('#86b0c6', 5))
    c.drawPath(smooth_path_open([(x - 160, 1540), (x + 20, 1528), (x + 200, 1536)]), strokep('#86b0c6', 5))
    draw(c, rrect(x - 310, 1596, 620, 26, 8), '#8a9299', INK, 3)
    for k in (-300, 284):
        c.drawRect(skia.Rect.MakeLTRB(x + k, 1620, x + k + 16, FLOOR + 30), fillp('#8a9299'))
        c.drawCircle(x + k + 8, FLOOR + 32, 12, fillp('#3a3e44'))


def shoulder_w(x, g, h, rot, s, ly=-52.0):
    u = h / 90.0
    vx, vy = rotv(s * 11.5 * u, ly * u, rot)
    return x + vx, g + vy


def joined_arm(c, spec, sx, sy, tx, ty, u, pref, L=13.2):
    (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, L * u, L * u, pref)
    if spec.get('top') == 'tee':
        mx, my = lerp(sx, ex, 0.45), lerp(sy, ey, 0.45)
        sw = clamp(u * 1.05, 2.2, 5.0)
        c.drawPath(poly([(sx, sy), (mx, my)], False), strokep(INK, 5.6 * u + sw * 1.2))
        c.drawPath(poly([(sx, sy), (mx, my)], False), strokep(spec['top_col'], 5.6 * u))
    c.drawPath(poly([(lerp(sx, ex, 0.3), lerp(sy, ey, 0.3)), (ex, ey), (hx, hy)], False), strokep(INK, clamp(u * 1.25, 2.0, 6.5)))
    hand_dot(c, spec, hx, hy, u)
    return hx, hy


def sh_hosp(c, lt, dur, T):
    """line 8: soft daylight; Dinh propped up in bed, alone, a white bandage round his head; he opens his eyes, weak smile,
    hand pressed to his heart, looking off toward camera-left. Gentle push-in. Mouth moves (small ovals)."""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(600, 585, e) + 2 * math.sin(T * 0.8), lerp(1090, 1060, e), lerp(1.08, 1.22, e))
    room_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        bed_back(c)
        x, g = D_BED
        u = UB
        rot = -4.0
        opened = ramp(lt, 0.15, 0.45)
        st = dict(legs='none', shadow=False, lhand=None, rhand=None, rot=rot, facing=-0.12,
                  expr='weaksmile' if opened > 0.5 else 'out', tilt=-6, mouth=mouth_of(DINH, T), nod=0.1, bob=True)
        draw_person(c, DINH, x, g, HB, st, T)
        bandage_on(c, dict(h=HB, x=x, y=g - 24 * u, rot=rot, tilt=-6, nod=0.1))
        # right arm resting on the blanket; left hand pressed to his heart
        sr = shoulder_w(x, g, HB, rot, 1)
        joined_arm(c, DINH, sr[0], sr[1], x + 17 * u, g - 24 * u, u, (1.0, 0.3))
        sl = shoulder_w(x, g, HB, rot, -1)
        heart = (x + 4 * u, g - 46 * u + 0.6 * u * math.sin(T * 2))
        joined_arm(c, DINH, sl[0], sl[1], heart[0], heart[1], u, (-1.0, 0.8))
        bed_front(c, T)
    K.vvignette(c, 0.35)


# ------------------------------------------------------------------ shot 9: the honour (plain medal, no text)
def medal(c, x, y, s, swing=0.0):
    """plain gold star on a short red/yellow ribbon (no text, no emblem)"""
    c.save()
    c.translate(x, y)
    c.rotate(swing)
    draw(c, poly([(-0.5 * s, 0), (0.5 * s, 0), (0.42 * s, 1.0 * s), (-0.42 * s, 1.0 * s)]), '#d23a2e', INK, max(2, 0.06 * s))
    c.drawRect(skia.Rect.MakeLTRB(-0.12 * s, 0, 0.12 * s, 1.0 * s), fillp('#f2c230'))
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = (0.62 if k % 2 == 0 else 0.27) * s
        pts.append((math.cos(a) * r, 1.62 * s + math.sin(a) * r))
    draw(c, poly(pts), '#f2c230', INK, max(2, 0.06 * s))
    c.drawPath(poly([(p[0] * 0.45, 1.62 * s + (p[1] - 1.62 * s) * 0.45) for p in pts]), fillp('#ffe27a'))
    c.drawCircle(-0.18 * s, 1.45 * s, 0.07 * s, fillp('#ffffff', 0.8))
    c.restore()


def hall_bg(c, cam, T):
    """plain hall: warm wall, a plain deep-red curtain backdrop (no flags, no lettering), potted plants, wood floor"""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#efe3c8'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-900, -600, 2000, 1500), fillp('#f1e4c6'))
        c.drawRect(skia.Rect.MakeLTRB(-120, 180, 1200, 1500), fillp('#a8282a'))
        for k in range(14):
            xx = -120 + k * 95
            c.drawLine(xx, 180, xx + 10, 1500, strokep('#8a1e22', 8, 0.7))
        c.drawRect(skia.Rect.MakeLTRB(-140, 150, 1220, 210), fillp('#d9a83a'))
        for xx in (-260, 1340):
            draw(c, poly([(xx - 70, 1500), (xx + 70, 1500), (xx + 55, 1380), (xx - 55, 1380)]), '#b8743a', INK, 4)
            for j in range(7):
                a = math.radians(-160 + j * 23)
                c.drawLine(xx, 1380, xx + math.cos(a) * 170, 1380 + math.sin(a) * 210, strokep('#4f8a45', 22))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-900, 1500, 2000, 3000), fillp(None, 1, shader=lin(0, 1500, 0, 2100, ['#b58a5a', '#9a7048'])))
        for k in range(12):
            c.drawLine(-900, 1500 + k * k * 6, 2000, 1500 + k * k * 6, strokep('#8a6040', 2, 0.6))
        glow(c, 540, 600, 900, '#fff2d0', 0.25)


def guest(c, spec, x, g, h, T, clap=1.0, face=0.0):
    u = h / 90.0
    ph = math.sin(T * 10 + spec['seed']) if clap > 0 else -1
    d = 5 * u * (0.5 + 0.5 * ph) * clap
    st = dict(facing=face, expr='smile', lhand=(-6 - d / u * 0 - 2, -40), rhand=(6 + 2, -40), noblink=False)
    st['lhand'] = (-(3 + d / u), -42)
    st['rhand'] = ((3 + d / u), -42)
    draw_person(c, spec, x, g, h, st, T)


def sh_medal(c, lt, dur, T):
    """line 9: a simple indoor ceremony: an official pins a plain star medal on Nhon's shirt; Nhon a little embarrassed,
    scratching the back of his head; polite applause. Slight push. (No visit to the hospital is shown.)"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(540, 560, e) + 2 * math.sin(T * 0.9), lerp(1000, 960, e), lerp(1.0, 1.1, e))
    hall_bg(c, cam, T)
    with vlayer(c, cam, 0.95):
        pass                                    # bystanders dropped (were cut off at the frame edges)
    with vlayer(c, cam, 1.0):
        g = 1560
        hN = 700
        uN = hN / 90.0
        xn, xo = 400, 720
        pin = 1 - ease_io(ramp(lt, 1.9, 2.4))            # official's hands at the medal, then he steps back to shake hands
        shy = ease_io(ramp(lt, 1.5, 2.1))
        # Nhon (no hat indoors), turned toward the official, a little bashful
        Pn = p_stand(xn, g, hN, 1, expr='shy', facing=0.45, nod=0.25 + 0.2 * shy, tilt=-4 * shy)
        Pn['hr'] = (14, -30)
        Pn['hl'] = (lerp(-14, -13, shy), lerp(-30, -80, shy))
        Pn['el'] = (-1.0, -0.2)
        Pn['mouth'] = 0
        draw_fig(c, NHON, Pn, T, mouth=0)
        mx, my = W_of(Pn)(5, -50)
        if lt > 0.9:
            medal(c, mx, my, 5.0 * uN, 4 * math.sin(T * 3) * math.exp(-(lt - 0.9) * 2))
        # the official, plain dark suit, no badges
        xo2 = xo + 40 * (1 - pin)
        Po = p_stand(xo2, g, 690, -1, expr='smile', facing=-0.5)
        uo = 690 / 90.0
        if pin > 0.02:
            tgt = ((mx - xo2) / uo, (my + 2 * uN - g) / uo + 24.2)
            Po['hl'] = (tgt[0] - 3, tgt[1])
            Po['hr'] = (tgt[0] + 2, tgt[1] - 4)
        else:
            Po['hl'] = (-14, -30)
            Po['hr'] = (-12, -30)
        Po['h'] = 690
        draw_fig(c, OFFICIAL, Po, T, mouth=0)
        if lt <= 0.9 and pin > 0.5:
            hx, hy = W_of(Po)(Po['hl'][0], Po['hl'][1])
            medal(c, hx - 12, hy - 10, 5.0 * uN, 0)
    K.vvignette(c, 0.35)
    tint(c, '#fff0d0', 0.05)


# ------------------------------------------------------------------ shot 10: home, modest
def home_bg(c, cam, T):
    sky_band(c, cam, 860, warm=0.3)
    with vlayer(c, cam, 0.6):
        c.drawRect(skia.Rect.MakeLTRB(-1500, 860, 2600, 2400), fillp(None, 1, shader=lin(0, 860, 0, 1400, ['#c9d18e', '#a6bd5c'])))
        palm_tree(c, -80, 1000, 420, T, 11)
        palm_tree(c, 1220, 980, 380, T, 12)
    with vlayer(c, cam, 0.85):
        village_house(c, 120, 1420, 820, 520)
        # bougainvillea over the door side
        for k in range(26):
            xx = 80 + 220 * hash01(k, 61)
            yy = 900 + 260 * hash01(k, 62)
            c.drawCircle(xx, yy, 26 + 20 * hash01(k, 63), fillp(['#d94a8a', '#e86aa0', '#4f8a45'][k % 3]))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1500, 1420, 2600, 3000), fillp(None, 1, shader=lin(0, 1420, 0, 2000, ['#d6c6a2', '#c2b08a'])))
        for k in range(30):
            c.drawCircle(-200 + 1500 * hash01(k, 64), 1500 + 400 * hash01(k, 65), 4 + 4 * hash01(k, 66), fillp('#b09e7a'))


def home_figs(c, T, lt, shrug_amt=1.0):
    g = 1560
    hN, hB = 680, 560
    xn, xb = 470, 760
    # parked motorbike behind them (on its stand)
    motorbike(c, 640, g - 60, 300, -1, T, BIKE_N, 0.0, False, 1.0)
    shrug = math.sin(math.pi * ramp(lt, 0.6, 1.5)) * shrug_amt
    Pb = p_stand(xb, g, hB, -1, expr='warm', facing=-0.5, look=1.0)
    backpack(c, Pb)
    Pn = p_stand(xn, g, hN, 1, expr='humble', facing=0.35, tilt=-5 * shrug + 2)
    uN = hN / 90.0
    uB = hB / 90.0
    hy = -30 + 3 * shrug
    Pn['hl'] = (-17, hy - 2 * shrug)
    shoulder_b = W_of(Pb)(-11, -38)
    Pn['hrw'] = (shoulder_b[0] - 2 * uB, shoulder_b[1] + 2 * uB)
    Pn['er'] = (0.2, 1.0)
    Pn['reach_r'] = 1.1
    draw_fig(c, BOY, Pb, T, mouth=0)
    draw_fig(c, NHON, Pn, T, arms=False)
    hat_on(c, Pn)
    mx, my = W_of(Pn)(5, -50)
    medal(c, mx, my, 5.0 * uN, 3 * math.sin(T * 2.2))
    fig_arms(c, NHON, Pn)
    return Pn


def sh_home(c, lt, dur, T, dim=0.0):
    """line 10: outside his home by the motorbike, medal on his chest, grandson beside him looking up; a small shrug and a
    modest smile, his hand on the boy's shoulder. Two-shot, slight drift."""
    cam = vcam(lt, 4.0, (560, 1080, 1.05), (540, 1060, 1.12), 'lin', 0.4, 9)
    home_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        home_figs(c, T, lt)
    heat_grade(c, 0.5)
    K.vvignette(c, 0.3)
    if dim > 0:
        tint(c, '#fffbea', dim)


# ------------------------------------------------------------------ shot 11: the loop back into frame 1
T_LOOP = 35.55
L_GLARE = 0.45          # local: white glare peak (home -> crossing)
L_POV = 2.95            # local: cut to his POV (the hook framing)


def sh_loop(c, lt, dur, T):
    """line 11: the warm scene dissolves into the glaring sun; back at the barrier he turns his head toward the tracks...
    cut to his POV: the man on the rails, the train far up the line - an accelerating push-in that lands exactly on frame 1"""
    if lt < L_GLARE:
        k = lt / L_GLARE
        sh_home(c, T - 31.62, 4.0, T, dim=0.0)
        sun_flare(c, 900, 260, ease_in(k), T)
        tint(c, '#fffbea', ease_in(k) * 0.95)
        return
    if lt < L_POV:
        la = (T - (T_LOOP + L_GLARE)) * 0.95             # bike rolls in again and stops
        look = ease_io(ramp(T, 36.75, 37.15))
        alarm = ease_out(ramp(T, 37.05, 37.3))
        push = ease_in(ramp(T, 37.9, T_LOOP + L_POV))
        base = cam_arrive(min(la, 1.6))
        cam = VCam(lerp(base.cx, 470, push), lerp(base.cy, 800, push), lerp(base.z, 1.9, push))
        arrive_scene(c, cam, T, la, look, alarm)
        if lt < L_GLARE + 0.35:
            tint(c, '#fffbea', 0.95 * (1 - ease_out((lt - L_GLARE) / 0.35)))
        return
    k = clamp((lt - L_POV) / (dur - L_POV))
    e = ease_in(k)
    c0 = cam_hook(0.0)
    cam = VCam(lerp(790, c0.cx, e), lerp(905, c0.cy, e), lerp(1.0, c0.z, e))
    lz = 52.0 + 1.6 * (TOTAL - T)
    hook_view(c, cam, T, lz)
    if DRAW == 'all':
        sun_flare(c, 930, 120, 0.55, T)
        if k < 0.1:
            tint(c, '#ffffff', 0.7 * (1 - k / 0.1))


# ------------------------------------------------------------------ shot list
SHOTS = [
    (0.0, 3.40, sh_hook), (3.40, 6.30, sh_barrier), (6.30, 9.60, sh_arrive), (9.60, 12.45, sh_run), (12.45, 14.62, sh_drag),
    (14.62, 17.10, sh_pass), (17.10, 18.95, sh_turn), (18.95, 22.35, sh_recog), (22.35, 25.65, sh_memory),
    (25.65, 27.95, sh_hosp), (27.95, 31.62, sh_medal), (31.62, T_LOOP, sh_home), (T_LOOP, 999, sh_loop),
]
CUTS = [s_[0] for s_ in SHOTS[1:]]
CROSSING_SHOTS = (sh_hook, sh_run, sh_drag, sh_pass)


def frame(c, T):
    for a, b, fn in SHOTS:
        if a <= T < b:
            break
    b = min(b, TOTAL)
    if DRAW != 'all':
        # mask passes for the overlap check: only shots that show the train
        if fn in CROSSING_SHOTS or (fn is sh_loop and T - a >= L_POV):
            c.save()
            fn(c, T - a, b - a, T)
            c.restore()
        return
    c.save()
    fn(c, T - a, b - a, T)
    c.restore()
    draw_true_story(c, T)
    draw_hook(c, T)
    K.draw_caption(c, V.caps, T, COLORS, maxw=716)


def overlap_check(step=1):
    """render train-only and figures-only alpha masks for every frame that shows the train; report any frame where they
    touch, and the smallest pixel gap while the train is passing (14.62-17.1 s)"""
    global DRAW
    from scipy.ndimage import binary_dilation
    surf = skia.Surface(VW, VH)
    c = surf.getCanvas()
    bad, gaps = [], []
    for fi in range(0, NF, step):
        T = fi / K.FPS
        masks = []
        for mode in ('train', 'figs'):
            DRAW = mode
            c.clear(skia.Color(0, 0, 0, 0))
            frame(c, T)
            a = surf.makeImageSnapshot().toarray()[:, :, 3] > 8
            masks.append(a)
        DRAW = 'all'
        tm, fm = masks
        if not tm.any() or not fm.any():
            continue
        if (tm & fm).any():
            bad.append((round(T, 2), int((tm & fm).sum())))
        if 14.62 <= T < 17.1:
            g = 0
            d = fm.copy()
            while g < 60 and not (d & tm).any():
                d = binary_dilation(d, iterations=4)
                g += 4
            gaps.append((round(T, 2), g))
    DRAW = 'all'
    return bad, gaps


# ------------------------------------------------------------------ audio
def sfx(n):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(2026)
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

    def ding(f0=1180.0, g=0.05):
        """electronic crossing bell: bright inharmonic strike, quick decay"""
        t = t_(0.45)
        x = (np.sin(2 * np.pi * f0 * t) + 0.55 * np.sin(2 * np.pi * f0 * 2.76 * t) * np.exp(-t * 18) +
             0.35 * np.sin(2 * np.pi * f0 * 1.51 * t)) * np.exp(-t * 7.5)
        x[:48] *= np.linspace(0, 1, 48)
        return norm(x) * g

    def horn(d=1.2, g=0.12):
        """two-tone diesel horn chord (synth)"""
        t = t_(d)
        x = np.zeros_like(t)
        for f in (277.0, 349.0, 415.0):
            ph = 2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 5.5 * t)
            x += np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph) * 0.2
        x = lp(x, 1600)
        env = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.18)
        return norm(x) * env * g

    def whoosh(d=0.3, g=0.03):
        t = t_(d)
        return norm(bp(rng.standard_normal(len(t)), 500, 4500)) * np.sin(np.pi * t / d) ** 2 * g

    def heartbeat(g=0.16):
        t = t_(0.5)
        b1 = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22)
        b2 = np.sin(2 * np.pi * 48 * t) * np.exp(-np.clip(t - 0.18, 0, None) * 26) * (t > 0.18)
        return norm(b1 + 0.7 * b2) * g

    def step(g=0.05):
        t = t_(0.09)
        x = bp(rng.standard_normal(len(t)), 700, 5000) * np.exp(-t * 55) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 60) * 0.4
        return x * g

    def chirp(f0, g=0.01):
        t = t_(0.12)
        return np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(np.pi * t / 0.12)) / SR) * np.sin(np.pi * t / 0.12) * g

    def claps(d, rate=10.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        for _ in range(int(d * rate)):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    def pluck(f0=392.0, d=0.8, g=0.04):
        N = int(SR / f0)
        buf = rng.uniform(-1, 1, N)
        out = np.zeros(int(d * SR))
        for i in range(len(out)):
            out[i] = buf[i % N]
            buf[i % N] = 0.996 * 0.5 * (buf[i % N] + buf[(i + 1) % N])
        return norm(out) * g * np.exp(-np.arange(len(out)) / SR * 4)

    # --- crossing bell: one ding per lamp change (every 0.5 s); same level at both loop ends; silent once the train is gone
    bell = np.zeros(n)
    for k in range(int(TOTAL * 2) + 1):
        K.place(bell, ding(1180.0 if k % 2 == 0 else 1050.0, 1.0), k * 0.5)
    bl = env_at([(0, 0.045), (3.4, 0.045), (3.42, 0.06), (6.3, 0.06), (6.32, 0.04), (9.6, 0.04), (14.6, 0.04), (14.75, 0.01),
                 (16.9, 0.01), (17.1, 0.0), (36.0, 0.0), (36.1, 0.035), (38.5, 0.04), (TOTAL, 0.045)])
    fx += bell * uniform_filter1d(bl, int(0.04 * SR))
    # --- train rumble: rises as it approaches (a function of its distance, so both loop ends match), peaks as it passes
    lzs = np.array([LZ(t) if t < 17.2 else (52.0 + 1.6 * (TOTAL - t) if t >= T_LOOP + L_POV - 0.4 else 999.0)
                    for t in np.arange(0, TOTAL, 0.01)])
    lvl_lz = np.clip(6.0 / np.maximum(lzs, 6.0), 0, 1) ** 1.2
    lvl = np.interp(tt, np.arange(len(lzs)) * 0.01, lvl_lz)
    lvl = np.where((tt > 14.7) & (tt < 16.9), 1.0, lvl) * np.where((tt > 16.6) & (tt < 17.6), np.clip((17.6 - tt) / 1.0, 0, 1), 1)
    rum = norm(lp(np.random.default_rng(5).standard_normal(n), 140)) * 0.7 + 0.25 * np.sin(2 * np.pi * 38 * tt)
    lvl = lvl * np.where((tt > 9.6) & (tt < 12.4), 10 ** (-2 / 20), 1.0)         # ~2 dB under line 3
    fx += norm(rum) * uniform_filter1d(lvl, int(0.1 * SR)) * 0.16
    # --- horns: the hook (t=0, also lands after "saw..." when the Short loops), during line 3, a long blast while braking
    K.place(fx, horn(1.3, 0.10), 0.03)
    K.place(fx, horn(0.8, 0.07), 10.25)
    K.place(fx, horn(1.7, 0.11), 13.05)
    # --- brake screech + sparks under the drag
    t = t_(2.2)
    f = 3100 + 380 * np.sin(2 * np.pi * 2.9 * t) + 140 * np.sin(2 * np.pi * 13 * t)
    scr = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    scr = scr * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.7 * t))) + 0.3 * norm(bp(rng.standard_normal(len(t)), 2500, 6000))
    K.place(fx, fade(norm(scr) * 0.03, 0.5, 0.4), 12.95)
    # --- the pass: a beat of silence on "[pause]", then the roar: whoosh + carriage clatter
    t = t_(2.3)
    roar = norm(bp(rng.standard_normal(len(t)), 120, 3000)) * 0.8 + 0.4 * norm(lp(rng.standard_normal(len(t)), 200))
    K.place(fx, fade(norm(roar) * 0.16, 0.06, 0.8), 14.72)
    K.place(fx, whoosh(0.7, 0.10), 14.62)
    for k in range(40):
        tc = 14.78 + k * 0.055 + 0.012 * math.sin(k)
        if tc > 16.9:
            break
        tk = t_(0.1)
        clack = (np.sin(2 * np.pi * 90 * tk) * np.exp(-tk * 40) + 0.5 * norm(bp(rng.standard_normal(len(tk)), 600, 3000)) *
                 np.exp(-tk * 60))
        K.place(fx, clack * (0.10 if k % 2 == 0 else 0.07), tc)
    for k in range(5):           # a few receding clacks
        tk = t_(0.1)
        K.place(fx, np.sin(2 * np.pi * 90 * tk) * np.exp(-tk * 40) * 0.05 * (1 - k / 5), 16.95 + k * 0.22)
    # --- motorbike idle (arrival + loop), kickstand clunk, footsteps on gravel, cloth drag
    putt = np.sign(np.sin(2 * np.pi * 26 * tt)) * 0.5 + np.sin(2 * np.pi * 52 * tt)
    putt = norm(lp(putt + 0.4 * np.random.default_rng(9).standard_normal(n), 420))
    ml = env_at([(0, 0), (6.3, 0.0), (6.5, 0.05), (7.6, 0.035), (9.5, 0.03), (9.9, 0.012), (12.4, 0.01), (12.6, 0.0),
                 (36.0, 0.0), (36.2, 0.04), (37.4, 0.028), (38.5, 0.02), (38.6, 0.0), (TOTAL, 0.0)])
    fx += putt * ml
    tk = t_(0.12)
    K.place(fx, (np.sin(2 * np.pi * 180 * tk) * np.exp(-tk * 50) + bp(rng.standard_normal(len(tk)), 1500, 5000) * np.exp(-tk * 70))
            * 0.06, 9.68)
    for k in range(9):
        K.place(fx, step(0.06), 9.95 + k * 0.27)
    for k in range(6):
        t = t_(0.28)
        K.place(fx, fade(norm(bp(rng.standard_normal(len(t)), 400, 2500)) * 0.025, 0.06, 0.12), 12.62 + k * 0.3)
    # --- heartbeat under the hook and the loop landing
    for t0 in (0.0, 0.8):
        K.place(fx, heartbeat(0.14), t0)
    for t0 in (TOTAL - 1.6, TOTAL - 0.8):
        K.place(fx, heartbeat(0.14), t0)
    # --- quiet after: settling, a soft chime into the memory
    K.place(fx, pluck(392.0, 1.2, 0.03), 22.4)
    K.place(fx, pluck(523.3, 1.0, 0.025), 22.62)
    # --- hospital room tone + distant birds; hall applause; village birds
    room = norm(bp(np.random.default_rng(8).standard_normal(n), 150, 900)) * 0.006
    rl = np.where((tt >= 25.65) & (tt < 27.95), 1.0, 0.0)
    fx += room * uniform_filter1d(rl, int(0.1 * SR))
    for t0 in (25.9, 26.6, 27.3):
        K.place(fx, chirp(2800, 0.006), t0)
    K.place(fx, fade(claps(2.2, 12, 0.05), 0.3, 0.8), 29.3)
    for k in range(10):
        K.place(fx, chirp(2600 + 600 * hash01(k, 71), 0.007), 31.8 + k * 0.38 + 0.1 * hash01(k, 72))
    # --- cut whooshes
    for tc in CUTS:
        if tc in (14.62, T_LOOP):
            continue
        K.place(fx, whoosh(0.3, 0.022), tc - 0.15)
    K.place(fx, whoosh(0.5, 0.035), T_LOOP + L_POV - 0.25)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-4 suspense (track bars 16-20: lines 1-4) + one more suspense bar (track 17-18, the drag) -> 5-8.5 tender
    # (track 4-7.5: lines 5-8) -> 8.5-10.5 lift (track 20-22: lines 9-10) -> 10.5-12 the bars just before track bar 16 (line
    # 11), so the loop back to bar 0 continues the track seamlessly into the suspense.
    segs = [(16 * B, 20 * B), (17 * B, 18 * B), (4 * B, 7.5 * B), (20 * B, 22 * B), (14.5 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.2, fade_out=0.01)
    tt = np.arange(n) / K.SR
    # suspense is quieter than the rest: lift it (same lift at both loop ends); dip under the roar; near silence on line 5
    g_db = 5.0 * (np.clip((16.9 - tt) / 1.0, 0, 1) + np.clip((tt - 38.0) / 2.0, 0, 1))
    g_db += np.interp(tt, [0, 14.5, 14.8, 16.8, 17.2, 18.9, 21.0, TOTAL], [0, 0, -8, -8, -16, -14, 0, 0])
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
    elif mode == 'overlap':
        bad, gaps = overlap_check(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
        print('train/figure overlaps:', bad or 'none')
        print('min gap while passing (px, capped 60):', min(g for _, g in gaps) if gaps else None)
    elif mode == 'still':
        outdir = os.environ.get('OSA_STILLS', os.path.join(WORK, 'frames'))
        ps = K.stills(frame, [float(t) for t in sys.argv[2:]], outdir)
        K.contact(ps, os.path.join(WORK, 'contact_%s.png' % sys.argv[2]))
        print('\n'.join(ps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=2, tmpdir=WORK)
        print('rendered', OUT_MP4)
