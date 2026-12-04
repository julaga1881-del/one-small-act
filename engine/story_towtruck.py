"""Short: "Grandpa's Tow Truck" (2026-12-tow-truck). Whitehall, Michigan: tow-truck driver Cole Schmidt offers $1,200 for his
late grandpa Ron's faded red 1960s tow truck; seller Rob Allor replies it's going for more, then secretly plans with Cole's
wife Destiny and backs the truck into Cole's yard three weeks later, title signed over, free.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_towtruck.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. Props carry no text at all: chat bubbles are blank
shapes, no phone UI, no plates, prices, badges, door lettering, fire-department seal, Army insignia, logos or map labels.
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
STORY = os.path.join(REPO, 'stories', '2026-12-tow-truck')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-tow-truck-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/1fa9dc0e-cf4b-5d26-a0fd-669fbba3f539/scratchpad/towtruck/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 44.621 s (192 kHz mono); onsets re-measured in the wav, all within ~40 ms of timing.json, except line 3:
# a sigh at 8.10-8.55 s, words start at 9.25 s (caption moved there).
# Output trims the 0.2 s silent lead-in (output t = story t - OFF) so Rob's message is heard on frame 0.
# Output = 45.0 s = 54 beats at 72 BPM (13.5 bars), so the music sits on the beat end to end.
B = 10 / 3
OFF = 0.2
OUT_TOTAL = 54 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=OUT_TOTAL + OFF - 44.621417)
TOTAL = V.total
NF = int(round(OUT_TOTAL * K.FPS))


def _fix_caps():
    for cp in V.caps:
        if cp['text'].startswith('I was pretty'):
            cp['start'] = 9.2
        if cp['text'].startswith("Can't do it"):
            cp['start'] = 0.08
        cp['end'] = min(cp['end'], 44.9)
    caps = sorted(V.caps, key=lambda cp: cp['start'])
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'ROB': '#cfe3ff', 'COLE': '#ffe2b0', 'DESTINY': '#ffd3e4'}

# ------------------------------------------------------------------ cast
COLE = dict(name='cole', skin='#e9bf98', hair='short', hair_col='#6a4a32', cap='#2f3e52', top='cardigan',
            top_col='#a5733f', inner_col='#59616c', full_sleeve=True, pants='#34425c', shoes='#4a3424', seed=71)
BOY = dict(name='boy', skin='#e9bf98', hair='short', hair_col='#6a4a32', top='tee', top_col='#3f8fd0', pants='#34425c',
           shoes='#f2f2f2', seed=72)
ROB = dict(name='rob', skin='#e0ad86', hair='buzz', hair_col='#8e8c88', beard=True, top='plaid', top_col='#3f6f8f',
           full_sleeve=True, pants='#4a4a50', shoes='#3a2a20', seed=73)
RON = dict(name='ron', skin='#efc7a8', hair='short', hair_col='#ecebe6', glasses=True, cap='#c9a24a', top='jumper',
           top_col='#6f7f5a', pants='#4a4a52', shoes='#3a2a20', seed=74)
DESTINY = dict(name='destiny', skin='#f0c7a4', hair='long', hair_col='#8a5a34', top='blouse', top_col='#d98a3a',
               pants='#3d5170', shoes='#5a2e2e', seed=75)
DAVE = dict(name='dave', skin='#e2b088', hair='short', hair_col='#8a7a6a', top='tee', top_col='#5a7a9a',
            pants='#3a3a44', shoes='#2a2a2a', seed=76)
SPECS = {'cole': COLE, 'boy': BOY, 'rob': ROB, 'ron': RON, 'destiny': DESTINY, 'dave': DAVE}
SPK = {'cole': 'COLE', 'rob': 'ROB', 'destiny': 'DESTINY'}
rig.EXPR['sly'] = (-8, 0.2, 'side', 'smile')
rig.EXPR['welling'] = (16, 0.9, 'soft', 'flat')
rig.EXPR['hopeful'] = (6, 0.7, 'dot', 'smile0')
rig.EXPR['frozen'] = (8, 1.8, 'dot', 'o')
rig.EXPR['reading'] = (4, 0.4, 'dot', 'flat')


def person(c, who, x, y, h, T, gest='rhand', **st):
    s = dict(SPECS[who])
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


def hand_xy(x, y, h, hand):
    """world position of a rig hand target (only valid when reachable)"""
    u = h / 90.0
    return x + hand[0] * u, y + hand[1] * u


def arm(c, x, y, h, spec, side, elbow, hand, sleeve='full'):
    """solid, joined limb drawn over a rig person whose own hand for that side was None.
    elbow / hand in u relative to the feet (x, y); side -1 = screen-left shoulder. Returns hand world pos."""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    sx, sy = x + side * 10.5 * u, y - 51 * u
    ex, ey = x + elbow[0] * u, y + elbow[1] * u
    hx, hy = x + hand[0] * u, y + hand[1] * u
    p = poly([(sx, sy), (ex, ey), (hx, hy)], False)
    wd = 4.4 * u
    c.drawPath(p, strokep(INK, wd + 2 * sw))
    if sleeve == 'full':
        c.drawPath(p, strokep(spec['top_col'], wd))
        c.drawLine(sx, sy, ex, ey, strokep(shade(spec['top_col'], 0.12), wd * 0.35, 0.5))
    else:
        c.drawPath(p, strokep(spec['skin'], wd))
        draw(c, oval(x + side * 11.5 * u, y - 51 * u, 4.2 * u, 4.2 * u), spec['top_col'], INK, sw * 0.7)
    c.drawCircle(hx, hy, 3.2 * u, fillp(spec['skin']))
    c.drawCircle(hx, hy, 3.2 * u, strokep(INK, sw * 0.8))
    return hx, hy


# ------------------------------------------------------------------ hero prop: faded red 1960s tow truck
RED = dict(body='#b5483b', hi='#d27462', lo='#82302a', chrome='#dfe3e6', chrome_lo='#9aa1a8', dark='#2a2626', boom='#3d3b40',
           tire='#1f1d1d', rim='#a63c32', glass='#a7c0cd', glass_lo='#6f8a9a', interior='#2b2522', wood=False)
WOOD = dict(body='#c99b63', hi='#e0b880', lo='#9b7142', chrome='#d8b27c', chrome_lo='#a37a48', dark='#7a5432', boom='#a97d49',
            tire='#8a6038', rim='#d6ae78', glass='#a77a46', glass_lo='#8d6236', interior='#8d6236', wood=True)


def _cab_path():
    p = skia.Path()
    p.moveTo(-40, -100)
    p.lineTo(-42, -330)
    p.cubicTo(-42, -386, -18, -408, 32, -408)
    p.lineTo(95, -408)
    p.cubicTo(118, -408, 128, -398, 135, -385)
    p.lineTo(182, -250)
    p.lineTo(182, -100)
    p.close()
    return p


def _win_path():
    p = skia.Path()
    p.moveTo(-18, -262)
    p.lineTo(-20, -342)
    p.cubicTo(-20, -378, -4, -390, 26, -390)
    p.lineTo(96, -390)
    p.cubicTo(108, -390, 116, -385, 121, -375)
    p.lineTo(160, -262)
    p.close()
    return p


def _hood_path():
    return smooth_path([(170, -250), (300, -246), (420, -236), (452, -214), (461, -170), (459, -118), (170, -118)], True, 0.25)


def _fender_path():
    return smooth_path([(160, -112), (182, -168), (236, -200), (330, -207), (402, -192), (446, -152), (465, -112), (465, -100),
                        (160, -100)], True, 0.35)


def _bed_path():
    return rrect(-482, -218, 448, 120, 12)


def _paint(c, path, P, y0, y1, sw=4.5):
    c.drawPath(path, fillp(None, 1, shader=lin(0, y0, 0, y1, [P['hi'], P['body'], P['lo']], [0, 0.45, 1])))
    c.drawPath(path, strokep(INK, sw))


def _wheel(c, x, y, P, rot, dual=False):
    if dual:
        draw(c, oval(x - 12, y, 60, 60), shade(P['tire'], -0.2), INK, 4)
    draw(c, oval(x, y, 62, 62), P['tire'], INK, 4.5)
    c.drawCircle(x, y, 50, strokep(shade(P['tire'], 0.18), 3))
    draw(c, oval(x, y, 36, 36), P['rim'], INK, 3.5)
    c.drawCircle(x, y, 36, fillp(None, 1, shader=rad(x - 10, y - 12, 44, [shade(P['rim'], 0.25), P['rim'], shade(P['rim'], -0.25)])))
    c.drawCircle(x, y, 36, strokep(INK, 3.5))
    draw(c, oval(x, y, 16, 16), P['chrome'], INK, 3)
    for k in range(6):
        a = rot + k * math.pi / 3
        c.drawCircle(x + math.cos(a) * 25, y + math.sin(a) * 25, 3.6, fillp(P['chrome_lo']))
    c.drawArc(skia.Rect.MakeXYWH(x - 13, y - 13, 26, 26), 200, 70, False, strokep('#ffffff', 2.5, 0.7))


def tow_truck(c, x, y, s, T, face=1, wheel=0.0, occ=None, P=RED, sway=1.0, beacon=0.0, puff=0.0, win_open=False):
    """Side view, front to the right (face=-1 mirrors). Ground at y. Local units: ~960 long, ~480 tall at s=1.
    occ(c) draws occupants in local coords; they are clipped to the cab and covered by the door."""
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    c.drawOval(skia.Rect.MakeLTRB(-500, -14, 500, 14), fillp('#000000', 0.22))
    # chassis
    draw(c, rect(-470, -112, 930, 26), P['dark'], INK, 4)
    if puff > 0:   # exhaust puffs from under the rear
        for k in range(4):
            ph = (T * 1.6 + k / 4) % 1
            c.drawCircle(-500 - ph * 120, -60 - ph * 70, 14 + 30 * ph, fillp('#c9c4bc', 0.35 * puff * (1 - ph)))
    # boom + cable + hook (behind the bed front edge)
    ang = math.sin(T * 1.7) * 4 * sway
    c.drawLine(-430, -216, -446, -446, strokep(INK, 16))
    c.drawLine(-430, -216, -446, -446, strokep(P['boom'], 10))
    c.drawLine(-150, -216, -458, -464, strokep(INK, 26))
    c.drawLine(-150, -216, -458, -464, strokep(P['boom'], 19))
    c.drawLine(-160, -224, -440, -450, strokep(shade(P['boom'], 0.3), 3, 0.7))
    draw(c, rrect(-150, -262, 66, 46, 8), shade(P['boom'], 0.1), INK, 4)          # winch drum
    c.drawLine(-140, -239, -94, -239, strokep(INK, 3))
    cable = '#5a4630' if P['wood'] else '#151515'
    c.drawLine(-118, -258, -452, -484, strokep(cable, 3.5))
    draw(c, oval(-458, -464, 20, 20), P['chrome_lo'], INK, 4)
    c.drawCircle(-458, -464, 6, fillp(INK))
    hx0, hy0 = -476, -464
    L = 250
    hx, hy = hx0 + math.sin(math.radians(ang)) * L, hy0 + math.cos(math.radians(ang)) * L
    c.drawLine(hx0, hy0, hx, hy, strokep(cable, 3.5))
    c.save()
    c.translate(hx, hy)
    c.rotate(-ang)
    draw(c, oval(0, 6, 7, 7), None, INK, 4)
    hook = skia.Path()
    hook.moveTo(0, 12)
    hook.lineTo(0, 30)
    hook.cubicTo(0, 52, 26, 52, 26, 32)
    hook.lineTo(20, 26)
    c.drawPath(hook, strokep(INK, 11))
    c.drawPath(hook, strokep(P['chrome_lo'] if not P['wood'] else P['dark'], 6))
    c.restore()
    # wrecker bed with plain compartment doors
    bed = _bed_path()
    _paint(c, bed, P, -218, -98)
    c.save()
    c.clipPath(bed, doAntiAlias=True)
    c.drawCircle(-262, -62, 80, fillp(INK))
    c.restore()
    for bx in (-468, -186):
        draw(c, rrect(bx, -204, 120, 62, 6), None, shade(P['body'], -0.35), 3)
        draw(c, rrect(bx + 50, -168, 22, 6, 3), P['chrome'], INK, 1.5)
    c.drawLine(-482, -218, -34, -218, strokep(P['dark'], 8))
    for px in (-470, -360, -250, -140, -46):
        c.drawLine(px, -218, px, -240, strokep(P['dark'], 6))
    c.drawLine(-482, -240, -34, -240, strokep(P['dark'], 6))
    c.drawPath(rrect(-482, -218, 448, 120, 12), strokep(INK, 4.5))
    # hood, cab, fender
    hood = _hood_path()
    _paint(c, hood, P, -250, -118)
    c.drawLine(200, -236, 445, -224, strokep(P['hi'], 4, 0.7))
    # grille + nose
    draw(c, rrect(447, -214, 18, 98, 6), P['chrome'], INK, 3.5)
    for k in range(6):
        c.drawLine(449, -200 + k * 15, 463, -200 + k * 15, strokep(P['chrome_lo'], 2.2))
    cab = _cab_path()
    _paint(c, cab, P, -408, -100)
    win = _win_path()
    if occ is not None:
        c.drawPath(win, fillp(P['interior']))
        c.save()
        c.clipPath(win, doAntiAlias=True)
        draw(c, rrect(-60, -380, 70, 200, 20), shade(P['interior'], 0.12), None, 0)   # seat back
        occ(c)
        if not win_open:
            c.drawPath(win, fillp(P['glass'], 0.16))
            c.drawPath(poly([(30, -392), (70, -392), (0, -258), (-40, -258)]), fillp('#ffffff', 0.10))
        c.restore()
    else:
        c.drawPath(win, fillp(None, 1, shader=lin(0, -390, 0, -262, [P['glass'], P['glass_lo']])))
        if not P['wood']:
            c.save()
            c.clipPath(win, doAntiAlias=True)
            draw(c, rrect(-50, -370, 60, 140, 18), '#3a3436', None, 0, fa=0.55)
            c.drawPath(poly([(30, -392), (78, -392), (8, -258), (-40, -258)]), fillp('#ffffff', 0.28))
            c.drawPath(poly([(92, -392), (108, -392), (40, -258), (24, -258)]), fillp('#ffffff', 0.18))
            c.restore()
    c.drawPath(win, strokep(INK, 4.5))
    c.drawPath(win, strokep(P['chrome'], 2.0, 0.8))
    c.drawLine(108, -388, 134, -264, strokep(P['chrome'], 4))       # vent-window post
    c.drawLine(108, -388, 134, -264, strokep(INK, 1.2))
    # door
    door = skia.Path()
    door.moveTo(-28, -256)
    door.lineTo(170, -256)
    door.lineTo(170, -122)
    door.cubicTo(170, -112, 164, -108, 156, -108)
    door.lineTo(-14, -108)
    door.cubicTo(-22, -108, -28, -114, -28, -122)
    door.close()
    c.drawPath(door, strokep(shade(P['body'], -0.4), 3))
    draw(c, rrect(-12, -236, 30, 8, 4), P['chrome'], INK, 2)
    c.drawLine(-28, -168, 170, -168, strokep(P['hi'], 3, 0.5))           # body crease
    # mirror on a bracket
    c.drawLine(170, -300, 200, -300, strokep(P['chrome_lo'], 4))
    c.drawLine(170, -250, 200, -270, strokep(P['chrome_lo'], 4))
    draw(c, rrect(196, -340, 14, 82, 5), P['chrome'], INK, 3)
    # roof beacon + spotlight
    draw(c, rrect(16, -418, 46, 12, 4), P['dark'], INK, 3)
    bc = '#e8a23a' if not P['wood'] else P['hi']
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(22, -446, 34, 56), 180, 180)
    p.close()
    draw(c, p, bc, INK, 3)
    if beacon > 0:
        glow(c, 39, -428, 90, '#ffb43a', beacon * (0.5 + 0.5 * max(0, math.sin(T * 9))))
    # front fender over the front wheel
    fen = _fender_path()
    _paint(c, fen, P, -207, -100)
    c.save()
    c.clipPath(fen, doAntiAlias=True)
    c.drawCircle(300, -62, 78, fillp(INK))
    c.restore()
    c.drawPath(fen, strokep(INK, 4.5))
    c.drawPath(smooth_path([(200, -186), (250, -201), (330, -205), (395, -190)], False), strokep(P['hi'], 4, 0.8))
    draw(c, oval(428, -170, 21, 21), P['chrome'], INK, 3.5)                 # round headlight
    draw(c, oval(428, -170, 14, 14), '#f6eed2' if not P['wood'] else P['hi'], INK, 2)
    draw(c, rrect(440, -110, 54, 26, 9), P['chrome'], INK, 3.5)              # bumper
    c.drawLine(446, -102, 488, -102, strokep('#ffffff', 2.5, 0.6))
    draw(c, rrect(-46, -106, 232, 13, 5), P['dark'], INK, 3)                # running board
    draw(c, rrect(-496, -116, 30, 22, 6), P['chrome'], INK, 3)              # rear bumper
    # weathering: chalky fade patches, highlight streaks, rust freckles (red palette) / wood grain (toy)
    if not P['wood']:
        for (px, py, rx, ry, a) in ((60, -330, 70, 40, 0.10), (320, -228, 90, 14, 0.12), (-300, -180, 110, 24, 0.08),
                                    (70, -170, 80, 30, 0.07), (300, -186, 60, 14, 0.10)):
            c.drawOval(skia.Rect.MakeLTRB(px - rx, py - ry, px + rx, py + ry), fillp('#f3dccb', a, blur=10))
        for (px, py, r) in ((-420, -110, 4), (-405, -118, 2.5), (180, -112, 3), (430, -118, 3.5), (-60, -112, 2.5), (155, -118, 2),
                            (-470, -150, 3), (250, -110, 2.5)):
            c.drawCircle(px, py, r, fillp('#6b3a24', 0.75))
        c.drawPath(smooth_path([(-30, -340), (-20, -392), (30, -404), (95, -404)], False), strokep('#ffffff', 4, 0.35))
    else:
        for k in range(12):
            yy = -400 + k * 26
            c.save()
            c.clipPath(cab, doAntiAlias=True)
            c.drawPath(smooth_path([(-60, yy), (40, yy + 5), (120, yy - 3), (200, yy + 4)], False), strokep(P['lo'], 1.6, 0.5))
            c.restore()
        for k in range(5):
            c.save()
            c.clipPath(bed, doAntiAlias=True)
            yy = -205 + k * 24
            c.drawPath(smooth_path([(-490, yy), (-300, yy + 6), (-150, yy - 4), (-20, yy + 3)], False), strokep(P['lo'], 1.6, 0.5))
            c.restore()
    # wheels
    _wheel(c, -262, -62, P, -wheel, dual=True)
    _wheel(c, 300, -62, P, -wheel)
    c.restore()


def pickup(c, x, y, s, T, wheel=0.0, occ=None, puff=0.0):
    """plain slate pickup, side view, front to the right; no badges, plates or text. Ground at y."""
    col, hi, lo = '#4d687e', '#6f8aa0', '#344a5e'
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-460, -12, 460, 12), fillp('#000000', 0.22))
    if puff > 0:
        for k in range(4):
            ph = (T * 1.8 + k / 4) % 1
            c.drawCircle(-470 - ph * 110, -50 - ph * 60, 12 + 26 * ph, fillp('#c9c4bc', 0.4 * puff * (1 - ph)))
    draw(c, rect(-440, -112, 870, 24), '#2a2a2e', INK, 4)
    c.drawLine(-440, -96, -480, -96, strokep('#2a2a2e', 10))          # hitch bar
    c.drawCircle(-482, -100, 9, fillp('#9aa1a8'))
    bed = rrect(-450, -236, 420, 140, 10)
    P = dict(hi=hi, body=col, lo=lo)
    _paint(c, bed, P, -236, -96)
    c.drawLine(-440, -214, -40, -214, strokep(hi, 3, 0.6))
    cab = skia.Path()
    cab.moveTo(-30, -100)
    cab.lineTo(-30, -350)
    cab.cubicTo(-30, -372, -14, -382, 10, -382)
    cab.lineTo(120, -382)
    cab.cubicTo(140, -382, 150, -372, 158, -356)
    cab.lineTo(200, -246)
    cab.lineTo(200, -100)
    cab.close()
    _paint(c, cab, P, -382, -100)
    win = skia.Path()
    win.moveTo(-12, -240)
    win.lineTo(-12, -346)
    win.cubicTo(-12, -360, -2, -366, 12, -366)
    win.lineTo(118, -366)
    win.cubicTo(130, -366, 136, -360, 142, -350)
    win.lineTo(178, -240)
    win.close()
    c.drawPath(win, fillp('#2b2826'))
    if occ:
        c.save()
        c.clipPath(win, doAntiAlias=True)
        occ(c)
        c.drawPath(win, fillp('#bcd0dc', 0.12))
        c.restore()
    c.drawPath(win, strokep(INK, 4.5))
    c.drawLine(-10, -170, 196, -170, strokep(shade(col, -0.35), 3))
    draw(c, rrect(10, -222, 30, 8, 4), '#d9dde0', INK, 2)
    hood = poly([(195, -246), (400, -232), (436, -206), (442, -112), (195, -112)])
    _paint(c, hood, P, -246, -112)
    draw(c, rrect(424, -200, 18, 30, 5), '#f6eed2', INK, 3)
    draw(c, rrect(430, -118, 40, 22, 7), '#c9ced2', INK, 3)
    c.drawLine(196, -300, 222, -300, strokep('#2a2a2e', 4))
    draw(c, rrect(216, -318, 14, 40, 4), '#2a2a2e', INK, 2.5)
    for wx in (-300, 290):
        c.drawCircle(wx, -58, 74, fillp('#1c1c1e'))
        draw(c, oval(wx, -58, 58, 58), '#1f1d1d', INK, 4.5)
        draw(c, oval(wx, -58, 30, 30), '#9aa1a8', INK, 3.5)
        for k in range(5):
            a = -wheel + k * 2 * math.pi / 5
            c.drawCircle(wx + math.cos(a) * 19, -58 + math.sin(a) * 19, 3.5, fillp('#5a5e64'))
    c.restore()


def trailer(c, x, y, s, T, wheel=0.0):
    """plain steel flatbed car trailer: deck, two axles, tongue to the right (coupler at local x=600). No text."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-480, -10, 520, 10), fillp('#000000', 0.2))
    c.drawPath(poly([(470, -96), (604, -74), (604, -64), (470, -80)]), fillp('#3a3d42'))
    c.drawPath(poly([(470, -96), (604, -74), (604, -64), (470, -80)]), strokep(INK, 3.5))
    draw(c, rrect(592, -82, 26, 22, 6), '#5a5e64', INK, 3)
    c.drawLine(540, -84, 540, -30, strokep('#3a3d42', 8))               # jack (raised)
    for wx in (-60, 60):
        draw(c, oval(wx, -34, 34, 34), '#1f1d1d', INK, 4)
        draw(c, oval(wx, -34, 16, 16), '#9aa1a8', INK, 3)
        a = -wheel
        c.drawLine(wx, -34, wx + math.cos(a) * 12, -34 + math.sin(a) * 12, strokep('#5a5e64', 4))
    c.drawPath(poly([(-112, -80), (-90, -100), (90, -100), (112, -80)]), fillp('#4a4e54'))
    c.drawPath(poly([(-112, -80), (-90, -100), (90, -100), (112, -80)]), strokep(INK, 3.5))
    draw(c, rect(-480, -104, 960, 24), '#6a6e74', INK, 4)               # deck
    for k in range(13):
        c.drawLine(-470 + k * 78, -102, -470 + k * 78, -82, strokep('#4f5359', 2.5))
    c.drawLine(-480, -100, 480, -100, strokep('#8a8e94', 2.5, 0.8))
    c.drawPath(poly([(-480, -104), (-470, -104), (-500, -230), (-512, -230)]), fillp('#6a6e74'))   # ramps folded up
    c.drawPath(poly([(-480, -104), (-470, -104), (-500, -230), (-512, -230)]), strokep(INK, 3))
    c.restore()


