"""Short: "The Paper Crane" (2026-12-paper-crane). Rika Matsuda, a stranger in a suit, a paper crane.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_papercrane.py audio | still t1 t2 ... | video | caps
No names, dates or readable text on any prop: the paper only ever shows soft, unreadable pencil scribbles.
"""
import os, sys, math, json, subprocess
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person, ik
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path, cloud, ridge, tree, bush

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-paper-crane')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-paper-crane-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/788e45ef-c8fb-553b-a2de-527615a676f7/scratchpad/papercrane/work')
os.makedirs(WORK, exist_ok=True)


def _fixed_timing():
    """voiceover_full.wav is 192 kHz and ~1% shorter than timing.json says: rescale starts/ends uniformly."""
    tm = json.load(open(os.path.join(AUD, 'timing.json')))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                os.path.join(AUD, 'voiceover_full.wav')], capture_output=True, text=True).stdout)
    k = dur / tm['total_duration']
    for ln in tm['lines']:
        ln['start'] = round(ln['start'] * k, 3)
        ln['end'] = round(ln['end'] * k, 3)
    tm['total_duration'] = round(dur, 3)
    out = os.path.join(WORK, 'timing_fixed.json')
    json.dump(tm, open(out, 'w'), indent=1)
    return out


V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), _fixed_timing(), tail=1.0)
TOTAL, NF = V.total, V.nf
COLORS = {'NARRATOR': '#ffffff', 'STRANGER': '#cfe6ff', 'TEEN RIKA': '#ffd9df'}

# ------------------------------------------------------------------ cast
CAST = {
    'teen': dict(name='teen', skin='#f3cba8', hair='long', hair_col='#241813', top='jumper', top_col='#c9705a',
                 pants='#3b3a4f', shoes='#5a2e2e', seed=11),
    'kid': dict(name='kid', skin='#f3cba8', hair='bunches', hair_col='#241813', top='tee', top_col='#f2b640',
                shorts='#3f77b8', pants='#3f77b8', shoes=None, seed=12),
    'man': dict(name='man', skin='#e9c29c', hair='short', hair_col='#1d1713', top='cardigan', top_col='#2b2f3a',
                inner_col='#f4f1ea', pants='#2b2f3a', shoes='#17171a', seed=13),
    'grandpa': dict(name='grandpa', skin='#e6bc94', hair='short', hair_col='#cfcfcf', glasses=True, top='plaid',
                    top_col='#5f8a8f', pants='#6b5a45', shoes='#3a2a20', seed=14),
}
SPK = {'man': 'STRANGER', 'teen': 'TEEN RIKA'}
PAPER, PAPER2, PAPER3 = '#f7f2e7', '#e6dfcd', '#d6cdb7'


def person(c, who, x, y, h, T, **st):
    spk = SPK.get(who)
    if spk:
        st.setdefault('mouth', V.mouth(spk, T))
        if who == 'teen' and st['mouth'] > 2:
            st['mouth'] = {3: 2, 4: 1}[st['mouth']]   # quiet, tearful mouth shapes
    draw_person(c, CAST[who], x, y, h, st, T)


def ease(t):
    return ease_io(clamp(t))


def sky_screen(c, top, bot, h=1300):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, h, [top, bot])))


# ------------------------------------------------------------------ paper, crane, hands
def scribbles(c, S, a=1.0, seed=3):
    """soft pencil squiggles in 'word'-like runs: continuous wavy strokes, no letter shapes -> unreadable"""
    rows = 8
    for r in range(rows):
        yy = -0.32 * S + r * 0.088 * S
        x = -0.30 * S
        k = 0
        while x < 0.27 * S:
            wl = (0.07 + 0.13 * hash01(r * 17 + k, seed)) * S
            if x + wl > 0.31 * S:
                wl = 0.31 * S - x
            if wl < 0.03 * S:
                break
            pts = []
            n = max(4, int(wl / (0.014 * S)))
            for i in range(n + 1):
                px = x + wl * i / n
                py = yy + (hash01(r * 131 + k * 17 + i, seed + 1) - 0.5) * 0.030 * S
                pts.append((px, py))
            c.drawPath(smooth_path(pts, False, 0.8), strokep('#5b5f6b', max(2.4, S * 0.0065), 0.78 * a))
            x += wl + 0.035 * S
            k += 1


def paper_sheet(c, S, a=1.0, crease=1.0, scrib=0.0, shade_=True):
    p = rrect(-S / 2, -S / 2, S, S, 6)
    c.drawPath(p, fillp('#000000', 0.18 * a, blur=14))
    draw(c, p, PAPER, '#8d8574', 3, fa=a, sa=a)
    c.save()
    c.clipPath(p, doAntiAlias=True)
    if shade_:
        c.drawRect(skia.Rect.MakeLTRB(-S / 2, -S / 2, S / 2, S / 2), fillp(None, 1, shader=lin(-S / 2, -S / 2, S / 2, S / 2,
                                                                                               [hexc('#ffffff', 0.0), hexc('#b8ac92', 0.28 * a)])))
    if crease > 0:
        for (x0, y0, x1, y1) in ((-S / 2, -S / 2, S / 2, S / 2), (S / 2, -S / 2, -S / 2, S / 2), (0, -S / 2, 0, S / 2), (-S / 2, 0, S / 2, 0)):
            c.drawLine(x0, y0, x1, y1, strokep('#bfb59d', 2.4, 0.7 * crease * a))
    c.restore()
    if scrib > 0:
        scribbles(c, S, scrib * a)


def crane(c, x, y, s, wing=0.0, a=1.0, rot=0.0):
    """simple side-view paper crane (plain, no marks); wing 0..1 lifts the wings"""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)

    def P(pts, col, st='#a39a86'):
        p = poly(pts)
        draw(c, p, col, st, 2.6 / max(s, 0.3) * min(s, 1.0) + 0.8, fa=a, sa=a)

    def R(pt, ang, pv):
        ca, sa_ = math.cos(ang), math.sin(ang)
        dx, dy = pt[0] - pv[0], pt[1] - pv[1]
        return (pv[0] + dx * ca - dy * sa_, pv[1] + dx * sa_ + dy * ca)
    w = wing * math.radians(30)
    pv = (5, -15)
    P([(70, 5), (135, -62), (98, 16)], PAPER2)                                  # tail
    P([R(q, w * 0.8, pv) for q in ((-5, -20), (62, -122), (55, -8))], PAPER3)    # back wing
    P([(-90, 14), (0, -28), (98, 14), (0, 74)], PAPER)                           # body
    P([(-70, 4), (-125, -74), (-88, 16)], PAPER2)                                # neck
    P([(-125, -74), (-158, -64), (-122, -50)], PAPER)                            # head
    P([(-4, 62), (0, 74), (-24, 20)], PAPER3)
    P([R(q, -w, pv) for q in ((0, -16), (-34, -132), (44, 0))], PAPER)           # front wing
    c.drawLine(0, -28, 0, 74, strokep('#b9af99', 2.0, 0.6 * a))
    c.restore()


def hand_blob(c, x, y, side, grip=0.0, sleeve='#c9705a', skin='#f3cba8', size=1.0, arm_to=None):
    """big close-up hand with forearm coming up from the bottom of the frame"""
    sx, sy = (arm_to or (x + side * 140, 2200))
    # forearm
    c.drawLine(sx, sy, x, y + 20, strokep(INK, 150 * size + 10))
    c.drawLine(sx, sy, x, y + 20, strokep(skin, 150 * size))
    # sleeve (jumper) over the lower part of the arm
    mx, my = lerp(x, sx, 0.34), lerp(y, sy, 0.34)
    c.drawLine(sx, sy, mx, my, strokep(INK, 188 * size + 10, cap='butt'))
    c.drawLine(sx, sy, mx, my, strokep(sleeve, 188 * size, cap='butt'))
    c.drawLine(lerp(mx, x, 0.0) - side * 0, my, mx + (x - sx) * 0.02, my, strokep(shade(sleeve, -0.25), 6))
    # palm + fingers
    palm = oval(x, y, 88 * size, 72 * size)
    draw(c, palm, skin, INK, 5)
    for k in range(4):
        fx = x - side * (50 - k * 34) * size
        fy = y - (60 - abs(k - 1.5) * 8) * size
        draw(c, oval(fx, fy - grip * 8, 24 * size, 40 * size), skin, INK, 4)
    draw(c, oval(x + side * 82 * size, y - 10 * size, 32 * size, 22 * size), skin, INK, 4)  # thumb


