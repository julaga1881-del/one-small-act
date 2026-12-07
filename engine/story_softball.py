"""Short: "The Softball Carry" (2026-12-softball-carry). Ellensburg, Wash., 26 April 2008: Western Oregon's Sara Tucholsky
hits her first home run, misses first, turns back and her knee gives out. Central Washington's Mallory Holtman (first base)
and Liz Wallace (shortstop) carry her round the bases, lowering her to touch each one with her good (left) leg.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_softball.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. Plain jerseys (no numbers, letters or logos),
plain fence, no scoreboard, no signs, no phones (2008), umpire without badge text.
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
STORY = os.path.join(REPO, 'stories', '2026-12-softball-carry')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-softball-carry-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/c788ad25-32c9-5501-b195-4a7779485482/scratchpad/softball/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 43.633 s (192 kHz mono); speech onsets re-measured in the wav, all within ~30 ms of timing.json.
# Tail so the video is 44.1667 s = 53 beats at 72 BPM (13.25 bars): the music loop stays on the beat.
B = 10 / 3
TOTAL_TARGET = 53 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 43.633208)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """re-time / re-chunk a few captions to the measured phrase onsets"""
    keep = [cp for cp in V.caps if not (12.4 < cp["start"] < 17.6 or 21.5 < cp['start'] < 26.7 or 26.7 < cp['start'] < 29.6
                                       or 29.6 < cp['start'] < 32.8 or 34.0 < cp['start'] < 34.5)]
    add = [
        dict(text='Then rival first baseman', start=12.52, end=13.62, speaker='NARRATOR'),
        dict(text='Mallory Holtman', start=13.62, end=14.62, speaker='NARRATOR'),
        dict(text='asked the umpire:', start=14.62, end=16.06, speaker='NARRATOR'),
        dict(text='could she and her', start=16.06, end=16.80, speaker='NARRATOR'),
        dict(text='teammates help?', start=16.80, end=17.66, speaker='NARRATOR'),
        dict(text='OK,', start=21.58, end=22.44, speaker='MALLORY'),
        dict(text="we're going to drop", start=22.44, end=23.16, speaker='MALLORY'),
        dict(text='you down gently.', start=23.16, end=24.22, speaker='MALLORY'),
        dict(text='OK,', start=24.23, end=25.30, speaker='SARA'),
        dict(text='thank you very much.', start=25.30, end=26.65, speaker='SARA'),
        dict(text='At each base,', start=26.79, end=28.12, speaker='NARRATOR'),
        dict(text='they lowered her to touch it.', start=28.12, end=29.55, speaker='NARRATOR'),
        dict(text='You deserve it;', start=29.63, end=31.00, speaker='MALLORY'),
        dict(text='you hit it over the fence.', start=31.00, end=32.72, speaker='MALLORY'),
        dict(text="Central Washington's", start=35.24, end=36.16, speaker='NARRATOR'),
    ]
    caps = sorted(keep + add, key=lambda cp: cp['start'])
    for cp in caps:
        cp['end'] = min(cp['end'], TOTAL - 0.05)
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'MALLORY': '#ffd2d8', 'SARA': '#ffe2b0', 'LIZ': '#cfe3ff'}

# ------------------------------------------------------------------ cast
WOU_RED = '#d8342c'
CWU_CRIMSON = '#8f1c2c'
SARA = dict(name='sara', skin='#efc6a2', hair='pony', hair_col='#b98a4e', top='tee', top_col=WOU_RED, pants='#ecebe6',
            shoes='#202020', seed=81, helmet='#9a1f1a')
MALLORY = dict(name='mallory', skin='#e8bf9a', hair='pony', hair_col='#4a2e1c', top='tee', top_col=CWU_CRIMSON,
               pants='#1d1d22', shoes='#202020', seed=82)
LIZ = dict(name='liz', skin='#f0caa6', hair='bun', hair_col='#d8b56a', top='tee', top_col=CWU_CRIMSON, pants='#1d1d22',
           shoes='#202020', seed=83)
UMP = dict(name='ump', skin='#e0b08a', hair='short', hair_col='#b8b4ae', cap='#14161c', top='jumper', top_col='#1f2530',
           full_sleeve=True, pants='#55585f', shoes='#151515', seed=84)
COACH = dict(name='coach', skin='#c99470', hair='short', hair_col='#2a2420', cap='#b02a24', top='jumper', top_col='#c0322b',
             full_sleeve=True, pants='#3a3d46', shoes='#151515', seed=85)
WOU_LOOKS = [('#e8c09a', 'pony', '#3a2414'), ('#c99470', 'bun', '#1f1712'), ('#f0cfae', 'long', '#c9963a'),
             ('#8a5a3c', 'bun', '#1f1712'), ('#e9bf98', 'pony', '#7a4a26')]
CWU_LOOKS = [('#e2b088', 'pony', '#2a1f19'), ('#f0cfae', 'pony', '#a0632c'), ('#b57c56', 'bun', '#1f1712')]


def team_spec(team, i):
    if team == 'wou':
        sk, hr, hc = WOU_LOOKS[i % len(WOU_LOOKS)]
        return dict(name='wou%d' % i, skin=sk, hair=hr, hair_col=hc, top='tee', top_col=WOU_RED, pants='#ecebe6',
                    shoes='#202020', seed=90 + i)
    sk, hr, hc = CWU_LOOKS[i % len(CWU_LOOKS)]
    return dict(name='cwu%d' % i, skin=sk, hair=hr, hair_col=hc, top='tee', top_col=CWU_CRIMSON, pants='#1d1d22',
                shoes='#202020', seed=100 + i)


SPECS = {'sara': SARA, 'mallory': MALLORY, 'liz': LIZ, 'ump': UMP, 'coach': COACH}
SPK = {'sara': 'SARA', 'mallory': 'MALLORY', 'liz': 'LIZ'}
rig.EXPR['pain'] = (16, 0.5, 'squint', 'teeth')
rig.EXPR['wince'] = (14, 0.4, 'soft', 'flat')
rig.EXPR['grateful'] = (12, 0.6, 'soft', 'smile')
rig.EXPR['steady'] = (2, 0.2, 'dot', 'smile0')
rig.EXPR['calm'] = (4, 0.4, 'soft', 'smile0')


# ------------------------------------------------------------------ limb helpers (joined, explicit elbows / knees)
def ik_pick(sx, sy, tx, ty, l1, l2, pref):
    """2-bone IK; of the two solutions take the joint lying furthest along pref (dx, dy)"""
    best = None
    for bend in (1, -1):
        (ex, ey), (hx, hy) = rig.ik(sx, sy, tx, ty, l1, l2, bend)
        sc = (ex - (sx + tx) / 2) * pref[0] + (ey - (sy + ty) / 2) * pref[1]
        if best is None or sc > best[0]:
            best = (sc, (ex, ey), (hx, hy))
    return best[1], best[2]


def limb(c, spec, x, y, u, side, hand, elbow=None, sleeve=True, draw_hand=True):
    """rig-style arm (thin ink line, tee sleeve, mitten hand) from the rig shoulder of `side` to hand (u, relative to the
    feet origin x, y). The elbow is explicit or IK'd outward, so arms never break near the body. Returns hand pos."""
    sw = clamp(u * 1.05, 2.2, 5.0)
    arm_w = clamp(u * 1.25, 2.0, 6.5)
    sx, sy = x + side * 11.5 * u, y - 52 * u
    tx, ty = x + hand[0] * u, y + hand[1] * u
    if elbow is None:
        up = ty < sy - 2 * u
        (ex, ey), (hx, hy) = ik_pick(sx, sy, tx, ty, 13.2 * u, 13.2 * u, (side, 0.6 if not up else 0.2))
    else:
        ex, ey = x + elbow[0] * u, y + elbow[1] * u
        hx, hy = tx, ty
    top = spec['top']
    if sleeve and top == 'tee':
        draw(c, oval(x + side * 12.5 * u, y - 51 * u, 3.6 * u, 3.6 * u), spec['top_col'], INK, sw * 0.7)
    if spec.get('full_sleeve'):
        pth = poly([(sx, sy), (ex, ey), (hx, hy)], False)
        c.drawPath(pth, strokep(INK, 5.2 * u + sw * 1.4))
        c.drawPath(pth, strokep(spec['top_col'], 5.2 * u))
    else:
        c.drawPath(poly([(sx, sy), (ex, ey), (hx, hy)], False), strokep(INK, arm_w))
    if draw_hand:
        hand_dot(c, spec, hx, hy, u)
    return hx, hy


def hand_dot(c, spec, hx, hy, u):
    sw = clamp(u * 1.05, 2.2, 5.0)
    c.drawCircle(hx, hy, 3.0 * u, fillp(spec['skin']))
    c.drawCircle(hx, hy, 3.0 * u, strokep(INK, sw * 0.8))


def leg_draw(c, spec, pts, u, d=1):
    sw = clamp(u * 1.05, 2.2, 5.0)
    p = poly(pts, False)
    c.drawPath(p, strokep(INK, 4.2 * u + sw * 1.6))
    c.drawPath(p, strokep(spec['pants'], 4.2 * u))
    fx, fy = pts[-1]
    draw(c, oval(fx + 1.5 * u * d, fy - 0.8 * u, 4.2 * u, 2.3 * u), spec['shoes'], INK, sw * 0.8)