def cab_seat(local_x, local_head_y, R=34):
    """foot point + height for a seated rig person whose head centre lands at (local_x, local_head_y), head radius R"""
    u = R / 15.5
    h = 90 * u
    return local_x, local_head_y + 72 * u, h


# ------------------------------------------------------------------ small props
def phone(c, x, y, w, h, ang=0.0, back=False, screen=None, glow_a=0.0, lit=1.0, buzz=0.0, T=0.0):
    """plain slab phone; screen(c, rect) draws blank content (no UI); back = lens only"""
    c.save()
    jx = math.sin(T * 90) * 5 * buzz
    c.translate(x + jx, y)
    c.rotate(ang)
    if glow_a > 0:
        glow(c, 0, 0, max(w, h) * 1.3, '#bcd4ff', 0.35 * glow_a)
    draw(c, rrect(-w / 2, -h / 2, w, h, w * 0.16), '#18191e', INK, max(2.5, w * 0.025))
    if back:
        draw(c, rrect(-w / 2 + w * 0.1, -h / 2 + w * 0.1, w * 0.34, w * 0.34, w * 0.08), '#2a2c33', None, 0)
        c.drawCircle(-w / 2 + w * 0.27, -h / 2 + w * 0.27, w * 0.09, fillp('#4a5060'))
        c.drawCircle(-w / 2 + w * 0.27, -h / 2 + w * 0.27, w * 0.09, strokep('#0a0a0a', 2))
    else:
        r = skia.Rect.MakeXYWH(-w / 2 + w * 0.06, -h / 2 + w * 0.08, w * 0.88, h - w * 0.16)
        c.save()
        c.clipRRect(skia.RRect.MakeRectXY(r, w * 0.1, w * 0.1), doAntiAlias=True)
        c.drawRect(r, fillp(None, 1, shader=lin(0, r.top(), 0, r.bottom(), [mix('#0e1220', '#3a4a78', lit), mix('#0a0d18', '#232c50', lit)])))
        if screen:
            screen(c, r)
        c.restore()
    if buzz > 0:
        for s2 in (-1, 1):
            for k in range(2):
                rr = w * (0.62 + 0.18 * k)
                c.drawArc(skia.Rect.MakeXYWH(-rr, -rr * 0.9, 2 * rr, 1.8 * rr), (0 if s2 > 0 else 180) - 25, 50, False,
                          strokep('#ffffff', max(2, w * 0.03), buzz * (0.8 - 0.3 * k)))
    c.restore()