def desk_set(c, cam, T, lamp_pulse=1.0):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#1b2530', '#2c3a47', '#35444f'])))
    with vlayer(c, cam, 0.35):
        # defocused shelf + string lights
        for k, col in enumerate(('#3d5a73', '#7d5a46', '#4a6b5a', '#8a6a4a', '#52456b', '#6b8a96', '#7a4a4a')):
            bh = 260 + 120 * hash01(k, 4)
            c.drawRect(skia.Rect.MakeXYWH(-60 + k * 100, 980 - bh, 82, bh), fillp(col, 0.55, blur=10))
        for k in range(9):
            glow(c, 40 + k * 135, 330 + 40 * math.sin(k * 1.3), 70, '#ffd9a0', 0.45 + 0.1 * math.sin(T * 1.7 + k))
    with vlayer(c, cam, 0.7):
        # lamp: arm + dome head, warm glow
        c.drawLine(930, 1300, 900, 900, strokep(INK, 26))
        c.drawLine(930, 1300, 900, 900, strokep('#2d3640', 17))
        c.drawLine(900, 900, 830, 640, strokep(INK, 26))
        c.drawLine(900, 900, 830, 640, strokep('#2d3640', 17))
        hd = poly([(750, 610), (930, 650), (900, 710), (780, 700)])
        glow(c, 800, 700, 520 * lamp_pulse, '#ffd28a', 0.55)
        draw(c, smooth_path([(745, 640), (790, 575), (880, 585), (935, 640), (890, 665), (790, 662)]), '#e9b44c', INK, 5)
        c.drawOval(skia.Rect.MakeLTRB(770, 640, 900, 690), fillp('#fff3c8'))
        c.drawPath(poly([(770, 668), (905, 668), (1180, 1350), (380, 1350)]), fillp('#ffd9a0', 0.13 * lamp_pulse))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, 1185, 1500, 2700), fillp(None, 1, shader=lin(0, 1185, 0, 1900, ['#8a5a36', '#5a3822'])))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1185, 1500, 1198), fillp('#b98a5a'))
        for k in range(6):
            yy = 1300 + k * 130
            c.drawLine(-400, yy, 1500, yy + 14, strokep('#4a2e1b', 3, 0.5))
        glow(c, 560, 1330, 560, '#ffd9a0', 0.32 * lamp_pulse)
        # a pencil and a mug of pencils (explains the scribbles)
        c.drawLine(130, 1560, 470, 1500, strokep(INK, 24))
        c.drawLine(130, 1560, 470, 1500, strokep('#f0c13a', 16))
        c.drawLine(470, 1500, 512, 1492, strokep(INK, 22))
        c.drawLine(470, 1500, 512, 1492, strokep('#e8c9a0', 14))
        c.drawCircle(512, 1492, 7, fillp('#4a4a50'))
        draw(c, rrect(-20, 1010, 170, 190, 18), '#4d6b8a', INK, 5)
        for k, col in enumerate(('#f0c13a', '#d2453d', '#3a7bc8')):
            c.drawLine(10 + k * 38, 1015, 0 + k * 52, 900 + k * 14, strokep(INK, 17))
            c.drawLine(10 + k * 38, 1015, 0 + k * 52, 900 + k * 14, strokep(col, 11))


def desk_hands(c, T, u, lt):
    """the shot-1 / shot-10 picture: hands, crane unfolding into an open sheet covered in soft scribbles. u 0..1"""
    e = ease(ramp(u, 0.3, 1.0))
    cx, cy = 540, 1015
    # sheet
    sa = ramp(u, 0.26, 0.5)
    if sa > 0:
        S = lerp(300, 640, e)
        c.save()
        c.translate(cx, cy + lerp(10, 0, e))
        c.rotate(lerp(45, -4, e))
        paper_sheet(c, S, sa, crease=ramp(u, 0.3, 0.7), scrib=ramp(u, 0.62, 0.9))
        c.restore()
    ca = 1 - ramp(u, 0.12, 0.42)
    if ca > 0:
        c.save()
        crane(c, cx, cy, 2.15, wing=clamp(u / 0.25) ** 0.7, a=ca)
        c.restore()
    hx0, hx1 = lerp(430, 215, e), lerp(650, 865, e)
    hy = lerp(1262, 1330, e)
    grip = 1 - e
    hand_blob(c, hx0, hy, -1, grip, arm_to=(hx0 - 170, 2250))
    hand_blob(c, hx1, hy, 1, grip, arm_to=(hx1 + 170, 2250))


U_OPEN = 0.07        # same pose at the start of shot 1 and the end of the loop shot
DESK_C = (540, 1000)


def cam_desk(lt, dur, z0, z1):
    return VCam(DESK_C[0], DESK_C[1], lerp(z0, z1, ease_out(lt / dur)))


def draw_hook(c, T):
    if T >= 2.2:
        return
    a = 1 - ramp(T, 1.85, 2.2)
    sz = 98
    f = font(FONT_SUB, sz)
    l1, l2a, l2b = 'HE LEFT HER', 'A ', 'SECRET'
    w1 = f.measureText(l1)
    w2 = f.measureText(l2a + l2b)
    while max(w1, w2) > 700 and sz > 50:
        sz -= 2
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
    cx, cy = 470, 330
    pulse = 1 + 0.02 * math.sin(T * 7)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    W = max(w1, w2) + 64
    draw(c, rrect(-W / 2, -sz * 1.22, W, sz * 2.44, 30), '#000000', None, 0, fa=0.42 * a)
    draw_text(c, l1, 0, -sz * 0.12, f, '#ffffff', 'center', '#0b0b0b', 11, a, a)
    wa = f.measureText(l2a)
    x0 = -w2 / 2
    draw_text(c, l2a, x0, sz * 0.98, f, '#ffffff', 'left', '#0b0b0b', 11, a, a)
    draw_text(c, l2b, x0 + wa, sz * 0.98, f, '#ffd23a', 'left', '#0b0b0b', 11, a, a)
    c.restore()


# ------------------------------------------------------------------ park world
GY = 1640           # far-lane ground (bike, wall)
YN = 1750           # near-lane ground (kid, stranger, grandfather)
WALL_X0, WALL_X1 = 1250, 1580
RW = 95             # wheel radius
KID_H, KID_U = 420, 420 / 90.0


def park_bg(c, cam, T):
    sky_screen(c, '#8fcbe8', '#fcefd0', 1250)
    with vlayer(c, cam, 0.06):
        glow(c, 820, 330, 420, '#fff3c2', 0.55)
        c.drawCircle(820, 330, 58, fillp('#fffbe6'))
        for (x, y, s) in ((-300, 260, 1.1), (330, 150, 0.8), (880, 300, 1.2), (1500, 200, 0.9), (2150, 280, 1.0)):
            cloud(c, x + T * 5, y, s, '#ffffff', 0.9)
    with vlayer(c, cam, 0.2):
        ridge(c, -2500, 4500, 870, 110, 2, 0.8, '#a9cfb0', False, 2800)
    with vlayer(c, cam, 0.4):
        ridge(c, -2500, 4500, 1070, 90, 5, 1.0, '#8fc08e', False, 2800)
        for k in range(14):
            tree(c, -700 + k * 300 + 90 * hash01(k, 2), 1160 + 30 * hash01(k, 3), 300 + 90 * hash01(k, 6),
                 ('#5d9a58', '#4f8a3d', '#6aa75f')[k % 3], T, k)
    with vlayer(c, cam, 0.75):
        ridge(c, -2500, 4500, 1300, 50, 9, 1.3, '#79b36d', False, 2800)
        for k in range(10):
            bush(c, -600 + k * 330 + 60 * hash01(k, 8), 1330, 70 + 30 * hash01(k, 9), '#4e9a4a', k, T)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-2500, 1440, 4600, 2800), fillp(None, 1, shader=lin(0, 1440, 0, 2300, ['#86bf62', '#6aa650'])))
        # path
        c.drawPath(smooth_path([(-2500, 1580), (0, 1572), (1500, 1578), (4600, 1570), (4600, 1900), (1500, 1912), (0, 1905), (-2500, 1910)]),
                   fillp('#ead3a6'))
        c.drawLine(-2500, 1580, 4600, 1570, strokep('#c9ae7c', 5, 0.8))
        c.drawLine(-2500, 1910, 4600, 1905, strokep('#c9ae7c', 5, 0.8))
        for k in range(60):
            c.drawOval(skia.Rect.MakeXYWH(-2400 + k * 118 + 40 * hash01(k, 1), 1600 + 280 * hash01(k, 2), 26, 9), fillp('#d6bb88', 0.7))
        for k in range(70):
            gx = -2400 + k * 100 + 50 * hash01(k, 5)
            gy = 1470 + 70 * hash01(k, 6)
            c.drawLine(gx, gy, gx - 6, gy - 22, strokep('#4f8a3d', 4))
            c.drawLine(gx, gy, gx + 7, gy - 20, strokep('#4f8a3d', 4))
            if k % 6 == 0:
                c.drawCircle(gx + 18, gy + 26, 8, fillp(('#ffffff', '#ffd23a', '#ff9bb0')[k % 3]))
        # low stone wall across the end of the path (far lane)
        draw(c, rrect(WALL_X0, GY - 210, WALL_X1 - WALL_X0, 235, 10), '#c3b39a', INK, 5)
        draw(c, rrect(WALL_X0 - 12, GY - 235, WALL_X1 - WALL_X0 + 24, 40, 10), '#d8cab2', INK, 5)
        for r in range(4):
            yy = GY - 175 + r * 52
            c.drawLine(WALL_X0 + 4, yy, WALL_X1 - 4, yy, strokep('#8f8068', 3, 0.8))
            for k in range(6):
                xx = WALL_X0 + 30 + ((k * 62 + (r % 2) * 31) % 330)
                c.drawLine(xx, yy, xx, yy + 52, strokep('#8f8068', 3, 0.8))
        c.drawOval(skia.Rect.MakeLTRB(WALL_X0 - 20, GY + 14, WALL_X1 + 30, GY + 40), fillp('#000000', 0.18))


