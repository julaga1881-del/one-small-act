"""Short: "The Piano Grandpa" (2026-12-piano-grandpa). Bowie, MD -> Northeast Philadelphia: Maggie Henkin steps out for
coffee, leaving the car running; her dad Frank Grow (78, Alzheimer's, hadn't driven in six years) drives off and turns up
100+ miles away on a Philadelphia street where a piano sits out on a front lawn. Stranger Angelo Torres asks if he's OK,
finds a number in the car, calls Maggie; Frank, a lifelong musician, sits down and plays. Angelo lost his own dad six
years ago.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_pianograndpa.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. Props carry no text at all: no shop sign or logo,
no plates, no car badges, no police lettering, no street signs or house numbers, no phone UI, nothing written on the slip
of paper, no map labels, no readable notation (note shapes are abstract).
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
STORY = os.path.join(REPO, 'stories', '2026-12-piano-grandpa')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-piano-grandpa-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/67800971-fae6-538d-9bad-bbfc8f142d11/scratchpad/piano/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 44.883 s (192 kHz mono); onsets re-measured in the wav, all within ~50 ms of timing.json.
# Output trims the 0.2 s silent lead-in (output t = story t - OFF) so Maggie is heard on frame 0.
# Output = 45.0 s = 54 beats at 72 BPM (13.5 bars), so the music sits on the beat end to end.
B = 10 / 3
OFF = 0.2
OUT_TOTAL = 54 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=OUT_TOTAL + OFF - 44.882542)
TOTAL = V.total
NF = int(round(OUT_TOTAL * K.FPS))


def _fix_caps():
    for cp in V.caps:
        cp['end'] = min(cp['end'], OUT_TOTAL + OFF - 0.05)
        if cp['start'] < OFF + 0.03:
            cp['start'] = OFF + 0.02
    caps = sorted(V.caps, key=lambda cp: cp['start'])
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'MAGGIE': '#ffd3e4', 'ANGELO': '#cfe3ff', 'FRANK': '#ffe2b0'}

# ------------------------------------------------------------------ cast
MAGGIE = dict(name='maggie', skin='#efc4a0', hair='bun', hair_col='#6b4a36', top='cardigan', top_col='#8a5a78',
              inner_col='#efe6d4', full_sleeve=True, pants='#3d4660', shoes='#4a2e2a', seed=81)
FRANK = dict(name='frank', skin='#f0c9aa', hair='short', hair_col='#eeede8', glasses=True, top='cardigan', top_col='#6f7a58',
             inner_col='#d9d0bc', full_sleeve=True, pants='#55525a', shoes='#3a2a20', seed=82)
ANGELO = dict(name='angelo', skin='#c98d64', hair='short', hair_col='#1f1712', stubble=True, top='jumper', top_col='#2f4a6a',
              full_sleeve=True, pants='#3a3a44', shoes='#2a2a2a', seed=83)
BOY = dict(name='boy', skin='#f0c9aa', hair='short', hair_col='#8a6a48', top='tee', top_col='#c9774a', pants='#4a5a7a',
           shoes='#3a2a20', seed=84)
DAD = dict(name='dad', skin='#f4ecdf', hair='short', hair_col='#ffffff', top='cardigan', top_col='#f2e6cf', inner_col='#fffaf0',
           full_sleeve=True, pants='#efe4d0', shoes='#e8dcc6', seed=85)
SPECS = {'maggie': MAGGIE, 'frank': FRANK, 'angelo': ANGELO, 'boy': BOY, 'dad': DAD}
SPK = {'maggie': 'MAGGIE', 'frank': 'FRANK', 'angelo': 'ANGELO'}
rig.EXPR['frozen'] = (10, 2.0, 'wide', 'o')
rig.EXPR['dread'] = (18, 1.0, 'dot', 'frown')
rig.EXPR['relief'] = (12, 0.4, 'closed', 'smile')
rig.EXPR['lost'] = (16, 0.1, 'soft', 'frown')
rig.EXPR['rueful'] = (6, 0.3, 'soft', 'smile0')
rig.EXPR['welling'] = (16, 0.9, 'soft', 'flat')
rig.EXPR['far'] = (4, 0.3, 'soft', 'smile0')
rig.EXPR['kind'] = (10, 0.6, 'dot', 'smile0')
rig.EXPR['bliss'] = (6, 0.6, 'closed', 'smile')

CAR_BLUE = '#5f7f93'      # Frank's car (colour not reported: neutral)
CAR_RED = '#7a3f3c'       # Angelo's car


def person(c, who, x, y, h, T, gest='rhand', **st):
    s = dict(SPECS[who])
    spk = SPK.get(who)
    if spk:
        m = V.mouth(spk, T)
        if who == 'frank':                       # quiet lines: gentle, small mouth
            m = {1: 1, 2: 1, 3: 2, 4: 1}.get(m, m)
        elif who == 'angelo' and T > 33.9:       # line 9, voice breaking
            m = {3: 2, 4: 2}.get(m, m)
        st.setdefault('mouth', m)
        if V.speaking(spk, T) and gest:
            gx, gy = gesture(T, s.get('seed', 0))
            hx, hy = st.get(gest, (15, -31) if gest == 'rhand' else (-15, -31))
            st[gest] = (hx + gx, hy + gy)
    draw_person(c, s, x, y, h, st, T)


def head_xy(x, y, h, nod=0.0):
    u = h / 90.0
    return x, y - 72 * u + nod * 1.2 * u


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
    c.drawCircle(hx, hy, 3.2 * u, fillp(spec['skin']))
    c.drawCircle(hx, hy, 3.2 * u, strokep(INK, sw * 0.8))
    return hx, hy


def age_lines(c, x, y, h, facing=0.0, nod=0.0, tilt=0.0):
    """soft smile lines + crow's feet for Frank (untilted head)"""
    u = h / 90.0
    hx, hy = head_xy(x, y, h, nod)
    fx = facing * 4.2 * u
    col = shade(FRANK['skin'], -0.32)
    c.save()
    c.translate(hx, hy)
    c.rotate(tilt)
    c.translate(0, nod * 2.8 * u)
    for s in (-1, 1):
        ex = fx + s * 5.4 * u
        c.drawLine(ex + s * 4.6 * u, -2.8 * u, ex + s * 5.9 * u, -3.4 * u, strokep(col, 0.4 * u))
        c.drawLine(ex + s * 4.6 * u, -1.6 * u, ex + s * 5.9 * u, -1.3 * u, strokep(col, 0.4 * u))
    c.drawArc(skia.Rect.MakeXYWH(fx - 4 * u, -12.6 * u, 8 * u, 3 * u), 200, 140, False, strokep(col, 0.4 * u))
    c.restore()


def legs_side(c, spec, x, y, h, d=1, knee=14, foot_x=15, seat_lift=0.0):
    """seated legs drawn AFTER the body: thighs forward (direction d), shins down to the floor 24u below the hips.
    (x, y) is the rig feet origin of a legs='none' person whose hips sit on a seat at y - 24u."""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    for s in (-1, 1):
        hip = (x + s * 4.5 * u, y - 24 * u)
        kn = (x + d * knee * u + s * 1.5 * u, y - 23 * u)
        ft = (x + d * foot_x * u + s * 1.5 * u, y - seat_lift * u)
        p = poly([hip, kn, ft], False)
        c.drawPath(p, strokep(INK, 4.2 * u + sw * 1.6))
        c.drawPath(p, strokep(spec['pants'], 4.2 * u))
        draw(c, oval(ft[0] + d * 1.5 * u, ft[1] - 0.8 * u, 4.2 * u, 2.3 * u), spec['shoes'], INK, sw * 0.8)