def bubble(c, x, y, w, h, side='in', scale=1.0, col=None, a=1.0):
    """blank chat bubble shape; side='in' = tail bottom-left (grey), 'out' = tail bottom-right (lighter)"""
    if scale <= 0.01:
        return
    col = col or ('#9aa0a8' if side == 'in' else '#d7dde3')
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    p = rrect(-w / 2, -h / 2, w, h, h * 0.45)
    tx = -w / 2 + h * 0.3 if side == 'in' else w / 2 - h * 0.3
    d = -1 if side == 'in' else 1
    tail = poly([(tx - d * h * 0.1, h / 2 - 2), (tx + d * h * 0.35, h / 2 - 2), (tx - d * h * 0.18, h / 2 + h * 0.32)])
    c.drawPath(tail, fillp(col, a))
    c.drawPath(p, fillp(col, a))
    c.drawPath(p, fillp(None, a * 0.5, shader=lin(0, -h / 2, 0, h / 2, [hexc('#ffffff', 0.25), hexc('#ffffff', 0)])))
    c.restore()


def pop_scale(t, t0, d=0.28):
    u = (t - t0) / d
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return ease_out(u) * (1 + 0.22 * math.sin(u * math.pi))


def chat_screen(lt_pop, T, pulse=0.0, show_in=True, offset=0.0):
    """my offer (light, right) + the reply (grey, left) popping in. Blank shapes only."""
    def f(c, r):
        cx = r.centerX()
        w = r.width()
        y0 = r.top() + r.height() * 0.17 - offset
        bubble(c, cx + w * 0.12, y0, w * 0.62, w * 0.2, 'out', 1.0)
        bubble(c, cx + w * 0.17, y0 + w * 0.27, w * 0.5, w * 0.17, 'out', 1.0)
        if show_in:
            s = pop_scale(T, lt_pop) * (1 + 0.035 * pulse)
            bubble(c, cx - w * 0.1, y0 + w * 0.62, w * 0.68, w * 0.3, 'in', s)
    return f


def photo_card(c, x, y, w, h, T, frame_a=1.0):
    """the old photo on the phone: the red tow truck in sunny grass (no text)"""
    c.save()
    r = skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h)
    c.clipRRect(skia.RRect.MakeRectXY(r, w * 0.05, w * 0.05), doAntiAlias=True)
    c.drawRect(r, fillp(None, 1, shader=lin(0, r.top(), 0, r.bottom(), ['#9fcbe0', '#e4ecd8'])))
    c.drawRect(skia.Rect.MakeLTRB(r.left(), y + h * 0.15, r.right(), r.bottom()), fillp('#8aa95a'))
    for k in range(5):
        c.drawCircle(x - w * 0.5 + k * w * 0.26, y + h * 0.12, w * 0.12, fillp('#5f8a45'))
    tow_truck(c, x + w * 0.04, y + h * 0.36, w / 1150, T, sway=0.3)
    c.drawRect(r, fillp('#f2d8a8', 0.18))
    c.restore()
    draw(c, rrect(x - w / 2, y - h / 2, w, h, w * 0.05), None, '#f4efe6', 6, sa=frame_a)


# ------------------------------------------------------------------ sets
def work_cab(c, cam, T, dusk=1.0, toy=True, toy_glow=0.0):
    """Cole's modern work truck at evening, seen from the passenger seat: Cole sits left, facing right (windshield off right)."""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#141826'))
    with vlayer(c, cam, 0.35):
        # dusk through the driver's window behind Cole
        c.drawRect(skia.Rect.MakeLTRB(-300, 100, 1300, 1200), fillp(None, 1, shader=lin(0, 150, 0, 1050, [
            mix('#2a2d5c', '#1a1d3c', 1 - dusk), mix('#a85a7a', '#3a3050', 1 - dusk), mix('#f2a05a', '#5a4050', 1 - dusk)], [0, 0.6, 1])))
        glow(c, 760, 980, 300, '#ffc070', 0.35 * dusk)
        for k in range(14):
            xx = -260 + k * 110
            hh = 120 + 90 * hash01(k, 3)
            c.drawPath(poly([(xx - 60, 1060), (xx, 1060 - hh), (xx + 60, 1060)]), fillp('#151a26'))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1040, 1300, 1300), fillp('#121620'))
        for k in range(4):
            lx = 120 + k * 260
            c.drawCircle(lx, 1000 + 10 * (k % 2), 5, fillp('#ffe0a0', 0.9))
            glow(c, lx, 1005, 40, '#ffd080', 0.35)
    with vlayer(c, cam, 1.0):
        # window frame, roof, B-pillar, door panel
        c.drawPath(poly([(-300, -300), (1400, -300), (1400, 230), (-300, 250)]), fillp('#1b1f2c'))
        c.drawPath(poly([(-300, 230), (1400, 210), (1400, 250), (-300, 270)]), fillp('#2a2f40'))
        c.drawRect(skia.Rect.MakeLTRB(860, 200, 1400, 2300), fillp('#1f2332'))
        c.drawLine(860, 230, 860, 1300, strokep('#2e3346', 10))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1080, 870, 2300), fillp(None, 1, shader=lin(0, 1080, 0, 1700, ['#262b3b', '#181b26'])))
        c.drawLine(-300, 1082, 870, 1082, strokep('#3a4056', 8))
        c.drawPath(poly([(-300, 230), (870, 220), (870, 240), (-300, 254)]), fillp('#ffffff', 0.04))
        for k in range(3):        # glass streaks
            c.drawPath(poly([(100 + k * 260, 260), (170 + k * 260, 260), (40 + k * 260, 1070), (-30 + k * 260, 1070)]),
                       fillp('#ffffff', 0.035))
        # seat back
        draw(c, rrect(150, 560, 520, 1300, 90), '#2c2f3a', INK, 5)
        draw(c, rrect(250, 470, 320, 180, 60), '#2c2f3a', INK, 5)


def steering_wheel(c, wheel_y=0, x=985):
    c.save()
    c.translate(x, 1160 + wheel_y)
    c.rotate(-14)
    c.drawOval(skia.Rect.MakeLTRB(-62, -250, 62, 250), strokep(INK, 46))
    c.drawOval(skia.Rect.MakeLTRB(-62, -250, 62, 250), strokep('#2a2c34', 36))
    c.drawArc(skia.Rect.MakeLTRB(-62, -250, 62, 250), 200, 60, False, strokep('#5a5e6a', 6, 0.7))
    c.drawLine(0, 0, 160, 40, strokep('#22242c', 46))
    c.restore()