def draw_bike(c, xf, rot=0.0, wa=0.0, ca=0.0, col='#d2453d', gy=GY):
    """xf = x of the front wheel contact; rotates about that contact point (rear lifts when rot > 0)"""
    c.save()
    c.translate(xf, gy)
    c.rotate(math.degrees(rot))
    R = RW
    for cx_ in (0, -230):
        c.drawCircle(cx_, -R, R, strokep(INK, 17))
        c.drawCircle(cx_, -R, R, strokep('#2f2f35', 11))
        c.drawCircle(cx_, -R, R - 10, strokep('#c7ccd4', 3))
        for k in range(8):
            a = wa + k * math.pi / 4
            c.drawLine(cx_, -R, cx_ + math.cos(a) * (R - 10), -R + math.sin(a) * (R - 10), strokep('#a4a9b3', 2))
        c.drawCircle(cx_, -R, 8, fillp('#6a6f78'))

    def tube(p0, p1, w=11):
        c.drawLine(p0[0], p0[1], p1[0], p1[1], strokep(INK, w + 6))
    pts = {'bb': (-115, -88), 'seat': (-150, -236), 'seatb': (-148, -214), 'htop': (-48, -232), 'hbot': (-42, -190),
           'rh': (-230, -R), 'fh': (0, -R)}
    segs = [('bb', 'seat'), ('seatb', 'htop'), ('bb', 'hbot'), ('htop', 'hbot'), ('hbot', 'fh'), ('bb', 'rh'), ('seatb', 'rh')]
    for a, b in segs:
        tube(pts[a], pts[b])
    for a, b in segs:
        c.drawLine(pts[a][0], pts[a][1], pts[b][0], pts[b][1], strokep(col, 10))
    c.drawLine(-48, -232, -40, -288, strokep(INK, 17))
    c.drawLine(-48, -232, -40, -288, strokep('#3a3a40', 10))
    c.drawLine(-40, -288, -8, -292, strokep(INK, 16))
    c.drawLine(-40, -288, -8, -292, strokep('#3a3a40', 9))
    draw(c, rrect(-182, -252, 64, 22, 10), '#2f2f35', INK, 4)
    # crank + pedals
    px, py = -115 + 38 * math.cos(ca), -88 + 38 * math.sin(ca)
    qx, qy = -115 - 38 * math.cos(ca), -88 - 38 * math.sin(ca)
    c.drawLine(qx, qy, px, py, strokep(INK, 12))
    c.drawLine(qx, qy, px, py, strokep('#8a8f99', 6))
    c.restore()


def bike_pedals(xb, ca):
    return ((xb + 38 * math.cos(ca), GY - 88 + 38 * math.sin(ca)), (xb - 38 * math.cos(ca), GY - 88 - 38 * math.sin(ca)))


def shorts_leg(c, hip, knee, foot, col, skin, w=17):
    p = poly([hip, knee, foot], False)
    c.drawPath(p, strokep(INK, w + 6))
    c.drawPath(p, strokep(skin, w))
    # shorts on the upper leg
    k = (lerp(hip[0], knee[0], 0.75), lerp(hip[1], knee[1], 0.75))
    q = poly([hip, k], False)
    c.drawPath(q, strokep(INK, w + 14, cap='butt'))
    c.drawPath(q, strokep(col, w + 8, cap='butt'))


def bare_foot(c, x, y, d, s=1.0, bruise=0.0):
    draw(c, oval(x + d * 9 * s, y - 3 * s, 20 * s, 11 * s), '#f3cba8', INK, 4)
    if bruise > 0:
        c.drawOval(skia.Rect.MakeLTRB(x - d * 14 * s - 24 * s + d * 4 * s, y - 20 * s, x + d * 4 * s + 40 * s, y + 8 * s),
                   fillp('#8a4cc0', 0.0))
        bx, by = x + d * 9 * s, y - 3 * s
        c.drawOval(skia.Rect.MakeLTRB(bx - 21 * s, by - 12 * s, bx + 21 * s, by + 12 * s), fillp('#8a4cc0', 0.88 * bruise))
        c.drawOval(skia.Rect.MakeLTRB(bx - 13 * s, by - 8 * s, bx + 8 * s, by + 3 * s), fillp('#5a2a8c', 0.7 * bruise))
        c.drawOval(skia.Rect.MakeLTRB(bx - 5 * s, by - 10 * s, bx + 12 * s, by - 3 * s), fillp('#c9a2ea', 0.55 * bruise))
        c.drawOval(skia.Rect.MakeLTRB(bx - 21 * s, by - 12 * s, bx + 21 * s, by + 12 * s), strokep(INK, 3.5))
        # swollen ankle
        ax, ay = x - d * 8 * s, y - 26 * s
        c.drawCircle(ax, ay, 14 * s, fillp('#8a4cc0', 0.7 * bruise))


def kid_ride(c, xb, T, wa, ca):
    """Rika (age 7) pedalling; xb = bottom-bracket x. Legs by IK, arms to the handlebar."""
    u = KID_U
    xp, yp = xb - 35, GY - 125
    hips = [(xp - 5 * u, yp - 24 * u), (xp + 5 * u, yp - 24 * u)]
    for hip, ped in zip(hips, bike_pedals(xb, ca)):
        (kx, ky), (fx, fy) = ik(hip[0], hip[1], ped[0] - 4, ped[1] - 8, 92, 92, bend=-1)
        shorts_leg(c, hip, (kx, ky), (fx, fy), CAST['kid']['shorts'], CAST['kid']['skin'])
        bare_foot(c, fx, fy + 6, 1, 1.0)
    hand = ((xb + 75) - xp) / u, ((GY - 285) - yp) / u
    person(c, 'kid', xp, yp, KID_H, T, legs='none', shadow=False, facing=0.8, expr='surprised' if T > 0 else 'smile', lhand=hand, rhand=hand,
           tilt=3, bob=False)