def phone_slab(c, x, y, w, h, ang=0.0, glow_a=0.0):
    """plain dark phone, no screen content"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    if glow_a:
        glow(c, 0, 0, max(w, h) * 1.2, '#bcd4ff', 0.3 * glow_a)
    draw(c, rrect(-w / 2, -h / 2, w, h, w * 0.2), '#18191e', INK, max(2.5, w * 0.06))
    c.drawRect(skia.Rect.MakeXYWH(-w * 0.32, -h * 0.4, w * 0.18, h * 0.8), fillp('#ffffff', 0.08))
    c.restore()


def warm_grade(c, col, a):
    p = skia.Paint()
    p.setColor(hexc(col, a))
    p.setBlendMode(skia.BlendMode.kSoftLight)
    c.drawRect(skia.Rect.MakeWH(VW, VH), p)


def xfade(c, a, fn_a, fn_b):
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


def alpha_layer(c, a):
    p = skia.Paint()
    p.setAlphaf(clamp(a))
    c.saveLayer(None, p)


# ------------------------------------------------------------------ vehicles (no badges, plates or lettering)
def _sedan_body():
    p = skia.Path()
    p.moveTo(-228, -30)
    p.lineTo(-232, -70)
    p.cubicTo(-232, -92, -224, -100, -205, -102)
    p.lineTo(-150, -106)
    p.lineTo(-100, -164)
    p.cubicTo(-92, -172, -84, -174, -70, -174)
    p.lineTo(48, -174)
    p.cubicTo(62, -174, 70, -170, 78, -162)
    p.lineTo(128, -110)
    p.lineTo(205, -100)
    p.cubicTo(226, -97, 236, -86, 238, -66)
    p.lineTo(236, -30)
    p.close()
    return p


def _sedan_win():
    p = skia.Path()
    p.moveTo(-136, -110)
    p.lineTo(-94, -158)
    p.cubicTo(-90, -162, -86, -163, -78, -163)
    p.lineTo(44, -163)
    p.cubicTo(52, -163, 58, -160, 64, -154)
    p.lineTo(108, -110)
    p.close()
    return p


def sedan_side(c, x, y, s, T, col, face=1, occ=None, wheel=0.0, puff=0.0, trunk=0.0, police=0.0, lights=0.0, idle=0.0):
    """plain sedan, side view, front toward +x*face; ground at y. occ(c) draws occupants in local coords inside the window.
    police>0: two-tone white/black with an unlettered light bar; lights = flashing amount."""
    c.save()
    c.translate(x, y + (math.sin(T * 47) * 0.8 * idle))
    c.scale(s * face, s)
    c.drawOval(skia.Rect.MakeLTRB(-250, -10, 250, 12), fillp('#000000', 0.25))
    if puff > 0:
        for k in range(5):
            ph = (T * 1.6 + k / 5) % 1
            c.drawCircle(-250 - ph * 120, -36 - ph * 50, 10 + 26 * ph, fillp('#d8d4cc', 0.45 * puff * (1 - ph)))
    body = _sedan_body()
    hi, lo = shade(col, 0.16), shade(col, -0.2)
    c.save()
    c.clipPath(body, doAntiAlias=True)
    c.drawPaint(fillp(None, 1, shader=lin(0, -175, 0, -30, [hi, col, lo])))
    if police:
        c.drawRect(skia.Rect.MakeLTRB(-120, -112, 132, -20), fillp('#1d1f26'))
        c.drawRect(skia.Rect.MakeLTRB(-240, -60, -120, -20), fillp('#1d1f26'))
        c.drawRect(skia.Rect.MakeLTRB(132, -60, 250, -20), fillp('#1d1f26'))
    c.drawLine(-230, -74, 236, -74, strokep(shade(col, 0.3), 3, 0.6))
    c.restore()
    c.drawPath(body, strokep(INK, 5))
    win = _sedan_win()
    c.drawPath(win, fillp('#2b3036'))
    if occ:
        c.save()
        c.clipPath(win, doAntiAlias=True)
        occ(c)
        c.restore()
    c.drawPath(win, fillp(None, 1, shader=lin(-120, -160, 60, -110, [hexc('#cfe2ee', 0.35), hexc('#cfe2ee', 0.05)])))
    c.drawPath(win, strokep(INK, 4.5))
    c.drawLine(-14, -163, -18, -110, strokep(INK, 7))
    # doors + handles
    c.drawLine(-18, -110, -22, -34, strokep(shade(col, -0.4) if not police else '#000000', 3))
    c.drawLine(118, -104, 112, -34, strokep(shade(col, -0.4) if not police else '#000000', 3))
    c.drawLine(-134, -108, -138, -36, strokep(shade(col, -0.4) if not police else '#000000', 3))
    for hx_ in (-52, 82):
        draw(c, rrect(hx_ - 12, -96, 24, 7, 3), '#d9dde0', INK, 2)
    # lights
    draw(c, rrect(218, -92, 18, 20, 6), '#fff4cc', INK, 3)
    draw(c, rrect(-234, -92, 14, 22, 5), '#d23b35', INK, 3)
    draw(c, rrect(228, -48, 16, 18, 5), '#c9ced2', INK, 3)
    draw(c, rrect(-238, -48, 14, 18, 5), '#c9ced2', INK, 3)
    # mirror
    draw(c, poly([(112, -116), (130, -124), (134, -108), (116, -106)]), shade(col, -0.1) if not police else '#1d1f26', INK, 3)
    if police:
        draw(c, rrect(-60, -192, 120, 18, 6), '#2a2a30', INK, 3)
        for k, (lx, lc) in enumerate(((-32, '#ff3a3a'), (32, '#3a7aff'))):
            on = 0.5 + 0.5 * math.sin(T * 13 + k * math.pi)
            on = on ** 2 * lights
            draw(c, rrect(lx - 24, -200, 48, 14, 5), mix(shade(lc, -0.5), lc, on), INK, 2.5)
            if on > 0.05:
                glow(c, lx, -194, 150, lc, 0.55 * on)
    # trunk lid
    if trunk > 0:
        c.save()
        c.translate(-150, -106)
        c.rotate(80 * trunk)
        draw(c, rrect(-84, -6, 86, 12, 5), col, INK, 4)
        c.restore()
        c.drawPath(poly([(-150, -106), (-205, -100), (-226, -92), (-226, -84), (-150, -92)]), fillp('#1d1c1e'))
    for wx in (-145, 150):
        c.drawCircle(wx, -30, 50, fillp(shade(col, -0.45) if not police else '#101014'))
        draw(c, oval(wx, -30, 40, 40), '#1f1d1d', INK, 4.5)
        draw(c, oval(wx, -30, 20, 20), '#a6abb0', INK, 3.5)
        for k in range(5):
            a = -wheel + k * 2 * math.pi / 5
            c.drawCircle(wx + math.cos(a) * 12, -30 + math.sin(a) * 12, 3, fillp('#5a5e64'))
    c.restore()


def car_front(c, x, yb, s, T, col, occ=None, idle=0.0, puff=0.0):
    """plain sedan from the front, parked nose-out; ground at yb. occ draws inside the windshield (local coords)."""
    c.save()
    c.translate(x, yb + math.sin(T * 47) * 0.9 * idle)
    c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-175, -14, 175, 14), fillp('#000000', 0.28))
    if puff > 0:
        for k in range(6):
            ph = (T * 1.3 + k / 6) % 1
            for sd in (-1, 1):
                c.drawCircle(sd * (150 + ph * 60), -30 - ph * 120, 10 + 30 * ph, fillp('#e2ded6', 0.35 * puff * (1 - ph)))
    for sd in (-1, 1):
        draw(c, rrect(sd * 120 - 24, -46, 48, 46, 10), '#1f1d1d', INK, 4)
    cab = poly([(-122, -126), (-98, -216), (98, -216), (122, -126)])
    draw(c, cab, shade(col, 0.05), INK, 5)
    ws = poly([(-106, -132), (-86, -204), (86, -204), (106, -132)])
    c.drawPath(ws, fillp('#2b3036'))
    if occ:
        c.save()
        c.clipPath(ws, doAntiAlias=True)
        occ(c)
        c.restore()
    c.drawPath(ws, fillp(None, 1, shader=lin(-100, -204, 60, -132, [hexc('#d8e8f2', 0.42), hexc('#d8e8f2', 0.06)])))
    c.drawPath(ws, strokep(INK, 4))
    body = rrect(-158, -136, 316, 104, 34)
    c.save()
    c.clipPath(body, doAntiAlias=True)
    c.drawPaint(fillp(None, 1, shader=lin(0, -136, 0, -32, [shade(col, 0.18), col, shade(col, -0.2)])))
    c.restore()
    c.drawPath(body, strokep(INK, 5))
    draw(c, rrect(-74, -104, 148, 34, 10), '#26262a', INK, 3.5)
    for k in range(3):
        c.drawLine(-66, -96 + k * 9, 66, -96 + k * 9, strokep('#4a4a50', 2.5))
    for sd in (-1, 1):
        draw(c, rrect(sd * 112 - 30, -118, 60, 24, 10), '#fff4cc', INK, 3.5)
        draw(c, oval(sd * 140, -152, 16, 10), shade(col, -0.05), INK, 3)
    draw(c, rrect(-164, -62, 328, 30, 12), '#c9ced2', INK, 4)
    c.restore()


# ------------------------------------------------------------------ sets
def sky_day(c, top='#8fb8d8', bot='#e8eef0'):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 1100, [top, bot])))


def soft_cloud(c, x, y, s, a=0.85):
    for dx, dy, r in ((-60, 10, 50), (0, -10, 70), (70, 8, 52), (130, 18, 38), (-110, 22, 34)):
        c.drawCircle(x + dx * s, y + dy * s, r * s, fillp('#ffffff', a))


def tree_round(c, x, yb, h, col='#5f8a4a', seed=0, T=0.0):
    c.drawLine(x, yb, x, yb - h * 0.45, strokep('#6a4a32', h * 0.07))
    sway = math.sin(T * 0.9 + seed) * h * 0.01
    for k, (dx, dy, r) in enumerate(((0, -0.72, 0.3), (-0.2, -0.58, 0.22), (0.2, -0.58, 0.22), (0, -0.5, 0.24))):
        c.drawCircle(x + dx * h + sway, yb + dy * h, r * h, fillp(shade(col, -0.06 * k)))
    c.drawCircle(x - 0.08 * h + sway, yb - 0.8 * h, 0.12 * h, fillp(shade(col, 0.15), 0.6))


SHOP_Y = 1040   # shop facade base / kerb line in the lot


def shop_facade(c, T, door_x=160):
    """generic small shop front: brick, big windows, glass door, striped awning. No sign, no logo."""
    wall = '#c9a27e'
    c.drawRect(skia.Rect.MakeLTRB(-600, 360, 1700, SHOP_Y), fillp(wall))
    for r in range(18):
        yy = 370 + r * 38
        off = (r % 2) * 40
        c.drawLine(-600, yy, 1700, yy, strokep(shade(wall, -0.12), 2))
        for k in range(-8, 30):
            c.drawLine(-600 + off + k * 80, yy, -600 + off + k * 80, yy + 38, strokep(shade(wall, -0.1), 1.5))
    c.drawRect(skia.Rect.MakeLTRB(-600, 360, 1700, 420), fillp('#6a4e3e'))
    c.drawLine(-600, 420, 1700, 420, strokep(INK, 4))
    # awning
    aw = poly([(-600, 560), (1700, 560), (1700, 650), (-600, 650)])
    c.save()
    c.clipPath(aw)
    for k in range(-10, 40):
        c.drawRect(skia.Rect.MakeXYWH(-600 + k * 80, 560, 40, 90), fillp('#2f6f62'))
        c.drawRect(skia.Rect.MakeXYWH(-560 + k * 80, 560, 40, 90), fillp('#efe6d4'))
    c.restore()
    for k in range(-10, 40):
        c.drawArc(skia.Rect.MakeXYWH(-600 + k * 40, 630, 40, 40), 0, 180, False, fillp('#2f6f62' if k % 2 == 0 else '#efe6d4'))
    c.drawPath(aw, strokep(INK, 4))
    # windows (warm interior, reflections) and the door
    for wx in (-560, 360, 760, 1160):
        draw(c, rect(wx, 690, 340, 300), '#f1d9a4', INK, 6)
        glow(c, wx + 170, 840, 220, '#fff2cf', 0.35)
        c.drawPath(poly([(wx + 40, 990), (wx + 120, 690), (wx + 170, 690), (wx + 90, 990)]), fillp('#ffffff', 0.22))
        c.drawRect(skia.Rect.MakeXYWH(wx + 20, 900, 300, 12), fillp('#8a6a4a', 0.6))
        for k in range(4):
            draw(c, rrect(wx + 40 + k * 70, 860, 34, 40, 6), ['#e9e3d6', '#c9774a', '#e9e3d6', '#6f8aa0'][k], INK, 2.5)
    draw(c, rect(door_x, 670, 160, 370), '#5a4636', INK, 6)
    draw(c, rect(door_x + 20, 690, 120, 300), '#e8d6ac', INK, 4)
    glow(c, door_x + 80, 840, 140, '#fff2cf', 0.4)
    c.drawLine(door_x + 120, 820, door_x + 120, 880, strokep('#d9dde0', 6))
    # planters
    for px in (-30, 1000):
        draw(c, rect(px, SHOP_Y - 70, 90, 70), '#7a5a46', INK, 4)
        for k in range(5):
            c.drawCircle(px + 12 + k * 17, SHOP_Y - 78 - (k % 2) * 10, 18, fillp('#5f8a4a'))


SLOT_X = 430
BAY_HW = 290


def ghost_car(c, x, yb, s, a):
    """dashed white outline of the missing car (no text)"""
    c.save()
    c.translate(x, yb)
    c.scale(s, s)
    p = strokep('#ffffff', 5, a)
    p.setPathEffect(skia.DashPathEffect.Make([18, 14], 0))
    c.drawPath(poly([(-122, -126), (-98, -216), (98, -216), (122, -126)]), p)
    c.drawPath(rrect(-158, -136, 316, 104, 34), p)
    for sd in (-1, 1):
        c.drawPath(rrect(sd * 120 - 24, -46, 48, 46, 10), p)
    c.restore()


def lot(c, cam, T, slot=None, idle=0.0, ghost=0.0):
    """parking lot in front of a small shop. slot: draw fn for the middle space (None = empty space)."""
    sky_day(c)
    with vlayer(c, cam, 0.25):
        soft_cloud(c, 200, 180, 1.0, 0.8)
        soft_cloud(c, 820, 120, 0.8, 0.7)
        for k in range(7):
            tree_round(c, -200 + k * 260, 420, 300, '#6f9a58', k, T)
    with vlayer(c, cam, 0.7):
        shop_facade(c, T)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-800, SHOP_Y, 1900, 2600), fillp(None, 1, shader=lin(0, SHOP_Y, 0, 1920, ['#8a8a88', '#6e6e70'])))
        c.drawRect(skia.Rect.MakeLTRB(-800, SHOP_Y, 1900, SHOP_Y + 40), fillp('#b9b6ae'))
        c.drawLine(-800, SHOP_Y + 40, 1900, SHOP_Y + 40, strokep(INK, 3, 0.6))
        # bay lines (perspective)
        for k in range(-2, 4):
            lx = SLOT_X + (2 * k - 1) * BAY_HW
            c.drawPath(poly([(lx - 6, SHOP_Y + 50), (lx + 6, SHOP_Y + 50), (lx + 40 + (lx - 540) * 0.25, 1480),
                             (lx + 14 + (lx - 540) * 0.25, 1480)]), fillp('#f0eee6', 0.9))
        car_front(c, SLOT_X - 2 * BAY_HW, 1330, 1.15, T, '#b9b4a6')
        car_front(c, SLOT_X + 2 * BAY_HW, 1330, 1.15, T, '#8a3b3b')
        if slot:
            slot(c)
        else:
            # empty bay: oil stain + a faint dashed outline where the car was
            draw(c, oval(SLOT_X, 1290, 110, 22), '#555456', None, 0, fa=0.5)
            draw(c, oval(SLOT_X + 30, 1284, 46, 9), '#4a494b', None, 0, fa=0.5)
            if ghost > 0:
                ghost_car(c, SLOT_X, 1330, 1.25, ghost)
        for k in range(30):
            x = hash01(k, 3) * 1600 - 260
            y = 1450 + hash01(k, 4) * 500
            c.drawCircle(x, y, 2 + 2 * hash01(k, 5), fillp('#5a5a5c', 0.6))


def frank_occ_front(T, expr='far', look=0.0):
    def f(c):
        draw_person(c, FRANK, 40, 30, 150, dict(legs='none', shadow=False, facing=0.1, expr=expr, look=look,
                                                lhand=(-12, -30), rhand=(12, -30)), T)
    return f


def frank_occ_side(T, expr='far'):
    def f(c):
        draw_person(c, FRANK, 30, 10, 190, dict(legs='none', shadow=False, facing=0.75, expr=expr, lhand=(4, -40),
                                                rhand=(18, -40)), T)
        c.drawArc(skia.Rect.MakeXYWH(60, -90, 90, 90), 150, 120, False, strokep('#16171c', 10))   # steering wheel rim
    return f


def angelo_occ_side(T, expr='concerned', look=0.0):
    def f(c):
        draw_person(c, ANGELO, 30, 10, 190, dict(legs='none', shadow=False, facing=0.85, expr=expr, look=look,
                                                 lhand=(6, -40), rhand=(18, -40)), T)
        c.drawArc(skia.Rect.MakeXYWH(60, -90, 90, 90), 150, 120, False, strokep('#16171c', 10))
    return f


# rowhome street ----------------------------------------------------------
BRICKS = ['#a5533e', '#b8694c', '#8f4a3a', '#c27b5a', '#9c5b48', '#b05a44']
AWN = ['#2f6f62', '#7a3b3b', '#2f4a6a', '#6a5a2a', '#4a6a3a', '#5a3a5a']
HOUSE_W, HOUSE_H = 380, 760
STREET_BASE = 1180          # facade base
LAWN_D = 120                # lawn depth below the facade
WALK_Y = STREET_BASE + LAWN_D


def rowhome(c, x, i, T, lit=0.0):
    """one brick rowhome, facade centred on x, base at STREET_BASE. Doors/windows plain, no numbers."""
    w, h, yb = HOUSE_W, HOUSE_H, STREET_BASE
    col = BRICKS[i % len(BRICKS)]
    x0 = x - w / 2
    draw(c, rect(x0, yb - h, w, h), col, INK, 4)
    for r in range(int(h / 34)):
        yy = yb - h + 20 + r * 34
        c.drawLine(x0, yy, x0 + w, yy, strokep(shade(col, -0.14), 1.6))
    # cornice
    draw(c, rect(x0 - 8, yb - h - 10, w + 16, 40), '#3a3836', INK, 4)
    for k in range(9):
        c.drawRect(skia.Rect.MakeXYWH(x0 + 10 + k * 42, yb - h + 30, 14, 12), fillp('#3a3836'))
    # upper windows
    for k in range(2):
        wx = x0 + 50 + k * 170
        draw(c, rect(wx, yb - h + 110, 110, 160), '#cfe0ea' if not lit else '#ffe2a0', INK, 4)
        c.drawLine(wx, yb - h + 190, wx + 110, yb - h + 190, strokep('#f4efe6', 6))
        c.drawLine(wx, yb - h + 190, wx + 110, yb - h + 190, strokep(INK, 1.5))
        c.drawRect(skia.Rect.MakeXYWH(wx - 6, yb - h + 270, 122, 12), fillp('#e8e2d4'))
    # porch with awning
    draw(c, rect(x0 + 6, yb - 360, w - 12, 34), AWN[i % len(AWN)], INK, 4)
    for k in range(int((w - 12) / 30)):
        c.drawArc(skia.Rect.MakeXYWH(x0 + 6 + k * 30, yb - 342, 30, 24), 0, 180, False, fillp(AWN[i % len(AWN)]))
    for px in (x0 + 16, x0 + w - 16):
        c.drawLine(px, yb - 326, px, yb - 40, strokep('#efeae0', 8))
        c.drawLine(px, yb - 326, px, yb - 40, strokep(INK, 1.5))
    draw(c, rect(x0 + 40, yb - 290, 120, 250), '#4a3a30' if i % 2 else '#2f3e3a', INK, 4)
    c.drawCircle(x0 + 140, yb - 160, 6, fillp('#d9c27a'))
    draw(c, rect(x0 + 200, yb - 260, 140, 130), '#cfe0ea' if not lit else '#ffe2a0', INK, 4)
    c.drawLine(x0 + 270, yb - 260, x0 + 270, yb - 130, strokep('#f4efe6', 6))
    # stoop
    draw(c, rect(x0 + 20, yb - 40, w - 40, 40), '#cfc7b8', INK, 3)
    c.drawLine(x0 + 20, yb - 20, x0 + w - 20, yb - 20, strokep(shade('#cfc7b8', -0.2), 2))


def street_scene(c, cam, T, n0=-2, n1=5, piano_x=None, piano_s=1.0, far=True, lit=0.0, bare=True):
    """Northeast Philly rowhome block: houses, small front lawns, sidewalk, street (from y WALK_Y + 80)."""
    sky_day(c, '#9cc0dc', '#eef0ea')
    if far:
        with vlayer(c, cam, 0.3):
            soft_cloud(c, 260, 220, 1.0, 0.75)
            soft_cloud(c, 900, 300, 0.7, 0.6)
    with vlayer(c, cam, 1.0):
        for i in range(n0, n1):
            rowhome(c, 540 + (i - 1) * HOUSE_W, i + 2, T, lit)
        # lawns + low hedges/railings
        c.drawRect(skia.Rect.MakeLTRB(-1400, STREET_BASE, 2600, WALK_Y), fillp('#7aa25a'))
        for k in range(160):
            gx = -1400 + k * 25
            c.drawLine(gx, WALK_Y - 6 - (k % 3) * 20, gx + 5, WALK_Y - 18 - (k % 3) * 20, strokep('#5f8a44', 3))
        for i in range(n0, n1 + 1):
            px = 540 + (i - 1) * HOUSE_W - HOUSE_W / 2
            c.drawLine(px, STREET_BASE, px, WALK_Y, strokep('#5a7a44', 6))
        # bare-ish autumn street trees
        for k, tx in enumerate((-480, 160, 1000, 1640)):
            c.drawLine(tx, WALK_Y + 40, tx, WALK_Y - 520, strokep('#5a4434', 22))
            for j in range(5):
                a = -math.pi / 2 + (j - 2) * 0.45
                c.drawLine(tx, WALK_Y - 300 - j * 30, tx + math.cos(a) * 200, WALK_Y - 300 - j * 30 + math.sin(a) * 200,
                           strokep('#5a4434', 9))
            for j in range(14):
                lx = tx + (hash01(j, k) - 0.5) * 380
                ly = WALK_Y - 480 + hash01(j, k + 9) * 260
                c.drawCircle(lx, ly, 26 + 16 * hash01(j, k + 3), fillp(['#d9a03a', '#c9773a', '#b8933a'][j % 3], 0.85))
        # sidewalk + kerb + street
        c.drawRect(skia.Rect.MakeLTRB(-1400, WALK_Y, 2600, WALK_Y + 80), fillp('#cdc8bc'))
        for k in range(60):
            c.drawLine(-1400 + k * 90, WALK_Y, -1400 + k * 90 - 20, WALK_Y + 80, strokep('#b3ad9f', 2))
        c.drawRect(skia.Rect.MakeLTRB(-1400, WALK_Y + 80, 2600, WALK_Y + 96), fillp('#a8a397'))
        c.drawRect(skia.Rect.MakeLTRB(-1400, WALK_Y + 96, 2600, 3000), fillp(None, 1, shader=lin(0, WALK_Y + 96, 0, 2100,
                                                                                           ['#6c6c70', '#58585c'])))
        for k in range(30):
            c.drawRect(skia.Rect.MakeXYWH(-1400 + k * 200, 1820, 110, 12), fillp('#e8d6a0', 0.7))
        # fallen leaves
        for k in range(40):
            lx = -600 + hash01(k, 61) * 2300
            ly = WALK_Y + hash01(k, 62) * 70
            draw(c, oval(lx, ly, 8, 4), ['#d9a03a', '#c9773a'][k % 2], None, 0, fa=0.9)
        if piano_x is not None:
            piano_front(c, piano_x, WALK_Y - 34, piano_s)


def piano_front(c, x, yb, s=1.0, glow_a=0.0):
    """plain upright piano facing camera, ground at yb. No brand. Local width 260, height 230."""
    c.save()
    c.translate(x, yb)
    c.scale(s, s)
    if glow_a:
        glow(c, 0, -120, 260, '#ffe0a0', 0.4 * glow_a)
    c.drawOval(skia.Rect.MakeLTRB(-150, -10, 150, 10), fillp('#000000', 0.25))
    wood, dk, lt_ = '#8a5a3a', '#6a4028', '#a87452'
    for sd in (-1, 1):
        draw(c, rect(sd * 118 - 9, -40, 18, 40), dk, INK, 3)
    draw(c, rect(-130, -230, 260, 130), wood, INK, 4)
    draw(c, rect(-138, -238, 276, 16), lt_, INK, 4)
    draw(c, rect(-104, -210, 208, 70), shade(wood, 0.08), INK, 3)
    c.drawLine(-60, -150, 60, -150, strokep(dk, 3))
    # keyboard
    draw(c, rect(-136, -104, 272, 18), dk, INK, 3)
    draw(c, rect(-128, -96, 256, 22), '#f6f2e6', INK, 3)
    for k in range(25):
        c.drawLine(-128 + k * 10.66, -96, -128 + k * 10.66, -74, strokep('#9a968c', 1))
    for k in range(25):
        if k % 7 in (0, 1, 3, 4, 5):
            c.drawRect(skia.Rect.MakeXYWH(-128 + k * 10.66 + 7, -96, 6, 13), fillp('#1a1612'))
    draw(c, rect(-130, -74, 260, 40), wood, INK, 4)
    c.drawLine(-110, -54, 110, -54, strokep(lt_, 2.5, 0.6))
    c.restore()


def piano_34(c, px, yb, D=220, H=440, W=150, rise=34, keys_lit=0.0):
    """upright piano in 3/4: side panel toward camera (px..px+D), front face receding to the right, keyboard ledge
    sticking out to the right of the front face. Returns (key_x0, key_x1, key_y) in world coords."""
    wood, dk, lt_ = '#8a5a3a', '#6a4028', '#a87452'
    c.drawOval(skia.Rect.MakeLTRB(px - 20, yb - 14, px + D + W + 30, yb + 14), fillp('#000000', 0.25))
    # front face (receding)
    fx0 = px + D
    face = poly([(fx0, yb - H), (fx0 + W, yb - H - rise), (fx0 + W, yb - rise * 0.6), (fx0, yb)])
    draw(c, face, shade(wood, -0.12), INK, 4)
    # side panel
    draw(c, rect(px, yb - H, D, H), wood, INK, 4)
    c.drawRect(skia.Rect.MakeXYWH(px + 20, yb - H + 30, D - 40, H - 140), strokep(dk, 3))
    draw(c, poly([(px - 6, yb - H - 14), (fx0 + 6, yb - H - 14), (fx0 + W + 8, yb - H - rise - 14), (px + W, yb - H - rise - 14)]),
         lt_, INK, 4)
    draw(c, rect(px - 6, yb - H - 14, D + 12, 16), lt_, INK, 4)
    # keyboard ledge (out of the front face toward +x)
    ky = yb - H * 0.47
    L = 70
    ledge = poly([(fx0, ky), (fx0 + L, ky + 6), (fx0 + L + W * 0.95, ky - rise * 0.8 + 6), (fx0 + W * 0.95, ky - rise * 0.8)])
    draw(c, ledge, '#f6f2e6', INK, 3)
    for k in range(14):
        q = k / 14
        a0 = (lerp(fx0, fx0 + W * 0.95, q), lerp(ky, ky - rise * 0.8, q))
        c.drawLine(a0[0], a0[1], a0[0] + L, a0[1] + 6, strokep('#9a968c', 1.2))
        if k % 7 in (0, 1, 3, 4, 5):
            c.drawLine(a0[0] + 4, a0[1] - 1, a0[0] + L * 0.55, a0[1] + 3, strokep('#1a1612', 4))
    if keys_lit:
        c.drawPath(ledge, fillp('#ffe6a8', 0.3 * keys_lit))
    draw(c, poly([(fx0, ky + 4), (fx0 + L, ky + 10), (fx0 + L, ky + 40), (fx0, ky + 34)]), dk, INK, 3)
    # legs under the keyboard
    c.drawLine(fx0 + L - 8, ky + 40, fx0 + L - 8, yb - 4, strokep(dk, 14))
    c.drawLine(fx0 + L - 8, ky + 40, fx0 + L - 8, yb - 4, strokep(INK, 2))
    return fx0 + 10, fx0 + L, ky


def bench(c, x, seat_y, yb, w=150):
    draw(c, rect(x - w / 2, seat_y, w, 22), '#6a4028', INK, 4)
    for sd in (-1, 1):
        c.drawLine(x + sd * (w / 2 - 14), seat_y + 22, x + sd * (w / 2 - 14), yb, strokep('#6a4028', 12))
        c.drawLine(x + sd * (w / 2 - 14), seat_y + 22, x + sd * (w / 2 - 14), yb, strokep(INK, 2))


def note_shape(c, x, y, s, a, col='#fff2c8', dbl=False):
    """abstract floating note shape (no staff, no readable notation)"""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in range(2 if dbl else 1):
        ox = k * 26
        c.save()
        c.translate(ox, 0)
        c.rotate(-20)
        draw(c, oval(0, 0, 11, 8), col, INK, 2.5, fa=a, sa=a)
        c.restore()
        c.drawLine(ox + 9, -3, ox + 9, -44, strokep(INK, 3, a))
    if dbl:
        c.drawLine(9, -44, 35, -50, strokep(INK, 6, a))
    else:
        c.drawPath(smooth_path([(9, -44), (22, -34), (20, -22)], False), strokep(INK, 3, a))
    c.restore()


def notes(c, x, y, T, t0, n=7, spread=200, a=1.0, seed=0, s=1.0):
    for k in range(n):
        ph = ((T - t0) * 0.32 + k / n + hash01(k, seed) * 0.3) % 1.0
        if T - t0 < k * 0.25:
            continue
        px = x + math.sin(ph * 5 + k * 1.7) * spread * 0.25 + (hash01(k, seed + 1) - 0.5) * spread
        py = y - ph * 520 * s
        aa = a * math.sin(ph * math.pi) ** 0.8
        note_shape(c, px, py, (0.8 + 0.5 * hash01(k, seed + 2)) * s, aa, ['#fff2c8', '#ffe0a8', '#f6f0ff'][k % 3], k % 3 == 1)


def kitchen(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e9dcc4'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, 0, 1500, 2400), fillp('#eadfc8'))
        for k in range(30):
            c.drawLine(-400 + k * 70, 0, -400 + k * 70, 2400, strokep('#e2d4ba', 3))
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(660, 930, 380, 330))
        c.drawRect(skia.Rect.MakeXYWH(660, 930, 380, 330), fillp('#bfe0f0'))
        tree_round(c, 820, 1330, 380, '#7aa25a', 2, T)
        c.restore()
        draw(c, rect(660, 930, 380, 330), None, '#ffffff', 16)
        c.drawLine(850, 930, 850, 1260, strokep('#ffffff', 10))
        draw(c, rect(660, 930, 380, 330), None, INK, 4)
        for k in range(2):
            draw(c, rect(-60 + k * 230, 760, 210, 300), '#c9a87a', INK, 4)
            c.drawCircle(-60 + k * 230 + 180, 920, 8, fillp('#6a4a32'))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1660, 1500, 2400), fillp('#b98a5a'))


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """output 0..2.3 s: bold two-line hook, left of centre (clear of the top-right UI)"""
    if T >= 2.3:
        return
    a = 1 - ramp(T, 2.0, 2.3)
    l1, l2a, l2b = 'HER DAD VANISHED', 'WITH THE ', 'CAR…'
    sz = 92
    f = font(FONT_SUB, sz)
    w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    while max(w1, w2) > 700 and sz > 50:
        sz -= 2
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    cx, cy = 480, 290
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
        x, y = 480, 462
        draw(c, rrect(x - w / 2 - 20, y - 26, w + 40, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'center', a=0.95 * a)


# ------------------------------------------------------------------ shots  fn(c, lt, dur, T)   (T = story time)
CAM0_A = (560, 1100, 1.0)
CAM0_B = (600, 1080, 1.1)
S1_DUR = 2.85
MAG_HOOK = (850, 1790, 720)


def maggie_bag(c, x, y, h, side=1):
    u = h / 90.0
    c.drawLine(x + side * 9 * u, y - 55 * u, x - side * 9 * u, y - 30 * u, strokep(INK, 2.6 * u))
    c.drawLine(x + side * 9 * u, y - 55 * u, x - side * 9 * u, y - 30 * u, strokep('#5a3a2a', 1.6 * u))
    draw(c, rrect(x - side * 9 * u - 7 * u, y - 31 * u, 14 * u, 10 * u, 2.5 * u), '#7a4a32', INK, max(2, u * 0.9))


def coffee_cup(c, x, y, u, ang=0.0, lid=True):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    draw(c, poly([(-4 * u, -6 * u), (4 * u, -6 * u), (3.2 * u, 6 * u), (-3.2 * u, 6 * u)]), '#f2ece0', INK, max(2, u * 0.8))
    c.drawRect(skia.Rect.MakeLTRB(-3.8 * u, -2 * u, 3.8 * u, 2 * u), fillp('#a8784a'))
    if lid:
        draw(c, rrect(-4.8 * u, -8 * u, 9.6 * u, 2.6 * u, 1 * u), '#3a3836', INK, max(1.5, u * 0.6))
    c.restore()


def hook_scene(c, cam, T, lt, expr='frozen', tip=None, ghost=None):
    ghost = 0.55 + 0.25 * math.sin(T * 5) if ghost is None else ghost
    lot(c, cam, T, ghost=ghost)
    with vlayer(c, cam, 1.0):
        x, y, h = MAG_HOOK
        u = h / 90.0
        person(c, 'maggie', x, y, h, T, gest=None, facing=-0.45, expr=expr, lhand=None, rhand=None, noblink=lt < 1.0)
        maggie_bag(c, x, y, h, 1)
        # coffee hand (screen right) – cup tipping, coffee splashing out
        tip = clamp(0.25 + lt / 0.9) if tip is None else tip
        hx, hy = arm(c, x, y, h, MAGGIE, 1, (19, -38), (21, -27))
        ang = lerp(10, 58, ease_out(tip))
        coffee_cup(c, hx + 1 * u, hy - 3 * u, u, ang)
        for k in range(7):
            ph = (lt * 1.6 + k / 7) % 1.0
            if tip < 0.3:
                break
            dx = hx + 5 * u + ph * 12 * u + k * 1.2 * u
            dy = hy - 7 * u + ph * ph * 40 * u
            if dy < y:
                draw(c, oval(dx, dy, 1.4 * u, 1.9 * u), '#8a5a32', None, 0, fa=0.9 * (1 - ph * 0.4))
        draw(c, oval(hx + 16 * u, y - 0.5 * u, 9 * u * min(1, tip + 0.2), 1.8 * u), '#8a5a32', None, 0, fa=0.7)
        # other hand up at her cheek (mouth stays visible)
        arm(c, x, y, h, MAGGIE, -1, (-21, -44), (-14.5, -63))
    K.vvignette(c, 0.38)


def sh_hook(c, lt, dur, T):
    cam = vcam(lt, dur, CAM0_A, CAM0_B, 'out', 0.5, 1)
    hook_scene(c, cam, T, lt)


def sh_driveoff(c, lt, dur, T):
    """line 2a: Frank behind the wheel of the running car, calm and far away, pulling out of the lot"""
    cam = vcam(lt, dur, (530, 1215, 1.75), (620, 1170, 1.1), 'io', 0.5, 2)
    sky_day(c)
    with vlayer(c, cam, 0.25):
        for k in range(7):
            tree_round(c, -200 + k * 260, 420, 300, '#6f9a58', k, T)
    with vlayer(c, cam, 0.7):
        shop_facade(c, T)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-800, SHOP_Y, 1900, 2600), fillp(None, 1, shader=lin(0, SHOP_Y, 0, 1920, ['#8a8a88', '#6e6e70'])))
        c.drawRect(skia.Rect.MakeLTRB(-800, SHOP_Y, 1900, SHOP_Y + 40), fillp('#b9b6ae'))
        u = ease_in(ramp(lt, 0.7, dur))
        x = lerp(480, 980, u)
        sedan_side(c, x, 1420, 1.55, T, CAR_BLUE, 1, occ=frank_occ_side(T), wheel=x / 60, puff=1.0, idle=1 - u)
    K.vvignette(c, 0.4)


def sh_search(c, lt, dur, T):
    """line 2b: Maggie pacing on the phone; an unlettered police car rolls past, lights on (the search)"""
    cam = vcam(lt, dur, (540, 1100, 1.06), (520, 1060, 1.0), 'lin', 0.5, 3)

    def police(cc):
        u = ease_io(ramp(lt, 0.0, dur))
        sedan_side(cc, lerp(-300, 1300, u), 1500, 1.25, T, '#f2f2f0', 1, wheel=lt * 9, police=1.0, lights=1.0)
    lot(c, cam, T, slot=police)
    with vlayer(c, cam, 1.0):
        x = 690 + math.sin(lt * 1.8) * 60
        y, h = 1770, 740
        d = math.cos(lt * 1.8)
        person(c, 'maggie', x, y, h, T, gest=None, facing=-0.5 if d > 0 else 0.4, expr='dread', legs='walk', phase=lt * 6,
               lhand=(-15, -31), rhand=None)
        maggie_bag(c, x, y, h, 1)
        u = h / 90.0
        hx, hy = arm(c, x, y, h, MAGGIE, 1, (20, -50), (14, -66))
        phone_slab(c, hx + 1 * u, hy - 2 * u, 5 * u, 10 * u, 12)
    # red/blue wash
    on = math.sin(T * 13) > 0
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#ff3030' if on else '#3060ff', 0.05))
    K.vvignette(c, 0.4)


def sh_route(c, lt, dur, T):
    """line 3a: 'over a hundred miles away' – a dotted route grows up a wordless landscape, a little car on it"""
    u = ease_io(clamp(lt / dur))
    cam = VCam(540, lerp(1500, 520, u), lerp(1.12, 1.0, u))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#9cc27a'))
    with vlayer(c, cam, 1.0):
        for k in range(26):
            fx = hash01(k, 71) * 1400 - 160
            fy = hash01(k, 72) * 2600 - 400
            draw(c, rrect(fx, fy, 180 + 160 * hash01(k, 73), 120 + 120 * hash01(k, 74), 30),
                 ['#a9cc86', '#8fb86c', '#b8d494', '#c9c27a'][k % 4], None, 0)
        # river
        c.drawPath(smooth_path([(-200, 300), (300, 520), (600, 420), (1300, 700)], False), strokep('#7fb6d8', 46))
        for k in range(50):
            tx = hash01(k, 81) * 1400 - 160
            ty = hash01(k, 82) * 2600 - 400
            c.drawCircle(tx, ty, 18, fillp('#5f8a4a'))
        pts = [(540, 2200), (420, 1900), (640, 1600), (460, 1300), (620, 1000), (500, 720), (560, 420), (540, 260)]
        road = smooth_path(pts, False)
        c.drawPath(road, strokep('#e8e2d0', 54))
        c.drawPath(road, strokep('#7a7a7c', 40))
        # dotted route grows
        meas = skia.PathMeasure(road, False)
        L = meas.getLength()
        prog = clamp(0.25 + 0.75 * u)
        k = 0
        while k * 34 < L * prog:
            pos, _ = meas.getPosTan(L - k * 34)
            c.drawCircle(pos.x(), pos.y(), 8, fillp('#ffffff'))
            c.drawCircle(pos.x(), pos.y(), 8, strokep(INK, 2.5))
            k += 1
        pos, tan = meas.getPosTan(max(0, L - L * prog))
        # little car marker (top-down)
        c.save()
        c.translate(pos.x(), pos.y())
        c.rotate(math.degrees(math.atan2(-tan.y(), -tan.x())) + 90)
        draw(c, rrect(-22, -38, 44, 76, 14), CAR_BLUE, INK, 4)
        draw(c, rrect(-16, -22, 32, 18, 6), '#cfe2ee', INK, 2.5)
        c.restore()
        # start + end pins (plain)
        for (px, py, col) in ((540, 2150, '#ffffff'), (540, 280, '#ffd23a')):
            draw(c, oval(px, py, 26, 26), col, INK, 4)
            c.drawCircle(px, py, 9, fillp(INK))
        # rowhome block at the top end (roofs)
        for r in range(3):
            for k2 in range(8):
                draw(c, rect(300 + k2 * 60, 80 + r * 70 - (k2 % 2) * 4, 56, 50), BRICKS[(k2 + r) % 6], INK, 3)
    K.vvignette(c, 0.35)


def frank_standing(c, x, y, h, T, expr='lost', facing=-0.3, nod=0.35, look=-0.5, tilt=0.0, gest=None, **kw):
    st = dict(gest=gest, facing=facing, expr=expr, nod=nod, look=look, tilt=tilt, lhand=(-14, -31), rhand=(14, -31))
    st.update(kw)
    person(c, 'frank', x, y, h, T, **st)
    if not st.get('no_lines'):
        age_lines(c, x, y, h, facing, nod, 0)


def sh_street(c, lt, dur, T):
    """line 3b: Philadelphia rowhome street; Angelo drives slowly, spots Frank alone at the corner by the lawn piano"""
    cam = vcam(lt, dur, (540, 1220, 0.92), (640, 1250, 1.05), 'io', 0.5, 4)
    street_scene(c, cam, T, piano_x=520, piano_s=1.05)
    with vlayer(c, cam, 1.0):
        frank_standing(c, 840, WALK_Y + 40, 330, T, facing=-0.2, no_lines=True)
        u = ease_out(ramp(lt, 0.0, dur - 0.4))
        x = lerp(-500, 330, u)
        look = ramp(lt, 1.2, 1.6)
        sedan_side(c, x, 1760, 1.6, T, CAR_RED, 1, occ=angelo_occ_side(T, 'concerned' if look > 0.5 else 'neutral'),
                   wheel=x / 60)
    K.vvignette(c, 0.38)


ANG_ASK = (330, 1760, 720)
FRANK_ASK = (790, 1745, 690)


def ask_scene(c, cam, T, lt, ang_expr='concerned', frank_expr='lost', lean=1.0, frank_shake=0.0):
    street_scene(c, cam, T, n0=0, n1=3, piano_x=1060, piano_s=1.25, far=False)
    with vlayer(c, cam, 1.0):
        x, y, h = ANG_ASK
        person(c, 'angelo', x, y, h, T, gest=None, facing=0.55, expr=ang_expr, rot=4 * lean, lhand=(-14, -31), rhand=None)
        g = gesture(T, ANGELO['seed']) if V.speaking('ANGELO', T) else (0, 0)
        arm(c, x, y, h, ANGELO, 1, (22, -44), (27 + g[0] * 0.4, -46 + g[1] * 0.4))
        fx, fy, fh = FRANK_ASK
        fac = -0.35 + 0.18 * math.sin(T * 6) * frank_shake
        frank_standing(c, fx, fy, fh, T, expr=frank_expr, facing=fac, nod=0.45, look=-0.6)
    K.vvignette(c, 0.38)


def sh_ask(c, lt, dur, T):
    cam = vcam(lt, dur, (560, 1180, 1.0), (580, 1160, 1.08), 'lin', 0.5, 5)
    ask_scene(c, cam, T, lt)


def sh_frank(c, lt, dur, T):
    """line 5: close on Frank, eyes down, a small shake of the head. Dignity, no gags."""
    cam = vcam(lt, dur, (540, 1000, 1.0), (540, 980, 1.08), 'lin', 0.4, 6)
    street_scene(c, cam, T, n0=-1, n1=4, piano_x=1080, piano_s=2.0, far=False)
    with vlayer(c, cam, 1.0):
        x, y, h = 520, 2120, 1380
        shake = 0.2 * math.sin(T * 5.2) * ramp(lt, 0.4, 0.7) * (1 - ramp(lt, 1.4, 1.7))
        frank_standing(c, x, y, h, T, expr='lost', facing=-0.15 + shake, nod=0.5, look=-0.8, no_lines=False)
    K.vvignette(c, 0.45)


def sh_memory(c, lt, dur, T):
    """line 6a: searching for his childhood home – a soft memory bubble of a little boy outside a modest house"""
    cam = vcam(lt, dur, (560, 1060, 1.05), (520, 1020, 1.0), 'lin', 0.4, 7)
    street_scene(c, cam, T, n0=-1, n1=4, piano_x=1000, piano_s=1.7, far=False)
    with vlayer(c, cam, 1.0):
        x, y, h = 700, 1980, 1150
        frank_standing(c, x, y, h, T, expr='far', facing=-0.4, nod=0.0, look=1.2, no_lines=False)
    # memory bubble (screen space, upper left)
    a = ease_out(ramp(lt, 0.15, 0.6))
    bx, by, r = 350, 500, 290 * (0.85 + 0.15 * a)
    for k, (tx, ty, tr) in enumerate(((566, 770, 12), (510, 742, 20))):
        c.drawCircle(tx, ty, tr * a, fillp('#fff6e6', 0.95 * a))
        c.drawCircle(tx, ty, tr * a, strokep(INK, 4, a))
    if a > 0.02:
        bub = oval(bx, by, r, r * 0.86)
        c.save()
        c.clipPath(bub, doAntiAlias=True)
        alpha_layer(c, a)
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, by - r, 0, by + r, ['#f6e2bc', '#e8cf9f'])))
        c.drawRect(skia.Rect.MakeLTRB(0, by + 120, VW, VH), fillp('#c9b47a'))
        # modest house (generic, no number)
        hx, hy = bx + 40 + math.sin(T * 0.4) * 8, by + 120
        draw(c, rect(hx - 130, hy - 190, 260, 190), '#efe2c8', INK, 4)
        draw(c, poly([(hx - 160, hy - 190), (hx, hy - 300), (hx + 160, hy - 190)]), '#a8644a', INK, 4)
        draw(c, rect(hx - 30, hy - 110, 60, 110), '#8a5a3a', INK, 3)
        for wx in (hx - 105, hx + 55):
            draw(c, rect(wx, hy - 160, 50, 50), '#f6e6b0', INK, 3)
        draw_person(c, BOY, bx - 170, by + 170, 200, dict(facing=0.3, expr='smile', lhand=(-14, -31), rhand=(16, -40)), T)
        c.restore()
        c.restore()
        c.drawPath(bub, strokep(INK, 5, a))
        c.drawPath(bub, strokep('#fff6e6', 2, a))
    warm_grade(c, '#ffd090', 0.15)
    K.vvignette(c, 0.4)


def sh_trunk(c, lt, dur, T):
    """line 6b: Angelo checks the car: leans into the open trunk, comes up with a blank slip of paper"""
    cam = vcam(lt, dur, (480, 1440, 1.1), (450, 1400, 1.18), 'io', 0.5, 8)
    street_scene(c, cam, T, n0=-1, n1=4, far=False)
    with vlayer(c, cam, 1.0):
        cx, cs = 850, 1.8
        sedan_side(c, cx, 1780, cs, T, CAR_BLUE, 1, trunk=1.0)
        x, y, h = 250, 1770, 700
        u = h / 90.0
        lift = ease_io(ramp(lt, 0.55, 1.05))
        rot = lerp(18, 3, lift)
        c.drawOval(skia.Rect.MakeLTRB(x - 15 * u, y - 3.2 * u, x + 25 * u, y + 3.2 * u), fillp('#000000', 0.25))
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        person(c, 'angelo', 0, 0, h, T, gest=None, facing=0.6, expr='concerned' if lift < 0.6 else 'surprised',
               lhand=(-14, -31), rhand=None, shadow=False)
        hand = (lerp(24, 19, lift), lerp(-30, -62, lift))
        hx, hy = arm(c, 0, 0, h, ANGELO, 1, (lerp(22, 23, lift), lerp(-40, -50, lift)), hand)
        if lift > 0.15:
            c.save()
            c.translate(hx + 3 * u, hy - 5 * u)
            c.rotate(-rot - 6 + 4 * math.sin(T * 3))
            draw(c, rect(-6 * u, -4.2 * u, 12 * u, 8.4 * u), '#fbf8f0', INK, 3)
            c.restore()
            if lift > 0.9:
                glow(c, hx + 3 * u, hy - 5 * u, 80, '#ffffff', 0.55 * (1 - ramp(lt, 1.1, 1.7)))
        c.restore()
    K.vvignette(c, 0.4)


SPLIT_Y = 960


def angelo_call(c, cam, T, lt):
    """top panel: Angelo on the phone in the street, Frank behind him, rubbing the back of his neck"""
    street_scene(c, cam, T, n0=-1, n1=4, piano_x=880, piano_s=1.3, far=False)
    with vlayer(c, cam, 1.0):
        fx, fy, fh = 800, 1560, 520
        fu = fh / 90
        spk = V.speaking('FRANK', T)
        person(c, 'frank', fx, fy, fh, T, gest=None, facing=-0.3, expr='rueful', nod=0.15, lhand=(-14, -31), rhand=None)
        age_lines(c, fx, fy, fh, -0.3, 0.15)
        rub = math.sin(T * 7) * 1.5 if spk else 0
        arm(c, fx, fy, fh, FRANK, 1, (22, -50), (14.5, -63 + rub))
        x, y, h = 360, 1800, 820
        u = h / 90
        person(c, 'angelo', x, y, h, T, gest=None, facing=0.35, expr='concerned' if lt < 1.2 else 'kind', lhand=(-14, -31), rhand=None)
        hx, hy = arm(c, x, y, h, ANGELO, 1, (21, -50), (14.5, -67))
        phone_slab(c, hx + 1 * u, hy - 2 * u, 5 * u, 10 * u, 14)


def maggie_kitchen(c, cam, T, lt, relief=0.0):
    kitchen(c, cam, T)
    with vlayer(c, cam, 1.0):
        x, y, h = 430, 1760, 760
        u = h / 90
        person(c, 'maggie', x, y, h, T, gest=None, facing=0.2, expr='relief' if relief > 0.5 else 'dread',
               lhand=None, rhand=None)
        hx, hy = arm(c, x, y, h, MAGGIE, 1, (21, -50), (14.5, -67))
        phone_slab(c, hx + 1 * u, hy - 2 * u, 5 * u, 10 * u, 14)
        # other hand: at her side -> on her chest
        e = ease_io(relief)
        arm(c, x, y, h, MAGGIE, -1, (lerp(-19, -17, e), lerp(-38, -42, e)), (lerp(-17, -4, e), lerp(-30, -48, e)))
        draw(c, rect(-400, 1580, 1900, 40), '#d8c8a8', INK, 4)
        c.drawRect(skia.Rect.MakeLTRB(-400, 1620, 1500, 2400), fillp('#b98a5a'))
        c.drawLine(-400, 1620, 1500, 1620, strokep(INK, 4))
        draw(c, rrect(760, 1490, 80, 92, 12), '#f2ead8', INK, 4)     # mug
        c.drawArc(skia.Rect.MakeXYWH(822, 1508, 40, 44), -80, 160, False, strokep(INK, 8))


def sh_split(c, lt, dur, T):
    """line 6c + 7: split screen. Top: Angelo dials, Frank behind him. Bottom: Maggie answers in her kitchen;
    on Frank's words her eyes close in relief, hand to her chest."""
    open_ = ease_io(ramp(lt, 0.0, 0.45))
    yb = lerp(VH, SPLIT_Y, open_)
    camT = vcam(lt, dur, (560, 1260, 1.0), (580, 1240, 1.06), 'lin', 0.5, 9)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, yb))
    c.translate(0, -520 * open_)
    angelo_call(c, camT, T, lt)
    c.restore()
    if yb < VH:
        camB = vcam(lt, dur, (540, 1300, 1.0), (520, 1280, 1.07), 'lin', 0.4, 10)
        relief = ease_io(ramp(T, 23.45, 24.2))
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, yb, VW, VH))
        c.translate(0, yb - 560)
        maggie_kitchen(c, camB, T, lt, relief)
        c.restore()
        c.drawRect(skia.Rect.MakeLTRB(0, yb - 7, VW, yb + 7), fillp('#fff6e6'))
        c.drawLine(0, yb - 7, VW, yb - 7, strokep(INK, 3))
        c.drawLine(0, yb + 7, VW, yb + 7, strokep(INK, 3))
    K.vvignette(c, 0.3)