def work_cab_front(c, cam, T, toy=True, toy_glow=0.0, wheel_y=0, wheel=True, toy_x=840):
    """steering wheel + dashboard + the carved wooden toy truck (drawn over Cole)"""
    with vlayer(c, cam, 1.0):
        # steering wheel seen from the side (tall ellipse), right of Cole
        # dashboard (right) + lower console
        dash = smooth_path([(700, 1290), (900, 1230), (1400, 1200), (1400, 2400), (700, 2400)], True, 0.2)
        c.drawPath(dash, fillp(None, 1, shader=lin(0, 1200, 0, 1800, ['#2a2e3a', '#14161e'])))
        c.drawPath(smooth_path([(700, 1290), (900, 1230), (1400, 1200)], False), strokep('#4a5064', 5))
        if wheel:
            steering_wheel(c, wheel_y)
        if toy:
            if toy_glow > 0:
                glow(c, toy_x, 1180, 180, '#ffd9a0', toy_glow)
            tow_truck(c, toy_x, 1250 - (toy_x - 840) * 0.25, 0.25, T, P=WOOD, sway=0.4)


def pine_yard(c, cam, T):
    """Rob's yard up north: pale northern sky, a strip of lake, pines, gravel, weathered shed (no lettering)"""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 1100, ['#a9c6dc', '#e6eef0'])))
    with vlayer(c, cam, 0.2):
        for k in range(4):
            cx = 100 + k * 320 + (T * 6) % 320
            for j in range(3):
                c.drawCircle(cx + j * 50, 300 + 40 * (k % 2), 46 - j * 6, fillp('#ffffff', 0.7))
    with vlayer(c, cam, 0.4):
        c.drawRect(skia.Rect.MakeLTRB(-400, 820, 1500, 900), fillp('#6f9ab8'))
        for k in range(8):
            c.drawLine(-300 + k * 220, 850 + (k % 3) * 12, -220 + k * 220, 850 + (k % 3) * 12, strokep('#d8e8f0', 3, 0.7))
        c.drawPath(smooth_path([(-400, 830), (100, 790), (500, 812), (900, 785), (1500, 820), (1500, 860), (-400, 860)]), fillp('#5d7a6a'))
    with vlayer(c, cam, 0.7):
        for k in range(12):
            x0 = -300 + k * 150 + 40 * hash01(k, 5)
            hh = 360 + 160 * hash01(k, 6)
            pine(c, x0, 1000, hh, '#2f5240' if k % 2 else '#3a5e48')
        # weathered shed at left
        draw(c, rect(-260, 640, 420, 380), '#7a6a5a', INK, 5)
        for k in range(10):
            c.drawLine(-260 + k * 42, 640, -260 + k * 42, 1020, strokep('#5f5246', 3))
        c.drawPath(poly([(-290, 650), (-50, 520), (190, 650)]), fillp('#4f4a48'))
        c.drawPath(poly([(-290, 650), (-50, 520), (190, 650)]), strokep(INK, 5))
        draw(c, rect(-150, 760, 190, 260), '#4a3f36', INK, 4)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, 1000, 1500, 2400), fillp(None, 1, shader=lin(0, 1000, 0, 1900, ['#bfae92', '#a8977a'])))
        for k in range(90):
            gx = -380 + 1880 * hash01(k, 11)
            gy = 1010 + 900 * hash01(k, 12)
            c.drawCircle(gx, gy, 3 + 4 * hash01(k, 13), fillp('#8f7f66', 0.7))
        for k in range(10):
            pine(c, -350 + k * 210, 1015, 120 + 40 * hash01(k, 9), '#4a6a48')


def pine(c, x, y, h, col):
    w = h * 0.36
    c.drawLine(x, y, x, y - h * 0.15, strokep('#4a3a2a', max(3, h * 0.04)))
    for k in range(4):
        yy = y - h * 0.12 - k * h * 0.22
        ww = w * (1 - k * 0.2)
        c.drawPath(poly([(x - ww, yy), (x, yy - h * 0.38), (x + ww, yy)]), fillp(shade(col, -0.05 * k)))
    c.drawPath(poly([(x, y - h), (x - w * 0.15, y - h * 0.8), (x + w * 0.15, y - h * 0.8)]), fillp(col))


def kitchen(c, cam, T):
    """Destiny's kitchen: warm wall, window, cabinets, doorway to the hall (left) for the over-the-shoulder glance"""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e9d8b4'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-400, -200, 1500, 1500), fillp(None, 1, shader=lin(0, 0, 0, 1500, ['#efdcb6', '#e2cba0'])))
        for k in range(-3, 16):
            c.drawLine(k * 90, -200, k * 90, 1500, strokep('#e6d2a8', 8))
        # doorway to the hall (left)
        c.drawRect(skia.Rect.MakeLTRB(-60, 420, 210, 1400), fillp('#6a5844'))
        c.drawRect(skia.Rect.MakeLTRB(-60, 420, 210, 1400), strokep('#f2e8d4', 18))
        glow(c, 80, 800, 200, '#ffe7b0', 0.25)
        # window (right)
        draw(c, rect(620, 380, 380, 360), '#bfe0f0', '#ffffff', 16)
        c.drawLine(810, 380, 810, 740, strokep('#ffffff', 10))
        c.drawCircle(700, 690, 60, fillp('#8ab36a'))
        c.drawCircle(950, 700, 50, fillp('#7aa35a'))
        glow(c, 810, 560, 360, '#fff6d8', 0.35)
        # cabinets
        for k in range(3):
            draw(c, rect(300 + k * 110, 160, 104, 220), '#7fa08e', INK, 4)
            c.drawCircle(300 + k * 110 + 88, 340, 5, fillp('#e8d6a0'))
        draw(c, rect(560, 820, 600, 60), '#cfc4ae', INK, 4)
        draw(c, rect(560, 880, 600, 420), '#7fa08e', INK, 4)
        for k in range(3):
            c.drawLine(560 + k * 200, 880, 560 + k * 200, 1300, strokep(INK, 3))
        draw(c, oval(1000, 790, 40, 30), '#e8e2d4', INK, 3)   # fruit bowl
        c.drawCircle(990, 770, 16, fillp('#d9583a'))
        c.drawCircle(1012, 772, 15, fillp('#e8b03a'))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1300, 1500, 2400), fillp('#b48a5e'))
        for k in range(14):
            c.drawLine(-400, 1300 + k * 70, 1500, 1300 + k * 70, strokep('#9e7650', 3))


def table_top(c, y, x0=-400, x1=1500):
    draw(c, rect(x0, y, x1 - x0, 46), '#a4764a', INK, 5)
    c.drawRect(skia.Rect.MakeLTRB(x0, y + 46, x1, y + 2000), fillp('#8a6038'))
    c.drawLine(x0, y + 8, x1, y + 8, strokep('#c0905e', 3, 0.7))


def coles_house(c, cam, T, warm=0.0):
    """day: Cole's house front (left), family dinner through the window, lawn + gravel drive"""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 1100, [mix('#8ec0e4', '#f2b06a', warm), mix('#e8f2f4', '#fbe2b0', warm)])))
    with vlayer(c, cam, 0.25):
        for k in range(3):
            cx = 200 + k * 380
            for j in range(3):
                c.drawCircle(cx + j * 56, 260 + 30 * (k % 2), 50 - j * 6, fillp('#ffffff', 0.8))
    with vlayer(c, cam, 0.6):
        for k in range(9):
            xx = -250 + k * 200
            r = 120 + 50 * hash01(k, 21)
            c.drawCircle(xx, 960 - r * 0.4, r, fillp('#5f8a45' if k % 2 else '#6f9a52'))
        c.drawRect(skia.Rect.MakeLTRB(-400, 940, 1500, 1100), fillp('#6f9a52'))


def house_front(c, x, yb, w, T, door_open=0.0, family=True, warm=1.0):
    """simple clapboard house front: door at x, big window right of it showing the dinner table. No number, no sign."""
    h = w * 0.85
    wall = '#e8e0cc'
    draw(c, rect(x - w * 0.35, yb - h, w, h), wall, INK, 5)
    for k in range(1, 12):
        c.drawLine(x - w * 0.35, yb - h + k * h / 12, x + w * 0.65, yb - h + k * h / 12, strokep('#d4cab2', 3))
    c.drawPath(poly([(x - w * 0.42, yb - h), (x + w * 0.15, yb - h - w * 0.42), (x + w * 0.72, yb - h)]), fillp('#6a4e44'))
    c.drawPath(poly([(x - w * 0.42, yb - h), (x + w * 0.15, yb - h - w * 0.42), (x + w * 0.72, yb - h)]), strokep(INK, 5))
    # door
    dw, dh = w * 0.17, h * 0.5
    dx = x - dw / 2
    c.drawRect(skia.Rect.MakeXYWH(dx, yb - dh, dw, dh), fillp('#ffd98a' if door_open > 0 else '#3a2a22'))
    if door_open > 0:
        glow(c, x, yb - dh * 0.5, dw * 1.2, '#ffe0a0', 0.5 * door_open)
    lw = dw * (1 - 0.8 * ease_io(door_open))
    draw(c, rect(dx, yb - dh, lw, dh), '#4f6a7a', INK, 4)
    if lw > dw * 0.4:
        c.drawCircle(dx + lw - dw * 0.15, yb - dh * 0.48, dw * 0.05, fillp('#e8c25a'))
    draw(c, rect(dx - 10, yb - dh - 14, dw + 20, 14), '#f2ead8', INK, 3)
    # step
    draw(c, rect(dx - dw * 0.4, yb - 18, dw * 1.8, 18), '#a8a090', INK, 4)
    # big window with the dinner inside
    wx, wy, ww, wh = x + w * 0.16, yb - h * 0.72, w * 0.4, h * 0.36
    c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), fillp(None, 1, shader=lin(0, wy, 0, wy + wh, ['#ffe2a8', '#f0b870'])))
    if family:
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(wx, wy, ww, wh))
        cols = ['#5a7a9a', '#c98a5a', '#7a5a8a', '#6a9a6a']
        for k in range(4):
            fx = wx + ww * (0.15 + 0.23 * k)
            bob = math.sin(T * 2 + k) * 2
            c.drawCircle(fx, wy + wh * 0.52 + bob, ww * 0.065, fillp('#3a2c28', 0.85))
            c.drawPath(smooth_path([(fx - ww * 0.08, wy + wh), (fx - ww * 0.06, wy + wh * 0.68), (fx + ww * 0.06, wy + wh * 0.68),
                                    (fx + ww * 0.08, wy + wh)]), fillp(shade(cols[k], -0.35), 0.9))
        c.drawRect(skia.Rect.MakeXYWH(wx, wy + wh * 0.8, ww, wh * 0.2), fillp('#8a5a3a'))
        glow(c, wx + ww * 0.5, wy + wh * 0.2, ww * 0.3, '#fff2c0', 0.6)
        c.restore()
    draw(c, rect(wx, wy, ww, wh), None, '#f6f0e2', 12)
    c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokep('#f6f0e2', 8))
    c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), strokep(INK, 3))


def lawn(c, y0, gravel=True):
    c.drawRect(skia.Rect.MakeLTRB(-500, y0, 1600, 2600), fillp(None, 1, shader=lin(0, y0, 0, y0 + 800, ['#7aa55a', '#5f8a45'])))
    for k in range(70):
        gx = -450 + 2000 * hash01(k, 31)
        gy = y0 + 20 + 900 * hash01(k, 32)
        c.drawLine(gx, gy, gx + 6, gy - 16, strokep('#4f7a3a', 4))
    if gravel:
        c.drawPath(poly([(300, y0), (1600, y0), (1600, y0 + 520), (500, y0 + 520)]), fillp('#c9bca2'))
        for k in range(60):
            gx = 420 + 1100 * hash01(k, 41)
            gy = y0 + 10 + 500 * hash01(k, 42)
            c.drawCircle(gx, gy, 3 + 3 * hash01(k, 43), fillp('#a89a80'))


