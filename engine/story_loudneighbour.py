"""Short: "The Loud Upstairs Neighbour" (2026-12-loud-neighbour). Culver City, LA: Heidi Widmer is kept awake by thuds
from the flat above; her elderly upstairs neighbour Carole (Parkinson's, lives alone) spills her recycling at Heidi's door
and asks if she is too loud: the "bowling" was her walker. Heidi cooks, cleans, gets the landlord to fix the kitchen.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_loudneighbour.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. No clock digits, no view counts, no money
figures, no logos/brand names, no "THUD" lettering, no apartment numbers, phone screens show no UI.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person, gesture
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path, steam

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-loud-neighbour')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-loud-neighbour-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/7afe4d87-a653-57e2-95c8-41ef8fe947bf/scratchpad/loudneighbour/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav is 45.206 s and matches timing.json (speech onsets re-measured in the wav: all within 30 ms).
# Measured: "Thud." vowel onsets at 0.38 s and 1.49 s (words 0.20-0.62 / 1.27-1.75 s) -> impact hits on the stressed vowel.
# Tail so the video is 45.833 s = 55 beats at 72 BPM (13.75 bars): the music loop stays on the beat.
B = 10 / 3
# Output trims the 0.2 s silent lead-in: output t = story t - OFF. Story-time constants below are wav times.
# Output = 45.0 s = 54 beats at 72 BPM (13.5 bars).
OFF = 0.2
OUT_TOTAL = 54 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=OUT_TOTAL + OFF - 45.206313)
TOTAL = V.total                       # story-time length (45.2 s)
NF = int(round(OUT_TOTAL * K.FPS))    # output frames (1350)
THUDS = (0.40, 1.51)
def _fix_caps():
    keep = [cp for cp in V.caps if not (cp['start'] < 4.9 or 10.0 < cp['start'] < 17.0)]
    add = [dict(text='Thud.', start=0.2, end=1.22), dict(text='Thud.', start=1.25, end=2.26),
           dict(text='From the ceiling.', start=2.28, end=3.58), dict(text='Like someone bowling.', start=3.58, end=4.98),
           dict(text='the upstairs neighbor,', start=10.06, end=11.3), dict(text='shaking so hard', start=11.3, end=12.7),
           dict(text='her recycling spilled.', start=12.7, end=13.75),
           dict(text='Are you my new neighbor?', start=13.76, end=15.6, speaker='CAROLE'),
           dict(text='Am I too loud for you?', start=15.6, end=16.98, speaker='CAROLE')]
    for cp in keep:      # line 6: 'Her fridge...' starts at the measured onset 24.73 s; last caption off before the loop frame
        if cp['text'].startswith('Her fridge'):
            cp['start'] = 24.70
        if cp['text'] == 'and lived alone.':
            cp['end'] = 24.45
        cp['end'] = min(cp['end'], 44.95)
    for a in add:
        a.setdefault('speaker', 'NARRATOR')
    caps = sorted(keep + add, key=lambda cp: cp['start'])
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'HEIDI': '#ffe2a8', 'CAROLE': '#f6d0e0'}

# ------------------------------------------------------------------ cast
HEIDI_DAY = dict(name='heidi', skin='#f0c7a4', hair='long', hair_col='#d9a441', top='tee', top_col='#2f9e94',
                 pants='#3d5170', shoes='#f2f2f2', seed=61)
HEIDI_PJ = dict(HEIDI_DAY, top='pjs', top_col='#7f70bf', pants='#7f70bf', shoes=None)
CAROLE = dict(name='carole', skin='#f2d4c0', hair='bun', hair_col='#efeee9', glasses=True, top='cardigan', top_col='#b8788c',
              inner_col='#f1e8da', pants='#6b6476', shoes='#5a4a40', seed=62)
SPK = {'heidi': 'HEIDI', 'carole': 'CAROLE'}
rig.EXPR['stare'] = (10, 1.6, 'dot', 'flat')         # wide awake, staring at the ceiling (with look=up)
rig.EXPR['glare'] = (-12, 0.0, 'dot', 'flat')
rig.EXPR['welling'] = (16, 0.9, 'soft', 'flat')
rig.EXPR['shy'] = (12, 0.6, 'soft', 'smile')         # gentle, embarrassed smile
rig.EXPR['frozen'] = (8, 1.8, 'dot', 'o')
rig.EXPR['frozen2'] = (8, 1.4, 'dot', 'flat')     # surprise settles: mouth closed while Carole talks


def person(c, who, x, y, h, T, spec=None, gest='rhand', **st):
    s = dict(spec or (CAROLE if who == 'carole' else HEIDI_DAY))
    spk = SPK.get(who)
    if spk:
        st.setdefault('mouth', V.mouth(spk, T))
        if V.speaking(spk, T) and gest:
            gx, gy = gesture(T, s.get('seed', 0))
            hx, hy = st.get(gest, (15, -31) if gest == 'rhand' else (-15, -31))
            st[gest] = (hx + gx, hy + gy)
    draw_person(c, s, x, y, h, st, T)


def head_xy(x, y, h, nod=0.0):
    u = h / 90.0
    return x, y - 72 * u + nod * 1.2 * u


def age_lines(c, x, y, h, facing=0.0):
    """soft smile lines + crow's feet on Carole's face (untilted head only)"""
    u = h / 90.0
    hx, hy = head_xy(x, y, h)
    fx = facing * 4.2 * u
    col = shade(CAROLE['skin'], -0.3)
    for s in (-1, 1):
        ex = hx + fx + s * 5.4 * u
        c.drawLine(ex + s * 4.3 * u, hy - 2.6 * u, ex + s * 5.6 * u, hy - 3.2 * u, strokep(col, 0.4 * u))
        c.drawLine(ex + s * 4.3 * u, hy - 1.6 * u, ex + s * 5.6 * u, hy - 1.3 * u, strokep(col, 0.4 * u))
        c.drawArc(skia.Rect.MakeXYWH(hx + fx + s * 5.2 * u - 1.4 * u, hy + 3.0 * u, 2.8 * u, 5 * u), 90 - s * 70, s * 60, False,
                  strokep(col, 0.4 * u))


def tired_eyes(c, x, y, h, facing=0.0, nod=0.0, a=0.6):
    u = h / 90.0
    hx, hy = head_xy(x, y, h, nod)
    fx = facing * 4.2 * u
    for s in (-1, 1):
        ex = hx + fx + s * 5.4 * u
        c.drawArc(skia.Rect.MakeXYWH(ex - 2.4 * u, hy + nod * 2.8 * u - 1.4 * u, 4.8 * u, 3.6 * u), 30, 120, False,
                  strokep('#7a5a8a', 0.55 * u, a))


def messy_hair(c, x, y, h, T, a=1.0):
    u = h / 90.0
    hx, hy = head_xy(x, y, h)
    R = 15.5 * u
    col = HEIDI_DAY['hair_col']
    for k, (ang, ln) in enumerate(((-130, 6), (-105, 8), (-80, 7), (-60, 6), (-40, 5), (-150, 5))):
        a0 = math.radians(ang)
        sx, sy = hx + math.cos(a0) * R * 0.98, hy + math.sin(a0) * R * 0.98
        wob = math.sin(T * 3 + k) * 0.6 * u
        ex, ey = sx + math.cos(a0) * ln * u + wob, sy + math.sin(a0) * ln * u
        p = smooth_path([(sx, sy), ((sx + ex) / 2 + 1.5 * u, (sy + ey) / 2), (ex, ey)], False)
        c.drawPath(p, strokep(INK, 2.4 * u, a))
        c.drawPath(p, strokep(col, 1.4 * u, a))


# ------------------------------------------------------------------ props
def walker_hold(view='side', shake=0.0, T=0.0, lift=0.0, bag=False):
    """returns a rig `hold` callback that draws a plain walking frame (walker) in front of the body, hands on the grips"""

    def hold(c, hands, u):
        col, dk = '#c9ccd2', '#8e939c'
        sw = max(2, 1.0 * u)
        ly = -lift * u
        if view == 'side':     # facing right: rear legs at x 13u, front legs at 31u
            xr, xf, top = 13 * u, 31 * u, -38 * u + ly
            for dx, cc in ((2.2 * u, dk), (0, col)):     # far pair (offset) then near pair
                for x0 in (xr + dx, xf + dx):
                    c.drawLine(x0, top, x0 + (0.5 * u if x0 > xr + 3 * u else -0.5 * u), ly - 0.5 * u, strokep(INK, 2.2 * u + sw))
                    c.drawLine(x0, top, x0 + (0.5 * u if x0 > xr + 3 * u else -0.5 * u), ly - 0.5 * u, strokep(cc, 2.2 * u))
                c.drawLine(xr + dx, top, xf + dx, top, strokep(INK, 2.2 * u + sw))
                c.drawLine(xr + dx, top, xf + dx, top, strokep(cc, 2.2 * u))
                c.drawLine(xr + dx, top + 20 * u, xf + dx, top + 20 * u, strokep(INK, 1.6 * u + sw))
                c.drawLine(xr + dx, top + 20 * u, xf + dx, top + 20 * u, strokep(cc, 1.6 * u))
            # front wheels, rear glide caps, grey grips
            for dx in (2.2 * u, 0):
                draw(c, oval(xf + dx + 0.5 * u, ly - 2.0 * u, 2.4 * u, 2.4 * u), '#4a4d55', INK, sw * 0.7)
                draw(c, rrect(xr + dx - 2.2 * u, ly - 3.2 * u, 3.4 * u, 3.4 * u, 1.2 * u), '#d8d2bd', INK, sw * 0.7)
            draw(c, rrect(xr - 1 * u, top - 1.6 * u, 9 * u, 3.2 * u, 1.6 * u), '#5a5e66', INK, sw * 0.7)
            if bag:   # plain blue recycling bag hanging from the front bar (no logo)
                sway = math.sin(T * 2.2) * 1.2 * u + shake * math.sin(T * 13) * 0.5 * u
                bx = (xr + xf) / 2 + 3 * u
                p = smooth_path([(bx - 5 * u, top + 1 * u), (bx + 5 * u, top + 1 * u), (bx + 7 * u + sway, top + 15 * u),
                                 (bx + sway, top + 18 * u), (bx - 7 * u + sway, top + 15 * u)], True, 0.5)
                draw(c, p, '#5f8fc4', INK, sw * 0.8)
                c.drawLine(bx - 2 * u + sway * 0.5, top + 5 * u, bx - 3 * u + sway, top + 14 * u, strokep('#82abd6', 0.8 * u))
        else:                  # front view: U-frame in front of the legs, grips at hip height
            top = -38 * u + ly
            for s in (-1, 1):
                x0 = s * 15 * u
                for x1, cc in ((s * 12.5 * u, dk), (x0, col)):
                    c.drawLine(x1, top, x1 + s * 1.2 * u, ly - 1 * u, strokep(INK, 2.2 * u + sw))
                    c.drawLine(x1, top, x1 + s * 1.2 * u, ly - 1 * u, strokep(cc, 2.2 * u))
                draw(c, oval(x0 + s * 1.2 * u, ly - 1.8 * u, 2.0 * u, 2.0 * u), '#4a4d55', INK, sw * 0.7)
                draw(c, rrect(x0 - 1.8 * u, top - 1.6 * u, 3.6 * u, 8 * u, 1.6 * u), '#5a5e66', INK, sw * 0.7)
            c.drawLine(-12.5 * u, top + 12 * u, 12.5 * u, top + 12 * u, strokep(INK, 1.8 * u + sw))
            c.drawLine(-12.5 * u, top + 12 * u, 12.5 * u, top + 12 * u, strokep(dk, 1.8 * u))
        # hands back on top of the grips
        for hd in hands:
            if hd:
                c.drawCircle(hd[0], hd[1], 3.0 * u, fillp(CAROLE['skin']))
                c.drawCircle(hd[0], hd[1], 3.0 * u, strokep(INK, max(2.2, u * 1.05) * 0.8))
    return hold


def carole_walker_hands(view, T, shake=0.0):
    jx = shake * (0.35 * math.sin(T * 37) + 0.2 * math.sin(T * 23))
    jy = shake * (0.3 * math.sin(T * 31 + 1) + 0.15 * math.sin(T * 19))
    if view == 'side':
        return (16 + jx, -38 + jy), (19 - jx, -38 - jy)
    return (-15 + jx, -36 + jy), (15 - jx, -36 - jy)


def can(c, x, y, s, ang=0.0, col='#c0c4ca', fallen=True):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    w, h = 26 * s, 44 * s
    draw(c, rrect(-w / 2, -h / 2, w, h, 5 * s), col, INK, 3 * s)
    c.drawLine(-w / 2 + 3 * s, -h / 2 + 6 * s, w / 2 - 3 * s, -h / 2 + 6 * s, strokep(shade(col, -0.3), 2 * s))
    c.drawLine(-w / 2 + 6 * s, -h / 2 + 10 * s, -w / 2 + 6 * s, h / 2 - 6 * s, strokep('#ffffff', 3 * s, 0.5))
    c.restore()


def bottle(c, x, y, s, ang=0.0, col='#6fb38a'):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    p = smooth_path([(-12 * s, 30 * s), (12 * s, 30 * s), (12 * s, -6 * s), (5 * s, -16 * s), (5 * s, -30 * s), (-5 * s, -30 * s),
                     (-5 * s, -16 * s), (-12 * s, -6 * s)], True, 0.2)
    draw(c, p, col, INK, 3 * s, fa=0.85)
    c.drawLine(-6 * s, -2 * s, -6 * s, 24 * s, strokep('#ffffff', 3 * s, 0.5))
    c.restore()


def phone_prop(c, x, y, s, ang=0.0, screen='ceiling', back=False, glow_a=0.0):
    """plain phone; screen shows only a dark ceiling (no UI); back = camera lens dot only"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    w, h = 46 * s, 86 * s
    if glow_a > 0:
        glow(c, 0, 0, 160 * s, '#9fb8ff', 0.25 * glow_a)
    draw(c, rrect(-w / 2, -h / 2, w, h, 8 * s), '#1c1d22', INK, 3 * s)
    if back:
        c.drawCircle(-w / 2 + 10 * s, -h / 2 + 10 * s, 4 * s, fillp('#3a3e48'))
    else:
        r = skia.Rect.MakeXYWH(-w / 2 + 4 * s, -h / 2 + 6 * s, w - 8 * s, h - 12 * s)
        c.drawRect(r, fillp(None, 1, shader=lin(0, r.top(), 0, r.bottom(), ['#2a3358', '#151a30'])))
        c.drawLine(0, r.top(), 0, r.top() + 22 * s, strokep('#5a6280', 1.2 * s))
        c.drawPath(poly([(-6 * s, r.top() + 22 * s), (6 * s, r.top() + 22 * s), (9 * s, r.top() + 30 * s), (-9 * s, r.top() + 30 * s)]),
                   fillp('#5a6280'))
    c.restore()