def legs_front(c, spec, x, y, u, drop=0.0, phase=None, amp=0.0, spread=6.5, face=0.0, shadow=True):
    """front-view legs (feet on the ground line y) for a body lowered by `drop` (px): knees bend outward"""
    if shadow:
        c.drawOval(skia.Rect.MakeLTRB(x - 17 * u, y - 3.0 * u, x + 19 * u, y + 3.0 * u), fillp('#000000', 0.22))
    hip_y = y + drop - 24 * u
    for s, off in ((-1, 0.0), (1, math.pi)):
        lift = max(0.0, math.sin(phase + off)) * amp * u if phase is not None else 0.0
        hip = (x + s * 5 * u, hip_y)
        foot = (x + s * spread * u, y - lift)
        knee, _ = ik_pick(hip[0], hip[1], foot[0], foot[1], 12.6 * u, 12.6 * u, (s, 0.0))
        leg_draw(c, spec, [hip, knee, foot], u, d=(1 if face > 0.1 else -1 if face < -0.1 else s))


def head_frame(c, spec, x, y, h, st, T):
    """apply the rig's head transform (after c.save()); returns facing"""
    u = h / 90.0
    seed = spec.get('seed', 0)
    face = st.get('facing', 0.0)
    c.translate(x, y)
    if st.get('flip'):
        c.scale(-1, 1)
        face = -face
    if st.get('rot'):
        c.rotate(st['rot'])
    breath = math.sin(T * 2.1 + seed) * 0.6 if st.get('bob', True) else 0
    c.translate(0, breath * u * 0.4 + (10 * u if st.get('legs') == 'kneel' else 0))
    tilt = st.get('tilt', 0.0) + (math.sin(T * 7.0 + seed) * 2.0 if st.get('mouth') else 0.0)
    c.translate(0, -72 * u + st.get('nod', 0.0) * 1.2 * u)
    c.rotate(tilt)
    return face


def helmet(c, spec, x, y, h, st, T):
    """plain batting helmet (no decal): dome, double ear flaps, short brim"""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    col = spec['helmet']
    c.save()
    face = head_frame(c, spec, x, y, h, st, T)
    R = 15.5 * u
    fx = face * 4.2 * u
    flaps = (-1, 1) if abs(face) < 0.15 else ((1,) if face < 0 else (-1,))
    for s in flaps:
        fr = 0.22 if len(flaps) == 2 else 0.3
        draw(c, rrect(s * R * 0.98 - R * fr, -R * 0.36, R * fr * 2, R * 0.62, R * fr), shade(col, -0.08), INK, sw * 0.9)
    p = skia.Path()
    p.moveTo(-R * 1.08, -R * 0.12)
    p.cubicTo(-R * 1.14, -R * 1.42, R * 1.14, -R * 1.42, R * 1.08, -R * 0.12)
    p.cubicTo(R * 0.8, -R * 0.42, R * 0.3, -R * 0.5, 0, -R * 0.5)
    p.cubicTo(-R * 0.3, -R * 0.5, -R * 0.8, -R * 0.42, -R * 1.08, -R * 0.12)
    p.close()
    draw(c, p, col, INK, sw)
    c.drawArc(skia.Rect.MakeLTRB(-R * 0.75, -R * 1.12, R * 0.35, -R * 0.45), 200, 70, False, strokep('#ffffff', u * 1.5, 0.45))
    c.drawPath(smooth_path([(-R * 0.55 + fx, -R * 0.5), (fx, -R * 0.62), (R * 0.55 + fx, -R * 0.5)], False),
               strokep(shade(col, -0.35), u * 2.0))
    c.restore()


def person(c, who, x, y, h, T, arms=None, mouth_ok=True, **st):
    """rig person with optional explicit arms {side: (hand_u, elbow_u|None)} (u, relative to feet origin)"""
    s = SPECS[who] if isinstance(who, str) else who
    spk = SPK.get(s['name'])
    if spk and mouth_ok:
        st.setdefault('mouth', V.mouth(spk, T))
    arms = arms or {}
    for side in arms:
        st['lhand' if side < 0 else 'rhand'] = None
    draw_person(c, s, x, y, h, st, T)
    if s.get('helmet'):
        helmet(c, s, x, y, h, st, T)
    u = h / 90.0
    out = {}
    for side, (hand, elbow) in arms.items():
        out[side] = limb(c, s, x, y, u, side, hand, elbow)
    return out