def baby(c, x, y, s, T, look=0.0):
    """5-month-old on a lap: round head, wisp of hair, soft onesie; x,y = bottom of body"""
    u = s
    bob = math.sin(T * 2.4) * 0.6 * u
    hy = -34 * u + bob
    c.save()
    c.translate(x, y)
    draw(c, smooth_path([(-12 * u, 0), (-13 * u, -16 * u), (-7 * u, -24 * u), (7 * u, -24 * u), (13 * u, -16 * u), (12 * u, 0)]),
         '#9fd0c8', INK, 1.0 * u)
    for s2 in (-1, 1):
        draw(c, oval(s2 * 11 * u, -14 * u, 3.4 * u, 3.4 * u), '#f1c9a8', INK, 0.8 * u)
    draw(c, oval(look * 1.5 * u, hy, 11.5 * u, 11 * u), '#f1c9a8', INK, 1.0 * u)
    c.drawPath(smooth_path([(-2 * u, hy - 10.5 * u), (1 * u, hy - 14 * u), (3 * u, hy - 11 * u)], False), strokep('#6a4a32', 1.2 * u))
    fx = look * 3 * u
    for s2 in (-1, 1):
        c.drawCircle(fx + s2 * 4 * u, hy - 0.5 * u, 1.2 * u, fillp(INK))
        c.drawOval(skia.Rect.MakeLTRB(fx + s2 * 6.5 * u - 2 * u, hy + 2.5 * u, fx + s2 * 6.5 * u + 2 * u, hy + 4 * u), fillp('#ff7a7a', 0.3))
    c.drawArc(skia.Rect.MakeLTRB(fx - 2.4 * u, hy + 2 * u, fx + 2.4 * u, hy + 5 * u), 20, 140, False, strokep(INK, 0.8 * u))
    c.restore()


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """output 0..2.1 s (story 0.2..2.3): bold two-line hook, left of centre (clear of the top-right UI)"""
    if T >= 2.3:
        return
    a = 1 - ramp(T, 2.0, 2.3)
    l1, l2a, l2b = 'HE SAID IT', 'WAS ', 'SOLD…'
    sz = 96
    f = font(FONT_SUB, sz)
    w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    while max(w1, w2) > 640 and sz > 50:
        sz -= 2
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    cx, cy = 470, 270
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.06 * math.exp(-max(0, T - 0.2) * 7) * (T > 0.2)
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


def draw_true_story(c, T, dur=3.2, text='Based on a true story'):
    if T < dur:
        a = 1 - ramp(T, dur - 0.4, dur)
        f = font(FONT_UI, 30)
        w = f.measureText(text)
        x, y = 470, 432
        draw(c, rrect(x - w / 2 - 20, y - 26, w + 40, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'center', a=0.95 * a)


def xfade(c, a, fn_a, fn_b):
    """draw fn_a fully, then fn_b on top at opacity a"""
    if a <= 0:
        fn_a()
        return
    if a >= 1:
        fn_b()
        return
    fn_a()
    p = skia.Paint()
    p.setAlphaf(a)
    c.saveLayer(None, p)
    fn_b()
    c.restore()


def warm_grade(c, col, a):
    p = skia.Paint()
    p.setColor(hexc(col, a))
    p.setBlendMode(skia.BlendMode.kSoftLight)
    c.drawRect(skia.Rect.MakeWH(VW, VH), p)


# ------------------------------------------------------------------ shot 1 / loop frame
CAM0_A = (520, 960, 1.0)
CAM0_B = (560, 990, 1.12)
S1_DUR = 3.85
COLE_CAB = (430, 1880, 1250)     # x, feet y, h  (head centre ~ y 880)


def cab_hook(c, cam, T, lt, bubble_on=True, expr=None, nod=0.0, glow_a=1.0, ph_lift=0.0):
    work_cab(c, cam, T)
    x, y, h = COLE_CAB
    with vlayer(c, cam, 1.0):
        u = h / 90
        if expr is None:
            expr = 'concerned' if lt < 1.1 else 'sad'
        person(c, 'cole', x, y, h, T, gest=None, legs='none', shadow=False, facing=0.55, expr=expr, nod=nod,
               lhand=(4, -39), rhand=(17, -41), noblink=lt < 1.2)
        hx, hy = head_xy(x, y, h, nod)
        # phone light on the face
        c.drawCircle(hx + 60, hy + 40, 260, fillp(None, 1, shader=rad(hx + 90, hy + 60, 300, [hexc('#a8c8ff', 0.16 * glow_a), hexc('#a8c8ff', 0)])))
        px, py = x + 14 * u, y - 43 * u - ph_lift
        pulse = float(np.interp(T * K.FPS, np.arange(len(V.env)), V.env)) * 12 if (bubble_on and V.speaking('ROB', T)) else 0.0
        phone(c, px, py, 220, 400, -8, screen=chat_screen(0.12, lt, min(1, pulse), show_in=bubble_on), glow_a=glow_a, T=T)
        # thumbs over the phone edge
        for (dx, dy) in ((-118, 40), (118, 80)):
            draw(c, oval(px + dx, py + dy, 3.2 * u, 3.2 * u), COLE['skin'], INK, 4)
    work_cab_front(c, cam, T, toy=False)
    K.vvignette(c, 0.45)


def sh_hook(c, lt, dur, T):
    cam = vcam(lt, dur, CAM0_A, CAM0_B, 'io', 0.5, 1)
    nod = 0.55 * ease_io(ramp(lt, 1.1, 2.6))
    cab_hook(c, cam, T, lt, True, nod=nod)


# ------------------------------------------------------------------ shots  fn(c, lt, dur, T)
def sh_photo(c, lt, dur, T):
    """line 2a: big phone, thumb scrolls the chat up to an old photo of the red truck; push into the photo"""
    z = lerp(1.0, 1.5, ease_in(ramp(lt, 0.9, dur)))
    cam = VCam(540, lerp(960, 900, ease_io(lt / dur)), z)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#0e111c'))
    with vlayer(c, cam, 1.0):
        glow(c, 540, 900, 700, '#6f8fd0', 0.25)
        scroll = ease_io(ramp(lt, 0.15, 0.9)) * 900
        def scr(cv, r):
            chat_screen(-1, 10, 0, True, offset=scroll)(cv, r)
            photo_card(cv, r.centerX(), r.top() + r.height() * 0.5 + 900 - scroll, r.width() * 0.86, r.width() * 0.62, T)
        phone(c, 540, 930, 600, 1100, 0, screen=scr, glow_a=0.6)
        # thumb swiping up
        ty = lerp(1250, 700, ease_io(ramp(lt, 0.15, 0.9)))
        ta = 1 - ramp(lt, 0.9, 1.2)
        if ta > 0:
            c.save()
            c.translate(760, ty)
            c.rotate(-30)
            draw(c, rrect(-55, -60, 110, 420, 55), COLE['skin'], INK, 5, fa=ta, sa=ta)
            draw(c, rrect(-34, -44, 68, 70, 24), shade(COLE['skin'], 0.12), None, 0, fa=ta)
            c.restore()
    K.vvignette(c, 0.4)


def memory_truck(c, cam, T, moving=True, sepia=True):
    """country road; the red truck side-on with Grandpa Ron at the wheel and little Cole beside him"""
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 1200, ['#9fcbe8', '#f4e6c4'])))
    scroll = T * 260 if moving else 0
    with vlayer(c, cam, 0.3):
        glow(c, 860, 520, 260, '#fff2c0', 0.6)
        c.drawPath(smooth_path([(-400, 980), (200, 900), (700, 940), (1500, 890), (1500, 1300), (-400, 1300)]), fillp('#8fae6a'))
    with vlayer(c, cam, 0.6):
        for k in range(10):
            xx = ((k * 260 - scroll * 0.45) % 2600) - 700
            c.drawCircle(xx, 1010, 90 + 30 * hash01(k, 7), fillp('#6f9a52'))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1000, 1500, 1100), fillp('#a6c07a'))
        for k in range(14):
            xx = ((k * 180 - scroll * 0.6) % 2520) - 700
            c.drawLine(xx, 1090, xx, 1020, strokep('#7a5a3a', 8))
        c.drawLine(-400, 1040, 1500, 1040, strokep('#7a5a3a', 3))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, 1100, 1500, 2400), fillp('#9a8a6a'))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1240, 1500, 1460), fillp('#6a6460'))
        for k in range(10):
            xx = ((k * 300 - scroll) % 3000) - 900
            c.drawRect(skia.Rect.MakeXYWH(xx, 1345, 140, 12), fillp('#e8d6a0', 0.8))
        bump = math.sin(T * 13) * 1.5 if moving else 0

        def occ(cv):
            bx, by, bh = cab_seat(108, -300, 26)
            person_local(cv, 'boy', bx, by, bh, T, facing=-0.35, expr='happy', lhand=(-14, -34), rhand=(12, -34))
            gx, gy, gh = cab_seat(30, -322 + bump * 0.5, 33)
            person_local(cv, 'ron', gx, gy, gh, T, facing=0.6, expr='smile', lhand=(16, -40), rhand=(24, -42))
            cv.drawLine(150, -250, 140, -300, strokep('#1a1a1a', 7))   # wheel rim edge
        tow_truck(c, 530, 1330 + bump, 0.98, T, wheel=T * 7 if moving else 0, occ=occ, win_open=True, sway=1.0)
    if sepia:
        warm_grade(c, '#d8a060', 0.55)
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#f0d8a8', 0.12))
        p = skia.Paint(AntiAlias=True)
        p.setShader(rad(540, 960, 1150, [hexc('#000000', 0), hexc('#000000', 0), hexc('#3a2410', 0.55)], [0, 0.55, 1]))
        c.drawRect(skia.Rect.MakeWH(VW, VH), p)
        for k in range(14):   # dust motes
            ph = (T * 0.1 + hash01(k, 3)) % 1
            c.drawCircle(VW * hash01(k, 4), VH * (1 - ph), 2 + 2 * hash01(k, 5), fillp('#fff6e0', 0.35))


def person_local(c, who, x, y, h, T, **st):
    person(c, who, x, y, h, T, gest=None, legs='none', shadow=False, **st)


MEM_CAM_A = (630, 1040, 2.25)
MEM_CAM_B = (540, 1010, 1.06)


def sh_photo_memory(c, lt, dur, T):
    """line 2: phone photo (to 1.85 s) dissolving into the warm memory"""
    t_x = 1.85
    if lt < t_x - 0.45:
        sh_photo(c, lt, t_x, T)
        return
    a = ease_io(ramp(lt, t_x - 0.45, t_x + 0.15))
    lm = lt - (t_x - 0.45)
    dm = dur - (t_x - 0.45)
    cam = vcam(lm, dm, MEM_CAM_A, MEM_CAM_B, 'out', 0.5, 2)
    xfade(c, a, lambda: sh_photo(c, min(lt, t_x), t_x, T), lambda: memory_truck(c, cam, T))