def heart_path(x, y, r):
    p = skia.Path()
    p.moveTo(x, y + r * 0.9)
    p.cubicTo(x - r * 1.4, y + r * 0.1, x - r * 0.9, y - r * 1.0, x, y - r * 0.35)
    p.cubicTo(x + r * 0.9, y - r * 1.0, x + r * 1.4, y + r * 0.1, x, y + r * 0.9)
    p.close()
    return p


def heart(c, x, y, r, col='#ff5c7a', a=1.0):
    draw(c, heart_path(x, y, r), col, INK, max(1.5, r * 0.12), fa=a, sa=a)
    c.drawCircle(x - r * 0.45, y - r * 0.3, r * 0.18, fillp('#ffffff', 0.6 * a))


def envelope_icon(c, x, y, s, a=1.0):
    draw(c, rrect(x - 22 * s, y - 15 * s, 44 * s, 30 * s, 4 * s), '#fff6e6', INK, 2.5 * s, fa=a, sa=a)
    c.drawPath(poly([(x - 20 * s, y - 13 * s), (x, y + 2 * s), (x + 20 * s, y - 13 * s)], False), strokep(INK, 2.5 * s, a))


def dog_curled(c, x, y, s, T, night=False):
    """small curled-up sleeping dog (tan with cream chest)"""
    col, lt = ('#b98a5a', '#ecd9b8')
    br = 1 + 0.03 * math.sin(T * 2.4)
    c.drawOval(skia.Rect.MakeLTRB(x - 80 * s, y - 8 * s, x + 80 * s, y + 10 * s), fillp('#000000', 0.25))
    draw(c, oval(x, y - 34 * s * br, 78 * s, 38 * s * br), col, INK, 4 * s)
    c.drawPath(smooth_path([(x + 70 * s, y - 30 * s), (x + 50 * s, y - 2 * s), (x + 5 * s, y + 2 * s)], False),
               strokep(INK, 13 * s))
    c.drawPath(smooth_path([(x + 70 * s, y - 30 * s), (x + 50 * s, y - 2 * s), (x + 5 * s, y + 2 * s)], False),
               strokep(shade(col, -0.1), 8 * s))
    hx, hy = x - 52 * s, y - 30 * s
    draw(c, oval(hx, hy, 32 * s, 27 * s), col, INK, 4 * s)
    draw(c, oval(hx - 10 * s, hy + 10 * s, 16 * s, 11 * s), lt, INK, 3 * s)
    c.drawCircle(hx - 22 * s, hy + 8 * s, 4.5 * s, fillp(INK))
    for k in (-1, 1):
        draw(c, smooth_path([(hx + k * 12 * s, hy - 20 * s), (hx + k * 28 * s, hy - 14 * s), (hx + k * 22 * s, hy + 6 * s),
                             (hx + k * 10 * s, hy - 8 * s)]), shade(col, -0.25), INK, 3 * s)
    for k in (-1, 1):
        c.drawArc(skia.Rect.MakeXYWH(hx + k * 10 * s - 6 * s, hy - 6 * s, 12 * s, 8 * s), 20, 140, False, strokep(INK, 2.6 * s))


# ------------------------------------------------------------------ set: Heidi's bedroom at night (front of the bed)
CAM0 = (540, 1000, 1.15)
CAM1 = (540, 1015, 1.22)
BED_HEAD = (540, 1035)      # Heidi's head centre on the pillow
BED_R = 118                 # head radius


def lamp_angle(T, thuds, decay=0.55):
    a = 0.0
    for th in thuds:
        if T > th:
            d = T - th
            a += 16.0 * math.exp(-d * decay) * math.sin(2 * math.pi * 0.62 * d)
    return a


def ceiling_lamp(c, x, y_top, length, ang, lit=False):
    c.save()
    c.translate(x, y_top)
    c.rotate(ang)
    c.drawLine(0, 0, 0, length, strokep('#0b0e1a', 4))
    p = poly([(-95, length + 90), (-34, length), (34, length), (95, length + 90)])
    draw(c, p, '#6a77a0' if not lit else '#e9b44c', INK, 6)
    c.drawLine(-66, length + 40, 66, length + 40, strokep('#8d9ac0', 4, 0.6))
    c.drawOval(skia.Rect.MakeXYWH(-30, length + 80, 60, 20), fillp('#8f9bc0' if not lit else '#fff4cf'))
    c.restore()
    draw(c, rrect(x - 26, y_top - 10, 52, 16, 6), '#3a4466', INK, 4)


def dust(c, T, thuds, x0=330, x1=780, y0=150, n=26, seed=3):
    for j, th in enumerate(thuds):
        d = T - th
        if d <= 0 or d > 3.2:
            continue
        for k in range(n):
            hx = hash01(k + j * 50, seed)
            delay = 0.05 * hash01(k, seed + 1)
            dd = d - delay
            if dd <= 0:
                continue
            x = lerp(x0, x1, hx) + 18 * math.sin(dd * 2.3 + k)
            y = y0 + 40 * dd + 0.5 * 140 * dd * dd * (0.6 + 0.6 * hash01(k, seed + 2))
            a = 0.85 * (1 - clamp(dd / 3.0)) * (0.5 + 0.5 * hash01(k, seed + 4))
            c.drawCircle(x, y, 2.2 + 2.6 * hash01(k, seed + 5), fillp('#c9d3ee', a))
        # puff at the ceiling
        pa = math.exp(-d * 2.5)
        c.drawOval(skia.Rect.MakeLTRB(x0 + 40, y0 - 30 - 30 * d, x1 - 40, y0 + 40 + 30 * d), fillp('#aab6d8', 0.22 * pa, blur=30))


def impact_lines(c, x, y, T, thuds, r0=60, n=9):
    for th in thuds:
        d = T - th
        if 0 <= d < 0.32:
            a = 1 - d / 0.32
            for k in range(n):
                ang = math.radians(15 + k * (150 / (n - 1)))
                rr = r0 + 220 * d
                c.drawLine(x + math.cos(ang) * rr, y + math.sin(ang) * rr * 0.6, x + math.cos(ang) * (rr + 50),
                           y + math.sin(ang) * (rr + 50) * 0.6, strokep('#dfe6ff', 5, 0.75 * a))


def night_overlay(c, a=0.34):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#0a1030', a))


def bedroom(c, cam, T, lamp_ang=0.0, thuds=(), heidi=None, ceiling_fx=True):
    """dark blue moonlit bedroom seen from the foot of the bed. heidi(c) draws the person layer (world coords)."""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#0d1226'))
    with vlayer(c, cam, 1.0):
        # back wall
        c.drawRect(skia.Rect.MakeLTRB(-400, 140, 1500, 2400), fillp(None, 1, shader=lin(0, 140, 0, 1500, ['#1d2747', '#182040'])))
        for k in range(-3, 16):   # faint wallpaper stripes
            c.drawLine(k * 90, 160, k * 90, 1500, strokep('#212c50', 10))
        # ceiling plane (perspective) + cornice
        c.drawPath(poly([(-400, -600), (1500, -600), (1500, 60), (1180, 140), (-100, 140), (-400, 60)]), fillp('#121935'))
        c.drawLine(-100, 140, 1180, 140, strokep('#2a3560', 8))
        # moonlit window (left)
        draw(c, rect(40, 470, 300, 420), '#13204a', '#3b4a78', 14)
        c.drawRect(skia.Rect.MakeLTRB(54, 484, 326, 876), fillp(None, 1, shader=lin(0, 484, 0, 876, ['#1f3470', '#2c4a8a'])))
        c.drawCircle(250, 580, 44, fillp('#eef3ff'))
        c.drawCircle(266, 570, 38, fillp('#2a4482', 0.0))
        glow(c, 250, 580, 160, '#cfe0ff', 0.35)
        for k in range(9):
            c.drawCircle(80 + 230 * hash01(k, 7), 520 + 300 * hash01(k, 8), 2.4, fillp('#ffffff', 0.7))
        c.drawLine(190, 470, 190, 890, strokep('#3b4a78', 10))
        c.drawLine(40, 680, 340, 680, strokep('#3b4a78', 10))
        draw(c, rect(18, 450, 50, 470), '#2c3a66', INK, 4)       # curtains
        draw(c, rect(312, 450, 50, 470), '#2c3a66', INK, 4)
        # moonbeam onto the bed
        c.drawPath(poly([(54, 484), (326, 484), (900, 1600), (300, 1600)]), fillp('#9fb8ff', 0.06))
        # nightstand (right) with an unlit lamp; no clock
        draw(c, rect(905, 1110, 200, 330), '#2b2f4a', INK, 5)
        c.drawLine(915, 1230, 1095, 1230, strokep(INK, 4))
        c.drawCircle(1005, 1290, 8, fillp('#5a6080'))
        draw(c, rrect(975, 1030, 50, 80, 10), '#4a5276', INK, 4)
        draw(c, poly([(945, 1035), (1055, 1035), (1035, 965), (965, 965)]), '#69739a', INK, 4)
        # headboard
        draw(c, rrect(150, 860, 780, 360, 60), '#3b2f3a', INK, 6)
        draw(c, rrect(185, 895, 710, 290, 44), '#463845', None, 0)
        # pillow
        draw(c, smooth_path([(330, 1050), (540, 1010), (750, 1050), (770, 1150), (540, 1180), (310, 1150)], True, 0.6),
             '#c8d0e8', INK, 5)
        # ceiling: impact lines + lamp
        if ceiling_fx:
            impact_lines(c, 540, 150, T, thuds)
        ceiling_lamp(c, 560, 146, 470, lamp_ang)
        if heidi:
            heidi(c)
        dust(c, T, thuds)
    K.vvignette(c, 0.55)