PIANO_X = 540


def sh_lawn_piano(c, lt, dur, T):
    """line 8a: wide on that street: the piano out on a front lawn; Frank walks over, rests a hand on it. Crane up."""
    cam = vcam(lt, dur, (560, 1380, 1.25), (540, 1120, 0.95), 'io', 0.4, 11)
    street_scene(c, cam, T, piano_x=PIANO_X, piano_s=1.1, lit=0.0)
    with vlayer(c, cam, 1.0):
        u = ease_io(ramp(lt, 0.2, 2.6))
        fx = lerp(900, 740, u)
        frank_standing(c, fx, WALK_Y + 20, 320, T, expr='far' if u < 1 else 'kind', facing=-0.6, nod=0.0, look=0.0,
                       legs='walk' if 0 < u < 1 else 'stand', phase=T * 7, no_lines=True,
                       lhand=(-24, -38) if u >= 1 else (-14, -31))
        person(c, 'angelo', 160, WALK_Y + 60, 340, T, gest=None, facing=0.5, expr='kind', lhand=(-14, -31), rhand=(14, -31))
    warm_grade(c, '#ffc080', 0.2 * ease_io(ramp(lt, 1.0, dur)))
    K.vvignette(c, 0.35)


PL_YB = 1520           # floor line in the playing shot
FR_PLAY = (740, 560)   # Frank's x, h