def kid_sit(c, x, y, h, T, d=-1, bruise=1.0, expr='sad', tears=False, hands=None, hold=None, shadow=True, look=0.0):
    """Rika sitting on the ground, legs out towards d (-1 = left). y = ground line."""
    u = h / 90.0
    hipx, hipy = x, y - 14 * u / 4.667
    if shadow:
        c.drawOval(skia.Rect.MakeLTRB(x - 38 * u, y - 5 * u, x + 38 * u, y + 5 * u), fillp('#000000', 0.2))
    L = 34 * u
    far = ((hipx + d * 4, hipy - 3), (hipx + d * L * 0.5, hipy - 24 * u * 0.9), (hipx + d * L * 0.88, hipy + 2))
    near = ((hipx, hipy), (hipx + d * L * 0.52, hipy - 7 * u), (hipx + d * L, hipy + 4 * u * 0.4))
    shorts_leg(c, far[0], far[1], far[2], CAST['kid']['shorts'], shade(CAST['kid']['skin'], -0.05))
    bare_foot(c, far[2][0], far[2][1] + 5, d, 0.9 * u / 4.667, 0.0)
    shorts_leg(c, near[0], near[1], near[2], CAST['kid']['shorts'], CAST['kid']['skin'])
    bare_foot(c, near[2][0], near[2][1] + 6, d, 1.0 * u / 4.667, bruise)
    fl = d < 0
    st = dict(legs='none', shadow=False, flip=fl, facing=0.6, expr=expr, tears=tears, look=look, bob=True)
    st['lhand'] = (14, -22)
    st['rhand'] = (16, -20)
    if hands:
        st.update(hands)
    if hold:
        st['hold'] = hold
    person(c, 'kid', x, y - 14 * u / 4.667 + 24 * u, h, T, **st)
    return near[2]


def puff(c, x, y, age, dur=0.9, s=1.0):
    if age < 0 or age > dur:
        return
    k = age / dur
    for i in range(7):
        a = i / 7 * 2 * math.pi + 0.6
        r = (22 + 46 * k) * s * (0.8 + 0.4 * hash01(i, 5))
        px = x + math.cos(a) * 70 * k * s
        py = y - 22 * s - abs(math.sin(a)) * 60 * k * s
        c.drawCircle(px, py, r, fillp('#efe3c6', 0.6 * (1 - k)))


# --- shot 2: ride, crash
T_HIT = 2.6
XB0, XB_HIT = -260, 1040
FLY = 0.85


def xb_at(lt):
    k = clamp(lt / T_HIT)
    return lerp(XB0, XB_HIT, k ** 1.25)


def sh_crash(c, lt, dur, T):
    kid_x_final = 770
    if lt < T_HIT + 0.9:
        cx = min(xb_at(lt) + 170, 940)
        cam = VCam(cx, 1420, 1.12 + 0.04 * ease(lt / 3.0))
    else:
        s = ease(ramp(lt, T_HIT + 0.9, dur))
        cam = VCam(lerp(940, 660, s), lerp(1420, 1705, s), lerp(1.16, 1.85, s))
    park_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        if lt < T_HIT:
            xb = xb_at(lt)
            wa = xb / RW
            ca = xb / 55.0
            wob = math.sin(lt * 9) * 0.02 * ramp(lt, 1.0, 2.6)
            draw_bike(c, xb + 115, wob, wa, ca)
            kid_ride(c, xb, T, wa, ca)
            c.drawOval(skia.Rect.MakeLTRB(xb - 190, GY + 4, xb + 190, GY + 28), fillp('#000000', 0.16))
        else:
            ht = lt - T_HIT
            # bike jams against the wall, rear lifts, settles leaning
            r = 0.34 * math.sin(clamp(ht / 0.28) * math.pi / 2) * (1 - 0.25 * ramp(ht, 0.3, 0.7))
            wa = XB_HIT / RW
            draw_bike(c, XB_HIT + 115, r, wa, XB_HIT / 55.0)
            c.drawOval(skia.Rect.MakeLTRB(XB_HIT - 120, GY + 4, XB_HIT + 270, GY + 28), fillp('#000000', 0.16))
            puff(c, XB_HIT + 200, GY, ht - 0.05, 0.9, 1.2)
            if ht < FLY:
                s = ht / FLY
                x0, y0 = XB_HIT - 35, GY - 125
                x1, y1 = kid_x_final + 20, YN - 14 + 24 * KID_U - 14 * KID_U / 4.667 * 0
                xx = lerp(x0, x1, ease_out(s))
                yy = lerp(y0, y1 - 20, s * s) - 330 * math.sin(math.pi * s)
                u = KID_U
                c.save()
                c.translate(xx, yy)
                c.rotate(300 * ease_io(s))
                person(c, 'kid', 0, 0, KID_H, T, legs='jump', shadow=False, facing=0.8, expr='surprised', lhand=(-24, -50), rhand=(24, -50),
                       bob=False)
                c.restore()
            else:
                st = ht - FLY
                puff(c, kid_x_final, YN, st, 0.9, 1.1)
                br = ramp(st, 0.3, 1.2)
                kid_sit(c, kid_x_final, YN, KID_H, T, d=-1, bruise=br, expr='sad' if st > 0.2 else 'surprised')
    K.vvignette(c, 0.32)


# --- shot 3: the stranger walks in
MAN_H = 620


def man_walk_phase(x, h=MAN_H):
    return x * 2 * math.pi / (277.0 * h / 640)


def man_bag(c, hands, u):
    if len(hands) > 1 and hands[1]:
        bx, by = hands[1]
        draw(c, rrect(bx - 5.5 * u, by + 1.5 * u, 15 * u, 11 * u, 1.5 * u), '#7a4e2e', INK, 3)
        c.drawArc(skia.Rect.MakeLTRB(bx - 1.5 * u, by - 3 * u, bx + 7 * u, by + 6 * u), 180, 180, False, strokep(INK, 3))
        c.drawRect(skia.Rect.MakeLTRB(bx - 5.5 * u, by + 5 * u, bx + 9.5 * u, by + 6.5 * u), fillp('#5a361f'))
        c.drawCircle(bx + 2 * u, by + 5.7 * u, 1.0 * u, fillp('#e8c25a'))
        c.drawCircle(bx, by, 3.0 * u, fillp(CAST['man']['skin']))
        c.drawCircle(bx, by, 3.0 * u, strokep(INK, 3))


def sh_stranger(c, lt, dur, T):
    cam = vcam(lt, dur, (560, 1430, 1.0), (640, 1420, 1.1), 'lin', 0.5, 4)
    park_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        draw_bike(c, XB_HIT + 115, 0.3, XB_HIT / RW, XB_HIT / 55.0)
        c.drawOval(skia.Rect.MakeLTRB(XB_HIT - 120, GY + 4, XB_HIT + 270, GY + 28), fillp('#000000', 0.16))
        kid_sit(c, 770, YN, KID_H, T, d=-1, bruise=1.0, expr='sad')
        walk = ease_io(clamp(lt / 2.7))
        x = lerp(-120, 470, walk)
        moving = lt < 2.7
        person(c, 'man', x, YN, MAN_H, T, legs='walk' if moving else 'stand', phase=man_walk_phase(x), facing=0.5, expr='concerned',
               lhand=(-12, -29), rhand=(14, -31), hold=man_bag, look=-0.3)
    K.vvignette(c, 0.32)


# --- shot 4: close-up, kneeling, hand out
def blur_park(c, cam, T):
    sky_screen(c, '#a8d5ea', '#f6ecd0', 1100)
    with vlayer(c, cam, 0.3):
        glow(c, 780, 400, 420, '#fff3c2', 0.5)
        for k in range(12):
            col = ('#79b36d', '#5d9a58', '#8fc08e')[k % 3]
            c.drawCircle(-300 + k * 220, 960 + 90 * math.sin(k * 1.7), 200, fillp(col, 0.8, blur=24))
        for k in range(10):
            glow(c, -200 + k * 240 + 60 * math.sin(T * 0.5 + k), 560 + 140 * hash01(k, 3), 80, '#fff6cf', 0.5)
    with vlayer(c, cam, 0.7):
        c.drawRect(skia.Rect.MakeLTRB(-600, 1180, 1800, 2800), fillp(None, 1, shader=lin(0, 1180, 0, 1900, ['#86bf62', '#6aa650'], )))
        c.drawRect(skia.Rect.MakeLTRB(-600, 1180, 1800, 1230), fillp('#9fcf80', 1, blur=10))


def sh_kneel(c, lt, dur, T):
    cam = vcam(lt, dur, (520, 1000, 1.0), (500, 985, 1.16), 'lin', 0.3, 5)
    blur_park(c, cam, T)
    with vlayer(c, cam, 1.0):
        h = 1250
        person(c, 'man', 470, 1930, h, T, legs='kneel', facing=0.55, expr='tender', tilt=-3, lhand=(-8, -23), rhand=(26, -40),
               look=-0.3)
    K.vvignette(c, 0.4)