def mitt(c, x, y, u, ang=0.0):
    """plain brown first-baseman's mitt"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    sw = clamp(u * 1.05, 2.2, 5.0)
    draw(c, smooth_path([(-4.5 * u, 3 * u), (-5.5 * u, -3 * u), (-3 * u, -7.5 * u), (2 * u, -8 * u), (5 * u, -5 * u),
                         (5.5 * u, 1 * u), (3 * u, 5.5 * u), (-2 * u, 6 * u)]), '#8a5a2b', INK, sw)
    draw(c, oval(-5.2 * u, 1 * u, 2.2 * u, 3.4 * u), '#7a4d24', INK, sw * 0.8)
    c.drawArc(skia.Rect.MakeLTRB(-2.5 * u, -5 * u, 3.5 * u, 3 * u), 200, 140, False, strokep('#5a3518', u * 0.7))
    for k in range(3):
        c.drawLine(-1 * u + k * 1.6 * u, -7.6 * u, -0.6 * u + k * 1.6 * u, -6 * u, strokep('#e8d8b0', u * 0.5))
    c.restore()


def ump_mask(c, x, y, u):
    sw = clamp(u * 1.05, 2.2, 5.0)
    draw(c, rrect(x - 4.5 * u, y - 2 * u, 9 * u, 11 * u, 3 * u), '#2a2c30', INK, sw)
    for k in range(3):
        c.drawLine(x - 3.5 * u, y + 1 * u + k * 2.6 * u, x + 3.5 * u, y + 1 * u + k * 2.6 * u, strokep('#6a6e76', u * 0.8))
    c.drawLine(x, y - 1.5 * u, x, y + 8.5 * u, strokep('#6a6e76', u * 0.8))


# ------------------------------------------------------------------ crowd
SPEC_COLS = ['#7c6a8e', '#4f6b8a', '#8a5a4a', '#5f7a5a', '#9a7a4a', '#c8463c', '#a0555a', '#3f5f6a', '#8f1c2c', '#d9c9a0']
SKINS = ['#e8c09a', '#c99470', '#8a5a3c', '#f0cfae', '#b57c56']


def fan(c, x, y, s, T, seed, mode='idle', haze=0.0):
    """seated spectator, waist up (legs hidden by the plank in front): waist at (x, y); s = px per unit"""
    col = mix(SPEC_COLS[seed % len(SPEC_COLS)], '#c9d6dc', haze)
    sk = mix(SKINS[(seed * 7) % len(SKINS)], '#c9d6dc', haze * 0.8)
    bob = math.sin(T * 2.5 + seed) * 0.5 * s
    if mode == 'stand':
        bob -= 6 * s
    c.drawPath(rrect(x - 11 * s, y - 34 * s + bob, 22 * s, 36 * s, 8 * s), fillp(col))
    hy = y - 44 * s + bob
    c.drawCircle(x, hy, 9.5 * s, fillp(sk))
    if seed % 3 == 0:
        c.drawArc(skia.Rect.MakeLTRB(x - 10 * s, hy - 10.5 * s, x + 10 * s, hy + 4 * s), 180, 180, True,
                  fillp(mix(SPEC_COLS[(seed + 3) % len(SPEC_COLS)], '#c9d6dc', haze)))
    else:
        c.drawArc(skia.Rect.MakeLTRB(x - 10 * s, hy - 10.5 * s, x + 10 * s, hy + 2 * s), 180, 180, True,
                  fillp(mix(['#2a1f19', '#6a4a32', '#c9963a', '#1f1712'][seed % 4], '#c9d6dc', haze)))
    ph = T * 9 + seed * 1.7
    for k in (-1, 1):
        sx, sy = x + k * 10 * s, y - 28 * s + bob
        if mode in ('clap', 'stand'):
            kk = 0.5 + 0.5 * math.sin(ph * 1.2)
            hx, hy2 = x + k * (2 + 5 * kk) * s, y - 34 * s + bob
        elif mode == 'gasp' and seed % 2 == 0:
            hx, hy2 = x + k * 4 * s, y - 44 * s + bob
        else:
            hx, hy2 = x + k * 12 * s, y - 6 * s + bob
        c.drawLine(sx, sy, hx, hy2, strokep(col, 5 * s))
        c.drawCircle(hx, hy2, 3 * s, fillp(sk))


def bleachers(c, x0, x1, base, T, rows=5, row_h=44, depth_step=22, s=1.0, mode='idle', seed=0, haze=0.0, fill=0.8):
    """aluminium bleachers seen from the field: rows step up and back; a small crowd seated (no signs)"""
    top = base - rows * row_h
    draw(c, poly([(x0, base), (x0 + rows * depth_step * 0.6, top - 10), (x1 - rows * depth_step * 0.6, top - 10), (x1, base)]),
         mix('#5d646c', '#c9d6dc', haze), None, 0)
    for r in range(rows - 1, -1, -1):
        y = base - r * row_h
        xa, xb = x0 + r * depth_step * 0.6, x1 - r * depth_step * 0.6
        n = int((xb - xa) / (26 * s))
        for k in range(n):
            sd = seed * 131 + r * 37 + k
            if hash01(sd, 3) > fill:
                continue
            fx = xa + (k + 0.5) * (xb - xa) / n + 6 * s * (hash01(sd, 4) - 0.5)
            fan(c, fx, y - 6 * s, s * 0.95, T, sd, mode, haze)
        c.drawRect(skia.Rect.MakeLTRB(xa - 6, y - 8 * s, xb + 6, y), fillp(mix('#c3cad0', '#dfe8ea', haze)))
        c.drawRect(skia.Rect.MakeLTRB(xa - 6, y, xb + 6, y + 4 * s), fillp(mix('#7d858d', '#c9d6dc', haze)))
    for xx in (x0 + 10, (x0 + x1) / 2, x1 - 10):
        c.drawLine(xx, base, xx, base + 40, strokep(mix('#7d858d', '#c9d6dc', haze), 6))


# ------------------------------------------------------------------ field pieces
def base_bag(c, x, y, s=1.0):
    """plain white base bag on the dirt (top face at about y)"""
    w, d, th = 74 * s, 22 * s, 10 * s
    c.drawOval(skia.Rect.MakeLTRB(x - w * 0.62, y + 4 * s, x + w * 0.62, y + d + 10 * s), fillp('#000000', 0.18))
    top = poly([(x - w / 2 + 8 * s, y - d / 2), (x + w / 2 + 8 * s, y - d / 2), (x + w / 2 - 8 * s, y + d / 2), (x - w / 2 - 8 * s, y + d / 2)])
    front = poly([(x - w / 2 - 8 * s, y + d / 2), (x + w / 2 - 8 * s, y + d / 2), (x + w / 2 - 8 * s, y + d / 2 + th),
                  (x - w / 2 - 8 * s, y + d / 2 + th)])
    draw(c, front, '#cfd3d6', INK, 3 * s)
    draw(c, top, '#fbfbf8', INK, 3 * s)


def home_plate(c, x, y, s=1.0):
    c.drawOval(skia.Rect.MakeLTRB(x - 52 * s, y - 4 * s, x + 52 * s, y + 22 * s), fillp('#000000', 0.12))
    p = poly([(x - 44 * s, y - 8 * s), (x + 44 * s, y - 8 * s), (x + 48 * s, y + 4 * s), (x, y + 16 * s), (x - 48 * s, y + 4 * s)])
    draw(c, p, '#fbfbf8', INK, 3 * s)


def grass_stripes(c, x0, x1, y0, y1, w=160, a=0.10):
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fillp(None, 1, shader=lin(0, y0, 0, y1, ['#5f9a48', '#4f8a3c'])))
    k0 = int(math.floor(x0 / w))
    for k in range(k0, int(x1 / w) + 2):
        if k % 2:
            continue
        xa = k * w
        c.drawPath(poly([(xa, y0), (xa + w, y0), (xa + w * 1.6, y1), (xa + w * 0.6, y1)]), fillp('#ffffff', a))


def sky(c, top='#79aedd', bot='#d6e7f1', y1=1100):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, y1, [top, bot])))


def far_bg(c, cam, T, hy=760):
    with vlayer(c, cam, 0.15):
        glow(c, 860, 300, 420, '#fff6dc', 0.45)
        for k, (x, y) in enumerate(((150, 260), (620, 190), (1000, 330), (-300, 360))):
            for j in range(4):
                c.drawCircle(x + j * 45 - 70, y + 8 * math.sin(j * 1.7 + k), 40 + 10 * hash01(j, k), fillp('#ffffff', 0.6))
    with vlayer(c, cam, 0.3):
        c.drawPath(smooth_path([(-2400, hy + 40), (-1400, hy - 70), (-500, hy - 20), (300, hy - 90), (1100, hy - 30),
                                (1900, hy - 80), (3200, hy), (3200, hy + 600), (-2400, hy + 600)], True, 0.4), fillp('#9bb79a'))
    with vlayer(c, cam, 0.45):
        for k in range(-30, 45):
            x = k * 70 + 25 * hash01(k, 31)
            r_ = 42 + 28 * hash01(k, 32)
            c.drawCircle(x, hy + 40 - r_ * 0.5, r_, fillp(mix('#4f7a4a', '#9bb79a', 0.25 + 0.2 * hash01(k, 33))))
        c.drawRect(skia.Rect.MakeLTRB(-3000, hy + 30, 4500, hy + 700), fillp('#5d8f4a'))


def fence(c, x0, x1, top, bot):
    c.drawRect(skia.Rect.MakeLTRB(x0, top, x1, bot), fillp(None, 1, shader=lin(0, top, 0, bot, ['#2f7a44', '#256338'])))
    k0 = int(x0 / 120)
    for k in range(k0, int(x1 / 120) + 1):
        c.drawLine(k * 120, top + 6, k * 120, bot, strokep('#1f5530', 2.5))
    c.drawRect(skia.Rect.MakeLTRB(x0, top - 8, x1, top + 6), fillp('#1d4a2a'))
    c.drawRect(skia.Rect.MakeLTRB(x0, bot - 4, x1, bot + 2), fillp('#1d4a2a', 0.6))


# ------------------------------------------------------------------ set F: low angle just past first base (shots 1, 2, loop end)
GYF = 1295
HF = 760
X_BAG = 470


def ball_pos(e):
    u = (e + 1.85) / 1.85
    x = lerp(430, 880, u)
    y = lerp(330, 770, u) - 70 * math.sin(math.pi * clamp(u)) * (1 if u <= 1 else 0)
    if u > 1:
        y = 770 + (u - 1) * 1.85 * 300
        x = 880 + (u - 1) * 1.85 * 80
    return x, y, lerp(12.0, 7.5, clamp(u))


def setF(c, cam, T, e, actors, crowd='idle'):
    sky(c)
    far_bg(c, cam, T, 770)
    with vlayer(c, cam, 1.0):
        # the home-run ball: a dot dropping over the fence (drawn before the fence so it vanishes behind it)
        if e < 0.6:
            bx, by, br = ball_pos(e)
            for k in range(1, 7):
                px, py, _ = ball_pos(e - k * 0.03)
                c.drawCircle(px, py, br * (1 - k * 0.12), fillp('#ffffff', 0.22 - k * 0.03))
            c.drawCircle(bx, by, br + 3, fillp('#000000', 0.35))
            c.drawCircle(bx, by, br, fillp('#fff8d0'))
            c.drawCircle(bx, by, br, strokep(INK, 2.2))
        fence(c, -3000, 4500, 800, 905)
        grass_stripes(c, -3000, 4500, 905, 1180, 170, 0.08)
        bleachers(c, -560, 300, 935, T, rows=5, row_h=46, s=1.0, mode=crowd, seed=3, fill=0.75)
        # infield dirt with a soft grass edge
        c.drawPath(smooth_path([(-3000, 1150), (-400, 1135), (400, 1118), (1200, 1140), (4500, 1160), (4500, 2700), (-3000, 2700)],
                               True, 0.4), fillp(None, 1, shader=lin(0, 1120, 0, 1900, ['#c08a5a', '#b07a4c', '#a06c42'])))
        for k in range(60):
            x = -600 + k * 47 + 20 * hash01(k, 7)
            y = 1170 + 700 * hash01(k, 8)
            w = (6 + 14 * hash01(k, 9)) * (0.6 + (y - 1150) / 600)
            c.drawOval(skia.Rect.MakeLTRB(x - w, y - w * 0.25, x + w, y + w * 0.25), fillp('#8f5f38', 0.35))
        # chalk foul line through the bag
        c.drawPath(poly([(X_BAG - 300, 1700), (X_BAG - 270, 1700), (X_BAG + 160, 1110), (X_BAG + 148, 1110)]), fillp('#f4f1ea', 0.85))
        c.drawPath(poly([(X_BAG + 160, 1110), (X_BAG + 148, 1110), (X_BAG + 250, 905), (X_BAG + 256, 905)]), fillp('#f4f1ea', 0.7))
        base_bag(c, X_BAG, GYF + 4, 1.25)
        actors(c)


# ---- Sara's run / pivot / collapse (side view), e = event time; e = 0 is the first frame of the video
XR0, VRUN = 690, 330.0
CAD = 10.0


def run_legs(c, spec, x, ground, h, ph, amp, d=1):
    """side-view running legs (from story_fairfinish), full-length pants. Returns the feet-y for the rig (legs='none')."""
    u = h / 90.0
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
        leg_draw(c, spec, [(hx, hip_y), (hx + d * kx, hip_y + ky), (hx + d * fx_, hip_y + fy_)], u, d)
    return hip_y + 24 * u


def run_hands(ph, side=1):
    a = math.sin(ph)
    return ((-16 + 7 * a, -37 + 7 * a), (16 + 7 * a, -37 - 7 * a))


#      e      x    hip_h  rot   footA (u rel hip x, u above ground)  footB     facing  clutch reach expr
KF = [(-0.75, 690, 23.5, 4.0, (5.0, 0.0), (-6.0, 0.0), 0.6, 0.0, 0.0),
      (-0.50, 735, 23.0, 0.0, (3.0, 0.0), (-4.0, 0.0), -0.6, 0.0, 0.0),
      (-0.28, 724, 22.5, -6.0, (-8.0, 0.0), (5.0, 0.0), -0.6, 0.15, 0.0),
      (0.00, 720, 13.0, -38.0, (-13.0, 0.0), (8.0, 0.0), -0.6, 1.0, 0.0),
      (0.60, 716, 4.5, -25.0, (-12.0, 0.0), (-26.0, 0.0), -0.5, 1.0, 0.0),
      (1.20, 714, 4.5, -21.0, (-12.0, 0.0), (-26.0, 0.0), -0.5, 1.0, 0.0),
      (1.75, 712, 4.5, -24.0, (-12.0, 0.0), (-26.0, 0.0), -0.6, 0.7, 1.0),
      (3.40, 650, 4.5, -26.0, (-12.0, 0.0), (-26.0, 0.0), -0.6, 0.7, 1.0)]


def kf_at(e):
    if e <= KF[0][0]:
        return KF[0]
    for a, b in zip(KF, KF[1:]):
        if a[0] <= e <= b[0]:
            k = (e - a[0]) / (b[0] - a[0])
            if a[0] >= 0.0 and b[0] <= 0.6:      # the fall: accelerate into the ground
                k = ease_in(k) * 0.6 + k * 0.4
            else:
                k = ease_io(k)
            out = [e]
            for i in range(1, len(a)):
                if isinstance(a[i], tuple):
                    out.append(tuple(lerp(p, q, k) for p, q in zip(a[i], b[i])))
                else:
                    out.append(lerp(a[i], b[i], k))
            return out
    return KF[-1]


def rotv(vx, vy, deg):
    r = math.radians(deg)
    return vx * math.cos(r) - vy * math.sin(r), vx * math.sin(r) + vy * math.cos(r)


def sara_side(c, e, T, expr=None):
    """Sara at first base, side view. e < -0.75: running right past the bag; then pivot, buckle, fall, sit, reach."""
    h = HF
    u = h / 90.0
    if e < KF[0][0]:
        x = XR0 + VRUN * (e - KF[0][0])
        ph = CAD * e
        lh, rh = run_hands(ph)
        fy = run_legs(c, SARA, x, GYF, h, ph, 1.0)
        person(c, 'sara', x, fy, h, T, legs='none', shadow=False, lhand=lh, rhand=rh, facing=0.6, expr=expr or 'happy', rot=6)
        return x
    _, x, hh, rot, fa, fb, fac, clutch, reach = kf_at(e)
    if e < 0:
        ex = 'happy' if e < -0.55 else 'surprised' if e < -0.12 else 'pain'
    else:
        ex = 'pain'
    ex = expr or ex
    hip = (x, GYF - hh * u)
    d = -1 if fac < 0 else 1
    # legs (world): hip -> knee (bends forward) -> foot on the ground
    c.drawOval(skia.Rect.MakeLTRB(x - 24 * u, GYF - 3 * u, x + 14 * u, GYF + 3 * u), fillp('#000000', 0.22))
    legs = []
    for k, (f, sx) in enumerate(((fb, 2.0), (fa, -2.0))):
        hx = x + sx * u * d * -1
        foot = (x + f[0] * u, GYF - f[1] * u)
        knee, _ = ik_pick(hx, hip[1], foot[0], foot[1], 12.6 * u, 12.6 * u, (d, -0.5))
        legs.append([(hx, hip[1]), knee, foot])
    kneeA = legs[1][1]
    legs_front_of_body = e > 0.25          # sitting: the legs lie in front of the torso

    def draw_legs():
        for pts in legs:
            leg_draw(c, SARA, pts, u, d)

    if not legs_front_of_body:
        draw_legs()

    def to_local(wx, wy):
        lx, ly = rotv(wx - hip[0], wy - hip[1], -rot)
        return lx / u, (ly - 24 * u) / u

    dflt = {-1: (-15.0, -31.0), 1: (15.0, -31.0)}
    clutch_w = {1: (kneeA[0] + 0.6 * u, kneeA[1] - 1.2 * u), -1: (kneeA[0] - 1.2 * u, kneeA[1] + 0.8 * u)}
    targets = {}
    for s in (-1, 1):
        cl = to_local(*clutch_w[s])
        tx, ty = lerp(dflt[s][0], cl[0], clutch), lerp(dflt[s][1], cl[1], clutch)
        if s == -1 and reach > 0:
            gx, gy = to_local(x - 30 * u, GYF + 1.5 * u)
            tx, ty = lerp(tx, gx, reach), lerp(ty, gy, reach)
        targets[s] = (tx, ty)
    st = dict(legs='none', shadow=False, facing=fac, expr=ex, lhand=None, rhand=None, noblink=e > -0.3,
              mouth=0)
    c.save()
    c.translate(hip[0], hip[1])
    c.rotate(rot)
    draw_person(c, SARA, 0, 24 * u, h, st, T)
    helmet(c, SARA, 0, 24 * u, h, st, T)
    c.restore()
    if legs_front_of_body:
        draw_legs()
    c.save()
    c.translate(hip[0], hip[1])
    c.rotate(rot)
    for s in (-1, 1):
        limb(c, SARA, 0, 24 * u, u, s, targets[s])
    c.restore()
    return x


# ------------------------------------------------------------------ set W: the infield, side-on (shots 3-5, 8-10, 12)
GY = 1300
HW = 640
UW = HW / 90.0


def setW(c, cam, T, bases=(), crowd='idle', dugout=None, mid=None):
    sky(c)
    far_bg(c, cam, T, 740)
    with vlayer(c, cam, 0.6):
        fence(c, -3000, 4500, 790, 860)
        grass_stripes(c, -3000, 4500, 860, 1500, 150, 0.07)
        bleachers(c, -1100, -240, 905, T, rows=5, row_h=36, s=0.8, mode=crowd, seed=5, fill=0.8)
        bleachers(c, 1320, 2200, 905, T, rows=5, row_h=36, s=0.8, mode=crowd, seed=8, fill=0.8)
    with vlayer(c, cam, 0.8):
        grass_stripes(c, -3000, 4500, 1000, 1700, 170, 0.07)
        if dugout:
            dugout(c)
    with vlayer(c, cam, 1.0):
        if mid:
            mid(c)
        c.drawPath(smooth_path([(-3000, 1165), (-1000, 1150), (500, 1140), (1500, 1152), (3000, 1140), (4500, 1160), (4500, 1440),
                                (-3000, 1440)], True, 0.4), fillp(None, 1, shader=lin(0, 1140, 0, 1440, ['#c69060', '#b07a4c'])))
        for k in range(110):
            x = -1600 + k * 47 + 20 * hash01(k, 17)
            y = 1170 + 250 * hash01(k, 18)
            w = 6 + 12 * hash01(k, 19)
            c.drawOval(skia.Rect.MakeLTRB(x - w, y - w * 0.22, x + w, y + w * 0.22), fillp('#8f5f38', 0.35))
        c.drawPath(smooth_path([(-3000, 1440), (-1000, 1430), (500, 1445), (1500, 1432), (4500, 1440), (4500, 2700), (-3000, 2700)],
                               True, 0.4), fillp(None, 1, shader=lin(0, 1430, 0, 2000, ['#579442', '#477f36'])))
        for x, kind in bases:
            if kind == 'home':
                home_plate(c, x, GY + 2)
            else:
                base_bag(c, x, GY + 2)


def dugout_wou(c, x0, T, base=1520, hh=430, cry=1.0):
    """plain dugout (no signs) with Western Oregon teammates wiping tears, in the foreground (layer 1.0)"""
    w, hgt = 900, 330
    draw(c, rect(x0, base - hgt, w, hgt), '#3b4a42', INK, 5)
    c.drawRect(skia.Rect.MakeLTRB(x0 + 16, base - hgt + 40, x0 + w - 16, base), fillp('#26302b'))
    draw(c, rect(x0 + 40, base - 110, w - 80, 22), '#8a7350', INK, 4)
    for k in range(4):
        sp = team_spec('wou', k)
        px = x0 + 130 + k * 210
        wipe = 0.5 + 0.5 * math.sin(T * 2.2 + k * 1.3)
        if k % 2 == 0:
            arms = {-1: ((-5.5, -71 + 1.5 * wipe), (-15, -56)), 1: ((14, -31), None)}
        else:
            arms = {1: ((5.5, -71 + 1.5 * wipe), (15, -56)), -1: ((-14, -31), None)}
        if cry < 0.5:
            arms = {-1: ((-14, -31), None), 1: ((14, -31), None)}
        person(c, sp, px, base - 30, hh, T, arms=arms, facing=0.35 if k < 2 else 0.1, expr='wince' if cry > 0.5 else 'smile',
               tears=cry > 0.5 and k % 2 == 1, nod=0.25)
    draw(c, rect(x0 - 14, base - hgt - 34, w + 28, 40), '#2c3832', INK, 5)
    draw(c, rect(x0, base - 92, w, 92), '#4a5a50', INK, 5)
    c.drawRect(skia.Rect.MakeLTRB(x0 - 30, base, x0 + w + 30, base + 400), fillp('#4a8a3a'))


# ------------------------------------------------------------------ the carry: front view trio
GAP = 31.0


def trio(c, x, y, h, T, lift=1.0, dip=0.0, crouch=0.0, grab=1.0, phase=None, walk=0.0, mx=None, lx=None,
         m_st=None, s_st=None, l_st=None, show_m=True, show_l=True, mitt_m=False):
    """Mallory (left) and Liz (right) carry Sara (centre): Sara's arms over their shoulders, their inner arms under her
    thighs, her injured right leg held up, the good left leg hanging so a dip puts her left foot down.
    lift: 0 = Sara sitting on the dirt, 1 = carried; crouch: carriers' squat (u) at lift 0; dip: 0..1 lower to touch."""
    u = h / 90.0
    m_st, s_st, l_st = dict(m_st or {}), dict(s_st or {}), dict(l_st or {})
    L = ease_io(lift)
    MX = x - GAP * u if mx is None else mx
    LX = x + GAP * u if lx is None else lx
    cd = lerp(crouch, 0.0, L) * u + 10 * u * dip
    bob = (walk * abs(math.sin(phase)) * 1.0 * u) if phase is not None else 0.0
    hip_y = lerp(y - 5 * u, y - 30 * u + 10 * u * dip, L) - bob * L
    # Sara's legs: injured right leg (screen left) knee-up when sitting, held up when carried; left leg hanging
    sw_ = math.sin(phase) * 0.8 * u * walk if phase is not None else 0.0
    kneeR = (lerp(x - 9 * u, x - 6 * u, L), lerp(hip_y - 8 * u, hip_y + 3 * u, L))
    footR = (lerp(x - 8 * u, x - 10.5 * u, L), lerp(y + 1 * u, hip_y + 10 * u, L))
    kneeL = (lerp(x + 6 * u, x + 6 * u, L), lerp(hip_y + 3 * u, hip_y + 3 * u, L))
    footL = (lerp(x + 8 * u, x + 8 * u + sw_, L), lerp(y + 3 * u, hip_y + 19 * u, L))
    if L < 0.05:
        c.drawOval(skia.Rect.MakeLTRB(x - 20 * u, y - 3 * u, x + 20 * u, y + 4 * u), fillp('#000000', 0.22))
    yc_m, yc_l = y + cd, y + cd
    oy = hip_y + 24 * u
    sh = {-1: (x - 11.5 * u, oy - 52 * u), 1: (x + 11.5 * u, oy - 52 * u)}
    clutch = {-1: (kneeR[0] - 1.5 * u, kneeR[1] + 0.5 * u), 1: (kneeR[0] + 3.5 * u, kneeR[1] - 1.5 * u)}
    carry_el = {-1: (MX + 12 * u, yc_m - 56.8 * u), 1: (LX - 12 * u, yc_l - 56.8 * u)}
    carry_hd = {-1: (MX - 8.5 * u, yc_m - 56.2 * u), 1: (LX + 8.5 * u, yc_l - 56.2 * u)}
    s_st.setdefault('expr', 'wince')
    s_st.setdefault('facing', 0.0)
    s_st.setdefault('mouth', V.mouth('SARA', T))
    st2 = dict(s_st, lhand=None, rhand=None, legs='none', shadow=False)
    # Sara: body, then her legs (in front: the raised knee must show), then her arms
    draw_person(c, SARA, x, oy, h, st2, T)
    helmet(c, SARA, x, oy, h, st2, T)
    leg_draw(c, SARA, [(x - 5 * u, hip_y), kneeR, footR], u, -1)
    leg_draw(c, SARA, [(x + 5 * u, hip_y), kneeL, footL], u, 1)
    sara_hands = {}
    arm_w = clamp(u * 1.25, 2.0, 6.5)
    sw = clamp(u * 1.05, 2.2, 5.0)
    for s in (-1, 1):
        if grab <= 0.0:
            limb(c, SARA, x, oy, u, s, ((clutch[s][0] - x) / u, (clutch[s][1] - oy) / u))
            continue
        g = ease_io(grab)
        hx, hy = lerp(clutch[s][0], carry_hd[s][0], g), lerp(clutch[s][1], carry_hd[s][1], g)
        ae, _ = ik_pick(sh[s][0], sh[s][1], hx, hy, 13.2 * u, 13.2 * u, (s, -0.3))
        ex, ey = lerp(ae[0], carry_el[s][0], g), lerp(ae[1], carry_el[s][1], g)
        draw(c, oval(x + s * 12.5 * u, oy - 51 * u, 3.6 * u, 3.6 * u), SARA['top_col'], INK, sw * 0.7)
        c.drawPath(poly([sh[s], (ex, ey), (hx, hy)], False), strokep(INK, arm_w))
        sara_hands[s] = (hx, hy)
    # carriers
    for who, cx_, yc, side_in, st, show in (('mallory', MX, yc_m, 1, m_st, show_m), ('liz', LX, yc_l, -1, l_st, show_l)):
        if not show:
            continue
        st = dict(st)
        st.setdefault('facing', 0.3)
        st.setdefault('expr', 'steady')
        legs_front(c, SPECS[who], cx_, y, u, drop=yc - y, phase=phase, amp=2.2 * walk, face=st['facing'])
        inner_hand = st.pop('inner', None)
        outer = st.pop('outer', None)
        tgt = None
        if grab > 0.0:
            # under Sara's knee (sitting) -> under her thigh (carried)
            kx = lerp(kneeR[0] - 3 * u if side_in > 0 else kneeL[0] + 5 * u, x - side_in * 9.5 * u, L)
            ky = lerp(kneeR[1] + 2 * u if side_in > 0 else kneeL[1] - 4 * u, hip_y + 1.5 * u, L)
            dflt = (cx_ + side_in * 15 * u, yc - 31 * u)
            gg = clamp(grab / 0.6)
            tgt = ((lerp(dflt[0], kx, gg) - cx_) / u, (lerp(dflt[1], ky, gg) - yc) / u)
        if inner_hand is not None:
            tgt = inner_hand
        arms = {}
        if tgt is not None:
            arms[side_in] = (tgt, None)
        if outer is not None:
            arms[-side_in] = (outer, None)
        hands = person(c, who, cx_, yc, h, T, arms=arms, legs='none', shadow=False, **st)
        if who == 'mallory' and mitt_m:
            pass
    for s, (hx, hy) in sara_hands.items():
        if grab > 0.85:      # upper arm visibly over the carrier's near shoulder
            ex, ey = carry_el[s]
            c.drawLine(sh[s][0], sh[s][1], ex, ey, strokep(INK, arm_w))
            c.drawLine(ex, ey, lerp(ex, hx, 0.18), lerp(ey, hy, 0.18), strokep(INK, arm_w))
        hand_dot(c, SARA, hx, hy, u)
    return hip_y