def heidi_in_bed(c, T, expr='stare', look=2.0, mouth=None, noblink=False, blanket_col='#6f7fb8', hands=True, at=None):
    """front view: head on the pillow, quilt pulled up to the chin, hands gripping the quilt edge.
    at=(x, y, R) redraws the same layout with the head at (x, y) and radius R (headboard + pillow included)."""
    if at:
        k = at[2] / BED_R
        c.save()
        c.translate(at[0], at[1])
        c.scale(k, k)
        c.translate(-BED_HEAD[0], -BED_HEAD[1])
        draw(c, rrect(150, 860, 780, 360, 60), '#3b2f3a', INK, 6)
        draw(c, rrect(185, 895, 710, 290, 44), '#463845', None, 0)
        draw(c, smooth_path([(330, 1050), (540, 1010), (750, 1050), (770, 1150), (540, 1180), (310, 1150)], True, 0.6),
             '#c8d0e8', INK, 5)
        heidi_in_bed(c, T, expr, look, mouth, noblink, blanket_col, hands)
        c.restore()
        return
    hx, hy = BED_HEAD
    u = BED_R / 15.5
    h = 90 * u
    feet = hy + 72 * u
    st = dict(legs='none', shadow=False, lhand=None, rhand=None, expr=expr, look=look, facing=0.0, noblink=noblink)
    if mouth is not None:
        st['mouth'] = mouth
    person(c, 'heidi', hx, feet, h, T, spec=HEIDI_PJ, gest=None, **st)
    tired_eyes(c, hx, feet, h, 0.0, 0.0, 0.5)
    # quilt: from the chin down over the bed, widening toward the camera
    q = smooth_path([(250, 1150), (420, 1140), (540, 1150), (660, 1140), (830, 1150), (930, 1500), (980, 2100), (100, 2100),
                     (150, 1500)], True, 0.35)
    draw(c, q, blanket_col, INK, 6)
    c.drawPath(smooth_path([(250, 1150), (420, 1140), (540, 1150), (660, 1140), (830, 1150)], False),
               strokep(shade(blanket_col, 0.35), 26))
    c.drawPath(smooth_path([(250, 1150), (420, 1140), (540, 1150), (660, 1140), (830, 1150)], False), strokep(INK, 5))
    for k in range(5):
        c.drawPath(smooth_path([(250 + k * 150, 1200), (220 + k * 160, 1500), (180 + k * 175, 2000)], False),
                   strokep(shade(blanket_col, -0.25), 4))
    if hands:
        for s in (-1, 1):
            hx2 = hx + s * 105
            c.drawCircle(hx2, 1172, 3.0 * u, fillp(HEIDI_DAY['skin']))
            c.drawCircle(hx2, 1172, 3.0 * u, strokep(INK, 5 * 0.8))


# ------------------------------------------------------------------ hook + label
def draw_hook(c, T):
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.9, 2.25)
    l1, l2a, l2b = 'THE CEILING', "WOULDN'T ", 'STOP…'
    sz = 92
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
        if max(w1, w2) <= 690 or sz <= 50:
            break
        sz -= 2
    cx, cy = 480, 272
    pulse = 1 + 0.015 * math.sin(T * 7)
    for th in THUDS:      # punch on each thud
        if T > th:
            pulse += 0.05 * math.exp(-(T - th) * 9)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    W = max(w1, w2) + 60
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
        x, y = 480, 432
        draw(c, rrect(x - w / 2 - 20, y - 26, w + 40, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'center', a=0.95 * a)


# ------------------------------------------------------------------ shots  fn(c, lt, dur, T)
def jolt(lt, thuds, amp=16):
    dy, dz = 0.0, 0.0
    for th in thuds:
        d = lt - th
        if d > 0:
            dy += amp * math.exp(-d * 8) * math.sin(d * 46)
            dz += 0.025 * math.exp(-d * 10)
    return dy, dz


def sh_bed(c, lt, dur, T):
    """line 1: first frame = the moment. Two thuds: lamp swings, dust drifts, camera jolts."""
    cam = vcam(lt, dur, CAM0, CAM1, 'io', 0.6, 0)
    dy, dz = jolt(lt, THUDS)
    cam = VCam(cam.cx, cam.cy + dy, cam.z + dz)
    flinch = sum(math.exp(-max(0, lt - th) * 6) for th in THUDS if lt > th)
    bedroom(c, cam, T, lamp_angle(lt, THUDS), THUDS,
            heidi=lambda cc: heidi_in_bed(cc, T, expr='stare', look=2.0 + 0.6 * flinch, noblink=lt < 2.0))
    night_overlay(c, 0.18)


def end_bed(c, cam, T):
    """the loop target: same composition as t=0 (lamp still, no dust)"""
    bedroom(c, cam, T, 0.0, (), heidi=lambda cc: heidi_in_bed(cc, T, expr='stare', look=2.0, noblink=True))
    night_overlay(c, 0.18)


def sh_situp(c, lt, dur, T):
    """line 2 (Heidi): sits up, pillow over her head, then glares up and films the ceiling with her phone. Dog beside her."""
    cam = vcam(lt, dur, (540, 1000, 1.24), (560, 980, 1.3), 'io', 0.6, 2)
    pillow_on = lt < 1.55
    lower = ease_io(ramp(lt, 1.35, 1.75))
    film = ease_out(ramp(lt, 1.9, 2.3))
    knock = 0.0
    if 2.3 < lt:     # a small extra thud while she films (lamp nudges)
        pass

    def act(cc):
        hx = 540
        u = BED_R / 15.5
        h = 90 * u
        feet = 905 + 72 * u
        if pillow_on or lower < 1:
            lh = (lerp(-17, -20, lower), lerp(-84, -40, lower))
            rh = (lerp(17, 20, lower), lerp(-84, -40, lower))
        else:
            lh = (-15, -32)
            rh = (lerp(16, 23, film), lerp(-36, -75, film))
        expr = 'sad' if lt < 1.5 else 'glare'
        person(cc, 'heidi', hx, feet, h, T, spec=HEIDI_PJ, gest=None, legs='none', shadow=False, lhand=lh, rhand=rh, expr=expr,
               look=0.0 if lt < 1.5 else 1.6 + 0.3 * film, facing=0.0 if lt < 1.5 else 0.15)
        tired_eyes(cc, hx, feet, h, 0.0 if lt < 1.5 else 0.15, 0.0, 0.7)
        messy_hair(cc, hx, feet, h, T, ramp(lt, 1.4, 1.7))
        if pillow_on or lower < 1:   # pillow squashed over the top of her head
            hx0, hy0 = head_xy(hx, feet, h)
            py = hy0 - 13 * u + lerp(0, 60 * u, lower)
            px = hx0 + lerp(0, -40 * u, lower)
            if lower < 0.98:
                draw(cc, smooth_path([(px - 26 * u, py + 2 * u), (px, py - 9 * u), (px + 26 * u, py + 2 * u), (px + 22 * u, py + 8 * u),
                                      (px, py + 4 * u), (px - 22 * u, py + 8 * u)], True, 0.6), '#c8d0e8', INK, 5)
        if film > 0:     # phone held in the raised hand (hand drawn over the phone's lower edge)
            (_, _), (hx2, hy2) = rig.ik(11.5 * u, -52 * u, rh[0] * u, rh[1] * u, 13 * u, 13 * u)
            hx2, hy2 = hx + hx2, feet + hy2 + math.sin(T * 2.1 + HEIDI_PJ['seed']) * 0.6 * u * 0.4
            phone_prop(cc, hx2, hy2 - 34, 1.1, 4, glow_a=film)
            cc.drawCircle(hx2, hy2, 3.0 * u, fillp(HEIDI_DAY['skin']))
            cc.drawCircle(hx2, hy2, 3.0 * u, strokep(INK, 4))
        # quilt over the lap
        q = smooth_path([(170, 1270), (540, 1250), (910, 1270), (980, 1600), (1000, 2200), (80, 2200), (110, 1600)], True, 0.35)
        draw(cc, q, '#6f7fb8', INK, 6)
        for k in range(5):
            cc.drawPath(smooth_path([(240 + k * 150, 1300), (210 + k * 160, 1600), (170 + k * 175, 2100)], False),
                        strokep(shade('#6f7fb8', -0.25), 4))
        dog_curled(cc, 300, 1250, 1.0, T)      # her dog, curled up on the quilt beside her
    # a quieter third bump as she films: the lamp shivers
    th3 = (2.55,)
    bedroom(c, cam, T, lamp_angle(lt, th3, 0.9) * 0.5, th3 if lt > 2.5 else (), heidi=act)
    night_overlay(c, 0.16)


# --- exterior: stairs + Heidi's door, daytime
FLOOR3 = 1300


def exterior(c, cam, T, door_open=0.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 700, ['#8fc3ea', '#d8ecf6'])))
    with vlayer(c, cam, 0.3):
        # palm silhouettes in the sky (generic)
        for px, ph in ((880, 520), (1040, 430)):
            c.drawLine(px, 760, px + 20, 760 - ph, strokep('#7b6a52', 16))
            for k in range(7):
                a0 = math.radians(-170 + k * 27)
                c.drawPath(smooth_path([(px + 20, 760 - ph), (px + 20 + math.cos(a0) * 70, 760 - ph + math.sin(a0) * 40 - 10),
                                        (px + 20 + math.cos(a0) * 130, 760 - ph + math.sin(a0) * 50 + 40)], False),
                           strokep('#4f8a4f', 12))
    with vlayer(c, cam, 1.0):
        # stucco building
        c.drawRect(skia.Rect.MakeLTRB(-600, 300, 1700, 2600), fillp(None, 1, shader=lin(0, 300, 0, 1300, ['#efdcbb', '#e2cba4'])))
        c.drawRect(skia.Rect.MakeLTRB(-600, 280, 1700, 320), fillp('#c98a5a'))
        for k in range(40):
            c.drawCircle(-500 + 2100 * hash01(k, 61), 340 + 900 * hash01(k, 62), 3, fillp('#d2b88e', 0.6))
        # upper walkway (Carole's floor) with railing
        c.drawRect(skia.Rect.MakeLTRB(-600, 560, 1700, 600), fillp('#cdbb98'))
        c.drawLine(-600, 600, 1700, 600, strokep(INK, 4))
        c.drawLine(-600, 470, 1700, 470, strokep('#4a4f58', 8))
        for k in range(-12, 30):
            c.drawLine(k * 60, 470, k * 60, 560, strokep('#4a4f58', 4))
        # upstairs window (left) and door (right), plain
        draw(c, rect(560, 340, 180, 120), '#a9c8dc', '#f4efe4', 10)
        # Heidi's door (ground floor), opening inward
        dx0, dx1, dy0 = 690, 940, 780
        draw(c, rect(dx0 - 20, dy0 - 20, dx1 - dx0 + 40, FLOOR3 - dy0 + 20), '#f4efe4', INK, 5)
        c.drawRect(skia.Rect.MakeLTRB(dx0, dy0, dx1, FLOOR3), fillp('#3a2f2a'))
        glow(c, (dx0 + dx1) / 2, 1050, 200, '#ffd9a0', 0.35 * door_open)
        w = (dx1 - dx0) * (1 - 0.82 * door_open)
        draw(c, rect(dx0, dy0, w, FLOOR3 - dy0), '#5f8a7a', INK, 5)
        if w > 60:
            draw(c, rrect(dx0 + 16, dy0 + 30, w - 32, 200, 8), None, shade('#5f8a7a', -0.25), 4)
            c.drawCircle(dx0 + w - 26, 1060, 10, fillp('#d9c27a'))
        # window next to the door
        draw(c, rect(1000, 820, 220, 200), '#a9c8dc', '#f4efe4', 10)
        # landing + ground
        c.drawRect(skia.Rect.MakeLTRB(-600, FLOOR3, 1700, 2600), fillp(None, 1, shader=lin(0, FLOOR3, 0, 1900, ['#bdb6aa', '#9d968a'])))
        c.drawLine(-600, FLOOR3, 1700, FLOOR3, strokep(INK, 5))
        for k in range(-6, 20):
            c.drawLine(k * 160, FLOOR3, k * 160 - 120, 1900, strokep('#a49d91', 3))
        draw(c, rrect(700, FLOOR3 + 6, 220, 30, 8), '#8a6a4a', INK, 3)   # plain doormat
        # plant pot by the door
        draw(c, poly([(960, 1300), (1040, 1300), (1030, 1220), (970, 1220)]), '#c2683e', INK, 4)
        for k in range(5):
            c.drawPath(smooth_path([(1000, 1220), (990 + k * 8 - 16, 1170), (970 + k * 16 - 30, 1130)], False), strokep('#3f7a46', 7))
        # exterior stairs coming down from the walkway (left), concrete with a metal rail
        steps = 10
        x_top, y_top, x_bot, y_bot = -260, 600, 270, FLOOR3
        run = (x_bot - x_top) / steps
        rise = (y_bot - y_top) / steps
        pts = [(x_top - 140, y_top)]
        for k in range(steps):
            x = x_top + k * run
            y = y_top + k * rise
            pts += [(x, y), (x, y + rise)]
        pts += [(x_bot, y_bot), (x_bot - 200, y_bot), (x_top - 140, y_top + 160)]
        draw(c, poly(pts), '#cfc8bb', INK, 5)
        for k in range(steps):
            x = x_top + k * run
            y = y_top + k * rise
            c.drawLine(x, y, x + run, y, strokep('#e6e0d4', 6))
        c.drawPath(poly([(x_top - 140, y_top + 160), (x_bot - 200, y_bot), (x_bot - 340, y_bot)], True), fillp('#000000', 0.12))
        rail = 170
        c.drawLine(x_top, y_top - rail, x_bot + 10, y_bot - rail, strokep('#3f444c', 10))
        for k in range(0, steps + 1, 2):
            x = x_top + k * run
            y = y_top + k * rise
            c.drawLine(x + 10, y, x + 10, y - rail, strokep('#3f444c', 6))
        c.drawLine(x_bot + 10, y_bot, x_bot + 10, y_bot - rail, strokep('#3f444c', 8))