# --- shot 5: fountain / phone / folding
FG = 1760


def plaza_bg(c, cam, T, warm=0.0):
    sky_screen(c, '#a9d6ea', '#f7ecd0', 1200)
    with vlayer(c, cam, 0.25):
        glow(c, 760, 380, 400, '#fff3c2', 0.5)
        for k in range(10):
            col = ('#79b36d', '#5d9a58', '#8fc08e')[k % 3]
            c.drawCircle(-250 + k * 240, 940 + 80 * math.sin(k * 1.9), 190, fillp(col, 0.85, blur=18))
    with vlayer(c, cam, 0.6):
        for k in range(7):
            tree(c, -200 + k * 330, 1180, 360 + 60 * hash01(k, 2), ('#5d9a58', '#4f8a3d', '#6aa75f')[k % 3], T, k)
        c.drawRect(skia.Rect.MakeLTRB(-600, 1180, 1800, 1500), fillp('#86bf62'))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-600, 1330, 1800, 2800), fillp(None, 1, shader=lin(0, 1330, 0, 2100, ['#d9c9a6', '#c4b38e'])))
        for k in range(14):
            yy = 1380 + k * 70
            c.drawLine(-600, yy, 1800, yy, strokep('#b3a27c', 3, 0.6))
        for k in range(10):
            c.drawLine(-400 + k * 230, 1330, -700 + k * 330, 2800, strokep('#b3a27c', 3, 0.45))
    if warm:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#ffd9a0', 0.05 * warm))


def fountain(c, cam, T, cx=700):
    """stone basin with a central pedestal and arcing jets (no text)"""
    with vlayer(c, cam, 1.0):
        base = FG - 8
        # pedestal + upper bowl
        draw(c, rrect(cx - 40, base - 560, 80, 470, 12), '#c9c2b2', INK, 5)
        draw(c, smooth_path([(cx - 150, base - 560), (cx + 150, base - 560), (cx + 100, base - 480), (cx - 100, base - 480)]), '#d6cfbf', INK, 5)
        # jets
        for k in range(9):
            ph = (T * 0.9 + k * 0.111) % 1.0
            for sgn in (-1, 1):
                ang = sgn * (0.35 + 0.35 * (k % 3) / 2)
                x = cx + sgn * (30 + 330 * ph * (0.6 + 0.4 * (k % 3) / 2) * abs(ang) * 1.6)
                y = base - 650 - 130 * (k % 3) / 2 * 0 + (-0.0) - 150 * math.sin(math.pi * ph) * 1.0 + 460 * ph * ph
                c.drawCircle(x, y, 9, fillp('#d9f0ff', 0.85 * (1 - ph * 0.3)))
        for k in range(7):
            ph = (T * 1.1 + k / 7) % 1.0
            c.drawCircle(cx + 6 * math.sin(k), base - 840 + 360 * ph * ph - 120 * math.sin(math.pi * ph), 8, fillp('#d9f0ff', 0.9))
        c.drawPath(smooth_path([(cx, base - 560), (cx - 5, base - 700), (cx + 4, base - 800)], False), strokep('#d9f0ff', 7, 0.8))
        # basin
        draw(c, rrect(cx - 520, base - 160, 1040, 150, 28), '#bdb5a2', INK, 5)
        draw(c, rrect(cx - 540, base - 190, 1080, 46, 22), '#d8d1c0', INK, 5)
        c.drawRect(skia.Rect.MakeLTRB(cx - 505, base - 148, cx + 505, base - 108), fillp('#7ec0e0', 0.9))
        for k in range(6):
            c.drawLine(cx - 480 + k * 190 + 20 * math.sin(T * 2 + k), base - 135, cx - 400 + k * 190 + 20 * math.sin(T * 2 + k), base - 135,
                       strokep('#c8e8f8', 4, 0.8))


def man_stand_hold(who):
    return None


def water_drops(c, x, y0, y1, T, n=7):
    for k in range(n):
        ph = (T * 2.2 + k / n) % 1.0
        c.drawOval(skia.Rect.MakeLTRB(x - 5 + 5 * math.sin(k * 2), lerp(y0, y1, ph) - 9, x + 5 + 5 * math.sin(k * 2), lerp(y0, y1, ph) + 9),
                   fillp('#bfe6ff', 0.9 * (1 - 0.4 * ph)))


def sh_fountain(c, lt, dur, T):
    cam = vcam(lt, dur, (610, 1470, 1.02), (590, 1500, 1.26), 'lin', 0.4, 6)
    plaza_bg(c, cam, T)
    cx = 700
    fountain(c, cam, T, cx)
    with vlayer(c, cam, 1.0):
        # Rika sits on the basin rim (rim height = leg length 24u), foot out to the left, stranger kneels and rinses it
        h = 540
        u = h / 90.0
        rim = FG - 190
        kx = 760
        yf = FG + 40
        # custom: she sits on the rim, near leg down with foot toward the stranger
        hipx, hipy = kx, rim
        for s_, dx in ((1, 0), (-1, 0)):
            pass
        # legs (facing left)
        L1 = ((kx + 12, rim - 4), (kx - 150, rim - 12), (kx - 168, FG - 10))
        L2 = ((kx + 26, rim - 8), (kx - 118, rim - 18), (kx - 128, FG - 22))
        shorts_leg(c, L2[0], L2[1], L2[2], CAST['kid']['shorts'], shade(CAST['kid']['skin'], -0.05), 20)
        bare_foot(c, L2[2][0], L2[2][1] + 4, -1, 1.0, 0)
        shorts_leg(c, L1[0], L1[1], L1[2], CAST['kid']['shorts'], CAST['kid']['skin'], 20)
        bare_foot(c, L1[2][0], L1[2][1] + 6, -1, 1.2, 0.85 - 0.25 * ramp(lt, 0.8, 2.2))
        person(c, 'kid', kx, rim + 24 * u - 24 * u + 24 * u - 0, h, T, legs='none', shadow=False, flip=True, facing=0.5,
               expr='concerned' if lt < 1.4 else 'tender', lhand=(16, -24), rhand=(15, -22), bob=True)
        # stranger kneeling in front of her foot, cupped hand pouring over it
        mx = 470
        person(c, 'man', mx, FG + 10, 700, T, legs='kneel', facing=0.6, expr='tender', tilt=-3, lhand=(22, -20), rhand=(26, -30),
               look=-1.1, nod=0.2)
        water_drops(c, L1[2][0] + 8, FG - 150, FG - 30, T)
        c.drawOval(skia.Rect.MakeLTRB(L1[2][0] - 40, FG - 12, L1[2][0] + 50, FG + 6), fillp('#7ec0e0', 0.45))
    K.vvignette(c, 0.3)


def phone_prop(c, x, y, rot, glow_a=0.6):
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(rot))
    glow(c, 0, 0, 90, '#9fd8ff', 0.35 * glow_a)
    draw(c, rrect(-22, -42, 44, 84, 9), '#23262d', INK, 4)
    draw(c, rrect(-17, -35, 34, 68, 5), '#35475c', None, 0)
    c.restore()


def sh_phone(c, lt, dur, T):
    cam = vcam(lt, dur, (610, 1380, 1.12), (680, 1330, 1.32), 'lin', 0.4, 7)
    plaza_bg(c, cam, T)
    fountain(c, cam, T, 700)
    with vlayer(c, cam, 1.0):
        h = 560
        u = h / 90.0
        rim = FG - 190
        kx = 790
        L1 = ((kx + 12, rim - 4), (kx - 150, rim - 12), (kx - 168, FG - 10))
        shorts_leg(c, L1[0], L1[1], L1[2], CAST['kid']['shorts'], CAST['kid']['skin'], 20)
        bare_foot(c, L1[2][0], L1[2][1] + 6, -1, 1.2, 0.45)
        ph = ramp(lt, 0.0, 0.5)

        person(c, 'kid', kx, rim + 24 * u, h, T, legs='none', shadow=False, flip=True, facing=0.35, expr='concerned' if lt < 1.0 else 'tender',
               lhand=(16, -24), rhand=(lerp(18, 16, ph), lerp(-30, -58, ph)), bob=True)
        if ph > 0.3:
            hy_ = rim + 24 * u - 72 * u
            phone_prop(c, kx + 17 * u, hy_ + 2 * u, math.radians(-12), 0.8 + 0.2 * math.sin(T * 6))
            c.drawCircle(kx + 15 * u, hy_ + 11 * u, 3.0 * u, fillp(CAST['kid']['skin']))
            c.drawCircle(kx + 15 * u, hy_ + 11 * u, 3.0 * u, strokep(INK, 4))
        person(c, 'man', 440, FG + 6, 760, T, legs='stand', facing=0.5, expr='tender', tilt=-2, lhand=(-11, -27), rhand=(15, -32),
               hold=man_bag, look=-0.4)
    K.vvignette(c, 0.3)