def walk_x(lt, x0, x1, t0, t1):
    return lerp(x0, x1, clamp((lt - t0) / max(t1 - t0, 1e-6)))


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.25 s: bold two-line hook, left of centre and below 8% height (clear of the top-right UI)"""
    if T >= 2.3:
        return
    a = 1 - ramp(T, 2.0, 2.3)
    l1, l2a, l2b = 'HER KNEE GAVE OUT', 'AT ', 'FIRST…'
    sz = 92
    f = font(FONT_SUB, sz)
    w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    while max(w1, w2) > 700 and sz > 50:
        sz -= 2
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    cx, cy = 470, 300
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.05 * math.exp(-T * 6)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    W = max(w1, w2) + 64
    draw(c, rrect(-W / 2, -sz * 1.12, W, sz * 2.24, 28), '#000000', None, 0, fa=0.5 * a)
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
        x, y = 470, 462
        draw(c, rrect(x - w / 2 - 20, y - 26, w + 40, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'center', a=0.95 * a)


def soft_blur_layer(c, fn, r):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(r, r))
    c.saveLayer(None, p)
    fn()
    c.restore()


# ------------------------------------------------------------------ shots  fn(c, lt, dur, T)
CAM0 = (600, 1000, 1.0)
CAM0B = (640, 1015, 1.12)


def sh_open(c, lt, dur, T):
    """line 1: the moment (slow motion): Sara crumples a step past first, ball dropping over the fence"""
    cam = vcam(lt, dur, CAM0, CAM0B, 'lin', 0.0 if lt < 0.05 else 0.6, 0)
    e = lt * 0.3
    setF(c, cam, T, e, lambda cc: sara_side(cc, e, T), crowd='gasp' if lt > 0.6 else 'idle')
    K.vvignette(c, 0.32)


def sh_replay(c, lt, dur, T):
    """line 2: replay: foot skims past the bag, she pivots back, the knee buckles, she falls, reaches for the bag"""
    e = -1.6 + lt * 1.05
    sx = sara_x(e)
    cxx = clamp(sx + 40, 420, 760)
    cam = VCam(cxx + 4 * math.sin(lt * 0.9), 1000 + 3 * math.sin(lt * 0.7), 1.0 + 0.05 * lt / dur)
    setF(c, cam, T, 5.0, lambda cc: sara_side(cc, e, T), crowd='gasp' if e > 0 else 'idle')
    # replay look: cool desaturated grade, soft vignette, a brief rewind streak at the cut
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#6f8fb0', 0.10))
    K.vvignette(c, 0.45)
    rw = 1 - ramp(lt, 0.0, 0.3)
    if rw > 0:
        for k in range(14):
            y = (k * 151 + lt * 4000) % VH
            c.drawRect(skia.Rect.MakeLTRB(0, y, VW, y + 6 + 10 * hash01(k, 2)), fillp('#ffffff', 0.25 * rw))


def sara_x(e):
    if e < KF[0][0]:
        return XR0 + VRUN * (e - KF[0][0])
    return kf_at(e)[1]


def mate(c, i, x, y, h, T, lt, reach=0.0, walking=False, phase=0.0, **st):
    sp = team_spec('wou', i)
    st.setdefault('facing', 0.4)
    st.setdefault('expr', 'concerned')
    arms = {1: ((lerp(15, 30, reach), lerp(-31, -48, reach)), None)}
    person(c, sp, x, y, h, T, arms=arms, legs='walk' if walking else 'stand', phase=phase, **st)


def coach_stop(c, x, y, h, T, up):
    u = h / 90
    hand = (lerp(-15, -27.5, up), lerp(-31, -50, up))
    hp = person(c, 'coach', x, y, h, T, arms={-1: (hand, None)}, facing=-0.5, expr='determined' if up > 0.5 else 'concerned')
    if up > 0.6:     # open palm: fingers up
        hx, hy = hp[-1]
        for k in range(4):
            fx = hx - 2.4 * u + k * 1.6 * u
            c.drawLine(fx, hy - 1.5 * u, fx - 0.3 * u, hy - 5.2 * u, strokep(INK, 1.9 * u))
            c.drawLine(fx, hy - 1.5 * u, fx - 0.3 * u, hy - 5.2 * u, strokep(COACH['skin'], 1.0 * u))
        hand_dot(c, COACH, hx, hy, u)


def stop_scene(c, cam, lt, T):
    """line 3a: Sara down by the bag; two teammates start towards her; the first-base coach's palm stops them"""
    setW(c, cam, T, bases=[(370, 'bag')], crowd='idle')
    with vlayer(c, cam, 1.0):
        stopk = ease_io(ramp(lt, 1.05, 1.45))
        for i, (x0, x1) in enumerate(((-700, -430), (-560, -175))):
            xx = lerp(x0, x1, ease_out(ramp(lt, 0.15, 1.15)))
            mv = 0.15 < lt < 1.15
            mate(c, i, xx, GY - 8 + i * 6, HW * 0.96, T, lt, reach=0.8 * (1 - stopk) + 0.15, walking=mv,
                 phase=lt * 9 + i, expr='concerned' if lt < 1.3 else 'sad', facing=0.45)
        coach_stop(c, 110, GY + 8, HW, T, ease_out(ramp(lt, 0.9, 1.25)))
        trio(c, 470, GY, HW, T, lift=0.0, grab=0.0, show_m=False, show_l=False, s_st=dict(expr='pain', facing=-0.3))