def cans_state(lt, t_spill):
    """recycling items: (kind, x, y, angle) at time lt; they fly from the bag and roll across the landing"""
    items = []
    if lt < t_spill:
        return items
    d = lt - t_spill
    for k in range(7):
        kind = 'bottle' if k in (2, 5) else 'can'
        x0, y0 = 450, 1110
        vx = 160 + 330 * hash01(k, 91)
        tl = 0.32 + 0.12 * hash01(k, 92)
        if d < tl:
            x = x0 + vx * d
            y = y0 + (FLOOR3 - 22 - y0) * (d / tl) ** 2
        else:
            roll = 1 - math.exp(-(d - tl) * 2.6)
            x = x0 + vx * tl + vx * 0.7 * roll / 2.6 * 2.6 * 0.55
            y = FLOOR3 - 22 + 4 * hash01(k, 93) - 2 * abs(math.sin((d - tl) * 14)) * math.exp(-(d - tl) * 5)
        ang = (d * (500 + 300 * hash01(k, 94))) % 360 if d < tl else 90 + (x - x0) * 0.9
        items.append((kind, x, y, ang, k))
    return items


def draw_items(c, items, s=1.0):
    cols = ['#c0c4ca', '#d06a5a', '#6fb38a', '#e0c070', '#9aa6c9', '#7fb0d0', '#c0c4ca']
    for kind, x, y, ang, k in items:
        if kind == 'can':
            can(c, x, y, s, ang, cols[k % len(cols)])
        else:
            bottle(c, x, y - 4, s * 0.8, ang, '#6fb38a' if k == 2 else '#9fcfd8')


T_SPILL3 = 3.45


def sh_stairs(c, lt, dur, T):
    """line 3: day. Carole at the bottom of the stairs with her walker, hands shaking; the recycling spills; Heidi's door opens."""
    cam = vcam(lt, dur, (560, 980, 1.0), (580, 1010, 1.08), 'io', 0.5, 3)
    door = ease_out(ramp(lt, T_SPILL3 + 0.35, T_SPILL3 + 0.75))
    exterior(c, cam, T, door)
    with vlayer(c, cam, 1.0):
        hC = 600
        u = hC / 90
        xC = 300
        lh, rh = carole_walker_hands('side', T, shake=1.0)
        bag = lt < T_SPILL3
        tip = ease_out(ramp(lt, T_SPILL3 - 0.15, T_SPILL3 + 0.1))
        person(c, 'carole', xC, FLOOR3, hC, T, gest=None, facing=0.45, expr='concerned' if lt > T_SPILL3 else 'neutral', tilt=4,
               lhand=lh, rhand=rh, hold=walker_hold('side', 1.0, T, bag=bag))
        age_lines(c, xC, FLOOR3, hC, 0.45)
        if not bag and tip < 1:   # the bag tipping as it falls
            pass
        if lt >= T_SPILL3:
            # emptied bag slumped on the landing
            bx, by = xC + 30 * u, FLOOR3
            draw(c, smooth_path([(bx - 40, by), (bx + 40, by), (bx + 30, by - 34), (bx - 20, by - 40)], True, 0.5), '#5f8fc4', INK, 4)
        draw_items(c, cans_state(lt, T_SPILL3), 1.0)
        # Heidi steps out and kneels to help
        if door > 0.3:
            e = ease_io(ramp(lt, T_SPILL3 + 0.6, T_SPILL3 + 1.35))
            xH = lerp(820, 690, e)
            kneel = e > 0.85
            hH = 640
            person(c, 'heidi', xH, FLOOR3 + 2, hH, T, gest=None, facing=-0.5, expr='concerned', legs='kneel' if kneel else 'walk',
                   phase=T * 8, lhand=(-22, -14) if kneel else (-14, -36), rhand=(-10, -20) if kneel else (14, -34))
    K.vvignette(c, 0.3)


def sh_twoshot(c, lt, dur, T):
    """line 4 (Carole): close two-shot. Carole looks down at Heidi, embarrassed smile; Heidi frozen mid-pickup with a can."""
    cam = vcam(lt, dur, (560, 960, 1.0), (560, 940, 1.05), 'io', 0.4, 4)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#efdcbb', '#e2cba4'])))
    with vlayer(c, cam, 0.6):
        # Heidi's door frame + a soft window, out of focus
        draw(c, rect(640, 120, 380, 1500), '#3a2f2a', '#f4efe4', 26)
        glow(c, 830, 700, 380, '#ffd9a0', 0.3)
        draw(c, rect(-80, 300, 300, 260), '#a9c8dc', '#f4efe4', 18)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, 1450, 1500, 2600), fillp('#b4ad9f'))
        c.drawLine(-400, 1450, 1500, 1450, strokep(INK, 6))
        hC = 1000
        uC = hC / 90
        xC, yC = 330, 1560
        lh, rh = carole_walker_hands('front', T, shake=0.6)
        person(c, 'carole', xC, yC, hC, T, gest=None, facing=0.35, expr='shy', tilt=6, nod=0.35, lhand=lh, rhand=rh,
               hold=walker_hold('front', 0.6, T))
        age_lines(c, xC, yC, hC, 0.35)
        hH = 940
        xH, yH = 790, 1620
        def hold_can(cv, hands, u):
            if hands[1]:
                can(cv, hands[1][0] - 1 * u, hands[1][1] - 4 * u, u * 0.3, 8, '#c0c4ca')
                cv.drawCircle(hands[1][0], hands[1][1], 3.0 * u, fillp(HEIDI_DAY['skin']))
                cv.drawCircle(hands[1][0], hands[1][1], 3.0 * u, strokep(INK, 4))
        person(c, 'heidi', xH, yH, hH, T, gest=None, legs='kneel', facing=-0.35, expr='frozen' if lt < 0.6 else 'frozen2',
               look=1.4, noblink=lt < 1.5,
               lhand=(-14, -30), rhand=(-16, -46), hold=hold_can)
        # a couple of cans still on the ground between them
        can(c, 560, 1510, 2.2, 90, '#d06a5a')
        bottle(c, 640, 1500, 1.8, 80, '#9fcfd8')
    K.vvignette(c, 0.3)


# --- split reveal
SPLIT_Y0, SPLIT_Y1 = 860, 960


def walker_steps(lt, t0=0.35, period=0.8, n=4):
    """Carole's walker placements: returns (x_offset of walker, lift 0..1, list of landing times)"""
    lands = [t0 + k * period for k in range(n)]
    x, lift = 0.0, 0.0
    for k, tl in enumerate(lands):
        a = tl - 0.32
        if lt >= tl:
            x += 70
        elif lt > a:
            p = (lt - a) / 0.32
            x += 70 * ease_io(p)
            lift = math.sin(p * math.pi)
    return x, lift, lands