def fold_poly(k):
    """origami square -> kite, 4 vertices in unit coords; k 0..1"""
    P0 = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    P1 = [(0, 0), (1, 0), (0, 1), (-1, 0)]
    P2 = [(0, 0.1), (0.55, 0.4), (0, 1.0), (-0.55, 0.4)]
    if k < 0.5:
        a, b, t = P0, P1, ease(k / 0.5)
    else:
        a, b, t = P1, P2, ease((k - 0.5) / 0.5)
    return [(lerp(p[0], q[0], t), lerp(p[1], q[1], t)) for p, q in zip(a, b)]


def origami(c, x, y, s, k, rot=0.0, a=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(rot))
    pts = [(px * s, py * s) for px, py in fold_poly(k)]
    p = poly(pts)
    c.drawPath(p, fillp('#000000', 0.15 * a, blur=6))
    draw(c, p, PAPER, '#8d8574', 3, fa=a, sa=a)
    c.drawLine(pts[0][0], pts[0][1], pts[2][0], pts[2][1], strokep('#bfb59d', 2.4, 0.7 * a))
    if k > 0.6:
        crane(c, 0, 4 * s * 0.1, s / 190.0, a=ramp(k, 0.75, 1.0) * a)
    c.restore()


def fold_scene(c, lt, T, cam):
    """stranger and Rika sit side by side on the basin rim; he folds white paper, she copies (shot 5c, also the memory)"""
    plaza_bg(c, cam, T, warm=1.0)
    fountain(c, cam, T, 560)
    with vlayer(c, cam, 1.0):
        rim = FG - 190
        kh = 560
        ku = kh / 90.0
        mk = ramp(lt, 0.0, 1.8)
        kk = ramp(lt, 0.35, 2.2)
        # Rika (right, facing left) and the stranger (left, facing right) on the rim
        kx = 780
        mx = 420

        def hold_kid(c_, hands, u_):
            if hands and hands[1]:
                hx, hy = hands[1]
                origami(c_, hx - 10, hy - 20, 40, kk, math.radians(-20))
                c_.drawCircle(hx, hy, 3.0 * u_, fillp(CAST['kid']['skin']))
                c_.drawCircle(hx, hy, 3.0 * u_, strokep(INK, 4))

        def hold_man(c_, hands, u_):
            if hands and hands[1]:
                hx, hy = hands[1]
                origami(c_, hx + 10, hy - 26, 48, mk, math.radians(15))
                c_.drawCircle(hx, hy, 3.0 * u_, fillp(CAST['man']['skin']))
                c_.drawCircle(hx, hy, 3.0 * u_, strokep(INK, 4))
        for s_ in (-1, 1):
            pass
        L = ((kx + 12, rim - 4), (kx - 140, rim - 10), (kx - 150, FG - 10))
        shorts_leg(c, L[0], L[1], L[2], CAST['kid']['shorts'], CAST['kid']['skin'], 20)
        bare_foot(c, L[2][0], L[2][1] + 6, -1, 1.2, 0.2)
        person(c, 'kid', kx, rim + 24 * ku, kh, T, legs='none', shadow=False, flip=True, facing=0.3, expr='smile',
               lhand=(14, -26), rhand=(26, -42 + 3 * math.sin(T * 5)), hold=hold_kid, look=-1.0)
        mh = 700
        mu = mh / 90.0
        person(c, 'man', mx, rim + 24 * mu, mh, T, legs='sit', facing=0.4, expr='tender', lhand=(10, -26), rhand=(28, -42),
               hold=hold_man, look=-1.0)


def sh_fold(c, lt, dur, T):
    cam = vcam(lt, dur, (610, 1360, 1.15), (610, 1330, 1.42), 'lin', 0.4, 8)
    fold_scene(c, lt, T, cam)
    K.vvignette(c, 0.3)


# --- shot 6: teen Rika at the desk, memory bubble
def room_bg(c, cam, T, window=False):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#2a3745', '#3d4d5a', '#4a5a66'])))
    with vlayer(c, cam, 0.4):
        for k in range(9):
            glow(c, 40 + k * 135, 270 + 40 * math.sin(k * 1.3), 70, '#ffd9a0', 0.4 + 0.1 * math.sin(T * 1.7 + k))
        for k, col in enumerate(('#3d5a73', '#7d5a46', '#4a6b5a', '#8a6a4a', '#52456b')):
            bh = 240 + 110 * hash01(k, 7)
            c.drawRect(skia.Rect.MakeXYWH(700 + k * 105, 900 - bh, 86, bh), fillp(col, 0.45, blur=8))


def desk_front(c, cam, T, top=1700):
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, top, 1500, 2800), fillp(None, 1, shader=lin(0, top, 0, top + 400, ['#8a5a36', '#5a3822'])))
        c.drawRect(skia.Rect.MakeLTRB(-400, top, 1500, top + 12), fillp('#b98a5a'))