def diamond_icon(c, cx, cy, s, lt_icon, shrink, T):
    """plain diamond (no text): a gold home-run circuit that shrinks back to a single base"""
    pts = [(cx, cy + s), (cx + s, cy), (cx, cy - s), (cx - s, cy), (cx, cy + s)]
    c.drawPath(poly(pts[:4]), fillp('#3f7a3a'))
    c.drawPath(poly([(cx, cy + s * 0.72), (cx + s * 0.72, cy), (cx, cy - s * 0.72), (cx - s * 0.72, cy)]), fillp('#c69060', 0.9))
    c.drawPath(poly([(cx, cy + s * 0.42), (cx + s * 0.42, cy), (cx, cy - s * 0.42), (cx - s * 0.42, cy)]), fillp('#4f8a3c'))
    c.drawPath(poly(pts[:4]), strokep('#f4f1ea', 5))
    prog = clamp(lt_icon / 0.9) * 4
    keep = lerp(4.0, 1.0, ease_io(shrink))
    done = min(prog, keep)
    for i in range(4):
        f = clamp(done - i)
        if f <= 0:
            break
        a, b = pts[i], pts[i + 1]
        c.drawLine(a[0], a[1], lerp(a[0], b[0], f), lerp(a[1], b[1], f), strokep('#ffd23a', 14))
    if shrink > 0:   # ghost of the lost circuit
        for i in range(1, 4):
            a, b = pts[i], pts[i + 1]
            c.drawLine(a[0], a[1], b[0], b[1], strokep('#ffffff', 5, 0.25 * shrink))
    # arrow head at the end of the path
    if done > 0.05:
        i = min(3, int(done - 1e-6))
        f = done - i
        a, b = pts[i], pts[i + 1]
        hx, hy = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        c.save()
        c.translate(hx, hy)
        c.rotate(math.degrees(ang))
        draw(c, poly([(16, 0), (-14, -18), (-14, 18)]), '#ffd23a', INK, 3)
        c.restore()
    for (bx, by) in pts[1:4]:
        draw(c, poly([(bx, by - 18), (bx + 18, by), (bx, by + 18), (bx - 18, by)]), '#ffffff', INK, 3)
    draw(c, poly([(cx - 16, cy + s - 10), (cx + 16, cy + s - 10), (cx + 16, cy + s + 4), (cx, cy + s + 16), (cx - 16, cy + s + 4)]),
         '#ffffff', INK, 3)
    if shrink > 0.5:
        k = 1 + 0.25 * math.exp(-max(0, lt_icon - 1.4) * 5) * math.sin(lt_icon * 20)
        c.drawCircle(cx + s, cy, 30 * k, strokep('#ffd23a', 6, 0.9))