def sh_split(c, lt, dur, T):
    """line 5a (Heidi): split frame. Top = Carole's flat above at night, pushing her walker, each landing sends rings across the
    floor; bottom = Heidi in bed below, staring up as the ceiling shakes."""
    z = lerp(1.0, 1.04, ease_io(lt / dur))
    wx, lift, lands = walker_steps(lt)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#05070f'))
    # --- top panel
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, SPLIT_Y0))
    c.translate(540, SPLIT_Y0 / 2)
    c.scale(z, z)
    c.translate(-540, -SPLIT_Y0 / 2)
    c.drawRect(skia.Rect.MakeLTRB(-100, -100, 1200, 1000), fillp(None, 1, shader=lin(0, 0, 0, 800, ['#2a2f4a', '#353a56'])))
    for k in range(-2, 14):
        c.drawLine(k * 100, 0, k * 100, 760, strokep('#30354f', 12))
    glow(c, 900, 300, 300, '#ffcf8a', 0.25)       # a dim table lamp in her flat
    draw(c, rect(860, 360, 80, 120), '#5a4a3a', INK, 4)
    draw(c, poly([(830, 360), (970, 360), (940, 290), (860, 290)]), '#c9a46a', INK, 4)
    draw(c, rect(820, 480, 160, 280), '#4a3f38', INK, 4)
    c.drawRect(skia.Rect.MakeLTRB(-100, 760, 1200, 900), fillp('#4a3d34'))
    c.drawLine(-100, 760, 1200, 760, strokep(INK, 5))
    # shockwave rings at each walker landing (graphic, no letters)
    hC, xC0 = 470, 170
    u = hC / 90
    for tl in lands:
        d = lt - tl
        if 0 <= d < 0.9:
            a = 1 - d / 0.9
            fx = xC0 + 70 * (lands.index(tl) + 1) + 31 * u
            for r in range(3):
                rr = 30 + 380 * d + r * 45
                if rr > 0:
                    c.drawOval(skia.Rect.MakeLTRB(fx - rr, 762 - rr * 0.16, fx + rr, 762 + rr * 0.16), strokep('#ffe08a', 7 - r * 2, a * (0.9 - r * 0.25)))
            c.drawOval(skia.Rect.MakeLTRB(fx - 60, 752, fx + 60, 772), fillp('#ffe08a', 0.5 * a, blur=8))
    xC = xC0 + wx
    lh, rh = carole_walker_hands('side', T, shake=0.5)
    walking = 0 < lift
    person(c, 'carole', xC, 762, hC, T, gest=None, facing=0.45, expr='determined', tilt=5, lhand=lh, rhand=rh,
           legs='walk' if walking else 'stand', phase=lt * 6, hold=walker_hold('side', 0.5, T, lift=lift * 4))
    age_lines(c, xC, 762, hC, 0.45)
    c.drawRect(skia.Rect.MakeLTRB(-100, -100, 1200, 1000), fillp('#0a1030', 0.2))
    c.restore()
    # --- slab (floor / ceiling cross-section) with the shock passing through
    c.drawRect(skia.Rect.MakeLTRB(0, SPLIT_Y0, VW, SPLIT_Y1), fillp('#7a6a5a'))
    c.drawRect(skia.Rect.MakeLTRB(0, SPLIT_Y0, VW, SPLIT_Y0 + 22), fillp('#9a7a5a'))
    for k in range(12):
        c.drawRect(skia.Rect.MakeLTRB(k * 100 + 20, SPLIT_Y0 + 30, k * 100 + 60, SPLIT_Y1 - 18), fillp('#5d5044'))
    c.drawRect(skia.Rect.MakeLTRB(0, SPLIT_Y1 - 16, VW, SPLIT_Y1), fillp('#c9c3b5'))
    c.drawLine(0, SPLIT_Y0, VW, SPLIT_Y0, strokep(INK, 5))
    c.drawLine(0, SPLIT_Y1, VW, SPLIT_Y1, strokep(INK, 5))
    for i, tl in enumerate(lands):
        d = lt - tl
        if 0 <= d < 0.35:
            fx = xC0 + 70 * (i + 1) + 31 * u
            a = 1 - d / 0.35
            yy = SPLIT_Y0 + (SPLIT_Y1 - SPLIT_Y0) * clamp(d / 0.15)
            for s in (-1, 0, 1):
                c.drawLine(fx + s * 30, SPLIT_Y0 + 4, fx + s * 50, yy, strokep('#ffe08a', 6, 0.8 * a))
    # --- bottom panel: Heidi's bedroom
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, SPLIT_Y1, VW, VH))
    shake = jolt(lt, lands, 7)[0]
    c.translate(0, shake)
    c.drawRect(skia.Rect.MakeLTRB(0, SPLIT_Y1, VW, VH), fillp(None, 1, shader=lin(0, SPLIT_Y1, 0, VH, ['#1d2747', '#182040'])))
    for k in range(-1, 13):
        c.drawLine(k * 90, SPLIT_Y1, k * 90, VH, strokep('#212c50', 10))
    draw(c, rect(830, 1110, 220, 260), '#13204a', '#3b4a78', 12)          # moonlit window
    c.drawCircle(970, 1180, 34, fillp('#eef3ff'))
    glow(c, 970, 1180, 130, '#cfe0ff', 0.3)
    c.drawLine(940, 1110, 940, 1370, strokep('#3b4a78', 8))
    # rings spreading across her ceiling under each landing
    for i, tl in enumerate(lands):
        d = lt - tl
        if 0 <= d < 0.8:
            fx = xC0 + 70 * (i + 1) + 31 * u
            for r in range(2):
                rr = 40 + 360 * d + r * 50
                c.drawOval(skia.Rect.MakeLTRB(fx - rr, SPLIT_Y1 - rr * 0.12, fx + rr, SPLIT_Y1 + rr * 0.12),
                           strokep('#ffe08a', 6 - 2 * r, (1 - d / 0.8) * 0.7))
    heidi_in_bed(c, T, expr='welling' if lt > 1.6 else 'stare', look=1.8, mouth=V.mouth('HEIDI', T), noblink=True,
                 at=(500, 1185, 100))
    ceiling_lamp(c, 760, SPLIT_Y1 + 4, 60, lamp_angle(lt, lands, 0.9) * 0.7)
    dust(c, lt, lands, 380, 900, SPLIT_Y1 + 10, 18)
    c.drawRect(skia.Rect.MakeLTRB(0, SPLIT_Y1, VW, VH + 40), fillp('#0a1030', 0.18))
    c.translate(0, -shake)
    K.vvignette(c, 0.3)


def sh_realise(c, lt, dur, T):
    """line 5b (Heidi): daylight close-up, 'That's her walker', then hand over her mouth, eyes welling."""
    cam = vcam(lt, dur, (540, 930, 1.0), (540, 900, 1.07), 'io', 0.4, 5)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#f1dfbf', '#dcc29a'])))
    with vlayer(c, cam, 0.6):
        glow(c, 300, 500, 600, '#fff2d0', 0.6)
        draw(c, rect(780, 150, 400, 1600), '#3a2f2a', '#f4efe4', 26)
        # Carole's walker, out of focus at the left edge
        p = skia.Paint()
        p.setImageFilter(skia.ImageFilters.Blur(10, 10))
        c.saveLayer(None, p)
        for x0 in (40, 230):
            c.drawLine(x0, 1000, x0 + 10, 1800, strokep('#c9ccd2', 34))
        c.drawLine(30, 1000, 250, 1000, strokep('#c9ccd2', 34))
        c.restore()
    with vlayer(c, cam, 1.0):
        h = 1450
        cover = ease_io(ramp(lt, 1.18, 1.45))
        lh = (lerp(-15, -3, cover), lerp(-31, -64, cover))
        rh = (lerp(15, 3.5, cover), lerp(-31, -63.5, cover))
        m = V.mouth('HEIDI', T) if cover < 0.5 else 0
        person(c, 'heidi', 560, 2000, h, T, gest=None, facing=-0.05, expr='welling', mouth=m, lhand=lh, rhand=rh,
               tear=lt > 1.25, noblink=lt > 1.1)
        if cover > 0.6:     # hands over her mouth (drawn over the face; the rig draws the head after the arms)
            u = h / 90
            for hx_, hy_ in ((560 - 3.2 * u, 2000 - 64.5 * u), (560 + 3.6 * u, 2000 - 63.5 * u)):
                c.drawCircle(hx_, hy_, 3.4 * u, fillp(HEIDI_DAY['skin']))
                c.drawCircle(hx_, hy_, 3.4 * u, strokep(INK, 5))
        if lt > 1.25:   # eyes glisten
            u = h / 90
            hx, hy = head_xy(560, 2000, h)
            for s in (-1, 1):
                c.drawCircle(hx - 0.2 * u + s * 5.4 * u + 0.6 * u, hy - 2.6 * u, 0.5 * u, fillp('#ffffff', 0.9))
                c.drawArc(skia.Rect.MakeXYWH(hx - 0.2 * u + s * 5.4 * u - 2.2 * u, hy - 1.2 * u, 4.4 * u, 3 * u), 20, 140, False,
                          strokep('#8fd0ff', 0.7 * u, 0.85 * ramp(lt, 1.25, 1.6)))
    K.vvignette(c, 0.3)


# --- Carole's apartment
FLOOR6 = 1330