def sh_memory(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 1010, 1.0), (560, 990, 1.1), 'lin', 0.4, 9)
    room_bg(c, cam, T)
    with vlayer(c, cam, 0.8):
        glow(c, 900, 700, 520, '#ffd28a', 0.35)
    with vlayer(c, cam, 1.0):
        h = 1180

        def hold(c_, hands, u_):
            if len(hands) == 2 and hands[0] and hands[1]:
                mx_, my_ = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2
                crane(c_, mx_ + 6, my_ - 50, 0.85, wing=0.1)
                for hx, hy in hands:
                    c_.drawCircle(hx, hy, 3.0 * u_, fillp(CAST['teen']['skin']))
                    c_.drawCircle(hx, hy, 3.0 * u_, strokep(INK, 4))
        person(c, 'teen', 430, 1960, h, T, facing=0.75, expr='thinking', tilt=-4, lhand=(-2, -42), rhand=(9, -44), hold=hold, look=0.4)
    desk_front(c, cam, T, 1720)
    # tinted memory bubble (the folding on the fountain rim)
    ba = ease(ramp(lt, 0.25, 0.8)) * (1 - ease(ramp(lt, dur - 0.5, dur)))
    if ba > 0:
        bx, by, br = 790, 610, 250
        for (dx, dy, rr) in ((-215, 300, 16), (-170, 245, 24), (-115, 190, 34)):
            c.drawCircle(bx + dx, by + dy, rr * ba, fillp('#fff4dc', 0.7 * ba))
        c.save()
        c.saveLayerAlpha(None, int(255 * ba))
        p = oval(bx, by, br * (0.8 + 0.2 * ba), br * (0.8 + 0.2 * ba))
        c.clipPath(p, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a2418'))
        c.save()
        c.translate(bx, by)
        c.scale(0.6, 0.6)
        c.translate(-540, -960)
        K_cam = VCam(600, 1450, 1.0)
        fold_scene(c, 1.0 + lt * 0.5, T, K_cam)
        c.restore()
        sepia_layer_fill(c, bx, by, br)
        c.restore()
        c.restore()
        c.drawCircle(bx, by, br * (0.8 + 0.2 * ba), strokep('#fff4dc', 9, 0.9 * ba))
    K.vvignette(c, 0.4)


def sepia_layer_fill(c, bx, by, br):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#e8b878', 0.30))
    p = skia.Paint(AntiAlias=True)
    p.setShader(rad(bx, by, br, [hexc('#ffe6b8', 0), hexc('#ffe6b8', 0), hexc('#e8b878', 0.55)], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeWH(VW, VH), p)


# --- shot 7: grandfather, bike, crane, he leaves
GP_H = 600


def lane(w):
    return lerp(GY, YN, w), lerp(0.9, 1.0, w)


def sh_handoff(c, lt, dur, T):
    cam = vcam(lt, dur, (780, 1420, 1.0), (650, 1420, 1.1), 'lin', 0.4, 10)
    park_bg(c, cam, T)
    kid_x = 770
    # stranger path
    w = ease(ramp(lt, 0.0, 0.5))
    if lt < 1.5:
        sx, w_ = lerp(790, 870, ease(ramp(lt, 0.0, 0.5))), 1 - ease(ramp(lt, 0.0, 0.5))
        w_ = 1 - w_
    else:
        w_ = 1.0
    with vlayer(c, cam, 1.0):
        # the bike is righted by the stranger (0.5 .. 1.3 s)
        rr = 0.34 * (1 - ease(ramp(lt, 0.5, 1.35)))
        draw_bike(c, XB_HIT + 115, rr, XB_HIT / RW, XB_HIT / 55.0)
        c.drawOval(skia.Rect.MakeLTRB(XB_HIT - 120, GY + 4, XB_HIT + 270, GY + 28), fillp('#000000', 0.16))
        # --- stranger
        crane_given = lt > 2.45
        # positions: 0-0.5 walk to the bike, 0.5-1.4 lift, 1.4-2.1 walk back, 2.1-2.8 kneel, 2.8+ leave
        if lt < 0.5:
            x, ww = lerp(470, 900, ease(lt / 0.5)), ease(lt / 0.5)
            pose = dict(legs='walk', phase=man_walk_phase(x))
        elif lt < 1.4:
            x, ww = 900, 1.0
            pose = dict(legs='stand')
        elif lt < 2.1:
            k_ = ease((lt - 1.4) / 0.7)
            x, ww = lerp(900, 470, k_), 1 - k_
            pose = dict(legs='walk', phase=man_walk_phase(x) + lt * 3, flip=True)
        elif lt < 2.85:
            x, ww = 470, 0.0
            pose = dict(legs='kneel')
        else:
            k_ = (lt - 2.85)
            x, ww = 470 - 175 * k_ * (0.4 + 0.6 * ease(k_ / 1.0)), 0.0
            pose = dict(legs='walk', phase=-x * 2 * math.pi / 277.0 * 640 / MAN_H, flip=True)
        yy, sc = lane(ww)
        mh = MAN_H * sc

        def hold(c_, hands, u_):
            if crane_given is False and 2.1 < lt < 2.45 and hands and hands[1]:
                hx, hy = hands[1]
                crane(c_, hx + 6, hy - 6, 0.17)
            man_bag(c_, hands, u_)
        st = dict(facing=0.5, expr='happy' if lt > 1.8 else 'tender', lhand=(-12, -29), rhand=(14, -31), hold=hold, look=-0.2)
        if lt < 0.5 or lt >= 2.85:
            pass
        if 0.5 <= lt < 1.4:
            u_ = mh / 90.0
            seat = (XB_HIT + 115 - 150, GY - 236 - lerp(0, 0, 0))
            seat_y = GY - 236 + 0
            st['rhand'] = ((seat[0] - x) / u_, (seat_y - yy) / u_)
            st['lhand'] = (st['rhand'][0] - 3, st['rhand'][1] + 4)
            st['hold'] = None
        if 2.1 <= lt < 2.85:
            st['rhand'] = (28, -30 + 6 * math.sin(lt * 4))
            st['lhand'] = (-8, -22)
        if lt >= 2.85:
            st['facing'] = 0.9
            st['expr'] = 'tender'
        st.update({k: v for k, v in pose.items() if k != 'phase'})
        if 'phase' in pose:
            st['phase'] = pose['phase']
        if lt >= 2.85 or (1.4 <= lt < 2.1):
            st['flip'] = (lt >= 2.85) or (1.4 <= lt < 2.1 and False)
        if lt < 1.4 and lt >= 0.5:
            st['flip'] = False
        person(c, 'man', x, yy, mh, T, **st)
        # --- Rika
        hold_crane = lt > 2.45
        def hold_k(c_, hands, u_):
            if hold_crane and len(hands) == 2 and hands[0] and hands[1]:
                mx_, my_ = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2
                crane(c_, mx_, my_ - 18, 0.34 * ease(ramp(lt, 2.45, 2.9)) + 0.01)
                for hx, hy in hands:
                    c_.drawCircle(hx, hy, 3.0 * u_, fillp(CAST['kid']['skin']))
                    c_.drawCircle(hx, hy, 3.0 * u_, strokep(INK, 4))
        if hold_crane:
            hh = dict(lhand=(8, -36), rhand=(12, -35))
        else:
            hh = None
        kid_sit(c, kid_x, YN, KID_H, T, d=-1, bruise=0.9, expr='tender' if lt > 1.0 else 'sad', hands=hh, hold=hold_k)
        # --- grandfather arrives from the right (near lane, in front of the wall)
        gx = lerp(1450, 1000, ease(ramp(lt, 0.0, 1.3)))
        gmoving = lt < 1.3
        person(c, 'grandpa', gx, YN + 6, GP_H, T, legs='walk' if gmoving else 'stand', phase=-gx * 2 * math.pi / 277.0 * 640 / GP_H, flip=True,
               facing=0.5, expr='concerned' if lt < 2.4 else 'tender', lhand=(-12, -29), rhand=(14, -31), look=-0.3)
    K.vvignette(c, 0.32)


# --- shot 8: teen Rika reads (close), shot 9: crane to her chest by the window
def sh_reading(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 1000, 1.0), (540, 975, 1.1), 'lin', 0.3, 11)
    room_bg(c, cam, T)
    with vlayer(c, cam, 0.8):
        glow(c, 950, 650, 560, '#ffd28a', 0.3)
    with vlayer(c, cam, 1.0):
        h = 1700
        u = h / 90.0

        def hold(c_, hands, u_):
            # the unfolded paper seen from behind (blank back side) held in both hands, below her eyes
            cx_, cy_ = 0, -34 * u_
            c_.save()
            c_.translate(cx_, cy_)
            c_.rotate(-3 + 1.5 * math.sin(T * 1.3))
            p = rrect(-250, -130, 500, 520, 8)
            c_.drawPath(p, fillp('#000000', 0.2, blur=16))
            draw(c_, p, PAPER, '#8d8574', 4)
            c_.drawLine(-250, 130, 250, 130, strokep('#c6bca6', 3, 0.7))
            c_.drawLine(0, -130, 0, 390, strokep('#c6bca6', 3, 0.5))
            c_.restore()
            if len(hands) == 2 and hands[0] and hands[1]:
                for hx, hy in hands:
                    c_.drawCircle(hx, hy, 3.0 * u_, fillp(CAST['teen']['skin']))
                    c_.drawCircle(hx, hy, 3.0 * u_, strokep(INK, 7))
        person(c, 'teen', 540, 2330, h, T, facing=0.0, expr='sad', tears=True, nod=0.55, look=-1.6, tilt=-2,
               lhand=(-13.5, -34), rhand=(13.5, -34), hold=hold, noblink=False)
    K.vvignette(c, 0.45)


def sh_chest(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 1010, 1.0), (545, 980, 1.12), 'lin', 0.3, 12)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#3a4756', '#59697a', '#6b7d8a'])))
    with vlayer(c, cam, 0.7):
        # window (plain panes, no text) with bright sky and light shaft across the room
        c.drawPath(poly([(60, 380), (470, 380), (1100, 1500), (300, 1500)]), fillp('#fff0c4', 0.16))
        draw(c, rrect(40, 330, 420, 620, 12), '#fdf4d8', INK, 6)
        c.drawRect(skia.Rect.MakeLTRB(60, 350, 440, 930), fillp(None, 1, shader=lin(0, 350, 0, 930, ['#cfe9f7', '#fdf2cf'])))
        c.drawLine(250, 350, 250, 930, strokep('#fdf4d8', 14))
        c.drawLine(60, 640, 440, 640, strokep('#fdf4d8', 14))
        glow(c, 250, 640, 520, '#fff2c4', 0.55)
    with vlayer(c, cam, 1.0):
        h = 1300

        def hold(c_, hands, u_):
            if len(hands) == 2 and hands[0] and hands[1]:
                mx_, my_ = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2
                crane(c_, mx_, my_ - 70, 1.05, wing=0.0)
                for hx, hy in hands:
                    c_.drawCircle(hx, hy, 3.0 * u_, fillp(CAST['teen']['skin']))
                    c_.drawCircle(hx, hy, 3.0 * u_, strokep(INK, 6))
        person(c, 'teen', 640, 2010, h, T, facing=-0.7, expr='tender', tear=True, tilt=-3, lhand=(-3, -40), rhand=(8, -44), hold=hold,
               look=0.5)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 900, 0, [hexc('#ffe9b0', 0.22), hexc('#ffe9b0', 0)])))
    K.vvignette(c, 0.4)