def play_scene(c, cam, T, lt, play=1.0, seated=1.0, notes_t0=None, angelo=True, glow_a=1.0, warm=1.0):
    street_scene(c, cam, T, n0=-1, n1=4, far=False)
    with vlayer(c, cam, 1.0):
        # pull the lawn down to the floor line so the piano stands on grass
        c.drawRect(skia.Rect.MakeLTRB(-1400, WALK_Y, 2600, PL_YB + 60), fillp('#7aa25a'))
        for k in range(120):
            gx = -1400 + k * 34
            c.drawLine(gx, PL_YB + 40 - (k % 4) * 40, gx + 5, PL_YB + 28 - (k % 4) * 40, strokep('#5f8a44', 3))
        c.drawRect(skia.Rect.MakeLTRB(-1400, PL_YB + 60, 2600, PL_YB + 140), fillp('#cdc8bc'))
        c.drawLine(-1400, PL_YB + 60, 2600, PL_YB + 60, strokep(INK, 2, 0.4))
        if glow_a:
            glow(c, 600, 1150, 520, '#ffd890', 0.35 * glow_a * play)
        kx0, kx1, ky = piano_34(c, 150, PL_YB, keys_lit=play)
        x, h = FR_PLAY
        u = h / 90
        if angelo:
            person(c, 'angelo', 950, PL_YB - 60, 400, T, gest=None, facing=-0.6, expr='welling' if play > 0.5 else 'kind',
                   lhand=(-14, -31), rhand=(14, -31))
        seat_y = PL_YB - 20 * u
        oy = seat_y + 24 * u
        bench(c, x + 2 * u, seat_y + 2, PL_YB, 150)

        def standing():
            sx = 640
            person(c, 'frank', sx, PL_YB, h, T, gest=None, facing=-0.6, expr='kind', lhand=None, rhand=(14, -31))
            age_lines(c, sx, PL_YB, h, -0.6)
            tap = math.sin(T * 3) * 0.6
            arm(c, sx, PL_YB, h, FRANK, -1, (-21, -42), (-20, (ky - PL_YB) / u - 1 + tap))

        def sitting():
            lift = play * (0.5 + 0.5 * math.sin(T * 1.3))
            sway = math.sin(T * 2.4) * 2.5 * play
            oy2 = oy - lift * 0.6 * u
            person(c, 'frank', x, oy2, h, T, gest=None, legs='none', shadow=False, facing=-0.7,
                   expr='bliss' if play > 0.5 else 'kind', tilt=sway * 0.8, lhand=None, rhand=None)
            legs_side(c, FRANK, x, oy, h, d=-1, knee=14, foot_x=17)
            k1 = math.sin(T * 9.0) * play
            k2 = math.sin(T * 9.0 + 2.1) * play
            hy0 = (ky - oy2) / u
            arm(c, x, oy2, h, FRANK, 1, (2, -38), (-20 + k2 * 1.2, hy0 - 2 - abs(k2) * 1.6))
            arm(c, x, oy2, h, FRANK, -1, (-21, -40), (-27 + k1 * 1.2, hy0 - 1 - abs(k1) * 1.6))
        xfade(c, seated, standing, sitting)
        if notes_t0 is not None and play > 0:
            notes(c, 500, ky - 60, T, notes_t0, n=8, spread=300, a=play, seed=3)
    if warm:
        warm_grade(c, '#ffc080', 0.25 * warm)