def carole_flat(c, cam, T, bright=0.0, new_kitchen=0.0, burner=0.0, fridge_x=None, envelopes=True):
    wall = mix('#b3aa98', '#e9dcc0', bright)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(wall))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-800, 0, 2600, FLOOR6), fillp(None, 1, shader=lin(0, 200, 0, FLOOR6, [mix('#b8ae9b', '#efe2c6', bright),
                                                                                                         mix('#a39a88', '#e2d2b2', bright)])))
        for k in range(-10, 30):   # faded wallpaper stripes
            c.drawLine(k * 110, 0, k * 110, FLOOR6, strokep(mix('#a9a08e', '#e6d6b8', bright), 16, 0.7))
        for k in range(6):          # water stains / peeling (fades as the place brightens)
            c.drawCircle(-300 + 2400 * hash01(k, 71), 300 + 400 * hash01(k, 72), 50 + 40 * hash01(k, 73), fillp('#8a8170', 0.18 * (1 - bright)))
        c.drawRect(skia.Rect.MakeLTRB(-800, FLOOR6 - 30, 2600, FLOOR6), fillp(mix('#8a7d6a', '#c9b48c', bright)))
        # worn carpet
        c.drawRect(skia.Rect.MakeLTRB(-800, FLOOR6, 2600, 2600), fillp(None, 1, shader=lin(0, FLOOR6, 0, 1900, [mix('#7d725f', '#b9a27a', bright),
                                                                                                             mix('#6a604f', '#a48d66', bright)])))
        for k in range(8):
            x = -400 + 2600 * hash01(k, 74)
            c.drawOval(skia.Rect.MakeLTRB(x - 120, FLOOR6 + 80 + 200 * hash01(k, 75), x + 120, FLOOR6 + 120 + 200 * hash01(k, 75)),
                       fillp('#8e836e', 0.5 * (1 - bright)))
        c.drawLine(-800, FLOOR6, 2600, FLOOR6, strokep(INK, 5))
        # window with net curtain
        draw(c, rect(-180, 360, 280, 380), mix('#9aaebb', '#bfe0f0', bright), '#e8e2d6', 12)
        # side table with a pile of unopened (blank) envelopes
        draw(c, rect(-40, 1060, 260, 34), '#7a5a40', INK, 5)
        for x in (-20, 190):
            c.drawLine(x, 1094, x, FLOOR6, strokep(INK, 14))
            c.drawLine(x, 1094, x, FLOOR6, strokep('#7a5a40', 8))
        if envelopes:
            for k in range(7):
                ex = 90 + 16 * math.sin(k * 2.1)
                ey = 1050 - k * 13
                c.save()
                c.translate(ex, ey)
                c.rotate(8 * math.sin(k * 1.7))
                draw(c, rect(-60, -9, 120, 18), '#f1ead8', INK, 3)
                c.drawPath(poly([(-58, -8), (0, 3), (58, -8)], False), strokep('#b9b09a', 2))
                c.restore()
        # kitchen run: counter + old fridge (door hanging open, dark, warm) OR the new one
        draw(c, rect(1180, 1000, 300, 330), '#8a7a62', INK, 5)
        draw(c, rect(1170, 980, 320, 30), '#a8a090', INK, 4)
        if new_kitchen < 1:
            a = 1 - new_kitchen
            c.saveLayerAlpha(None, int(255 * a)) if a < 1 else c.save()
            fx0 = 830
            draw(c, rrect(fx0, 640, 300, 690, 18), '#d9d2bf', INK, 6)
            c.drawRect(skia.Rect.MakeLTRB(fx0 + 16, 660, fx0 + 284, 1310), fillp('#2a2620'))   # dark inside, no light
            for k in range(3):
                c.drawLine(fx0 + 20, 820 + k * 160, fx0 + 280, 820 + k * 160, strokep('#4a443a', 6))
            sw_ = 10 * math.sin(T * 1.1)
            draw(c, poly([(fx0, 650), (fx0 - 150, 600 + sw_), (fx0 - 150, 1290 + sw_), (fx0, 1320)]), '#cfc7b2', INK, 6)
            c.drawLine(fx0 - 130, 760 + sw_, fx0 - 130, 900 + sw_, strokep('#8a8270', 8))
            # tiny mini-fridge on the floor beside it
            draw(c, rrect(1520, 1150, 150, 180, 12), '#e4e0d6', INK, 5)
            c.drawLine(1650, 1180, 1650, 1240, strokep('#8a8270', 6))
            # cold old stove, no flame
            draw(c, rect(1720, 1000, 300, 330), '#cfc9bc', INK, 6)
            draw(c, rect(1740, 1100, 260, 200), '#6a665e', INK, 4)
            for k in range(2):
                c.drawOval(skia.Rect.MakeLTRB(1750 + k * 140, 975, 1850 + k * 140, 1000), fillp('#3a3834'))
            for k in range(4):
                c.drawCircle(1760 + k * 60, 1050, 10, fillp('#5a564e'))
            c.restore()
        if new_kitchen > 0:
            a = new_kitchen
            c.saveLayerAlpha(None, int(255 * a)) if a < 1 else c.save()
            fx0 = 830 if fridge_x is None else fridge_x
            # new fridge: white, closed, plain (no brand)
            draw(c, rrect(fx0, 620, 300, 710, 22), '#f6f7f8', INK, 6)
            c.drawLine(fx0 + 4, 880, fx0 + 296, 880, strokep(INK, 4))
            c.drawLine(fx0 + 260, 700, fx0 + 260, 830, strokep('#9aa0a8', 10))
            c.drawLine(fx0 + 260, 930, fx0 + 260, 1100, strokep('#9aa0a8', 10))
            c.drawLine(fx0 + 40, 650, fx0 + 40, 1290, strokep('#ffffff', 12, 0.7))
            # new stove with blue burner flames
            draw(c, rect(1720, 1000, 300, 330), '#f2f2f0', INK, 6)
            draw(c, rect(1740, 1100, 260, 200), '#2a2c32', INK, 4)
            c.drawRect(skia.Rect.MakeLTRB(1755, 1120, 1985, 1200), fillp('#ffffff', 0.12))
            for k in range(2):
                bx = 1800 + k * 140
                c.drawOval(skia.Rect.MakeLTRB(bx - 52, 975, bx + 52, 1000), fillp('#2a2a2e'))
                if burner > 0 and k == 0:
                    fl = burner
                    glow(c, bx, 950, 220, '#6fa8ff', 0.65 * fl)
                    for j in range(9):
                        ang = -70 + j * 17.5
                        hgt = (52 + 12 * math.sin(T * 23 + j * 1.7)) * fl
                        x0 = bx + 44 * math.sin(math.radians(ang))
                        c.drawPath(smooth_path([(x0 - 7, 984), (x0 - 2, 984 - hgt * 0.6), (x0, 984 - hgt), (x0 + 3, 984 - hgt * 0.5),
                                                (x0 + 7, 984)], True, 0.5), fillp('#4f8cff', 0.9))
                        c.drawPath(smooth_path([(x0 - 3, 984), (x0, 984 - hgt * 0.55), (x0 + 3, 984)], True, 0.5), fillp('#bfe0ff', 0.9))
            for k in range(4):
                c.drawCircle(1760 + k * 60, 1050, 10, fillp('#9aa0a8'))
            c.restore()


def sh_flat(c, lt, dur, T):
    """line 6: inside Carole's flat, muted: blank envelopes, walker; pan to the broken fridge, the mini-fridge, the cold stove;
    Heidi takes it in."""
    T_CUT6 = 2.4          # story 24.45 s, in the pause after "and lived alone."
    if lt < T_CUT6:       # (a) Carole by her pile of unopened envelopes, slow push
        cam = vcam(lt, T_CUT6, (300, 990, 1.0), (330, 975, 1.07), 'io', 0.5, 61)
    else:                 # (b) fridge -> mini-fridge -> cold stove, Heidi taking it in (Carole out of frame)
        l2 = lt - T_CUT6
        p2 = ease_io(ramp(l2, 2.3, 3.2))
        cam = VCam(lerp(1130, 1520, p2) + 5 * math.sin(lt * 0.9), 980 + 4 * math.sin(lt * 0.7), lerp(1.0, 1.04, l2 / (dur - T_CUT6)))
    carole_flat(c, cam, T)
    with vlayer(c, cam, 1.0):
        hC = 640
        lh, rh = carole_walker_hands('side', T, shake=0.25)
        person(c, 'carole', 360, FLOOR6, hC, T, gest=None, facing=0.45, expr='shy', tilt=4, lhand=lh, rhand=rh,
               hold=walker_hold('side', 0.25, T))
        age_lines(c, 360, FLOOR6, hC, 0.45)
        look = ease_io(ramp(lt, 4.7, 5.2))
        person(c, 'heidi', 1390, FLOOR6, 660, T, gest=None, facing=lerp(-0.5, 0.5, look), expr='concerned', look=0.0,
               lhand=(-4, -46), rhand=(14, -30))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#6a6a70', 0.10))
    K.vvignette(c, 0.4)


# --- montage
def heidi_kitchen(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#f3e3c4'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, 0, 1500, 1330), fillp(None, 1, shader=lin(0, 0, 0, 1330, ['#f6e7c9', '#ead3a8'])))
        for r in range(6):
            for k in range(-3, 12):
                draw(c, rect(k * 110 + (r % 2) * 55, 700 + r * 50, 110, 50), '#f2ece0', '#d8cbb4', 2)
        glow(c, 300, 300, 500, '#fff2cf', 0.6)
        draw(c, rect(-400, 1000, 1900, 40), '#b88a5a', INK, 5)
        draw(c, rect(-400, 1040, 1900, 900), '#c79b6a', INK, 5)
        for k in range(-2, 8):
            draw(c, rect(k * 220 + 20, 1080, 190, 240), None, '#a77b4c', 4)


def sh_cook(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 960, 1.05), (570, 940, 1.12), 'io', 0.5, 71)
    heidi_kitchen(c, cam, T)
    with vlayer(c, cam, 1.0):
        # stove top with a flame under a pot (Heidi's own working stove)
        draw(c, rect(560, 960, 420, 50), '#e9e6e0', INK, 5)
        for j in range(7):
            x0 = 680 + j * 25
            c.drawPath(smooth_path([(x0 - 6, 962), (x0, 940 - 6 * math.sin(T * 21 + j)), (x0 + 6, 962)], True, 0.5), fillp('#4f8cff', 0.9))
        draw(c, rrect(620, 820, 240, 140, 18), '#b9bec4', INK, 6)
        c.drawLine(600, 840, 880, 840, strokep(INK, 8))
        steam(c, 740, 800, T, 1.4, 6, 0.75, 4)
        stir = math.sin(lt * 9)
        person(c, 'heidi', 400, 1500, 900, T, gest=None, facing=0.4, expr='smile', lhand=(-14, -32), rhand=(28 + 3 * stir, -46))
        sp = (400 + (28 + 3 * stir) * 10, 1500 - 46 * 10)
        c.drawLine(sp[0], sp[1], sp[0] + 70 + 20 * stir, 860, strokep(INK, 16))
        c.drawLine(sp[0], sp[1], sp[0] + 70 + 20 * stir, 860, strokep('#b07a44', 10))
    K.vvignette(c, 0.25)


def sh_sweep(c, lt, dur, T):
    cam = vcam(lt, dur, (560, 980, 1.0), (520, 960, 1.06), 'io', 0.5, 72)
    carole_flat(c, cam, T, bright=0.45, envelopes=False)
    with vlayer(c, cam, 1.0):
        sw_ = math.sin(lt * 10)
        person(c, 'heidi', 520, FLOOR6, 680, T, gest=None, facing=0.3, expr='happy', lhand=(8 + 6 * sw_, -40), rhand=(16 + 6 * sw_, -30))
        u = 680 / 90
        top = (520 + (8 + 6 * sw_) * u, FLOOR6 - 46 * u)
        bot = (520 + 40 * u + 10 * sw_ * u, FLOOR6 - 4)
        c.drawLine(top[0], top[1], bot[0], bot[1], strokep('#8a5a34', 12))
        draw(c, poly([(bot[0] - 50, FLOOR6), (bot[0] + 50, FLOOR6), (bot[0] + 24, bot[1] - 50), (bot[0] - 24, bot[1] - 50)]),
             '#d9b45a', INK, 5)
        for k in range(8):      # dust puffs swept away
            ph = (lt * 1.8 + k / 8) % 1
            c.drawCircle(bot[0] + 60 + 220 * ph, FLOOR6 - 20 - 60 * ph * hash01(k, 5), 10 + 24 * ph, fillp('#e8dcc4', 0.6 * (1 - ph)))
        lh, rh = carole_walker_hands('side', T, 0.2)
        person(c, 'carole', 860, FLOOR6, 640, T, gest=None, facing=-0.45, flip=True, expr='smile', lhand=lh, rhand=rh,
               hold=walker_hold('side', 0.2, T))
    K.vvignette(c, 0.25)


def sh_call(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 940, 1.0), (540, 920, 1.08), 'io', 0.5, 73)
    carole_flat(c, VCam(1300 + 20 * lt, 980, 1.2), T, bright=0.5)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#f3e3c4', 0.35))
    with vlayer(c, cam, 1.0):
        h = 1350
        u = h / 90
        nodk = 0.25 * math.sin(lt * 6)
        person(c, 'heidi', 540, 2000, h, T, gest=None, facing=0.3, expr='determined', lhand=(-15, -30), rhand=(13.5, -68), nod=nodk)
        hx, hy = head_xy(540, 2000, h)
        phone_prop(c, hx + 14 * u, hy + 1 * u, 2.6, 18, back=True)
        # little sound arcs = talking on the phone (no text)
        for k in range(3):
            a = 0.5 + 0.5 * math.sin(lt * 8 - k)
            c.drawArc(skia.Rect.MakeXYWH(hx + 18 * u + k * 30, hy - 60 - k * 30, 80 + k * 60, 120 + k * 60), -50, 100, False,
                      strokep('#ffffff', 8, 0.6 * a))
    K.vvignette(c, 0.25)