def sh_slump(c, lt, dur, T):
    """line 3: Cole drops the phone on the seat, sighs and slumps forward: forearms on the steering wheel, chin resting on
    his hands; the carved wooden toy truck sits on the dashboard"""
    cam = vcam(lt, dur, (560, 1000, 1.04), (640, 1090, 1.12), 'io', 0.5, 3)
    work_cab(c, cam, T)
    x0, y0, h = COLE_CAB
    u = h / 90
    lean = ease_io(ramp(lt, 0.15, 1.1))
    with vlayer(c, cam, 1.0):
        # dashboard top (behind the wheel) with the toy truck on it
        dash = poly([(-300, 1215), (1400, 1170), (1400, 1340), (-300, 1360)])
        c.drawPath(dash, fillp(None, 1, shader=lin(0, 1170, 0, 1360, ['#3a3f50', '#1e212c'])))
        c.drawLine(-300, 1215, 1400, 1170, strokep('#5a6078', 5))
        glow(c, 960, 1130, 170, '#ffd9a0', 0.35 * ease_io(ramp(lt, 1.0, 2.0)))
        tow_truck(c, 965, 1190, 0.25, T, P=WOOD, sway=0.4)
        # phone tumbling onto the seat
        drop = ease_in(ramp(lt, 0.0, 0.4))
        if lt < 0.4:
            phone(c, lerp(x0 + 14 * u, 300, drop), lerp(y0 - 43 * u, 1700, drop), lerp(220, 150, drop), lerp(400, 270, drop),
                  lerp(-8, 70, drop), glow_a=0.5, T=T, screen=chat_screen(-1, 10, 0, True))
        else:
            c.save()
            c.translate(300, 1700)
            c.rotate(70)
            draw(c, rrect(-75, -135, 150, 270, 24), '#18191e', INK, 5)
            c.restore()
        x, y = lerp(x0, 500, lean), lerp(y0, 2040, lean)
        m = V.mouth('COLE', T)
        m = {0: 0, 1: 1, 2: 0, 3: 1, 4: 0}[m]          # small talking mouth, never a wide "O"
        person(c, 'cole', x, y, h, T, gest=None, legs='none', shadow=False, facing=0.5, expr='sad', mouth=m,
               tilt=14 * lean, nod=0.25 * lean, lhand=None, rhand=None)
        # steering wheel seen from slightly above, in front of his chest
        c.save()
        c.translate(600, 1395)
        c.drawOval(skia.Rect.MakeLTRB(-300, -118, 300, 118), strokep(INK, 50))
        c.drawOval(skia.Rect.MakeLTRB(-300, -118, 300, 118), strokep('#2a2c34', 38))
        c.drawArc(skia.Rect.MakeLTRB(-300, -118, 300, 118), 200, 70, False, strokep('#5e6270', 6, 0.7))
        for a_ in (200, 340, 90):
            r_ = math.radians(a_)
            c.drawLine(0, 0, 290 * math.cos(r_), 110 * math.sin(r_), strokep('#22242c', 26))
        draw(c, oval(0, 0, 60, 26), '#22242c', INK, 4)
        c.restore()
        # forearms on the wheel rim, hands under his chin (upright: holding the phone)
        def L(p, q):
            return (lerp(p[0], q[0], lean), lerp(p[1], q[1], lean))
        le = L((x0 - 6 * u, y0 - 30 * u), (290, 1272))
        lh = L((x0 + 6 * u, y0 - 39 * u), (505, 1262))
        re = L((x0 + 26 * u, y0 - 30 * u), (875, 1278))
        rh = L((x0 + 21 * u, y0 - 41 * u), (610, 1262))
        rel = lambda p: ((p[0] - x) / u, (p[1] - y) / u)
        arm(c, x, y, h, COLE, -1, rel(le), rel(lh))
        arm(c, x, y, h, COLE, 1, rel(re), rel(rh))
    K.vvignette(c, 0.5)


ROB_POS = (730, 1700, 760)
TRUCK_ROB = (420, 1120, 0.78)


def rob_scene(c, cam, T, lt, expr='neutral', typing=True, look=0.0):
    pine_yard(c, cam, T)
    with vlayer(c, cam, 1.0):
        tx, ty, ts = TRUCK_ROB
        tow_truck(c, tx, ty, ts, T, sway=0.6)
        x, y, h = ROB_POS
        tap = math.sin(T * 18) * 1.2 if typing else 0
        person(c, 'rob', x, y, h, T, gest=None, facing=-0.25, expr=expr, nod=0.35, lhand=(-6, -46 + tap), rhand=(10, -48))
        u = h / 90
        phone(c, x + 2 * u, y - 50 * u, 70, 126, 12, glow_a=0.3, T=T, screen=chat_screen(-1, 10, 0, False))


def sh_rob(c, lt, dur, T):
    """line 4a: up north, Rob beside the red truck, reading Cole's story on his phone, then a sly smile"""
    cam = vcam(lt, dur, (560, 1060, 1.0), (640, 1100, 1.14), 'io', 0.5, 4)
    rob_scene(c, cam, T, lt, 'reading' if lt < 2.3 else 'sly')
    K.vvignette(c, 0.3)


SPLIT_Y = 960


def destiny_kitchen(c, cam, T, lt, buzz_t=None, pick=0.0, expr='neutral', look_back=0.0, hand_mouth=0.0):
    kitchen(c, cam, T)
    with vlayer(c, cam, 1.0):
        x, y, h = 470, 1690, 820
        u = h / 90
        buzz = 0.0
        if buzz_t is not None and buzz_t <= lt < buzz_t + 0.9:
            buzz = 1.0 if ((lt - buzz_t) % 0.45) < 0.3 else 0.0
        ph = (640, 1400)
        person(c, 'destiny', x, y, h, T, gest=None, legs='none', shadow=False,
               facing=lerp(0.25, -0.75, look_back), expr=expr, lhand=None, rhand=None)
        if pick < 0.05:      # forearms resting on the table
            arm(c, x, y, h, DESTINY, -1, (-18, -37), (-6, -33.5))
            arm(c, x, y, h, DESTINY, 1, (19, -38), (12, -33.5))
        table_top(c, 1400)
        draw(c, oval(220, 1404, 50, 12), '#f2ead8', INK, 3)     # mug
        draw(c, rrect(185, 1330, 70, 76, 12), '#f2ead8', INK, 4)
        c.drawArc(skia.Rect.MakeXYWH(240, 1345, 40, 40), -80, 160, False, strokep(INK, 8))
        lit = 1.0 if (buzz_t is not None and lt >= buzz_t) else 0.25
        if pick < 0.05:
            c.save()
            c.translate(ph[0], ph[1] - 6)
            c.scale(1, 0.42)
            phone(c, 0, 0, 120, 220, 80, glow_a=lit * 0.6, lit=lit, buzz=buzz, T=T,
                  screen=chat_screen(buzz_t or 0, lt, 0, buzz_t is not None and lt >= buzz_t))
            c.restore()
        else:
            g = gesture(T, DESTINY['seed']) if V.speaking('DESTINY', T) else (0, 0)
            rh = (16 + g[0] * 0.5, -53 + g[1] * 0.5)
            # phone held up in the right hand
            phone(c, x + (rh[0] + 1) * u, y + (rh[1] - 9) * u, 110, 200, -8, glow_a=0.6, T=T, screen=chat_screen(-1, 10, 0, True))
            arm(c, x, y, h, DESTINY, 1, (19, -36), rh)
            # other hand up by her mouth (mouth stays visible); drops a little as she glances back at the door
            lh = (lerp(-8, -13, look_back), lerp(-60, -50, look_back))
            arm(c, x, y, h, DESTINY, -1, (-18, -37), lh)


def sh_split(c, lt, dur, T):
    """line 4b: split screen. Top: Rob sends a message by the truck. Bottom: Destiny's phone buzzes on the kitchen table.
    A dotted trail with a blank bubble zips from his phone to hers."""
    open_ = ease_io(ramp(lt, 0.0, 0.45))
    t_send, t_buzz = 0.5, 0.95
    # bottom panel slides up
    yb = lerp(VH, SPLIT_Y, open_)
    camT = vcam(3.6 + lt, 6.0, (640, 1100, 1.14), (660, 1110, 1.2), 'lin', 0.5, 4)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, yb))
    c.translate(0, -560 * open_)
    rob_scene(c, camT, T, lt + 3.6, 'sly', typing=lt < t_send)
    c.restore()
    if yb < VH:
        camB = vcam(lt, dur, (560, 1180, 1.0), (560, 1160, 1.06), 'lin', 0.4, 5)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, yb, VW, VH))
        c.translate(0, yb - 640)
        destiny_kitchen(c, camB, T, lt, buzz_t=t_buzz, expr='neutral' if lt < 1.3 else 'surprised')
        c.restore()
        c.drawRect(skia.Rect.MakeLTRB(0, yb - 7, VW, yb + 7), fillp('#fff6e6'))
        c.drawLine(0, yb - 7, VW, yb - 7, strokep(INK, 3))
        c.drawLine(0, yb + 7, VW, yb + 7, strokep(INK, 3))
    # dotted trail: Rob's phone (top) -> Destiny's phone (bottom)
    if lt > t_send:
        k = ease_io(ramp(lt, t_send, t_buzz))
        p0 = (ROB_POS[0] + 2 * ROB_POS[2] / 90, 1700 - 50 * 760 / 90 - 560)   # approx screen pos of Rob's phone
        p1 = (640, SPLIT_Y + 1400 - 1180 + 960 - 560 - 0)
        p0 = (p0[0] - 80, p0[1] + 40)
        p1 = (620, 1490)
        ctrl = (980, (p0[1] + p1[1]) / 2)
        fade = 1 - ramp(lt, t_buzz + 0.5, t_buzz + 0.9)
        n = 22
        for i in range(n):
            q = i / (n - 1)
            if q > k:
                break
            bx = (1 - q) ** 2 * p0[0] + 2 * (1 - q) * q * ctrl[0] + q * q * p1[0]
            by = (1 - q) ** 2 * p0[1] + 2 * (1 - q) * q * ctrl[1] + q * q * p1[1]
            c.drawCircle(bx, by, 9, fillp('#ffffff', 0.95 * fade))
            c.drawCircle(bx, by, 9, strokep(INK, 3, 0.8 * fade))
        if k < 1:
            q = k
            bx = (1 - q) ** 2 * p0[0] + 2 * (1 - q) * q * ctrl[0] + q * q * p1[0]
            by = (1 - q) ** 2 * p0[1] + 2 * (1 - q) * q * ctrl[1] + q * q * p1[1]
            bubble(c, bx, by - 30, 110, 60, 'in', 1.0, '#9aa0a8')
            c.drawPath(rrect(bx - 55, by - 60, 110, 60, 27), strokep(INK, 3))
    K.vvignette(c, 0.3)


def sh_destiny(c, lt, dur, T):
    """line 5: close on Destiny, hand up by her cheek in disbelief, then a glance back at the hall door"""
    cam = vcam(lt, dur, (500, 1020, 1.25), (470, 960, 1.4), 'io', 0.5, 6)
    lb = ease_io(ramp(lt, dur - 0.75, dur - 0.3))
    destiny_kitchen(c, cam, T, 5.0, pick=1.0, expr='surprised' if lt < 2.2 else 'happy', look_back=lb, hand_mouth=1.0)
    K.vvignette(c, 0.35)