def sh_play(c, lt, dur, T):
    """line 8b: 'a lifelong musician... sat down and played' – he sits, posture lifts, note shapes drift up; crane up"""
    cam = vcam(lt, dur, (560, 1180, 1.15), (540, 1090, 1.04), 'io', 0.4, 12)
    seated = ease_io(ramp(T, 32.25, 32.45))
    play = ease_io(ramp(T, 32.5, 33.0))
    play_scene(c, cam, T, lt, play=play, seated=seated, notes_t0=32.6)
    K.vvignette(c, 0.35)


def angelo_close(c, cam, T, lt, wipe=0.0, dad=0.0, dad_pos=0):
    street_scene(c, cam, T, n0=-1, n1=4, far=False)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1400, WALK_Y, 2600, 2600), fillp('#7aa25a'))
        glow(c, 300, 1100, 500, '#ffd890', 0.4)
        notes(c, 260, 1300, T, 31.0, n=6, spread=260, a=0.8, seed=5, s=0.9)
        x, y, h = (600, 2050, 1200) if dad_pos == 0 else (420, 2050, 1150)
        u = h / 90
        if dad > 0:
            alpha_layer(c, 0.45 * dad)
            draw_person(c, DAD, 800, 1990, 1020, dict(facing=-0.5, expr='tender', lhand=(-14, -31), rhand=(14, -31), shadow=False), T)
            c.restore()
        person(c, 'angelo', x, y, h, T, gest=None, facing=-0.35, expr='welling', tear=True, lhand=(-14, -31), rhand=None)
        e = ease_io(wipe)
        g = gesture(T, ANGELO['seed']) if V.speaking('ANGELO', T) else (0, 0)
        arm(c, x, y, h, ANGELO, 1, (lerp(20, 22, e), lerp(-38, -52, e)),
            (lerp(15 + g[0] * 0.3, 14.5, e), lerp(-31 + g[1] * 0.3, -71, e)))
    warm_grade(c, '#ffc080', 0.3)