SPLIT_T = 10.45


def sh_rules(c, lt, dur, T):
    """line 3: teammates may not help (full frame) -> split: a pinch runner would only get a single"""
    split = ease_io(ramp(T, SPLIT_T, SPLIT_T + 0.45))
    camA = vcam(lt, dur, (10, 1000, 0.8), (40, 990, 0.84), 'io', 0.5, 3)
    if split <= 0:
        stop_scene(c, camA, lt, T)
        return
    # left: same scene, recentred into the left half
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, lerp(VW, 540, split), VH))
    camL = VCam(lerp(camA.cx, -150 + 270 / 0.62, split), camA.cy, lerp(camA.z, 0.62, split))
    stop_scene(c, camL, lt, T)
    c.restore()
    # right panel slides in
    ox = lerp(VW, 540, split)
    c.save()
    c.translate(ox, 0)
    c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, VH))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, 540, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#24402c', '#18301f'])))
    glow(c, 270, 640, 420, '#5f9a48', 0.35)
    li = T - SPLIT_T
    zoom = 1 + 0.03 * li
    c.translate(270, 700)
    c.scale(zoom, zoom)
    c.translate(-270, -700)
    diamond_icon(c, 270, 560, 175, li, ramp(T, 11.45, 11.95), T)
    # the pinch runner pops onto first base
    pk = ease_out(ramp(T, 11.55, 11.85))
    if pk > 0:
        sp = dict(team_spec('wou', 4), helmet='#9a1f1a', cap=None, name='pinch')
        c.save()
        c.translate(300, 1290)
        c.scale(pk, pk)
        person(c, sp, 0, 0, 400, T, facing=0.3, expr='neutral', arms={-1: ((-15, -31), None), 1: ((15, -31), None)})
        c.restore()
    c.restore()
    x = lerp(VW, 540, split)
    c.drawRect(skia.Rect.MakeLTRB(x - 4, 0, x + 4, VH), fillp('#f4f1ea'))
    K.vvignette(c, 0.25)


SARA_X = 660


def sh_ask(c, lt, dur, T):
    """line 4: Mallory (mitt) walks from first base to the umpire and gestures back at Sara"""
    cam = vcam(lt, dur, (560, 1000, 1.0), (250, 990, 0.93), 'io', 0.5, 4)
    setW(c, cam, T, bases=[(500, 'bag')], crowd='idle')
    with vlayer(c, cam, 1.0):
        trio(c, SARA_X, GY, HW, T, lift=0.0, grab=0.0, show_m=False, show_l=False, s_st=dict(expr='pain', facing=0.2))
        u = UW
        # umpire: dark outfit, plain mask in hand
        ump_look = ramp(lt, 1.6, 2.0)
        hp = person(c, 'ump', -80, GY, HW * 1.02, T, arms={-1: ((-14, -30), None), 1: ((15, -33), None)},
                    facing=lerp(0.2, 0.55, ump_look), expr='neutral' if lt < 3 else 'thinking')
        ump_mask(c, hp[1][0], hp[1][1] - 1 * u, u * 1.02)
        mxw = walk_x(lt, 520, 280, 0.3, 2.5)
        moving = 0.3 < lt < 2.5
        point = ease_io(ramp(lt, 2.6, 3.0))
        rh = (lerp(15, 31, point), lerp(-31, -50, point))
        hp = person(c, 'mallory', mxw, GY, HW, T, legs='walk' if moving else 'stand', phase=lt * 8,
                    arms={1: (rh, None), -1: ((-15, -36), None)}, facing=-0.45 if lt < 2.55 else lerp(-0.45, 0.4, point * (lt < 4.0)) if lt < 3.6 else -0.45,
                    expr='concerned', mouth_ok=False)
        mitt(c, hp[-1][0] - 1 * u, hp[-1][1] - 2 * u, u, -20)
    K.vvignette(c, 0.28)


def sh_lift(c, lt, dur, T):
    """line 5: umpire shrugs and nods; Liz jogs in; they crouch either side of Sara and lift her"""
    pk = ease_io(ramp(lt, 1.2, 2.2))
    cam = VCam(lerp(250, SARA_X, pk) + 4 * math.sin(lt * 0.9), lerp(990, 1040, pk) + 3 * math.sin(lt * 0.7), lerp(0.93, 1.25, pk) + 0.02 * lt / dur)
    setW(c, cam, T, bases=[(500, 'bag')], crowd='idle' if lt < 3 else 'clap')
    u = UW
    with vlayer(c, cam, 1.0):
        shrug = ease_io(ramp(lt, 0.05, 0.35)) * (1 - ease_io(ramp(lt, 0.9, 1.2)))
        nod = 0.6 * math.sin(math.pi * clamp((lt - 1.05) / 0.5)) if 1.05 < lt < 1.55 else 0.0
        hp = person(c, 'ump', -80, GY, HW * 1.02, T,
                    arms={-1: ((lerp(-14, -25, shrug), lerp(-30, -45, shrug)), None), 1: ((lerp(15, 25, shrug), lerp(-33, -45, shrug)), None)},
                    facing=0.55, expr='thinking' if shrug > 0.3 else 'smile', tilt=6 * shrug, nod=nod)
        ump_mask(c, hp[1][0], hp[1][1] - 1 * u, u * 1.02)
        MXF, LXF = SARA_X - GAP * u, SARA_X + GAP * u
        mx = walk_x(ease_io(ramp(lt, 0.6, 1.9)), 280, MXF, 0, 1)
        lx = walk_x(ease_out(ramp(lt, 0.25, 1.9)), 1350, LXF, 0, 1)
        crouch = 18.0 * ease_io(ramp(lt, 1.9, 2.3))
        grab = ease_io(ramp(lt, 2.15, 2.55))
        lift = ease_io(ramp(lt, 2.6, 3.65))
        # walking carriers (before they arrive) drawn by the trio helper with Sara still sitting
        moving_m, moving_l = 0.6 < lt < 1.9, 0.25 < lt < 1.9
        m_st = dict(facing=0.45 if lt < 2.0 else 0.25, expr='steady' if lt > 1.9 else 'concerned', outer=(-15, -31))
        l_st = dict(facing=-0.5 if lt < 2.0 else -0.25, expr='steady', outer=(15, -31))
        if lt < 1.9:
            trio(c, SARA_X, GY, HW, T, lift=0, grab=0.0, show_m=False, show_l=False, s_st=dict(expr='pain', facing=-0.2 if lt < 1.0 else 0.0))
            person(c, 'mallory', mx, GY, HW, T, legs='walk' if moving_m else 'stand', phase=lt * 8, facing=0.45, expr='concerned',
                   arms={-1: ((-15, -31), None), 1: ((15, -31), None)}, mouth_ok=False)
            person(c, 'liz', lx, GY, HW, T, legs='walk' if moving_l else 'stand', phase=lt * 11, facing=-0.5, expr='concerned',
                   arms={-1: ((-17 + 6 * math.sin(lt * 11), -40), None), 1: ((17 - 6 * math.sin(lt * 11), -40), None)} if moving_l else
                   {-1: ((-15, -31), None), 1: ((15, -31), None)}, mouth_ok=False)
        else:
            trio(c, SARA_X, GY, HW, T, lift=lift, crouch=crouch, grab=grab, mx=MXF, lx=LXF, m_st=m_st, l_st=l_st,
                 s_st=dict(expr='pain' if lift < 0.5 else 'wince', facing=0.0))
    K.vvignette(c, 0.28)