def sh_selfie(c, lt, dur, T):
    """line 6: Rob by the truck, selfie phone held up, finger by his lips ("shh"), grin; shutter flash"""
    cam = vcam(lt, dur, (540, 1080, 1.05), (600, 1060, 1.16), 'io', 0.5, 7)
    pine_yard(c, cam, T)
    with vlayer(c, cam, 1.0):
        tow_truck(c, 300, 1150, 0.86, T, sway=0.6)
        x, y, h = 700, 1720, 820
        u = h / 90
        shh = ramp(lt, 0.45, 0.7) * (1 - ramp(lt, 1.75, 2.0))
        grin = lt > 2.0
        lh = (lerp(-14, -9, shh), lerp(-32, -61, shh))
        person(c, 'rob', x, y, h, T, gest='lhand' if shh < 0.1 else None, facing=-0.15, expr='happy' if grin else 'sly',
               lhand=lh, rhand=(22, -74), tilt=-4)
        if shh > 0.5:
            hx, hy = hand_xy(x, y, h, lh)
            c.drawLine(hx + 0.5 * u, hy - 1 * u, hx + 1.2 * u, hy - 9 * u, strokep(INK, 3.6 * u))
            c.drawLine(hx + 0.5 * u, hy - 1 * u, hx + 1.2 * u, hy - 9 * u, strokep(ROB['skin'], 2.2 * u))
            draw(c, oval(hx, hy, 3 * u, 3 * u), ROB['skin'], INK, 4)
        hx, hy = hand_xy(x, y, h, (22, -74))
        phone(c, hx - 10, hy - 50, 90, 164, -14, back=True, T=T)
        draw(c, oval(hx, hy, 3 * u, 3 * u), ROB['skin'], INK, 4)
    fl = 1 - ramp(lt, 3.75, 4.05) if lt > 3.7 else 0
    if fl > 0:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#ffffff', 0.55 * fl))
    K.vvignette(c, 0.3)


TRUCK_YARD_STOP = 230
KC = 0.6      # convoy scale (trailer + pickup)


def yard_scene(c, cam, T, lt, xt, moving, dave_wave=True):
    """Rob backs his plain pickup in, pushing the flatbed trailer with the red truck strapped on, looking back over his shoulder"""
    coles_house(c, cam, T)
    with vlayer(c, cam, 1.0):
        lawn(c, 1080)
        house_front(c, 220, 1090, 640, T, door_open=0.0)
        yg = 1330
        wr = -xt / (34 * KC)
        trailer(c, xt, yg, KC, T, wheel=wr)
        tow_truck(c, xt + 20, yg - 104 * KC, 0.5, T, sway=1.4 if moving else 0.6)
        px = xt + 600 * KC + 482 * KC

        def occ(cv):
            gx, gy, gh = cab_seat(72, -300, 52)
            person_local(cv, 'rob', gx, gy, gh, T, facing=-0.9, expr='concerned' if moving else 'smile', tilt=-6)
        pickup(c, px, yg, KC, T, wheel=-xt / (58 * KC), occ=occ, puff=1.0 if moving else 0.3)
        dx, dy, dh = 140, 1580, 400
        wave = math.sin(T * 7) if dave_wave else 0
        person(c, 'dave', dx, dy, dh, T, gest=None, facing=0.6, expr='happy', lhand=None, rhand=None)
        arm(c, dx, dy, dh, DAVE, -1, (-13, -40), (-15, -28), sleeve='short')
        arm(c, dx, dy, dh, DAVE, 1, (20, -50), (22 + 5 * wave, -70 + 1.5 * abs(wave)), sleeve='short')


def sh_yard(c, lt, dur, T):
    """line 7a: day, Cole's yard. Family inside at dinner through the window; the faded red truck backs in, Cole's dad
    waving it back."""
    cam = vcam(lt, dur, (590, 1080, 1.0), (560, 1090, 0.95), 'io', 0.5, 8)
    u = ease_out(ramp(lt, 0.1, dur - 0.5))
    tx = lerp(1250, TRUCK_YARD_STOP, u)
    yard_scene(c, cam, T, lt, tx, u < 0.98)
    K.vvignette(c, 0.3)


def sh_porch(c, lt, dur, T):
    """line 7b: Destiny leads Cole out; he freezes on the step; Rob walks up, hands over the folded (blank) title and shakes hands"""
    cam = vcam(lt, dur, (520, 1040, 1.25), (560, 1020, 1.32), 'io', 0.5, 9)
    coles_house(c, cam, T)
    with vlayer(c, cam, 1.0):
        lawn(c, 1080)
        tow_truck(c, 1150, 1210, 0.62, T, sway=0.5)
        house_front(c, 300, 1300, 640, T, door_open=1.0, family=False)
        out = ease_out(ramp(lt, 0.0, 0.5))
        h = 480
        u = h / 90
        cx, cy = lerp(300, 350, out), 1282
        # Destiny in the doorway, hand on Cole's arm
        person(c, 'destiny', cx - 110, cy - 4, h * 0.93, T, gest=None, facing=0.5, expr='happy', lhand=None, rhand=None)
        arm(c, cx - 110, cy - 4, h * 0.93, DESTINY, -1, (-13, -40), (-15, -28))
        arm(c, cx - 110, cy - 4, h * 0.93, DESTINY, 1, (16, -40), (26, -43))      # arm round Cole (behind him)
        walk = ease_io(ramp(lt, 0.2, 1.1))
        rx = lerp(1000, 640, walk)
        give = ramp(lt, 1.1, 1.5) * (1 - ramp(lt, 1.9, 2.1))
        shake = ramp(lt, 2.0, 2.3)
        sh = math.sin(T * 14) * 1.5 * shake
        took = lt > 1.75
        cole_rh = (lerp(15, 30, max(give if took else 0, shake)), lerp(-31, -42, max(give if took else 0, shake)) + sh)
        cole_lh = (-4, -46) if took else (-15, -31)
        expr = 'frozen' if lt < 1.3 else 'welling'
        person(c, 'cole', cx, cy, h, T, gest=None, facing=0.45, expr=expr, rhand=cole_rh, lhand=cole_lh)
        if took:
            hx, hy = hand_xy(cx, cy, h, cole_lh)
            draw(c, poly([(hx - 18, hy - 20), (hx + 22, hy - 26), (hx + 26, hy + 8), (hx - 14, hy + 14)]), '#f6f2e8', INK, 3)
            draw(c, oval(hx, hy, 3 * u, 3 * u), COLE['skin'], INK, 3)
        rob_lh = (lerp(-15, -30, max(give, shake)), lerp(-31, -42, max(give, shake)) - sh)
        person(c, 'rob', rx, 1300, h * 1.02, T, gest=None, facing=-0.45, expr='smile', legs='walk' if walk < 1 else 'stand',
               phase=T * 9, lhand=rob_lh, rhand=(15, -31))
        if give > 0.2 and not took:
            hx, hy = hand_xy(rx, 1300, h * 1.02, rob_lh)
            draw(c, poly([(hx - 26, hy - 22), (hx + 14, hy - 28), (hx + 18, hy + 6), (hx - 22, hy + 12)]), '#f6f2e8', INK, 3)
            draw(c, oval(hx, hy, 3 * u, 3 * u), ROB['skin'], INK, 3)
    K.vvignette(c, 0.3)


def sh_fender(c, lt, dur, T):
    """line 8: close on Cole, hand on the red fender, eyes welling; turns away and wipes his face; Destiny's hand on his back"""
    cam = vcam(lt, dur, (560, 1000, 1.0), (600, 960, 1.1), 'io', 0.4, 10)
    coles_house(c, cam, T)
    with vlayer(c, cam, 1.0):
        lawn(c, 1080, gravel=False)
        turn = ease_io(ramp(lt, dur - 0.85, dur - 0.25))
        dx, dy, dh = 930, 1600, 760
        person(c, 'destiny', dx, dy, dh, T, gest=None, facing=-0.4, expr='tender', lhand=None, rhand=None)
        arm(c, dx, dy, dh, DESTINY, 1, (13, -40), (15, -28))
        x, y, h = 560, 1640, 880
        u = h / 90
        person(c, 'cole', x, y, h, T, gest=None, facing=lerp(-0.2, -0.9, turn), expr='welling', tears=lt > 0.6,
               lhand=(lerp(-15, -6, turn), lerp(-31, -68, turn)), rhand=(10, -34), tilt=lerp(0, -10, turn))
        tow_truck(c, -60, 1700, 2.0, T, sway=0.3)
        # Cole's arm + hand resting on the fender top (redrawn over the truck)
        hx, hy = -60 + 330 * 2.0, 1700 - 207 * 2.0 + 4
        sx, sy = x + 11.5 * u, y - 52 * u
        (ex, ey), (hx2, hy2) = rig.ik(sx, sy, hx, hy, 13 * u, 13 * u, bend=-1)
        pth = poly([(sx, sy), (ex, ey), (hx2, hy2)], False)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-500, 1700 - 250 * 2.0, 2000, 3000))
        c.drawPath(pth, strokep(INK, 5.2 * u + 6))
        c.drawPath(pth, strokep(COLE['top_col'], 5.2 * u))
        c.restore()
        draw(c, oval(hx2, hy2, 3.2 * u, 2.8 * u), COLE['skin'], INK, 4)
        # Destiny's hand flat on Cole's back (his back is towards her)
        tx_, ty_ = x + 7 * u, y - 51 * u
        arm(c, dx, dy, dh, DESTINY, -1, (-19, -40), ((tx_ - dx) / (dh / 90), (ty_ - dy) / (dh / 90)))
    warm_grade(c, '#ffb070', 0.25)
    K.vvignette(c, 0.35)


def sh_twoshot(c, lt, dur, T):
    """line 9: golden light; Rob and Cole side by side looking at the truck, Rob gives a small nod"""
    cam = vcam(lt, dur, (540, 1060, 1.06), (520, 1040, 1.0), 'io', 0.4, 11)
    coles_house(c, cam, T, warm=1.0)
    with vlayer(c, cam, 0.4):
        glow(c, 900, 700, 500, '#ffd08a', 0.6)
    with vlayer(c, cam, 1.0):
        lawn(c, 1080)
        tow_truck(c, 520, 1250, 0.8, T, sway=0.5)
        nod = 0.35 * max(0, math.sin(lt * 3.2)) if lt > 0.8 else 0
        person(c, 'cole', 340, 1700, 700, T, gest=None, facing=0.35, expr='tender', lhand=(-15, -31), rhand=(15, -31))
        person(c, 'rob', 730, 1710, 720, T, facing=-0.35, expr='tender', nod=nod, lhand=(-15, -31), rhand=(16, -36))
    warm_grade(c, '#ffa850', 0.45)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#ffb060', 0.06))
    K.vvignette(c, 0.35)