def sh_newkit(c, lt, dur, T):
    """new stove lights blue (Heidi turns the knob), pan left: a delivery worker wheels in the new fridge (plain, no brand)"""
    pan = ease_io(ramp(lt, 0.75, 1.6))
    cam = VCam(lerp(1780, 920, pan) + 4 * math.sin(lt), 975 + 3 * math.sin(lt * 0.8), lerp(1.06, 1.0, pan))
    roll = ease_out(ramp(lt, 0.3, 1.45))
    fx = lerp(250, 830, roll)
    burner = ease_out(ramp(lt, 0.18, 0.4))
    carole_flat(c, cam, T, bright=lerp(0.6, 1.0, ease_io(lt / dur)), new_kitchen=1.0, burner=burner, fridge_x=fx, envelopes=False)
    with vlayer(c, cam, 1.0):
        lh, rh = carole_walker_hands('side', T, 0.2)
        person(c, 'carole', 1140, FLOOR6, 630, T, gest=None, facing=-0.45, flip=True, expr='happy', lhand=lh, rhand=rh,
               hold=walker_hold('side', 0.2, T))
        person(c, 'heidi', 1660, FLOOR6, 660, T, gest=None, facing=0.45, expr='happy', lhand=(-14, -32),
               rhand=(24, -44) if lt < 0.6 else (18, -36))
        # delivery worker (plain grey cap and shirt, no logo) pushing a hand truck from the left
        moving = roll < 0.98
        wx = fx - 170
        c.drawLine(fx - 20, FLOOR6 - 8, wx + 70, FLOOR6 - 470, strokep(INK, 18))
        c.drawLine(fx - 20, FLOOR6 - 8, wx + 70, FLOOR6 - 470, strokep('#4a4e56', 11))
        draw(c, oval(fx - 10, FLOOR6 - 22, 24, 24), '#2a2c32', INK, 4)
        wk = dict(name='worker', skin='#c99470', hair='short', hair_col='#2a1f19', top='tee', top_col='#7a808a',
                  pants='#3a3e46', shoes='#2a2a2a', seed=75)
        draw_person(c, wk, wx, FLOOR6, 640, dict(facing=0.5, expr='smile', legs='walk' if moving else 'stand',
                                                 phase=lt * 9, lhand=(9, -60), rhand=(11, -57)), T)
    K.vvignette(c, 0.22)


MONTAGE = [(0.0, 0.85, sh_cook), (0.85, 1.75, sh_sweep), (1.75, 3.2, sh_call), (3.2, 99, sh_newkit)]


def sh_montage(c, lt, dur, T):
    for a, b, fn in MONTAGE:
        if a <= lt < b:
            break
    b = min(b, dur)
    fn(c, lt - a, b - a, T)
    if a > 0 and lt - a < 0.12:      # quick flash transition
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#fff8e6', 0.55 * (1 - (lt - a) / 0.12)))


# --- viral + jar
def living_room(c, cam, T, warm=0.0, night=0.0):
    wall = mix('#e9dcc0', '#d9b88a', warm)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(wall))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-600, 0, 1700, 1460), fillp(None, 1, shader=lin(0, 0, 0, 1460, [mix('#efe2c6', '#d7ae7a', warm),
                                                                                                    mix('#e2d2b2', '#c69a66', warm)])))
        draw(c, rect(80, 300, 300, 360), mix('#bfe0f0', '#2a3a6a', warm), '#f4efe4', 12)
        # floor lamp (right)
        c.drawLine(930, 1460, 930, 640, strokep(INK, 12))
        c.drawLine(930, 1460, 930, 640, strokep('#7a6a50', 7))
        draw(c, poly([(850, 650), (1010, 650), (980, 540), (880, 540)]), '#f0c878', INK, 5)
        glow(c, 930, 640, 380 + 140 * warm, '#ffd590', 0.35 + 0.3 * warm)
        c.drawRect(skia.Rect.MakeLTRB(-600, 1460, 1700, 2600), fillp(None, 1, shader=lin(0, 1460, 0, 1900, ['#b9a27a', '#a48d66'])))
        c.drawLine(-600, 1460, 1700, 1460, strokep(INK, 5))
        # couch
        draw(c, rrect(70, 930, 940, 330, 60), '#7a8fb0', INK, 6)
        draw(c, rrect(40, 1080, 140, 330, 50), '#6a7fa0', INK, 6)
        draw(c, rrect(900, 1080, 140, 330, 50), '#6a7fa0', INK, 6)
        draw(c, rrect(150, 1180, 780, 130, 30), '#8aa0c0', INK, 6)
        draw(c, rect(150, 1300, 780, 110), '#6a7fa0', INK, 6)


def sitting(c, who, x, seat_y, h, T, spec=None, **st):
    """front-view sitting figure: hips on the seat, shins straight down to the floor"""
    u = h / 90
    s = spec or (CAROLE if who == 'carole' else HEIDI_DAY)
    for k in (-1, 1):
        x0 = x + k * 6 * u
        c.drawLine(x0, seat_y + 2 * u, x0 + k * 0.5 * u, seat_y + 26 * u, strokep(INK, 4.2 * u + 4))
        c.drawLine(x0, seat_y + 2 * u, x0 + k * 0.5 * u, seat_y + 26 * u, strokep(s['pants'], 4.2 * u))
        draw(c, oval(x0 + k * 0.5 * u, seat_y + 26 * u, 4.2 * u, 2.3 * u), s['shoes'] or s['skin'], INK, 3)
    person(c, who, x, seat_y + 24 * u, h, T, spec=spec, legs='none', shadow=False, **st)


def sh_viral(c, lt, dur, T):
    """line 8a: Heidi films a selfie video with Carole; hearts and envelope icons stream up and multiply into a wall of hearts"""
    cam = vcam(lt, dur, (540, 1000, 1.05), (540, 1040, 1.12), 'io', 0.5, 8)
    living_room(c, cam, T)
    u = 700 / 90
    with vlayer(c, cam, 1.0):
        sitting(c, 'carole', 380, 1200, 680, T, gest=None, facing=0.2, expr='happy', lhand=(-14, -32), rhand=(10, -34))
        age_lines(c, 380, 1200 + 24 * 680 / 90, 680, 0.2)
        sitting(c, 'heidi', 700, 1200, 700, T, gest=None, facing=-0.2, expr='happy', lhand=(-14, -34), rhand=(26, -76))
        px, py = 700 + 26 * u, 1200 + 24 * u - 76 * u - 40
        phone_prop(c, px, py, 1.5, -10, back=True)
    # hearts / envelopes float up from the phone (screen coords)
    sx, sy = 540 + (px - cam.cx) * cam.z, 960 + (py - cam.cy) * cam.z
    for k in range(26):
        t0 = 0.15 + k * 0.11
        d = lt - t0
        if d <= 0:
            continue
        ph = d / 1.6
        tx = 120 + 840 * hash01(k, 31)
        ty = 140 + 560 * hash01(k, 32)
        e = ease_out(clamp(ph))
        x = lerp(sx, tx, e) + 14 * math.sin(lt * 3 + k)
        y = lerp(sy, ty, e)
        sc = lerp(0.4, 1.0, e)
        if k % 5 == 3:
            envelope_icon(c, x, y, 1.2 * sc)
        else:
            heart(c, x, y, 34 * sc, ['#ff5c7a', '#ff7e9a', '#ff4a6a', '#ff9ab0'][k % 4])
    # the wall of hearts fills in
    wall = ease_io(ramp(lt, 1.6, 3.0))
    if wall > 0:
        n = int(wall * 60)
        for k in range(n):
            gx = 110 + (k % 10) * 95 + (k // 10 % 2) * 45
            gy = 150 + (k // 10) * 92
            if gy > 720:
                continue
            pop = ease_out(clamp((wall * 60 - k) / 4))
            heart(c, gx, gy, 30 * pop, ['#ff5c7a', '#ff7e9a', '#ff4a6a', '#ff9ab0'][(k * 7) % 4], 0.92)
    K.vvignette(c, 0.25)


def sh_jar(c, lt, dur, T):
    """line 8b: a plain glass jar fills with coins and paper hearts (no figures, no labels)"""
    cam = vcam(lt, dur, (540, 1000, 1.0), (540, 960, 1.1), 'io', 0.5, 9)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e7cfa4'))
    with vlayer(c, cam, 0.5):
        glow(c, 300, 400, 600, '#fff2d0', 0.6)
        for k in range(6):
            c.drawCircle(-100 + 260 * k, 700 + 120 * math.sin(k), 120, fillp(['#d9b88a', '#c9a77a', '#e6c99a'][k % 3], 0.7, blur=30))
    with vlayer(c, cam, 1.0):
        draw(c, rect(-300, 1260, 1700, 60), '#b88a5a', INK, 5)
        draw(c, rect(-300, 1320, 1700, 800), '#a8794a', INK, 5)
        jx0, jx1, jy0, jy1 = 330, 750, 640, 1262
        fill = lerp(1220, 760, ease_io(ramp(lt, 0.2, dur - 0.2)))
        c.save()
        c.clipPath(rrect(jx0 + 10, jy0 + 40, jx1 - jx0 - 20, jy1 - jy0 - 50, 50), doAntiAlias=True)
        y = 1250
        k = 0
        while y > fill:
            for i in range(9):
                x = jx0 + 30 + i * 46 + (k % 2) * 23
                if (k * 9 + i) % 11 == 4:
                    heart(c, x, y, 18, '#ff7e9a')
                else:
                    draw(c, oval(x, y, 22, 9), ['#e8c25a', '#d9b04a', '#c9c4b8'][(k + i) % 3], INK, 2.5)
            y -= 16
            k += 1
        c.restore()
        # falling coins / hearts
        for k in range(14):
            t0 = k * 0.21
            d = (lt - t0)
            if d < 0 or d > 0.6:
                continue
            x = jx0 + 80 + 260 * hash01(k, 41)
            yy = 300 + 1300 * d * d * 2.2
            if yy > fill:
                continue
            if k % 4 == 1:
                heart(c, x, yy, 22, '#ff5c7a')
            else:
                c.save()
                c.translate(x, yy)
                c.rotate(d * 600)
                draw(c, oval(0, 0, 22, 9), '#e8c25a', INK, 2.5)
                c.restore()
        # glass
        draw(c, rrect(jx0, jy0 + 30, jx1 - jx0, jy1 - jy0 - 30, 60), '#dff2ff', INK, 6, fa=0.18)
        c.drawLine(jx0 + 40, jy0 + 120, jx0 + 40, jy1 - 60, strokep('#ffffff', 16, 0.5))
        draw(c, rrect(jx0 + 20, jy0, jx1 - jx0 - 40, 50, 14), '#cfe6f2', INK, 5, fa=0.5)
    K.vvignette(c, 0.25)


# --- couch
def lap_plate(T, seed, skin=None):
    """rig hold callback: a hot meal on a plate resting on the lap, both hands on its rim"""
    skin = skin or HEIDI_DAY['skin']

    def hold(c, hands, u):
        y = -23 * u
        draw(c, oval(0, y, 12 * u, 3.2 * u), '#f4efe4', INK, max(2, 0.9 * u))
        draw(c, oval(-2 * u, y - 0.8 * u, 6 * u, 1.8 * u), '#d98a4a', None, 0)
        draw(c, oval(4 * u, y - 0.6 * u, 3 * u, 1.4 * u), '#7fb069', None, 0)
        for k in range(3):
            ph = (T * 0.5 + k / 3 + 0.3 * seed) % 1.0
            c.drawCircle(math.sin(ph * 6 + k) * 2 * u + (k - 1) * 2.5 * u, y - 3 * u - ph * 14 * u, (1.2 + 2.5 * ph) * u,
                         fillp('#ffffff', 0.45 * math.sin(ph * math.pi)))
        for hd in hands:
            if hd:
                c.drawCircle(hd[0], hd[1], 3.0 * u, fillp(skin))
                c.drawCircle(hd[0], hd[1], 3.0 * u, strokep(INK, max(2.2, u * 1.05) * 0.8))
    return hold


def couch_scene(c, cam, T, lt):
    living_room(c, cam, T, warm=1.0)
    with vlayer(c, cam, 1.0):
        laugh = ramp(lt, 0.9, 1.1)
        hH = 720
        sitting(c, 'heidi', 680, 1200, hH, T, gest=None, facing=-0.15, expr='laugh' if laugh else 'happy',
                lhand=(-11, -25), rhand=(11, -25), tear=True, hold=lap_plate(T, 1))
        # Carole leaning her head on Heidi's shoulder, a plate on her lap too
        hC = 600
        sitting(c, 'carole', 400, 1200, hC, T, gest=None, facing=0.3, expr='tender', tilt=14, rot=9,
                lhand=(-11, -25), rhand=(11, -25), hold=lap_plate(T, 2, CAROLE['skin']))
    K.vvignette(c, 0.3)


def sh_couch(c, lt, dur, T):
    """line 9 (Heidi): side by side on Carole's couch with a hot meal, Carole's head on Heidi's shoulder; Heidi laughs, wipes a tear"""
    cam = vcam(lt, dur, (560, 1010, 1.12), (550, 1040, 1.2), 'io', 0.5, 10)
    couch_scene(c, cam, T, lt)


SLAB = 220


def sh_tilt(c, lt, dur, T):
    """line 10: tilt down from the couch through the floor into Heidi's dark bedroom; settle on the opening frame (loop)"""
    t_end = dur - 1.0 / K.FPS
    s = ease_io(ramp(lt, 0.45, 2.35))
    off = s * (VH + SLAB)
    # upper: the couch scene (camera keeps drifting from where shot 9 left it)
    cam_u = vcam(2.67 + lt, 2.67, (560, 1010, 1.12), (550, 1040, 1.2), 'io', 0.5, 10)
    if off < VH:
        c.save()
        c.translate(0, -off)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, VH))
        couch_scene(c, cam_u, T, 2.67 + lt)
        c.restore()
    # slab
    y0 = VH - off
    if y0 < VH and y0 + SLAB > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, y0, VW, y0 + SLAB), fillp('#5d5044'))
        c.drawRect(skia.Rect.MakeLTRB(0, y0, VW, y0 + 40), fillp('#9a7a5a'))
        for k in range(12):
            c.drawRect(skia.Rect.MakeLTRB(k * 100 + 20, y0 + 50, k * 100 + 70, y0 + SLAB - 30), fillp('#463c33'))
        c.drawRect(skia.Rect.MakeLTRB(0, y0 + SLAB - 26, VW, y0 + SLAB), fillp('#2a3050'))
        c.drawLine(0, y0, VW, y0, strokep(INK, 6))
        c.drawLine(0, y0 + SLAB, VW, y0 + SLAB, strokep(INK, 6))
    # lower: the bedroom, camera easing onto the exact opening camera at the last frame
    yb = VH + SLAB - off
    if yb < VH:
        u = ease_out(clamp((lt - 0.45) / (t_end - 0.45)))
        cam_b = VCam(CAM0[0], lerp(CAM0[1] - 60, CAM0[1], u), lerp(CAM0[2] + 0.05, CAM0[2], u))
        c.save()
        c.translate(0, yb)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, VH))
        end_bed(c, cam_b, T)
        c.restore()