def sh_angelo(c, lt, dur, T):
    """line 9: close on Angelo watching Frank play; eyes glistening, he wipes one eye (mouth stays visible)"""
    cam = vcam(lt, dur, (540, 1080, 1.0), (560, 1040, 1.08), 'lin', 0.4, 13)
    wipe = ramp(lt, 1.7, 2.1) * (1 - ramp(lt, 2.4, 2.6))
    angelo_close(c, cam, T, lt, wipe=wipe)
    K.vvignette(c, 0.42)


def sh_dad(c, lt, dur, T):
    """line 10a: 'Angelo lost his dad six years ago' – a faint, generic memory figure beside him, fading"""
    cam = vcam(lt, dur, (560, 1040, 1.06), (580, 1010, 0.98), 'lin', 0.4, 14)
    dad = ease_io(ramp(lt, 0.2, 0.9)) * (1 - ease_io(ramp(lt, dur - 0.9, dur - 0.1)))
    angelo_close(c, cam, T, lt, dad=dad, dad_pos=1)
    K.vvignette(c, 0.42)


def sh_aerial(c, lt, dur, T):
    """line 10b: pull back high over thousands of streets; one warm street with a tiny piano and two figures"""
    u = clamp(lt / dur)
    z = 3.2 * (1.0 / 3.2) ** ease_io(u)
    cam = VCam(540, lerp(980, 960, u), z)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#8fae74'))
    with vlayer(c, cam, 1.0):
        bw, bh = 300, 130
        for r in range(-6, 22):
            yy = r * bh * 1.0 - 400
            c.drawRect(skia.Rect.MakeLTRB(-2000, yy + bh - 26, 3200, yy + bh), fillp('#6c6c70'))
            for k in range(-8, 12):
                bx = k * bw + (r % 2) * 60
                for j in range(6):
                    col = BRICKS[(j + k + r) % 6]
                    c.drawRect(skia.Rect.MakeXYWH(bx + 10 + j * 40, yy + 30, 38, 44), fillp(shade(col, -0.05)))
                    c.drawRect(skia.Rect.MakeXYWH(bx + 10 + j * 40, yy + 30, 38, 6), fillp(shade(col, 0.2)))
                c.drawRect(skia.Rect.MakeXYWH(bx + 10, yy + 74, 240, 18), fillp('#7fa860'))
                c.drawCircle(bx + 280, yy + 50, 14, fillp('#6f9a4e'))
        for k in range(-8, 12):
            c.drawRect(skia.Rect.MakeLTRB(k * bw * 2 + 250, -2000, k * bw * 2 + 280, 4000), fillp('#6c6c70'))
        # the one street (row r=10 -> yy=900): warm glow, piano + two figures
        yy = 10 * bh - 400
        c.drawRect(skia.Rect.MakeLTRB(-2000, yy + bh - 26, 3200, yy + bh), fillp('#e8b860', 0.55))
        glow(c, 540, yy + 85, 160, '#ffd890', 0.7)
        c.drawRect(skia.Rect.MakeXYWH(530, yy + 76, 20, 12), fillp('#6a4028'))
        c.drawRect(skia.Rect.MakeXYWH(530, yy + 76, 20, 3), fillp('#f6f2e6'))
        c.drawCircle(540, yy + 94, 4.5, fillp('#eeede8'))
        c.drawCircle(558, yy + 98, 4.5, fillp('#1f1712'))
        for k in range(4):
            ph = (T * 0.5 + k / 4) % 1
            c.drawCircle(540 + math.sin(k * 2 + T) * 8, yy + 70 - ph * 30, 2.2, fillp('#fff2c8', 1 - ph))
    warm_grade(c, '#ffc080', 0.35)
    K.vvignette(c, 0.45)