def baby_truck(c, cam, T, warm=0.6):
    """present day echo of the memory: parked truck in the yard, Cole at the wheel, baby son safely on his lap, toy on the dash"""
    coles_house(c, cam, T, warm=warm)
    with vlayer(c, cam, 1.0):
        lawn(c, 1080, gravel=False)

        def occ(cv):
            gx, gy, gh = cab_seat(28, -324, 33)
            u = gh / 90
            cv.save()
            person_local(cv, 'cole', gx, gy, gh, T, facing=0.35, expr='tender', nod=0.3, lhand=(4, -38), rhand=(22, -36))
            baby(cv, 78, -255, 2.0, T, look=-0.3)
            for hx, hy in ((60, -262), (98, -266)):
                draw(cv, oval(hx, hy, 3.0 * u, 3.0 * u), COLE['skin'], INK, 2.4)
            tow_truck(cv, 155, -262, 0.05, T, P=WOOD, sway=0.3)
            cv.restore()
        tow_truck(c, 530, 1330, 0.98, T, occ=occ, win_open=True, sway=0.5)
    warm_grade(c, '#ffb070', 0.3)
    K.vvignette(c, 0.35)


def sh_baby(c, lt, dur, T):
    cam = vcam(lt, dur, MEM_CAM_A, (540, 1010, 1.06), 'io', 0.4, 12)
    baby_truck(c, cam, T)


def sh_loop_end(c, lt, dur, T):
    """line 10b: dissolve from the baby shot to the evening cab, easing onto the exact opening frame for the loop"""
    t_end = dur - 1.0 / K.FPS
    a = ease_io(ramp(lt, 0.0, 1.1))
    cam_b = vcam(4.9 + lt, 4.9 + 1.2, MEM_CAM_A, (540, 1010, 1.06), 'io', 0.4, 12)
    u = ease_out(clamp(lt / t_end))
    c0 = vcam(OFF, S1_DUR, CAM0_A, CAM0_B, 'io', 0.5, 1)       # camera of the first output frame
    cam = VCam(lerp(c0.cx - 40, c0.cx, u), lerp(c0.cy + 60, c0.cy, u), lerp(c0.z - 0.1, c0.z, u))
    xfade(c, a, lambda: baby_truck(c, cam_b, T), lambda: cab_hook(c, cam, T, OFF - (TOTAL - T), True, expr='neutral', glow_a=lerp(0.6, 1.0, u)))


SHOTS = [
    (0.0, S1_DUR, sh_hook), (S1_DUR, 8.05, sh_photo_memory), (8.05, 10.95, sh_slump), (10.95, 14.55, sh_rob),
    (14.55, 16.93, sh_split), (16.93, 19.82, sh_destiny), (19.82, 24.95, sh_selfie), (24.95, 28.7, sh_yard),
    (28.7, 31.5, sh_porch), (31.5, 34.75, sh_fender), (34.75, 37.5, sh_twoshot), (37.5, 42.4, sh_baby),
    (42.4, 999, sh_loop_end),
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
    draw_true_story(c, T - OFF)
    draw_hook(c, T - OFF)
    K.draw_caption(c, V.caps, T, COLORS, maxw=716)


# ------------------------------------------------------------------ audio
CUTS = [s[0] for s in SHOTS[1:]]


def sfx(n):
    from scipy.signal import lfilter, butter
    SR = K.SR
    rng = np.random.default_rng(68)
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

    def buzz(g=0.14, pulses=2, table=False):
        out = np.zeros(int(0.45 * pulses * SR + SR * 0.1))
        for k in range(pulses):
            t = t_(0.3)
            env = np.minimum(1, t / 0.01) * np.minimum(1, (0.3 - t) / 0.02)
            x = np.sign(np.sin(2 * np.pi * 165 * t)) * 0.5 + np.sin(2 * np.pi * 330 * t) * 0.3
            x = lp(x, 900 if not table else 1600) * env
            if table:
                x += bp(rng.standard_normal(len(t)), 1500, 4000) * env * 0.25 * (np.sin(2 * np.pi * 165 * t) > 0.6)
            K.place(out, x, k * 0.45)
        return out / (np.abs(out).max() + 1e-9) * g

    def ding(g=0.09):
        t = t_(1.0)
        s = np.zeros_like(t)
        for f0, t0 in ((1318.5, 0.0), (1760.0, 0.09)):
            tt = np.clip(t - t0, 0, None)
            s += (np.sin(2 * np.pi * f0 * tt) + 0.25 * np.sin(4 * np.pi * f0 * tt)) * np.exp(-tt * 7) * (t >= t0)
        return s * g

    def whoosh(d=0.35, g=0.03):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * g

    def tap(g=0.03):
        t = t_(0.03)
        return bp(rng.standard_normal(len(t)), 2000, 7000) * np.exp(-t * 250) * g

    def thump(g=0.2):
        t = t_(0.3)
        return (np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 22) + lp(rng.standard_normal(len(t)), 500)
                * np.exp(-t * 40) * 0.6) * g

    def idle(d, g=0.03, f0=38):
        """modern diesel cab idle hum"""
        t = t_(d)
        x = lp(rng.standard_normal(len(t)), 120) * 0.6 + 0.3 * np.sin(2 * np.pi * f0 * t) + 0.12 * np.sin(2 * np.pi * 2 * f0 * t)
        return x / np.abs(x).max() * g

    def old_engine(d, g=0.16, rate=11.0):
        """lumpy vintage V8 idle: firing pulses through a low-pass, plus rumble"""
        t = t_(d)
        jitter = 1 + 0.08 * np.sin(2 * np.pi * 0.7 * t)
        ph = np.cumsum(rate * jitter) / SR
        pulses = np.maximum(0, np.sin(2 * np.pi * ph)) ** 6 * (1 + 0.3 * np.sin(2 * np.pi * ph / 4))
        x = lp(pulses * (0.6 + rng.standard_normal(len(t)) * 0.4), 260) + 0.25 * lp(rng.standard_normal(len(t)), 90)
        x += 0.18 * np.sin(2 * np.pi * 44 * t)
        return x / np.abs(x).max() * g

    def crunch(g=0.1):
        """old gearbox crunch into reverse: gritty band-passed grind + a low clunk"""
        t = t_(0.35)
        grind = bp(rng.standard_normal(len(t)), 600, 3500) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * t)))
        x = grind * np.exp(-t * 9) * 0.7 + np.sin(2 * np.pi * 85 * t) * np.exp(-np.clip(t - 0.22, 0, None) * 30) * (t > 0.22) * 0.8
        return x / np.abs(x).max() * g

    def gravel(d, g=0.02):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 800, 5000) * (rng.random(len(t)) > 0.9) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
        return lp(x, 4000) * g * 10

    def shutter(g=0.08):
        out = np.zeros(int(0.2 * SR))
        for tc, gg in ((0.0, 1.0), (0.07, 0.7)):
            t = t_(0.04)
            K.place(out, bp(rng.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 160) * gg, tc)
        return out * g

    def rustle(d=0.5, g=0.02):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 2000, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t) ** 2) * np.sin(np.pi * t / d)
        return x / np.abs(x).max() * g

    def birds(d, g=0.025):
        out = np.zeros(int(d * SR))
        for _ in range(int(d * 1.6)):
            t0 = rng.uniform(0, d - 0.5)
            f0 = rng.uniform(2800, 4200)
            for j in range(rng.integers(2, 5)):
                tt = t_(0.09)
                ch = np.sin(2 * np.pi * (f0 + 7000 * tt * rng.choice([-1, 1])) * tt) * np.sin(np.pi * tt / 0.09)
                K.place(out, ch * g, t0 + j * 0.12)
        return out

    tt = np.arange(n) / SR
    # cab idle: shot 1, shot 3 and the loop return (same level at both ends)
    cab = idle(TOTAL + 1, 0.035)[:n]
    env = np.zeros(n)
    env[tt < S1_DUR] = 1.0
    env[(tt >= 8.05) & (tt < 10.95)] = 0.9
    env[tt >= 43.0] = 1.0
    env = lfilter([0.0004], [1, -0.9996], env)
    env[tt < 0.5] = 1.0
    fx += cab * env
    # the reply arrives on frame 0 (story 0.2): buzz + ding
    K.place(fx, buzz(0.16, 2), 0.2)
    K.place(fx, ding(0.08), 0.28)
    # line 2: swipe, then the warm memory (soft vintage engine far away)
    K.place(fx, whoosh(0.5, 0.025), S1_DUR + 0.15)
    K.place(fx, fade(old_engine(2.9, 0.06, 13.0), 0.6, 0.6), S1_DUR + 1.3)
    # line 3: phone drops on the seat
    K.place(fx, thump(0.18), 8.05 + 0.4)
    # line 4: typing taps, send whoosh, buzz on the kitchen table + ding
    for k in range(14):
        K.place(fx, tap(0.025 + 0.01 * hash01(k, 2)), 11.4 + k * 0.16 + 0.05 * hash01(k, 3))
    K.place(fx, whoosh(0.45, 0.035), 14.55 + 0.5)
    K.place(fx, buzz(0.15, 2, table=True), 14.55 + 0.95)
    K.place(fx, ding(0.07), 14.55 + 1.05)
    # line 6: selfie shutter on the flash
    K.place(fx, shutter(0.09), 19.82 + 3.72)
    # line 7: Rob's pickup rumbles in reverse with the trailer (gear crunch, gravel, no reverse beeps); then idles behind the porch scene
    K.place(fx, fade(old_engine(6.8, 0.17), 0.5, 1.2), 24.95 - 0.2)
    K.place(fx, crunch(0.10), 24.95 + 0.15)
    K.place(fx, crunch(0.06), 24.95 + 3.0)
    K.place(fx, fade(gravel(3.2), 0.3, 0.5), 24.95 + 0.1)
    K.place(fx, rustle(0.5, 0.025), 28.7 + 1.2)
    K.place(fx, fade(birds(12.5), 1.0, 1.5), 24.95)
    K.place(fx, fade(birds(5.0, 0.018), 0.8, 1.0), 37.5)
    for tc in (S1_DUR, 10.95, 14.55, 16.93, 19.82, 24.95, 31.5, 37.5):
        K.place(fx, whoosh(0.3, 0.02), tc - 0.15)
    K.place(fx, whoosh(1.2, 0.025), 42.4 + 0.1)
    return fx


def build_audio():
    ns = int(round(TOTAL * K.SR))
    i0 = int(round(OFF * K.SR))
    n = ns - i0
    voice = np.zeros(n)
    vx = V.x[i0:i0 + n]
    voice[:len(vx)] = vx
    x = K.load_track(MUSIC)
    # output bars: 0-3 suspense (track bars 16-19, lines 1-3) -> 3-7.5 folk (track 28-32.5, playful, lines 4-6)
    # -> 7.5-12.5 lift (track 20.5-25.5, from line 7 "Three weeks later" at 24.9 s) -> 12.5-13.5 resolve (track 40.5-41.5,
    # line 10), faded out over the last 0.8 s so the loop seam is soft.
    segs = [(16 * B, 19 * B), (28 * B, 32.5 * B), (20.5 * B, 25.5 * B), (40.5 * B, None)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.8)
    tt = np.arange(n) / K.SR
    g = np.ones(n)
    # the suspense section is much quieter than the rest of the track: lift it under lines 1-3
    g *= 10 ** ((5.0 * (1 - np.clip((tt - 9.3) / 1.4, 0, 1))) / 20)
    g *= np.clip(tt / 0.03, 0, 1)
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