def carry_walk(c, cam, T, x, lt, faces=(0.35, 0.1, 0.35), exprs=('steady', 'wince', 'steady'), dip=0.0, moving=True,
               rate=7.0, bases=(), dugout=None, mid=None, crowd='idle', extra=None, m_extra=None):
    setW(c, cam, T, bases=bases, crowd=crowd, dugout=dugout, mid=mid)
    with vlayer(c, cam, 1.0):
        if extra:
            extra(c, 'back')
        trio(c, x, GY, HW, T, lift=1.0, dip=dip, phase=lt * rate if moving else None, walk=1.0 if moving else 0.0,
             m_st=dict(facing=faces[0], expr=exprs[0], outer=(-15 + 3 * math.sin(lt * rate), -31), **(m_extra or {})),
             s_st=dict(facing=faces[1], expr=exprs[1]), l_st=dict(facing=faces[2], expr=exprs[2], outer=(15 - 3 * math.sin(lt * rate), -31)))
        if extra:
            extra(c, 'front')


def sh_close3(c, lt, dur, T):
    """line 6 (Mallory): three faces, walking towards second"""
    x = walk_x(lt, 300, 560, 0, dur)
    cam = VCam(x + 6 * math.sin(lt * 0.8), 905 + 4 * math.sin(lt * 0.6), lerp(1.30, 1.42, ease_io(lt / dur)))
    carry_walk(c, cam, T, x, lt, faces=(0.55, -0.15, 0.25), exprs=('calm', 'wince', 'steady'))
    K.vvignette(c, 0.3)


def sh_sara(c, lt, dur, T):
    """line 7 (Sara): close on her face, eyes wet, small grateful nod"""
    x = walk_x(lt, 560, 700, 0, dur)
    u = UW
    hy = GY - 30 * u - 48 * u
    cam = VCam(x + 4 * math.sin(lt * 0.9), hy + 70 + 3 * math.sin(lt * 0.7), lerp(3.0, 3.2, lt / dur))
    setW(c, cam, T, crowd='idle')
    nod = 0.55 * math.sin(math.pi * clamp((lt - 1.15) / 0.6)) if 1.15 < lt < 1.75 else 0.0
    with vlayer(c, cam, 1.0):
        trio(c, x, GY, HW, T, lift=1.0, phase=lt * 7, walk=0.6,
             m_st=dict(facing=0.5, expr='calm', outer=(-15, -31)), l_st=dict(facing=-0.4, expr='calm', outer=(15, -31)),
             s_st=dict(facing=-0.2, expr='grateful', tears=True, nod=nod))
    K.vvignette(c, 0.35)


X_2B = 900


def sh_second(c, lt, dur, T):
    """line 8: wide: at second the pair dip together and Sara taps the bag with her left foot; on towards third"""
    u = UW
    xs = X_2B - 8 * u
    if lt < 1.2:
        x = lerp(560, xs, ease_out(lt / 1.2) * 0.3 + (lt / 1.2) * 0.7)
    elif lt < 2.35:
        x = xs
    else:
        x = xs + (lt - 2.35) * 240
    dip = ease_io(ramp(lt, 1.25, 1.7)) * (1 - ease_io(ramp(lt, 1.95, 2.35)))
    moving = lt < 1.2 or lt > 2.35
    cam = VCam(lerp(660, 900, ease_io(lt / dur)) + 4 * math.sin(lt * 0.9), 1060 + 3 * math.sin(lt * 0.7), lerp(1.2, 1.27, ease_io(lt / dur)))
    carry_walk(c, cam, T, x, lt, faces=(0.35, 0.05, 0.35), exprs=('steady', 'wince' if dip < 0.5 else 'tender', 'steady'), dip=dip,
               moving=moving, bases=[(X_2B, 'bag')], crowd='clap' if lt > 1.5 else 'idle')
    K.vvignette(c, 0.28)


def sh_third(c, lt, dur, T):
    """line 9 (Mallory): rounding third, Mallory grins at Sara; clean three-shot, carry fully visible"""
    x = walk_x(lt, 520, 860, 0, dur)
    cam = VCam(x + 10 + 5 * math.sin(lt * 0.9), 1030 + 3 * math.sin(lt * 0.7), lerp(1.2, 1.27, ease_io(lt / dur)))
    carry_walk(c, cam, T, x, lt, faces=(0.65, -0.25, 0.3), exprs=('happy', 'tender', 'smile'), bases=[(470, 'bag')],
               crowd='clap')
    K.vvignette(c, 0.28)


X_HOME = 1000


def celebrate(c, T, lt, xs):
    """Western Oregon teammates rush in around the three (arms up)"""
    u = UW
    for i, (x0, x1, yy, hh) in enumerate(((1700, xs + 450, GY - 30, HW * 0.9), (1950, xs + 660, GY - 40, HW * 0.86),
                                          (-250, xs - 450, GY - 34, HW * 0.9))):
        k = ease_out(ramp(lt, 1.25 + 0.12 * i, 2.3 + 0.12 * i))
        x = lerp(x0, x1, k)
        mv = 0 < k < 0.98
        up = ramp(lt, 2.1, 2.4)
        jump = abs(math.sin(T * 6 + i)) * 8 * up
        sp = team_spec('wou', i)
        arms = {-1: ((lerp(-15, -22, up), lerp(-31, -76, up)), None), 1: ((lerp(15, 22, up), lerp(-31, -76, up)), None)}
        person(c, sp, x, yy - jump, hh, T, arms=arms, legs='walk' if mv else 'stand', phase=T * 11 + i,
               facing=-0.5 if x0 > 1000 else 0.5, expr='laugh' if up > 0.5 else 'happy', tears=i == 0 and up > 0.5)


def cwu_walk(c, T, lt):
    """Central Washington players walk off, heads bowed, still clapping"""
    for i, (x0, yy) in enumerate(((1480, GY - 120), (1640, GY - 128), (1800, GY - 116))):
        x = x0 + 30 * lt
        sp = team_spec('cwu', i)
        k = 0.5 + 0.5 * math.sin(T * 6 + i * 2)
        arms = {-1: ((-1.5 - 3 * k, -43), (-12, -38)), 1: ((1.5 + 3 * k, -43), (12, -38))}
        person(c, sp, x, yy, HW * 0.72, T, arms=arms, legs='walk', phase=T * 5 + i, facing=0.35, expr='sad', nod=0.9)


def sh_home(c, lt, dur, T):
    """line 10: home plate: her left foot touches it; teammates rush in; Central Washington walk away, clapping"""
    u = UW
    xs = X_HOME - 8 * u
    x = lerp(660, xs, ease_out(clamp(lt / 0.75)))
    dip = ease_io(ramp(lt, 0.7, 1.05)) * (1 - ease_io(ramp(lt, 1.6, 2.0)))
    moving = lt < 0.75
    pan = ease_io(ramp(lt, 2.3, 5.2))
    cam = VCam(lerp(xs - 20, 1460, pan) + 4 * math.sin(lt * 0.9), lerp(1060, 1010, pan) + 3 * math.sin(lt * 0.7), lerp(1.24, 0.8, pan))

    def extra(cc, layer):
        if layer == 'back':
            cwu_walk(cc, T, lt)
            celebrate(cc, T, lt, xs)

    carry_walk(c, cam, T, x, lt, faces=(0.3, 0.0, -0.2), exprs=('steady' if lt < 1.4 else 'smile', 'tender' if lt < 1.4 else 'happy', 'smile'),
               dip=dip, moving=moving, bases=[(X_HOME, 'home')], crowd='stand' if lt > 1.0 else 'clap', extra=extra)
    K.vvignette(c, 0.28)


def sh_liz(c, lt, dur, T):
    """line 11 (Liz): alone, close, calm, slight shrug and a soft smile; soft plain background"""
    cam = vcam(lt, dur, (540, 960, 1.0), (548, 950, 1.05), 'io', 0.4, 11)

    def bg():
        setW(c, VCam(1300 + 30 * lt, 900, 1.6), T, crowd='stand')
    soft_blur_layer(c, bg, 16)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#f4efe4', 0.18))
    with vlayer(c, cam, 1.0):
        h = 1500
        shrug = ease_io(ramp(lt, 0.25, 0.6)) * (1 - ease_io(ramp(lt, 1.3, 1.7)))
        person(c, 'liz', 540, 2010, h, T, arms={-1: ((lerp(-15, -21, shrug), lerp(-31, -40, shrug)), None),
                                                1: ((lerp(15, 21, shrug), lerp(-31, -40, shrug)), None)},
               facing=-0.25, expr='calm', tilt=5 * shrug)
    K.vvignette(c, 0.3)