def maggie_back_head(c, x, y, h, T):
    """cover the face with the back of her head (hair + bun) so she walks away from camera"""
    u = h / 90.0
    hx, hy = head_xy(x, y, h)
    R = 15.5 * u
    sw = clamp(u * 1.05, 2.2, 5.0)
    hc = MAGGIE['hair_col']
    draw(c, oval(hx, hy, R, R), hc, INK, sw)
    c.drawArc(skia.Rect.MakeLTRB(hx - R * 0.7, hy - R * 0.9, hx + R * 0.5, hy - R * 0.2), 200, 80, False,
              strokep(shade(hc, 0.35), u * 1.4, 0.8))
    for k in range(4):
        a0 = hx - 0.45 * R + k * 0.3 * R
        c.drawLine(a0, hy - R * 0.6, a0 + 0.05 * R, hy + R * 0.7, strokep(shade(hc, -0.25), u * 0.5))
    draw(c, oval(hx, hy - R * 1.05, R * 0.42, R * 0.36), shade(hc, -0.05), INK, sw)
    # nape of the neck
    draw(c, rect(hx - 3 * u, hy + R * 0.92, 6 * u, 2.2 * u), MAGGIE['skin'], None, 0)


def loop_scene(c, cam, T, lt, walk_u):
    """parking lot just before it happened: car idling in the bay with Frank in it, Maggie heading in for coffee"""
    def slot(cc):
        car_front(cc, SLOT_X, 1300, 1.25, T, CAR_BLUE, occ=frank_occ_front(T, 'far'), idle=1.0, puff=0.8)
    lot(c, cam, T, slot=slot)
    with vlayer(c, cam, 1.0):
        x = lerp(780, 120, walk_u)
        y = lerp(1720, 1330, walk_u)
        h = lerp(700, 500, walk_u)
        sw = math.sin(T * 7)
        person(c, 'maggie', x, y, h, T, gest=None, facing=0.0, expr='neutral', legs='walk', phase=T * 7,
               lhand=(-15 - 3 * sw, -31), rhand=(15 + 3 * sw, -31), noblink=True)
        maggie_back_head(c, x, y, h, T)
        maggie_bag(c, x, y, h, 1)


def sh_loop_end(c, lt, dur, T):
    """line 10c: '...all because Maggie stepped out for coffee—': back to the lot, car idling, Maggie walks toward the
    shop. The camera settles on the opening framing so frame 1 (the empty bay) completes the loop."""
    a = ease_io(ramp(lt, 0.0, 0.45))
    t_end = dur - 1.0 / K.FPS
    u = ease_out(clamp(lt / t_end))
    cam = VCam(lerp(600, CAM0_A[0], u), lerp(1040, CAM0_A[1], u), lerp(1.18, CAM0_A[2], u))
    walk_u = ease_in(clamp(lt / t_end)) * 0.85
    xfade(c, a, lambda: sh_aerial(c, 3.4, 3.4, T), lambda: loop_scene(c, cam, T, lt, walk_u))
    K.vvignette(c, 0.38 * a)