SHOTS = [
    (0.0, 5.0, sh_bed), (5.0, 8.42, sh_situp), (8.42, 13.72, sh_stairs), (13.72, 17.0, sh_twoshot), (17.0, 20.25, sh_split),
    (20.25, 22.05, sh_realise), (22.05, 28.1, sh_flat), (28.1, 33.18, sh_montage), (33.18, 36.45, sh_viral),
    (36.45, 39.65, sh_jar), (39.65, 42.32, sh_couch), (42.32, 999, sh_tilt),
]


def frame(c, T):
    """output time -> story time"""
    frame_story(c, T + OFF)


def frame_story(c, T):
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
CUTS = [s[0] for s in SHOTS[1:]] + [28.1 + m[0] for m in MONTAGE[1:]]


def sfx(n):
    from scipy.signal import lfilter, butter
    SR = K.SR
    rng = np.random.default_rng(57)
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

    def thud(g=0.9, muffle=1.0):
        """heavy ceiling thud: low sine drop + muffled body knock + a little rattle"""
        t = t_(0.9)
        f = 48 + 40 * np.exp(-t * 18)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
        knock = lp(rng.standard_normal(len(t)), 260 * muffle) * np.exp(-t * 30) * 3.0
        rattle = bp(rng.standard_normal(len(t)), 1800, 5000) * np.exp(-((t - 0.05) / 0.06) ** 2) * 0.04
        x = body + knock + rattle
        return x / np.abs(x).max() * g

    def trickle(d=1.6, g=0.012):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 2500, 7000) * np.exp(-t * 1.8) * (rng.random(len(t)) > 0.97)
        return lp(x, 6000) * g * 30

    def clink(f0, g=0.06):
        t = t_(0.25)
        return (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 2.76 * t)) * np.exp(-t * 28) * g

    def can_hit(g=0.12):
        t = t_(0.3)
        x = bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 40) * 0.6
        f0 = rng.uniform(1500, 2600)
        x += (np.sin(2 * np.pi * f0 * t) + 0.6 * np.sin(2 * np.pi * f0 * 1.6 * t)) * np.exp(-t * 22) * 0.5
        return x * g

    def bottle_hit(g=0.10):
        t = t_(0.3)
        f0 = rng.uniform(700, 1100)
        return (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 18) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 50) * 0.4) * g

    def whoosh(d=0.3, g=0.035):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * g

    def burner(g=0.12):
        """gas burner: ignition click-click + soft roaring whoosh"""
        out = np.zeros(int(1.6 * SR))
        for tc in (0.0, 0.11):
            tt = t_(0.02)
            K.place(out, bp(rng.standard_normal(len(tt)), 2000, 8000) * np.exp(-tt * 300) * 0.5, tc)
        t = t_(1.4)
        roar = bp(rng.standard_normal(len(t)), 250, 2500) * np.minimum(1, t / 0.08) * np.exp(-np.clip(t - 0.3, 0, None) * 1.2)
        K.place(out, roar / np.abs(roar).max() * 0.6, 0.15)
        return out * g

    def pop(g=0.05):
        t = t_(0.12)
        f = 600 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * g

    def room(d, g=0.006, fc=220):
        x = lp(rng.standard_normal(int(d * SR)), fc)
        return x / np.abs(x).max() * g

    def roll(d, g=0.02):
        t = t_(d)
        x = lp(rng.standard_normal(len(t)), 300) * (1 + 0.5 * np.sin(2 * np.pi * 9 * t))
        return x / np.abs(x).max() * g

    def swish(g=0.03):
        t = t_(0.25)
        x = bp(rng.standard_normal(len(t)), 1500, 6000) * np.sin(np.pi * t / 0.25) ** 2
        return x / np.abs(x).max() * g

    def bubble_pot(d, g=0.02):
        out = np.zeros(int(d * SR))
        for _ in range(int(d * 18)):
            tt = t_(0.05)
            f0 = rng.uniform(300, 700)
            K.place(out, np.sin(2 * np.pi * (f0 + 2000 * tt) * tt) * np.exp(-tt * 60) * g, rng.uniform(0, d - 0.05))
        return out

    # night room tone: bedroom (shots 1-2, split, the loop return) - same level at the start and the end
    tt = np.arange(n) / SR
    rt = room(TOTAL + 1, 0.007)
    env = np.zeros(n)
    env[tt < 8.42] = 1.0
    env[(tt >= 17.0) & (tt < 20.25)] = 0.8
    env[tt >= 42.32 + 1.0] = 1.0
    env = lfilter([0.0005], [1, -0.9995], env)
    env[tt < 0.5] = 1.0
    fx += rt[:n] * env
    # the two thuds, synced to the spoken "Thud. Thud."
    for th in THUDS:
        K.place(fx, thud(0.95), th - 0.01, 1.0)
        K.place(fx, trickle(), th + 0.08, 1.0)
    K.place(fx, thud(0.35, 0.7), 5.0 + 2.55, 1.0)          # softer bump while she films
    # line 3: cans clattering across the landing + a door latch
    t_sp = 8.42 + T_SPILL3
    for k in range(7):
        tl = t_sp + 0.32 + 0.12 * hash01(k, 92)
        if k in (2, 5):
            K.place(fx, bottle_hit(0.12), tl)
            K.place(fx, bottle_hit(0.06), tl + 0.18)
        else:
            K.place(fx, can_hit(0.14), tl)
            K.place(fx, can_hit(0.07), tl + 0.15 + 0.05 * hash01(k, 3))
            K.place(fx, fade(roll(0.6, 0.012), 0.02, 0.3), tl + 0.05)
    K.place(fx, clink(1200, 0.03), t_sp + 0.4)
    tl = t_ (0.03)
    K.place(fx, bp(rng.standard_normal(len(tl)), 800, 5000) * np.exp(-tl * 150) * 0.08, t_sp + 0.36)    # door latch
    # split reveal: muffled walker thuds with each landing
    _, _, lands = walker_steps(0.0)
    for tl_ in lands:
        K.place(fx, thud(0.45, 0.6), 17.0 + tl_ - 0.01, 1.0)
    # montage: pot bubbling, broom swishes, burner whoosh, fridge roll
    K.place(fx, fade(bubble_pot(0.85, 0.03), 0.05, 0.2), 28.1)
    for k in range(4):
        K.place(fx, swish(0.035), 28.1 + 0.85 + 0.1 + k * 0.31)
    K.place(fx, burner(0.13), 28.1 + 3.2 + 0.16)
    K.place(fx, fade(roll(1.0, 0.03), 0.1, 0.3), 28.1 + 3.2 + 0.55)
    # hearts: soft pops as icons appear, coins clinking into the jar
    for k in range(26):
        K.place(fx, pop(0.03 + 0.01 * (k % 3)), 33.18 + 0.15 + k * 0.11)
    for k in range(14):
        t0 = k * 0.21
        if k % 4 != 1:
            K.place(fx, clink(rng.uniform(2200, 3400), 0.035), 36.45 + t0 + 0.42)
    # whooshes on the cuts; a long soft one for the tilt through the floor
    for tc in CUTS:
        if tc in (8.42, 28.1 + 0.85, 28.1 + 1.75, 28.1 + 3.2, 13.72, 20.25, 22.05, 33.18, 36.45, 39.65):
            K.place(fx, whoosh(), tc - 0.15)
    K.place(fx, whoosh(1.6, 0.04), 42.32 + 0.5)
    K.place(fx, fade(room(13.0, 0.004, 300), 0.3, 0.3), 22.05)
    return fx


def build_audio():
    ns = int(round(TOTAL * K.SR))
    i0 = int(round(OFF * K.SR))
    n = ns - i0
    voice = np.zeros(n)
    vx = V.x[i0:i0 + n]
    voice[:len(vx)] = vx
    x = K.load_track(MUSIC)
    # video bars: 0-4 suspense (track bars 16-20, lines 1-3) -> 4-6.5 suspense again (track 16-18.5, lines 4-5)
    # -> 6.5-8.5 tender (track 4-6, line 6) -> 8.5-11 lift (track 20-22.5, lines 7-8) -> 11-12.75 folk (track 28-29.75, line 8b-9)
    # -> 12.75-13.5 resolve (track 40-40.75, line 10), faded out over the last 0.8 s (clean ending / soft loop seam).
    # (output time; story time = output + 0.2 s)
    segs = [(16 * B, 20 * B), (16 * B, 18.5 * B), (4 * B, 6 * B), (20 * B, 22.5 * B), (28 * B, 29.75 * B), (40 * B, 40.75 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.8)
    tt = np.arange(n) / K.SR
    g = np.ones(n)
    # the suspense section is quieter than the rest: lift it under lines 1-5
    g *= 10 ** ((4.5 * np.clip((tt - 0.25) / 1.0, 0, 1) * (1 - np.clip((tt - 21.0) / 1.2, 0, 1))) / 20)
    g *= np.clip(tt / 0.04, 0, 1)        # declick at the very start (follows the faded end on the loop)
    mus = mus * g[:, None]
    fx = sfx(ns)[i0:i0 + n]
    st = K.mix(voice, fx, mus, os.path.join(WORK, 'mix.wav'), target=-14.0, bed=-24.0, tp=-3.0)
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