WHIP0, WHIP1 = 1.85, 2.3


def home_hold(c, cam, T, lt):
    xs = X_HOME - 8 * UW

    def extra(cc, layer):
        if layer == 'back':
            celebrate(cc, T, 9.0, xs)
    carry_walk(c, cam, T, xs, 9 + lt, faces=(0.35, 0.0, -0.35), exprs=('smile', 'happy', 'smile'), moving=False,
               bases=[(X_HOME, 'home')], crowd='stand', extra=extra)


def loop_cam(T, t0):
    """camera for the loop return: follow Sara's run, landing exactly on the first-frame camera"""
    e = T - TOTAL
    u_ = ease_io(clamp((T - t0) / (TOTAL - t0)))
    sx = sara_x(e)
    return VCam(lerp(sx + 120, CAM0[0], u_), lerp(990, CAM0[1], u_), lerp(1.05, CAM0[2], u_))


def loop_view(c, T, t0):
    e = T - TOTAL
    cam = loop_cam(T, t0)
    setF(c, cam, T, e, lambda cc: sara_side(cc, e, T), crowd='idle')
    K.vvignette(c, 0.32)


def sh_end(c, lt, dur, T):
    """line 12: pull back from the three at home plate, whip-pan back along the base path to first: the loop"""
    t_land = T - lt + WHIP1
    if lt < WHIP0:
        cam = VCam(X_HOME - 57 + 4 * math.sin(lt), lerp(900, 990, ease_io(lt / WHIP0)), lerp(1.35, 0.9, ease_io(lt / WHIP0)))
        home_hold(c, cam, T, lt)
        K.vvignette(c, 0.28)
        return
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
        home_hold(c, VCam(X_HOME - 57, 990, 0.9), T, lt)
        c.restore()
        c.save()
        c.translate(VW - o, 0)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, VH))
        loop_view(c, T, t_land)
        c.restore()
        c.restore()
        return
    loop_view(c, T, t_land)


SHOTS = [
    (0.0, 4.15, sh_open), (4.15, 7.55, sh_replay), (7.55, 12.45, sh_rules), (12.45, 17.65, sh_ask), (17.65, 21.5, sh_lift),
    (21.5, 24.2, sh_close3), (24.2, 26.7, sh_sara), (26.7, 29.55, sh_second), (29.55, 32.8, sh_third), (32.8, 38.25, sh_home),
    (38.25, 40.05, sh_liz), (40.05, 999, sh_end),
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
    SR = K.SR
    rng = np.random.default_rng(2008)
    fx = np.zeros(n)
    t_ = lambda d: np.arange(int(d * SR)) / SR

    def bp(x, lo, hi):
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
        return lfilter(b, a, x)

    def lpf(x, fc):
        b, a = butter(2, fc / (SR / 2), 'low')
        return lfilter(b, a, x)

    def fade(x, fi=0.3, fo=0.3):
        x = x.copy()
        a, b = int(fi * SR), int(fo * SR)
        if a:
            x[:a] *= np.linspace(0, 1, a)
        if b:
            x[-b:] *= np.linspace(1, 0, b)
        return x

    def bat_crack(g=0.55):
        """aluminium softball bat on the ball: sharp click + short metallic ring + body thump"""
        t = t_(0.45)
        click = rng.standard_normal(len(t)) * np.exp(-t * 900)
        ring = (np.sin(2 * np.pi * 1720 * t) * 0.6 + np.sin(2 * np.pi * 2930 * t) * 0.35 + np.sin(2 * np.pi * 4410 * t) * 0.2) * np.exp(-t * 26)
        body = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40)
        x = click * 0.9 + ring * 0.55 + body * 0.5
        return x / np.abs(x).max() * g

    def thud(g=0.35):
        t = t_(0.35)
        body = np.sin(2 * np.pi * (60 + 50 * np.exp(-t * 25)) * t) * np.exp(-t * 14)
        dirt = bp(rng.standard_normal(len(t)), 200, 2200) * np.exp(-t * 30)
        x = body + 0.35 * dirt / (np.abs(dirt).max() + 1e-9)
        return x / np.abs(x).max() * g

    def crowd(d, lo=250, hi=2400, seed=0):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        x = bp(r2.standard_normal(len(t)), lo, hi) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.37 * t))
        voices = np.zeros(len(t))
        for _ in range(24):
            f0 = r2.uniform(170, 420)
            ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * r2.uniform(2, 5) * t + r2.uniform(0, 6)))) / SR
            voices += np.sin(ph) * r2.uniform(0.3, 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * r2.uniform(0.2, 0.7) * t + r2.uniform(0, 6)))
        x = x / np.abs(x).max() + 0.45 * bp(voices, 300, 1400) / (np.abs(voices).max() + 1e-9)
        return x / np.abs(x).max()

    def gasp(g=0.12, d=1.1, seed=3):
        """crowd 'ohh': many voices sliding down, breathy"""
        t = t_(d)
        r2 = np.random.default_rng(seed)
        v = np.zeros(len(t))
        for _ in range(30):
            f0 = r2.uniform(220, 480)
            fr = f0 * (1 - 0.18 * t / d)
            ph = 2 * np.pi * np.cumsum(fr) / SR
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

    def step(g=0.06):
        t = t_(0.09)
        x = bp(rng.standard_normal(len(t)), 300, 2500) * np.exp(-t * 60) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 50) * 0.5
        return x * g

    def steps(d, rate, g=0.06):
        out = np.zeros(int(d * SR) + SR)
        k = 0
        while k / rate < d:
            K.place(out, step(g * (0.8 + 0.4 * rng.random())), k / rate + 0.01 * rng.standard_normal())
            k += 1
        return out[:int(d * SR)]

    tt = np.arange(n) / SR
    # light crowd murmur for the whole ballpark (same level at both ends: seamless loop); a bit lower in the close-ups
    mur = crowd(TOTAL + 1, seed=5)[:n]
    lvl = np.full(n, 0.028)
    for a, b, l in ((21.5, 26.7, 0.018), (38.25, 40.05, 0.016)):
        lvl = np.where((tt >= a) & (tt < b), l, lvl)
    from scipy.ndimage import uniform_filter1d
    lvl = uniform_filter1d(lvl, int(0.3 * SR))
    lvl[:int(0.2 * SR)] = 0.028
    lvl[-int(0.2 * SR):] = 0.028
    fx += mur * lvl
    # t = 0: the bat crack (the swing is the last thing before the loop), the crowd cheers then gasps
    K.place(fx, bat_crack(0.6), 0.0)
    K.place(fx, fade(crowd(1.2, 350, 3500, 11) * 0.06, 0.05, 0.6), 0.05)
    K.place(fx, gasp(0.13, 1.3, 3), 0.55)
    K.place(fx, thud(0.32), 2.0)                       # shot 1: slow-motion fall hits the dirt (e = 0.6)
    # replay: running steps on the dirt, the fall
    K.place(fx, steps(1.0, 6.5, 0.05), 4.15)
    t_fall = 4.15 + (0.6 + 1.6) / 1.05
    K.place(fx, thud(0.36), t_fall)
    K.place(fx, gasp(0.09, 1.0, 4), t_fall - 0.45)
    # applause: soft swell at second base, then light applause when she touches home
    K.place(fx, fade(claps(4.5, 16, 0.045), 0.6, 1.5), 26.7 + 1.5)
    K.place(fx, fade(crowd(3.0, 400, 3000, 12) * 0.025, 0.6, 1.2), 26.7 + 1.5)
    t_home = 32.8 + 0.95
    K.place(fx, fade(claps(7.5, 26, 0.06), 0.25, 3.0), t_home - 0.1)
    K.place(fx, fade(crowd(6.5, 350, 3500, 13) * 0.05, 0.3, 3.0), t_home - 0.1)
    K.place(fx, fade(claps(6.0, 18, 0.04), 0.3, 1.0), 40.05)
    # whooshes on cuts, a bigger one on the whip-pan; the loop run-up's footsteps
    for tc in CUTS:
        K.place(fx, whoosh(), tc - 0.15)
    K.place(fx, whoosh(0.55, 0.06), 40.05 + WHIP0 - 0.05)
    t_land = 40.05 + WHIP1
    K.place(fx, steps(TOTAL - 0.75 - t_land, 6.5, 0.05), t_land)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars: 0-4 suspense (track bars 16-20: lines 1-3) -> 4-8 tender (track 4-8: lines 4-7)
    # -> 8-12.25 lift (track 20-24.25: line 8 to 12) -> 12.25-13.25 the last tender bar (track 15-16), which leads
    # straight into the suspense start (track bar 16) when the Short loops.
    segs = [(16 * B, 20 * B), (4 * B, 8 * B), (20 * B, 24.25 * B), (15 * B, 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.01)
    tt = np.arange(n) / K.SR
    # the suspense section is ~7 dB quieter than the rest: lift it under lines 1-3
    g = 10 ** ((6.0 * (1 - np.clip((tt - 12.6) / 1.4, 0, 1))) / 20)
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
        outdir = os.environ.get('OSA_STILLS', os.path.join(WORK, 'frames'))
        ps = K.stills(frame, [float(t) for t in sys.argv[2:]], outdir)
        K.contact(ps, os.path.join(WORK, 'contact_%s.png' % sys.argv[2]))
        print('\n'.join(ps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=2, tmpdir=WORK)
        print('rendered', OUT_MP4)