SHOTS = [
    (0.0, S1_DUR, sh_hook), (S1_DUR, 5.6, sh_driveoff), (5.6, 8.55, sh_search), (8.55, 11.2, sh_route),
    (11.2, 13.85, sh_street), (13.85, 15.65, sh_ask), (15.65, 17.7, sh_frank), (17.7, 20.3, sh_memory),
    (20.3, 22.1, sh_trunk), (22.1, 26.5, sh_split), (26.5, 30.2, sh_lawn_piano), (30.2, 33.95, sh_play),
    (33.95, 36.55, sh_angelo), (36.55, 39.35, sh_dad), (39.35, 42.75, sh_aerial), (42.75, 999, sh_loop_end),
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
def sfx(n):
    from scipy.signal import lfilter, butter
    SR = K.SR
    rng = np.random.default_rng(91)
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

    def norm(x, g):
        return x / (np.abs(x).max() + 1e-9) * g

    def ambience(d, g=0.012):
        t = t_(d)
        x = lp(rng.standard_normal(len(t)), 500) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t))
        for _ in range(int(d / 4)):       # distant passing cars
            t0 = rng.uniform(0, max(0.1, d - 3))
            seg = t_(3.0)
            K.place(x, lp(rng.standard_normal(len(seg)), 300) * np.sin(np.pi * seg / 3.0) ** 2 * 1.4, t0)
        return norm(x, g)

    def birds(d, g=0.02):
        out = np.zeros(int(d * SR))
        for _ in range(int(d * 1.2)):
            t0 = rng.uniform(0, d - 0.5)
            f0 = rng.uniform(2800, 4200)
            for j in range(rng.integers(2, 4)):
                tt = t_(0.09)
                ch = np.sin(2 * np.pi * (f0 + 7000 * tt * rng.choice([-1, 1])) * tt) * np.sin(np.pi * tt / 0.09)
                K.place(out, ch * g, t0 + j * 0.12)
        return out

    def splash(g=0.08):
        t = t_(0.35)
        return norm(bp(rng.standard_normal(len(t)), 600, 4000) * np.exp(-t * 14) * (1 + 0.5 * np.sin(2 * np.pi * 30 * t)), g)

    def door(g=0.18):
        t = t_(0.4)
        x = np.sin(2 * np.pi * (70 + 50 * np.exp(-t * 30)) * t) * np.exp(-t * 18) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 35) * 0.7
        return norm(x, g)

    def engine(d, g=0.1, f0=34, rise=0.0):
        t = t_(d)
        f = f0 * (1 + rise * t / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = lp(rng.standard_normal(len(t)), 160) * 0.6 + 0.35 * np.sin(ph) + 0.15 * np.sin(2 * ph)
        return norm(x, g)

    def whoosh(d=0.35, g=0.025):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return norm(x * np.sin(np.pi * t / d) ** 2, g)

    def dtmf(g=0.03):
        out = np.zeros(int(0.9 * SR))
        pairs = [(697, 1209), (770, 1336), (852, 1477), (697, 1336), (941, 1336), (770, 1209), (852, 1336)]
        for k, (a, b2) in enumerate(pairs):
            t = t_(0.07)
            K.place(out, (np.sin(2 * np.pi * a * t) + np.sin(2 * np.pi * b2 * t)) * 0.5 * np.sin(np.pi * t / 0.07), k * 0.11)
        return out * g

    def ring(g=0.05):
        """generic phone ring: two short warbles"""
        out = np.zeros(int(1.0 * SR))
        for k in range(2):
            t = t_(0.32)
            x = np.sin(2 * np.pi * 900 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
            K.place(out, lp(x, 3000) * np.minimum(1, (0.32 - t) / 0.02), k * 0.42)
        return out * g

    def click(g=0.05):
        t = t_(0.03)
        return bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 200) * g

    def trunk_pop(g=0.12):
        t = t_(0.3)
        return norm(np.sin(2 * np.pi * 120 * t) * np.exp(-t * 25) + bp(rng.standard_normal(len(t)), 800, 3000) * np.exp(-t * 60) * 0.5, g)

    def rustle(d=0.5, g=0.02):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 2000, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t) ** 2) * np.sin(np.pi * t / d)
        return norm(x, g)

    def steps(d, rate=1.9, g=0.03):
        out = np.zeros(int(d * SR))
        for k in range(int(d * rate)):
            t = t_(0.08)
            K.place(out, lp(rng.standard_normal(len(t)), 1200) * np.exp(-t * 60), k / rate)
        return norm(out, g)

    def pnote(f0, d=1.6, g=0.03):
        """soft piano-ish tone (a few decaying partials) – single notes only, no tune"""
        t = t_(d)
        x = sum(np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * (2.2 + m * 1.4)) / m ** 1.3 for m in range(1, 6))
        x *= np.minimum(1, t / 0.004)
        return norm(x, g)

    tt = np.arange(n) / SR
    # street/lot ambience bed (whole piece) + birds outdoors
    amb = ambience(TOTAL + 1)[:n]
    env = np.ones(n)
    env[(tt > 8.6) & (tt < 11.2)] = 0.3                       # route graphic
    env[(tt > 39.35) & (tt < 42.75)] = 0.4                    # aerial
    env = lfilter([0.0005], [1, -0.9995], env)
    env[tt < 0.5] = 1.0
    fx += amb * env
    K.place(fx, fade(birds(8.0), 0.5, 1.0), 0.0)
    K.place(fx, fade(birds(15.0, 0.016), 1.0, 1.5), 11.2)
    K.place(fx, fade(birds(4.0, 0.016), 0.6, 1.0), 26.5)
    K.place(fx, fade(birds(3.0), 0.5, 0.5), 42.75)
    # hook: coffee sloshes out of the cup
    K.place(fx, splash(0.07), 0.55)
    # line 2: car door, engine pulls away
    K.place(fx, door(0.16), S1_DUR + 0.12)
    K.place(fx, fade(engine(2.9, 0.12, 30, 0.8), 0.1, 0.8), S1_DUR + 0.3)
    # police car rolls past (engine only, no siren)
    K.place(fx, fade(engine(2.9, 0.07, 28, 0.2), 0.8, 0.9), 5.65)
    # route: travel hum + whoosh
    K.place(fx, whoosh(0.6, 0.03), 8.45)
    K.place(fx, fade(engine(2.6, 0.04, 40, 0.1), 0.4, 0.6), 8.6)
    # Angelo's car slows and stops, door
    K.place(fx, fade(engine(2.7, 0.09, 36, -0.4), 0.3, 0.6), 11.2)
    K.place(fx, door(0.12), 13.7)
    # trunk + slip of paper
    K.place(fx, trunk_pop(0.11), 20.4)
    K.place(fx, rustle(0.45, 0.025), 20.95)
    # dial + ring + pick-up
    K.place(fx, dtmf(0.025), 21.35)
    K.place(fx, ring(0.05), 22.15)
    K.place(fx, click(0.06), 23.05)
    for tc in (S1_DUR, 5.6, 11.2, 13.85, 17.7, 20.3, 26.5, 33.95, 36.55):
        K.place(fx, whoosh(0.3, 0.018), tc - 0.15)
    K.place(fx, whoosh(1.0, 0.03), 39.3)
    K.place(fx, whoosh(0.8, 0.025), 42.7)
    # loop end: car idling in the bay, Maggie's footsteps
    K.place(fx, fade(engine(TOTAL - 42.75 + 0.2, 0.05, 32), 0.4, 0.3), 42.75)
    K.place(fx, steps(2.3, 1.9, 0.025), 42.9)
    return fx


def piano_notes(n, music_seg):
    """a few soft, sparse single notes (no melody) on chord tones of the music under the playing shot"""
    SR = K.SR
    m = music_seg.mean(1)
    spec = np.abs(np.fft.rfft(m * np.hanning(len(m))))
    fr = np.fft.rfftfreq(len(m), 1 / SR)
    chroma = np.zeros(12)
    sel = (fr > 110) & (fr < 1000)
    pcs = np.round(12 * np.log2(fr[sel] / 261.63)).astype(int) % 12
    np.add.at(chroma, pcs, spec[sel] ** 2)
    top = list(np.argsort(chroma)[::-1][:3])
    rng = np.random.default_rng(5)
    out = np.zeros(n)
    t_ = lambda d: np.arange(int(d * SR)) / SR
    times = [32.75, 33.4, 34.3, 35.5, 36.5]
    for k, t0 in enumerate(times):
        pc = top[[0, 1, 2, 0, 1][k]]
        f0 = 261.63 * 2 ** (pc / 12) * (2 if k % 3 == 2 else 1)
        t = t_(2.0)
        x = sum(np.sin(2 * np.pi * f0 * mm * t) * np.exp(-t * (2.0 + mm * 1.5)) / mm ** 1.3 for mm in range(1, 6))
        x *= np.minimum(1, t / 0.004)
        x = x / np.abs(x).max() * (0.035 if k < 2 else 0.022)
        K.place(out, x, t0 + rng.uniform(-0.03, 0.03))
    print('piano note pitch classes', top)
    return out


def phone_filter(voice, t0, t1):
    """line 7 is heard through Maggie's phone: mild band-limit, blended with the dry voice for clarity"""
    from scipy.signal import butter, lfilter
    SR = K.SR
    a0, a1 = int(t0 * SR), int(t1 * SR)
    seg = voice[a0:a1]
    b, a = butter(2, [350 / (SR / 2), 3400 / (SR / 2)], 'band')
    w = lfilter(b, a, seg)
    w = w * (np.sqrt((seg ** 2).mean()) / (np.sqrt((w ** 2).mean()) + 1e-9))
    y = 0.6 * w + 0.4 * seg
    ramp_n = int(0.02 * SR)
    win = np.ones(len(seg))
    win[:ramp_n] = np.linspace(0, 1, ramp_n)
    win[-ramp_n:] = np.linspace(1, 0, ramp_n)
    voice[a0:a1] = seg * (1 - win) + y * win
    return voice


def build_audio():
    ns = int(round(TOTAL * K.SR))
    i0 = int(round(OFF * K.SR))
    n = ns - i0
    vfull = np.zeros(ns)
    vfull[:min(ns, len(V.x))] = V.x[:ns]
    vfull = phone_filter(vfull, 23.25, 26.45)
    voice = vfull[i0:i0 + n]
    x = K.load_track(MUSIC)
    # output bars: 0-3 suspense (track bars 16-19) + 3-5 suspense again (17-19) under lines 1-5 (out 0-17.3)
    # -> 5-8 tender (track bars 4-7) under lines 6-7 -> 8-11 lift (track bars 20-23) under 8-9 (from "And on that street")
    # -> 11-13.5 resolve (track bars 40-) under line 10; faded over the last 0.8 s so the loop seam is soft.
    segs = [(16 * B, 19 * B), (17 * B, 19 * B), (4 * B, 7 * B), (20 * B, 23 * B), (40 * B, None)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.8)
    tt = np.arange(n) / K.SR
    g = np.ones(n)
    g *= 10 ** ((5.0 * (1 - np.clip((tt - 16.0) / 1.4, 0, 1))) / 20)    # suspense section is quiet: lift it
    g *= np.clip(tt / 0.03, 0, 1)
    mus = mus * g[:, None]
    # no piano in the call: the lift section starts after the call (out 26.67 s)
    fx = sfx(ns)
    fx += piano_notes(ns, x[int(20 * B * K.SR):int(23 * B * K.SR)])
    fx = fx[i0:i0 + n]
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