# --- shot 10: loop (matches shot 1)
def sh_open(c, lt, dur, T):
    cam = cam_desk(lt, 5.3, 1.0, 1.1)
    flick = 1 + 0.015 * math.sin(T * 2.3)
    desk_set(c, cam, T, flick)
    with vlayer(c, cam, 1.0):
        u = lerp(U_OPEN, 1.0, ease(ramp(lt, 0.0, 4.4)))
        desk_hands(c, T, u, lt)
    K.vvignette(c, 0.42)


def sh_loop(c, lt, dur, T):
    cam = VCam(DESK_C[0], DESK_C[1], lerp(0.84, 1.0, ease_in(lt / dur) ** 0.6 if False else ease(lt / dur)))
    desk_set(c, cam, T, 1 + 0.015 * math.sin(0.0))
    with vlayer(c, cam, 1.0):
        u = lerp(0.0, U_OPEN, ease_in(ramp(lt, dur * 0.35, dur)))
        desk_hands(c, T, u, lt)
    K.vvignette(c, 0.42)


SHOTS = [
    (0.0, 5.3, sh_open), (5.3, 11.0, sh_crash), (11.0, 14.1, sh_stranger), (14.1, 16.0, sh_kneel),
    (16.0, 18.4, sh_fountain), (18.4, 20.4, sh_phone), (20.4, 22.3, sh_fold), (22.3, 26.6, sh_memory),
    (26.6, 30.4, sh_handoff), (30.4, 32.5, sh_reading), (32.5, 35.4, sh_chest), (35.4, 999, sh_loop),
]


def frame(c, T):
    for a, b, fn in SHOTS:
        if a <= T < b:
            break
    b = min(b, TOTAL)
    c.save()
    fn(c, T - a, b - a, T)
    c.restore()
    K.draw_true_story(c, T)
    draw_hook(c, T)
    K.draw_caption(c, V.caps, T, COLORS)


# ------------------------------------------------------------------ audio
CUTS = [s[0] for s in SHOTS[1:]]


def sfx(n):
    from scipy.signal import lfilter, butter
    SR = K.SR
    rng = np.random.default_rng(52)
    fx = np.zeros(n)
    t_ = lambda d: np.arange(int(d * SR)) / SR

    def lp(x, fc):
        a = np.exp(-2 * np.pi * fc / SR)
        return lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], x))

    def bp(x, lo, hi):
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
        return lfilter(b, a, x)

    def hp(x, fc):
        b, a = butter(2, fc / (SR / 2), 'high')
        return lfilter(b, a, x)

    def fade(x, fi=0.3, fo=0.3):
        x = x.copy()
        a, b = int(fi * SR), int(fo * SR)
        if a:
            x[:a] *= np.linspace(0, 1, a)
        if b:
            x[-b:] *= np.linspace(1, 0, b)
        return x

    def whoosh(d=0.3):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * 0.045

    def roll(d):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 300, 2200) * 0.5 * (0.8 + 0.2 * np.sin(2 * np.pi * 6.5 * t))
        tick = np.sin(2 * np.pi * 26 * t) > 0.97
        return (x / np.abs(x).max() * 0.07 + tick * 0.01)

    def skid(d=0.38):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 900, 5200) * np.exp(-t * 4.5)
        return x / np.abs(x).max() * 0.6

    def thud(g=0.6):
        t = t_(0.5)
        return (np.sin(2 * np.pi * 66 * t) * np.exp(-t * 13) * g + lp(rng.standard_normal(len(t)), 420) * np.exp(-t * 20) * 0.5 * g)

    def clatter():
        t = t_(0.9)
        s = np.zeros(len(t))
        for f0, dk in ((920, 9), (1460, 11), (2230, 14), (3110, 18)):
            s += np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6)) * np.exp(-t * dk)
        s *= 0.14
        s += bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 30) * 0.35
        return s

    def step(g=0.22):
        t = t_(0.07)
        return lp(rng.standard_normal(len(t)), 1100) * np.exp(-t * 55) * g

    def water(d):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 700, 6500)
        x = x * (0.7 + 0.3 * lp(rng.standard_normal(len(t)), 9) / (np.abs(lp(rng.standard_normal(len(t)), 9)).max() + 1e-9))
        return x / np.abs(x).max()

    def drip():
        t = t_(0.18)
        f = 900 + 1500 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * 0.1

    def crinkle(d=0.28):
        t = t_(d)
        x = hp(rng.standard_normal(len(t)), 2500) * (rng.random(len(t)) > 0.7) * np.exp(-t * 7)
        return lp(x, 9000) * 0.5

    def chirp(f0=3200, d=0.13):
        t = t_(d)
        ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.45 * np.sin(np.pi * t / d))) / SR
        return np.sin(ph) * np.sin(np.pi * t / d) ** 1.5 * 0.05

    def chime(g=0.055):
        t = t_(1.8)
        s = np.zeros_like(t)
        for f0, t0 in ((784.0, 0.0), (1046.5, 0.14), (1318.5, 0.28)):
            tt = np.clip(t - t0, 0, None)
            s += np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 3.2) * (t >= t0)
        return s * g

    # room tone / air under everything (quiet)
    amb = lp(rng.standard_normal(int((TOTAL + 1) * SR)), 240)
    amb = amb / np.abs(amb).max() * 0.016
    fx += amb[:n]
    for tc in CUTS:
        K.place(fx, whoosh(), tc - 0.15, 1.0)
    # shot 1: paper crinkles as she unfolds
    for t0, g in ((0.35, 0.8), (1.1, 0.7), (1.9, 0.9), (2.7, 0.7), (3.5, 0.6), (4.2, 0.5)):
        K.place(fx, crinkle(), t0, g)
    # shot 2: birds, rolling bike, skid + thud + clatter
    for t0 in (5.5, 6.9, 9.6, 12.5, 14.3):
        K.place(fx, chirp(3000 + 400 * rng.random()), t0, 1.0)
        K.place(fx, chirp(3500 + 300 * rng.random()), t0 + 0.2, 0.8)
    K.place(fx, fade(roll(2.7), 0.4, 0.15), 5.3, 1.0)
    t_hit = 5.3 + T_HIT
    K.place(fx, skid(), t_hit - 0.28, 0.9)
    K.place(fx, thud(0.7), t_hit, 1.0)
    K.place(fx, clatter(), t_hit + 0.05, 0.8)
    K.place(fx, thud(0.45), t_hit + 0.78, 0.9)
    # shot 3: footsteps
    for k in range(4):
        K.place(fx, step(), 11.15 + k * 0.62, 1.0)
    # shot 5: fountain water, rinse drips, paper crinkles; the water runs quietly under the next beats
    K.place(fx, fade(water(7.2), 0.5, 0.8) * 0.035, 15.8, 1.0)
    for k in range(9):
        K.place(fx, drip(), 16.7 + k * 0.23, 0.8)
    for k in range(7):
        K.place(fx, crinkle(0.22), 20.5 + k * 0.26, 0.9)
    # memory + handoff chimes, soft tail chime
    K.place(fx, chime(0.05), 22.35, 1.0)
    K.place(fx, step(0.14), 26.9, 1.0)
    K.place(fx, crinkle(0.2), 28.9, 0.8)
    K.place(fx, chime(0.05), 29.1, 1.0)
    for k in range(5):
        K.place(fx, step(0.16), 29.6 + k * 0.6, 1.0)
    K.place(fx, chime(0.045), 35.5, 1.0)
    K.place(fx, crinkle(0.3), 40.2, 0.9)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    B = 10 / 3
    # tender open (0-6.7), suspense for the crash + stranger (to 16.7), lift for the fountain/folding, tender memory,
    # resolve from line 9 to the end
    segs = [(0.0, 2 * B), (16 * B, 19 * B), (20 * B, 22 * B), (4 * B, 7 * B), (41 * B, None)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=1.0)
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
        ps = K.stills(frame, [float(t) for t in sys.argv[2:]], os.path.join(WORK, 'frames'))
        K.contact(ps, os.path.join(WORK, 'contact_%s.png' % sys.argv[2]))
        print('\n'.join(ps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=2, tmpdir=WORK)
        print('rendered', OUT_MP4)
