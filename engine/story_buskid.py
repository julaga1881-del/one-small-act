"""Short: "Bus Kid and the Bench People" (2026-12-bus-kid). A girl waits for her school bus in the dirt at the end of a
teachers' driveway; they order her a bench; notes, a little free library and a picture book follow.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_buskid.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story", captions, the girl's three verbatim note sentences,
"The Bench People" sign-off and the book title "The Adventures of Bus Kid". No names, dates, timestamps, logos or numbers.
"""
import os, sys, math, json
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person, gesture
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-bus-kid')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-bus-kid-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/88bd80a1-c5c5-55a2-8ab7-4886c61799b2/scratchpad/buskid/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav (44.803 s) matches timing.json (onsets re-measured: within 20 ms). Tail so the video is 45.0 s:
# 45.0 s = 13.5 bars, which keeps the music loop beat-aligned (end of the track's tender section -> its suspense start).
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=45.0 - 44.803083)
TOTAL, NF = V.total, V.nf
# line 2's caption chunks: snap to the measured phrase onsets (5.67 / 7.42 / 8.62 s)
_FIX = {'No sidewalk.': 7.38, 'Just the end of': 8.58, 'their driveway.': 9.25}
for _i, _cp in enumerate(V.caps):
    if _cp['text'] in _FIX:
        _cp['start'] = _FIX[_cp['text']]
        V.caps[_i - 1]['end'] = _cp['start']
for _i in range(len(V.caps) - 1):
    V.caps[_i]['end'] = min(V.caps[_i]['end'], V.caps[_i + 1]['start'])
    V.caps[_i + 1]['start'] = max(V.caps[_i + 1]['start'], V.caps[_i]['end'])
COLORS = {'NARRATOR': '#ffffff', 'MAREN': '#ffd6e6', 'BUSKID': '#fff0a6'}
FONT_SERIF_IT = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
FONT_BLACK = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'

# ------------------------------------------------------------------ cast
CAST = {
    'girl': dict(name='girl', skin='#d9a878', hair='pony', hair_col='#3a2618', top='tee', top_col='#e0703a', pants='#3c5378',
                 shoes='#f4f4f4', seed=21),
    'maren': dict(name='maren', skin='#f0c8a4', hair='long', hair_col='#8a5a3a', top='cardigan', top_col='#c0645a',
                  inner_col='#f1e6cc', pants='#3b3a4f', shoes='#5a2e2e', seed=22),
    'david': dict(name='david', skin='#eac29c', hair='short', hair_col='#5a4636', glasses=True, top='tee', top_col='#a9c6dc',
                  pants='#a9c6dc', shoes='#3a2a20', seed=23),
    'kid1': dict(name='kid1', skin='#8a5a3c', hair='short', hair_col='#1f1712', top='tee', top_col='#3f7fd0', pants='#4a4a52',
                 shoes='#f2f2f2', seed=24),
    'kid2': dict(name='kid2', skin='#f3cba8', hair='bunches', hair_col='#c9963a', top='tee', top_col='#6fbf5a', pants='#3f5a80',
                 shoes='#d23b6a', seed=25),
}
BP_COL = '#6a4fa0'
rig.EXPR['glum'] = (9, 0.1, 'side', 'flat')   # waiting in the dirt: flat mouth, eyes down the road
SPK = {'maren': 'MAREN', 'girl': 'BUSKID'}
PAPER = '#fbfaf4'


def person(c, who, x, y, h, T, gest='rhand', **st):
    s = CAST[who]
    spk = SPK.get(who)
    if spk:
        st.setdefault('mouth', V.mouth(spk, T))
        if V.speaking(spk, T) and gest and not st.get('nogest'):
            gx, gy = gesture(T, s.get('seed', 0))
            hx, hy = st.get(gest, (15, -31) if gest == 'rhand' else (-15, -31))
            st[gest] = (hx + gx, hy + gy)
    draw_person(c, s, x, y, h, st, T)


# ------------------------------------------------------------------ the girl (always with her backpack)
def backpack(c, x, y, u, d, sw):
    """drawn behind the body; d = facing side (+1 right, -1 left); front view when d == 0"""
    c.save()
    c.translate(x, y)
    if d == 0:
        draw(c, rrect(-15 * u, -58 * u, 30 * u, 33 * u, 6 * u), shade(BP_COL, -0.1), INK, sw)
    else:
        bx = -d * 13 * u
        draw(c, rrect(bx - 9.5 * u, -59 * u, 19 * u, 33 * u, 6 * u), BP_COL, INK, sw)
        draw(c, rrect(bx - d * 3 * u - 6 * u, -42 * u, 12 * u, 11 * u, 3 * u), shade(BP_COL, -0.18), INK, sw * 0.7)
        c.drawArc(skia.Rect.MakeLTRB(bx - 4 * u, -63 * u, bx + 4 * u, -56 * u), 180, 180, False, strokep(INK, sw * 0.8))
    c.restore()


def straps(c, x, y, u, d, sw):
    c.save()
    c.translate(x, y)
    if d == 0:
        for s in (-1, 1):
            c.drawLine(s * 7 * u, -57 * u, s * 8.5 * u, -36 * u, strokep(INK, 2.6 * u + sw))
            c.drawLine(s * 7 * u, -57 * u, s * 8.5 * u, -36 * u, strokep(shade(BP_COL, 0.1), 2.6 * u))
    else:
        c.drawLine(-d * 4 * u, -57.5 * u, -d * 7.5 * u, -35 * u, strokep(INK, 2.6 * u + sw))
        c.drawLine(-d * 4 * u, -57.5 * u, -d * 7.5 * u, -35 * u, strokep(shade(BP_COL, 0.1), 2.6 * u))
    c.restore()


def _leg(c, pts, u, sw, col):
    p = poly(pts, close=False)
    c.drawPath(p, strokep(INK, 4.2 * u + sw * 1.6))
    c.drawPath(p, strokep(col, 4.2 * u))


def _shoe(c, fx, fy, u, d, sw, col=None):
    draw(c, oval(fx + 1.5 * u * d, fy - 0.8 * u, 4.2 * u, 2.3 * u), col or CAST['girl']['shoes'], INK, sw * 0.8)


def _hand(c, x, y, u, sw, skin):
    c.drawCircle(x, y, 3.0 * u, fillp(skin))
    c.drawCircle(x, y, 3.0 * u, strokep(INK, sw * 0.8))


def girl(c, x, y, h, T, d=1, **st):
    """standing / walking / jumping girl, feet at (x, y)"""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    fd = 0 if abs(st.get('facing', 0.6 * d)) < 0.2 else d
    st.setdefault('facing', 0.6 * d)
    backpack(c, x, y, u, fd, sw)
    person(c, 'girl', x, y, h, T, gest=None, **st)
    straps(c, x, y, u, fd, sw)


def girl_ground(c, x, yg, h, T, d=-1, expr='neutral', **st):
    """sitting on the bare ground, knees up, arms around the knees; hips at (x, yg)"""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    y0 = yg + 24 * u
    c.drawOval(skia.Rect.MakeLTRB(x - 16 * u + d * 8 * u, yg - 3 * u, x + 16 * u + d * 8 * u, yg + 3 * u), fillp('#000000', 0.22))
    backpack(c, x, y0, u, d, sw)
    hx, hy = d * 10, -41
    # rig's ponytail sits behind a right-facing head: mirror the body when she faces left
    fl = d < 0
    person(c, 'girl', x, y0, h, T, gest=None, legs='none', shadow=False, facing=0.75 * d, expr=expr, flip=fl,
           lhand=(abs(hx), hy), rhand=None, **st)   # far arm hidden behind the knees
    straps(c, x, y0, u, d, sw)
    for s in (-1, 1):
        hip = (x + s * 4 * u, yg - 1 * u)
        knee = (x + d * 10 * u + s * 2 * u, yg - 16 * u)
        foot = (x + d * 19 * u + s * 3 * u, yg - 1 * u)
        _leg(c, [hip, knee, foot], u, sw, CAST['girl']['pants'])
        _shoe(c, foot[0], foot[1] + 0.8 * u, u, d, sw)
    _hand(c, x + hx * u, y0 + hy * u, u, sw, CAST['girl']['skin'])


def girl_bench(c, x, seat_y, h, T, d=1, swing=1.0, expr='happy', book=False, **st):
    """sitting on a bench seat (hips at seat_y), legs dangling and swinging"""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    y0 = seat_y + 24 * u
    backpack(c, x, y0, u, 0, sw)
    if book:
        st.setdefault('lhand', (-6, -38))
        st.setdefault('rhand', (6, -38))
    else:
        st.setdefault('lhand', (-15, -27))
        st.setdefault('rhand', (15, -27))
    person(c, 'girl', x, y0, h, T, gest=None, legs='none', shadow=False, facing=0.25 * d, expr=expr, **st)
    straps(c, x, y0, u, 0, sw)
    for s in (-1, 1):
        hip = (x + s * 5 * u, seat_y)
        knee = (x + s * 6.5 * u + d * 2 * u, seat_y + 2 * u)
        a = swing * (0.32 * math.sin(T * 4.6 + s * 1.3)) + 0.05 * s
        foot = (knee[0] + 17 * u * math.sin(a), knee[1] + 17 * u * math.cos(a))
        _leg(c, [hip, knee, foot], u, sw, CAST['girl']['pants'])
        _shoe(c, foot[0], foot[1] + 0.8 * u, u, s if s else 1, sw)
    if book:
        bx, by = x, y0 - 40 * u
        draw(c, rrect(bx - 11 * u, by - 7 * u, 22 * u, 14 * u, 1.5 * u), '#f2c14e', INK, sw * 0.8)
        c.drawLine(bx, by - 7 * u, bx, by + 7 * u, strokep(INK, sw * 0.6))
        for s in (-1, 1):
            _hand(c, x + s * 9 * u, by + 2 * u, u, sw, CAST['girl']['skin'])


# ------------------------------------------------------------------ props
def bench_front(c, x, yg, w, seat_h, back_h, sw=4.0):
    """simple wooden bench seen from the front; yg = ground line under its legs"""
    wood, dark = '#b07a48', '#7a4e2a'
    for s in (-1, 1):
        lx = x + s * w * 0.4
        draw(c, rect(lx - w * 0.025, yg - seat_h, w * 0.05, seat_h), dark, INK, sw)
        draw(c, rect(lx - w * 0.022, yg - back_h, w * 0.044, back_h - seat_h), dark, INK, sw)
    for k in range(2):
        yy = yg - back_h + k * (back_h - seat_h) * 0.36
        draw(c, rrect(x - w / 2, yy, w, (back_h - seat_h) * 0.26, 4), wood, INK, sw)
        c.drawLine(x - w / 2 + 12, yy + 6, x + w / 2 - 12, yy + 6, strokep(shade(wood, 0.25), 2, 0.6))
    draw(c, rrect(x - w / 2 - 6, yg - seat_h - seat_h * 0.1, w + 12, seat_h * 0.2, 4), shade(wood, 0.08), INK, sw)
    c.drawOval(skia.Rect.MakeLTRB(x - w * 0.55, yg - 6, x + w * 0.55, yg + 8), fillp('#000000', 0.18))


def bench_seat_front(c, x, yg, w, seat_h, sw=4.0):
    """front lip of the seat, drawn over the sitter's hips (legs are drawn after it)"""
    wood = '#b07a48'
    draw(c, rrect(x - w / 2 - 6, yg - seat_h - seat_h * 0.1, w + 12, seat_h * 0.2, 4), shade(wood, 0.08), INK, sw)


def car_side(c, x, y, s, T, col='#3a6a8e', facing=1):
    c.save()
    c.translate(x, y)
    c.scale(s * facing, s)
    c.drawOval(skia.Rect.MakeLTRB(-170, -8, 170, 10), fillp('#000000', 0.25))
    body = smooth_path([(-160, -10), (-150, -50), (-90, -60), (-50, -105), (60, -108), (110, -62), (155, -52), (162, -12),
                        (150, 0), (-150, 0)], True, 0.25)
    draw(c, body, col, INK, 5)
    draw(c, smooth_path([(-40, -98), (52, -100), (92, -64), (-62, -62)], True, 0.2), '#bcd6e6', INK, 4)
    c.drawLine(10, -100, 6, -62, strokep(INK, 5))
    draw(c, oval(152, -36, 9, 7), '#fff6c8', INK, 3)
    draw(c, rect(-160, -34, 12, 10), '#d23b35', INK, 2)
    for wx in (-95, 95):
        draw(c, oval(wx, 0, 30, 30), '#222226', INK, 4)
        for k in range(3):
            ang = T * 14 + k * 2.094
            c.drawLine(wx, 0, wx + math.cos(ang) * 18, math.sin(ang) * 18, strokep('#8a8a90', 3))
    for k in range(4):  # speed lines
        yy = -90 + k * 26
        c.drawLine(-200 - k * 30, yy, -300 - k * 40, yy, strokep('#ffffff', 5, 0.5))
    c.restore()


def bug(c, x, y, s, ang, T, seed=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(ang))
    wig = math.sin(T * 22 + seed) * 0.35
    for k in (-1, 0, 1):
        for sd in (-1, 1):
            c.drawLine(k * 2.4 * s, 0, k * 2.4 * s + (1.5 + wig * sd) * s, sd * 4 * s, strokep('#1a1410', 0.9 * s))
    c.drawOval(skia.Rect.MakeLTRB(-5 * s, -1.8 * s, -1 * s, 1.8 * s), fillp('#1a1410'))
    c.drawOval(skia.Rect.MakeLTRB(-1.2 * s, -1.4 * s, 2 * s, 1.4 * s), fillp('#1a1410'))
    c.drawCircle(3.4 * s, 0, 1.5 * s, fillp('#1a1410'))
    c.restore()


def bushes_row(c, y, x0, x1, step, r, col, seed=0):
    for k in range(int((x1 - x0) / step) + 1):
        x = x0 + k * step + (hash01(k, seed) - 0.5) * step * 0.4
        rr = r * (0.75 + 0.5 * hash01(k, seed + 1))
        c.drawCircle(x, y - rr * 0.6, rr, fillp(shade(col, -0.12)))
        c.drawCircle(x - rr * 0.25, y - rr * 0.8, rr * 0.8, fillp(col))
        c.drawCircle(x - rr * 0.35, y - rr * 1.05, rr * 0.35, fillp(shade(col, 0.15), 0.8))


def pebbles(c, x0, x1, y0, y1, n, seed=0):
    for k in range(n):
        x = x0 + (x1 - x0) * hash01(k, seed)
        y = y0 + (y1 - y0) * hash01(k, seed + 7)
        r = 2 + 5 * hash01(k, seed + 3)
        c.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 0.6, x + r, y + r * 0.6), fillp(('#7a5a3c', '#c2a27a', '#8e6c4a')[k % 3], 0.9))


def tuft(c, x, y, s, col='#5f7f3e'):
    for k in (-1, 0, 1):
        c.drawLine(x, y, x + k * 6 * s, y - (12 + 4 * (k == 0)) * s, strokep(col, 2.4 * s))


def library_box(c, x, yg, s=1.0, sw=4.0):
    """plain painted little free library on a post: no words, no characters, no logos"""
    post_h, bw, bh = 300 * s, 210 * s, 220 * s
    top = yg - post_h
    draw(c, rect(x - 14 * s, top, 28 * s, post_h), '#7a5a3c', INK, sw)
    draw(c, rect(x - bw / 2, top - bh, bw, bh), '#4f9a8a', INK, sw)
    draw(c, poly([(x - bw / 2 - 22 * s, top - bh + 4 * s), (x, top - bh - 90 * s), (x + bw / 2 + 22 * s, top - bh + 4 * s)]),
         '#c0645a', INK, sw)
    gx, gy, gw, gh = x - bw / 2 + 22 * s, top - bh + 24 * s, bw - 44 * s, bh - 48 * s
    draw(c, rect(gx, gy, gw, gh), '#2e4a52', '#f4f1ea', 6 * s)
    cols = ['#e2668d', '#f2c14e', '#3f7fd0', '#6fbf5a', '#e8743a', '#9a6ad0', '#3fb3a8']
    for row in range(2):
        yb = gy + gh * (0.48 + row * 0.5) - 4 * s
        bx = gx + 8 * s
        k = row * 3
        while bx < gx + gw - 22 * s:
            wdt = (12 + 8 * hash01(k, 5)) * s
            ht = gh * (0.32 + 0.1 * hash01(k, 6))
            c.drawRect(skia.Rect.MakeXYWH(bx, yb - ht, wdt, ht), fillp(cols[k % len(cols)]))
            c.drawRect(skia.Rect.MakeXYWH(bx, yb - ht, wdt, ht), strokep(INK, 1.5 * s))
            bx += wdt + 3 * s
            k += 1
        c.drawLine(gx, yb, gx + gw, yb, strokep('#f4f1ea', 4 * s))
    c.drawPath(poly([(gx + 6 * s, gy + 6 * s), (gx + gw * 0.4, gy + 6 * s), (gx + 6 * s, gy + gh * 0.5)]), fillp('#ffffff', 0.12))
    c.drawCircle(gx + gw - 10 * s, gy + gh / 2, 5 * s, fillp('#e8d6a0'))


# ------------------------------------------------------------------ driveway world (home-camera POV)
GY = 1062          # ground line where she sits (driveway end / road edge)
GIRL_X, GIRL_H = 800, 440
BENCH_X, BENCH_W, BENCH_SEAT, BENCH_BACK = 800, 330, 118, 250


def drive_world(c, T, bench=False, actors=None, car_x=None):
    c.drawRect(skia.Rect.MakeLTRB(-600, -400, 1700, 620), fillp(None, 1, shader=lin(0, -400, 0, 620, ['#bcd8ea', '#eef2e6'])))
    c.drawRect(skia.Rect.MakeLTRB(-600, 600, 1700, 860), fillp('#9bb46a'))
    bushes_row(c, 690, -600, 1700, 120, 70, '#5d7f4a', 3)
    bushes_row(c, 760, -560, 1700, 160, 46, '#6f8f52', 9)
    # road (no sidewalk), faded centre dashes
    c.drawRect(skia.Rect.MakeLTRB(-600, 850, 1700, 1012), fillp('#6d6f73'))
    c.drawLine(-600, 853, 1700, 853, strokep('#8a8c8e', 6))
    for k in range(-4, 12):
        c.drawRect(skia.Rect.MakeXYWH(k * 170 + 20, 926, 90, 7), fillp('#e8dfa8', 0.75))
    if car_x is not None:
        car_side(c, car_x, 1000, 2.35, T, '#3a6a8e', 1)
    # bare dirt shoulder + near grass
    dirt = smooth_path([(-600, 1008), (300, 1010), (900, 1008), (1700, 1010), (1700, 1092), (1100, 1102), (900, 1118), (620, 1112),
                        (300, 1096), (-600, 1098)], True, 0.3)
    c.drawRect(skia.Rect.MakeLTRB(-600, 1080, 1700, 2300), fillp(None, 1, shader=lin(0, 1080, 0, 2000, ['#8fa964', '#728f4c'])))
    c.drawPath(dirt, fillp('#a2805a'))
    c.drawOval(skia.Rect.MakeLTRB(620, 1016, 1010, 1124), fillp('#9a7650'))
    pebbles(c, -500, 1600, 1016, 1100, 70, 2)
    for k in range(26):
        tuft(c, -500 + k * 85 + 30 * hash01(k, 4), 1100 + 40 * hash01(k, 5), 1.4)
    # concrete driveway running toward the house (behind the camera)
    dw = poly([(445, 1010), (640, 1010), (1020, 2300), (40, 2300)])
    c.drawPath(dw, fillp(None, 1, shader=lin(0, 1010, 0, 1900, ['#bdb8ae', '#d4d0c6'])))
    c.drawPath(dw, strokep('#8a867c', 3))
    for yy in (1160, 1400, 1760):
        f = (yy - 1010) / 1290
        c.drawLine(lerp(445, 40, f), yy, lerp(640, 1020, f), yy, strokep('#a29d92', 3))
    # foreground shrub, bottom right
    c.drawCircle(1090, 1560, 150, fillp('#4f6f3c'))
    c.drawCircle(1010, 1640, 110, fillp('#5d7f4a'))
    if bench:
        bench_front(c, BENCH_X, GY, BENCH_W, BENCH_SEAT, BENCH_BACK, 4)
    if actors:
        actors(c)


_scan_img = None
_barrel = {}


def scanlines():
    global _scan_img
    if _scan_img is None:
        a = np.zeros((VH, VW, 4), np.uint8)
        a[::5, :, 3] = 20
        a[1::5, :, 3] = 8
        _scan_img = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)
    return _scan_img


def barrel_idx(k):
    key = round(k, 3)
    if key not in _barrel:
        yy, xx = np.mgrid[0:VH, 0:VW].astype(np.float64)
        R = math.hypot(VW / 2, VH / 2)
        dx, dy = (xx - VW / 2) / R, (yy - VH / 2) / R
        s = (1 + key * (dx * dx + dy * dy)) / (1 + key)
        sx = np.clip(np.round(VW / 2 + dx * s * R), 0, VW - 1).astype(np.int64)
        sy = np.clip(np.round(VH / 2 + dy * s * R), 0, VH - 1).astype(np.int64)
        _barrel[key] = (sy * VW + sx).ravel().astype(np.int32)
    return _barrel[key]


def cam_tint(c, r, amt):
    """grey-green home-camera grade inside rect r"""
    if amt <= 0:
        return
    p = skia.Paint()
    p.setColor(hexc('#808080', 0.28 * amt))
    p.setBlendMode(skia.BlendMode.kSaturation)
    c.drawRect(r, p)
    p = skia.Paint()
    p.setColor(hexc(mix('#ffffff', '#cfdcc6', amt)))
    p.setBlendMode(skia.BlendMode.kMultiply)
    c.drawRect(r, p)
    p = skia.Paint()
    p.setColor(hexc('#22302a', 0.45 * amt))
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawRect(r, p)


def cam_overlay(c, T, amt, r=None, rec=(58, 150)):
    r = r or skia.Rect.MakeWH(VW, VH)
    if amt <= 0:
        return
    c.save()
    c.clipRect(r)
    p = skia.Paint()
    p.setAlphaf(amt)
    c.drawImage(scanlines(), 0, 0, skia.SamplingOptions(), p)
    cx, cy = r.centerX(), r.centerY()
    rr = math.hypot(r.width() / 2, r.height() / 2)
    c.drawRect(r, fillp(None, amt, shader=rad(cx, cy, rr, [hexc('#000000', 0), hexc('#000000', 0.0), hexc('#000000', 0.6)],
                                              [0, 0.55, 1])))
    if rec and (T % 1.2) < 0.8:
        c.drawCircle(r.left() + rec[0], r.top() + rec[1], 13, fillp('#e8322a', 0.9 * amt))
        c.drawCircle(r.left() + rec[0], r.top() + rec[1], 13, strokep('#000000', 2, 0.4 * amt))
    c.restore()


def pov(c, T, cam, amt=1.0, k=0.14, **kw):
    """render the driveway world through the camera into an offscreen, grade, barrel-distort, overlay"""
    off = skia.Surface(VW, VH)
    oc = off.getCanvas()
    oc.clear(hexc('#000000'))
    with vlayer(oc, cam, 1.0):
        drive_world(oc, T, **kw)
    cam_tint(oc, skia.Rect.MakeWH(VW, VH), amt)
    kk = round(k * amt * 100) / 100
    if kk > 0:
        arr = off.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        flat = arr.view(np.uint32).reshape(-1)
        out = flat[barrel_idx(kk)].reshape(VH, VW).view(np.uint8).reshape(VH, VW, 4)
        img = skia.Image.fromarray(np.ascontiguousarray(out), colorType=skia.kRGBA_8888_ColorType)
    else:
        img = off.makeImageSnapshot()
    c.drawImage(img, 0, 0)
    cam_overlay(c, T, amt)


# ------------------------------------------------------------------ hook text
def draw_hook(c, T):
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.9, 2.25)
    sz = 100
    l1, l2a, l2b = 'WHY IS SHE', 'IN THE ', 'DIRT?'
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2a + l2b)
        if max(w1, w2) <= 700 or sz <= 50:
            break
        sz -= 2
    cx, cy = 480, 370
    pulse = 1 + 0.02 * math.sin(T * 7)
    c.save()
    c.translate(cx, cy)
    c.scale(pulse, pulse)
    W = max(w1, w2) + 64
    draw(c, rrect(-W / 2, -sz * 1.22, W, sz * 2.44, 30), '#000000', None, 0, fa=0.45 * a)
    draw_text(c, l1, 0, -sz * 0.12, f, '#ffffff', 'center', '#0b0b0b', 11, a, a)
    x0 = -w2 / 2
    draw_text(c, l2a, x0, sz * 0.98, f, '#ffffff', 'left', '#0b0b0b', 11, a, a)
    draw_text(c, l2b, x0 + f.measureText(l2a), sz * 0.98, f, '#ffd23a', 'left', '#0b0b0b', 11, a, a)
    c.restore()


# ------------------------------------------------------------------ shots  fn(c, lt, dur, T)
def girl_sitting_actor(T):
    return lambda cc: girl_ground(cc, GIRL_X, GY, GIRL_H, T, d=-1, expr='glum')


CAM0 = (690, 975, 1.4)


def sh_hook(c, lt, dur, T):
    cam = vcam(lt, dur, CAM0, (705, 965, 1.5), 'io', 1.0, 0)
    car = None
    if 0.9 < lt < 2.6:
        car = lerp(-800, 2100, (lt - 0.9) / 1.7)
    pov(c, T, cam, 1.0, actors=girl_sitting_actor(T), car_x=car)


def sh_shoes(c, lt, dur, T):
    """low angle at ground level: her shoes in the dirt, bugs, a bus silhouette far down the road"""
    cam = vcam(lt, dur, (540, 1080, 1.0), (580, 1120, 1.1), 'lin', 0.6, 2)
    HZ = 1060
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, HZ, ['#a9cde6', '#eef2e6'])))
    with vlayer(c, cam, 0.35):
        bushes_row(c, HZ + 10, -400, 1500, 110, 60, '#6f8f52', 5)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-400, HZ, 1500, 2400), fillp(None, 1, shader=lin(0, HZ, 0, 1900, ['#b08c62', '#8e6a44'])))
        c.drawPath(poly([(-700, 2400), (420, 2400), (270, HZ), (230, HZ)]), fillp(None, 1, shader=lin(0, HZ, 0, 1900, ['#8a8c90', '#5d5f63'])))
        c.drawPath(poly([(420, 2400), (432, 2400), (271, HZ), (270, HZ)]), fillp('#d9d6cc', 0.6))
        # school-bus silhouette far down the road (front view, no text, no number)
        u = ease_in(ramp(lt, 0.0, dur))
        bs = lerp(0.75, 1.05, u)
        bx, by = 252, HZ + 4
        draw(c, rrect(bx - 50 * bs, by - 82 * bs, 100 * bs, 78 * bs, 12 * bs), '#d9a42a', '#4a3a1a', 3)
        c.drawRect(skia.Rect.MakeXYWH(bx - 40 * bs, by - 72 * bs, 80 * bs, 28 * bs), fillp('#3a3a40', 0.85))
        c.drawRect(skia.Rect.MakeXYWH(bx - 50 * bs, by - 24 * bs, 100 * bs, 8 * bs), fillp('#3a3a40', 0.7))
        for s in (-1, 1):
            c.drawCircle(bx + s * 32 * bs, by - 32 * bs, 6 * bs, fillp('#fff2c0', 0.95))
            c.drawRect(skia.Rect.MakeXYWH(bx + s * 34 * bs - 7 * bs, by - 6 * bs, 14 * bs, 8 * bs), fillp('#222226'))
        pebbles(c, 300, 1400, HZ + 30, 1900, 90, 11)
        for k in range(14):
            tuft(c, 480 + k * 70 + 30 * hash01(k, 9), HZ + 30 + 400 * hash01(k, 8), 2.0, '#6f7f3e')
        girl_ground(c, 720, 1300, 900, T, d=-1, expr='glum', look=0.0)
        # bugs crawling around her shoes
        for k in range(7):
            ph = T * (0.25 + 0.1 * hash01(k, 3)) + hash01(k, 4) * 6
            bx = 540 + 420 * hash01(k, 5) + 60 * math.sin(ph)
            by = 1330 + 180 * hash01(k, 6) + 30 * math.cos(ph * 1.3)
            bug(c, bx, by, 2.4, ph * 1.3 + math.pi / 2, T, k)
    K.vvignette(c, 0.35)


def hospital_room(c, cam, T):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#cfe3dc'))
    with vlayer(c, cam, 0.9):
        c.drawRect(skia.Rect.MakeLTRB(-400, -300, 1500, 1460), fillp(None, 1, shader=lin(0, -300, 0, 1460, ['#d8ebe4', '#bcd6cd'])))
        c.drawRect(skia.Rect.MakeLTRB(-400, 880, 1500, 900), fillp('#a9c4bb'))
        # window with daylight
        draw(c, rect(460, 300, 420, 420), '#bfe0f0', '#f4f4f0', 14)
        c.drawLine(670, 300, 670, 720, strokep('#f4f4f0', 10))
        glow(c, 670, 510, 420, '#fffbe6', 0.35)
        bushes_row(c, 720, 470, 880, 70, 40, '#8fb06a', 2)
        draw(c, rect(410, 270, 80, 480), '#e8d6b0', INK, 3)
        draw(c, rect(850, 270, 80, 480), '#e8d6b0', INK, 3)
        c.drawRect(skia.Rect.MakeLTRB(-400, 1460, 1500, 2400), fillp('#b8c4c0'))
        for k in range(10):
            c.drawLine(-400, 1460 + k * 90, 1500, 1460 + k * 90, strokep('#a8b4b0', 3))
        # IV pole: plain pole and a clear bag, nothing else
        c.drawLine(70, 1560, 70, 600, strokep('#9aa0a6', 10))
        c.drawLine(40, 1560, 100, 1560, strokep('#7a8086', 10))
        c.drawLine(40, 610, 100, 610, strokep('#9aa0a6', 6))
        draw(c, rrect(40, 630, 60, 100, 14), '#eef6fa', '#9aa0a6', 3, fa=0.85)
        c.drawLine(70, 730, 70, 760, strokep('#c8d0d4', 3))
        c.drawPath(smooth_path([(70, 760), (110, 900), (150, 1000)], False), strokep('#d6dde0', 3))


def bed(c, x0, x1, top, floor, T):
    draw(c, rrect(x0, top - 10, x1 - x0, 70, 16), '#f4f4f0', INK, 5)
    draw(c, rect(x0 + 10, top + 60, x1 - x0 - 20, 40), '#9aa0a6', INK, 4)
    for lx in (x0 + 30, x1 - 30):
        c.drawLine(lx, top + 100, lx, floor, strokep('#7a8086', 12))
        c.drawCircle(lx, floor, 14, fillp('#3a3a40'))
    c.drawLine(x1 - 8, top - 60, x1 - 8, top + 60, strokep('#9aa0a6', 12))


def sh_hospital(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 1080, 1.0), (560, 1060, 1.13), 'io', 0.5, 3)
    hospital_room(c, cam, T)
    with vlayer(c, cam, 1.0):
        top, floor = 1180, 1520
        # raised backrest + pillow
        draw(c, poly([(150, top), (230, 760), (330, 760), (330, top)]), '#e4e8ea', INK, 5)
        draw(c, oval(285, 860, 95, 60), '#ffffff', INK, 4)
        bed(c, 130, 760, top, floor, T)
        hd = 640
        u = hd / 90.0
        y0 = top - 6 + 24 * u
        person(c, 'david', 300, y0, hd, T, gest=None, legs='none', shadow=False, facing=0.45, expr='tender', tilt=6,
               nod=0.25, lhand=(-15, -34), rhand=(15, -34))
        # blanket over his lap and legs
        draw(c, smooth_path([(205, top + 30), (215, top - 60), (420, top - 70), (600, top - 50), (700, top - 30), (720, top + 30)], True, 0.35),
             '#9fb8d8', INK, 5)
        c.drawLine(260, top - 40, 680, top - 30, strokep('#ffffff', 4, 0.4))
        # Maren beside the bed, holding the phone so they both see the clip
        hm = 760
        um = hm / 90.0
        mx, my = 830, 1600
        hand = (-24, -52)
        person(c, 'maren', mx, my, hm, T, gest=None, facing=-0.55, expr='tender', nod=0.3, lhand=hand, rhand=(-6, -40))
        hx_, hy_ = mx + hand[0] * um, my + hand[1] * um
        mini_phone(c, hx_ + 40, hy_ - 78, 1.0, T, lt, tilt=-8)
        _hand(c, hx_, hy_, um, 4, CAST['maren']['skin'])   # her hand gripping the phone's lower corner
    K.vvignette(c, 0.3)


def mini_clip(c, x, y, w, h, T, girl_on=True):
    """the home-camera clip (girl sitting in the dirt) shown inside a phone screen at (x, y, w, h)"""
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.translate(x + w / 2, y + h / 2)
    s = w / 620
    c.scale(s, s)
    c.translate(-GIRL_X + 60, -GY + 60)
    drive_world(c, T, actors=girl_sitting_actor(T) if girl_on else None)
    c.restore()
    r = skia.Rect.MakeXYWH(x, y, w, h)
    cam_tint(c, r, 1.0)
    c.save()
    c.clipRect(r)
    for k in range(int(h / 4)):
        c.drawLine(x, y + k * 4, x + w, y + k * 4, strokep('#000000', 1, 0.06))
    c.drawCircle(x + w * 0.08, y + w * 0.08, max(3, w * 0.022), fillp('#e8322a', 0.9 if (T % 1.2) < 0.8 else 0.0))
    c.restore()


def mini_phone(c, x, y, s, T, lt, tilt=0):
    """small phone, screen facing the viewer, showing the camera clip; (x, y) = centre"""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    w, h = 130, 236
    glow(c, 0, 0, 180, '#d9ecff', 0.35)
    draw(c, rrect(-w / 2, -h / 2, w, h, 18), '#1c1d22', INK, 4)
    mini_clip(c, -w / 2 + 8, -h / 2 + 30, w - 16, 120, T)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 8, -h / 2 + 150, w - 16, 70), fillp('#f4f4f0'))
    c.restore()


def cart_icon(c, x, y, s, col='#ffffff'):
    p = strokep(col, 7 * s)
    c.drawPath(poly([(x - 52 * s, y - 34 * s), (x - 36 * s, y - 34 * s), (x - 20 * s, y + 18 * s), (x + 38 * s, y + 18 * s),
                     (x + 50 * s, y - 20 * s), (x - 28 * s, y - 20 * s)], False), p)
    c.drawCircle(x - 14 * s, y + 34 * s, 7 * s, fillp(col))
    c.drawCircle(x + 32 * s, y + 34 * s, 7 * s, fillp(col))


def finger_hand(c, tx, ty, skin, sleeve, press=0.0):
    """hand from the lower right with the index finger extended; fingertip at (tx, ty)"""
    c.save()
    c.translate(tx, ty)
    c.rotate(-32)
    c.scale(1 - 0.04 * press, 1 - 0.04 * press)
    c.drawLine(40, 300, 70, 1200, strokep(INK, 190))
    c.drawLine(40, 300, 70, 1200, strokep(skin, 180))
    c.drawLine(60, 700, 80, 1300, strokep(INK, 230, cap='butt'))
    c.drawLine(60, 700, 80, 1300, strokep(sleeve, 220, cap='butt'))
    draw(c, rrect(-28, -10, 56, 190, 28), skin, INK, 5)                 # index finger
    draw(c, oval(40, 250, 110, 100), skin, INK, 5)                      # palm / fist
    for k in range(3):
        draw(c, oval(-10 + k * 42, 200 + k * 6, 30, 34), skin, INK, 4)   # curled fingers
    draw(c, oval(-55, 260, 34, 54), skin, INK, 4)                        # thumb
    c.drawArc(skia.Rect.MakeLTRB(-16, 8, 16, 40), 200, 140, False, strokep(shade(skin, -0.2), 3))
    c.restore()


def sh_phone_order(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 900, 1.0), (540, 880, 1.07), 'lin', 0.4, 4)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#c6ddd5'))
    with vlayer(c, cam, 0.5):
        glow(c, 860, 400, 520, '#fffbe6', 0.6)
        c.drawCircle(150, 1300, 300, fillp('#9fb8d8', 0.45, blur=40))
        c.drawCircle(950, 1500, 260, fillp('#c0645a', 0.35, blur=40))
    with vlayer(c, cam, 1.0):
        # holding hand behind the phone (left)
        c.drawLine(120, 2300, 290, 1180, strokep(INK, 180))
        c.drawLine(120, 2300, 290, 1180, strokep(CAST['maren']['skin'], 170))
        c.drawLine(80, 2300, 170, 1650, strokep(INK, 220, cap='butt'))
        c.drawLine(80, 2300, 170, 1650, strokep(CAST['maren']['top_col'], 210, cap='butt'))
        draw(c, oval(300, 1130, 110, 120), CAST['maren']['skin'], INK, 5)
        px, py, pw, ph = 290, 330, 500, 980
        glow(c, px + pw / 2, py + ph / 2, 700, '#d9ecff', 0.3)
        draw(c, rrect(px, py, pw, ph, 60), '#1c1d22', INK, 6)
        sx, sy, sw_, sh_ = px + 22, py + 22, pw - 44, ph - 44
        c.save()
        c.clipPath(rrect(sx, sy, sw_, sh_, 44), doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(sx, sy, sw_, sh_), fillp('#f4f4f0'))
        mini_clip(c, sx, sy + 40, sw_, 520, T)
        # plain cart button (no store name, no text) -> check mark after the tap
        bx, by = sx + sw_ / 2, sy + 720
        t_tap = 0.95
        press = math.exp(-((lt - t_tap) / 0.08) ** 2)
        done = ease_out(ramp(lt, t_tap + 0.1, t_tap + 0.35))
        bs = 1 - 0.08 * press + 0.06 * math.sin(math.pi * done)
        bcol = mix('#3a8f5a', '#2f7fd0', done)
        draw(c, rrect(bx - 150 * bs, by - 75 * bs, 300 * bs, 150 * bs, 75 * bs), bcol, None, 0)
        if done < 0.5:
            cart_icon(c, bx, by - 4, 1.05 * bs)
        else:
            c.drawPath(poly([(bx - 40, by), (bx - 10, by + 30), (bx + 45, by - 30)], False), strokep('#ffffff', 14))
        if press > 0.05:
            c.drawCircle(bx, by, 120 + 60 * (1 - press), strokep('#ffffff', 6, 0.6 * press))
        c.restore()
        # thumb of the holding hand over the left edge
        draw(c, oval(300, 980, 40, 70), CAST['maren']['skin'], INK, 5)
        # tapping finger from the lower right
        u = ease_io(ramp(lt, 0.25, 0.85))
        back = ease_io(ramp(lt, 1.35, 1.9))
        tx = lerp(1150, bx + 10, u) + back * 500
        ty = lerp(1700, by + 10, u) + back * 700 + 14 * press
        if tx < 1400:
            finger_hand(c, tx, ty, CAST['maren']['skin'], CAST['maren']['top_col'], press)
    K.vvignette(c, 0.3)


def sh_bench_arrives(c, lt, dur, T):
    cam = vcam(lt, dur, (640, 985, 1.3), (655, 975, 1.38), 'io', 1.0, 5)
    walk = ease_io(ramp(lt, 0.0, 1.35))
    gx = lerp(150, 545, walk)
    stopped = lt > 1.35

    def actors(cc):
        if not stopped:
            girl(cc, gx, GY + 6, GIRL_H, T, d=1, legs='walk', phase=T * 9, expr='neutral', facing=0.6)
        else:
            fr = ease_out(ramp(lt, 1.35, 1.6))
            girl(cc, gx, GY + 6, GIRL_H, T, d=1, expr='surprised', facing=0.55, bob=False,
                 lhand=(lerp(-15, -20, fr), lerp(-31, -52, fr)), rhand=(lerp(15, 22, fr), lerp(-31, -56, fr)))
    pov(c, T, cam, 1.0, bench=True, actors=actors)
    if stopped:
        a = ease_out(ramp(lt, 1.4, 1.6))
        # little freeze ticks by her head (screen space, after the lens)
        hx = 540 + (gx - cam.cx) * cam.z
        hy = 960 + (GY - 72 * GIRL_H / 90 - cam.cy) * cam.z
        for s in (-1, 1):
            c.drawLine(hx + s * 110, hy - 70, hx + s * 150, hy - 110, strokep('#ffffff', 7, 0.85 * a))
            c.drawLine(hx + s * 125, hy - 20, hx + s * 175, hy - 30, strokep('#ffffff', 7, 0.85 * a))


def jump_h(lt, t0=0.25, P=0.74, H=78):
    if lt < t0:
        return 0.0
    p = ((lt - t0) % P) / P
    return math.sin(math.pi * min(1.0, p / 0.8)) * H if p < 0.8 else 0.0


def maren_room(c, x0, x1, T):
    c.drawRect(skia.Rect.MakeLTRB(x0, 0, x1, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#f3dfc0', '#e6c9a2'])))
    draw(c, rect(x0 + 70, 240, 300, 360), '#cfe6f2', '#fbf6ec', 14)
    c.drawLine(x0 + 220, 240, x0 + 220, 600, strokep('#fbf6ec', 10))
    glow(c, x0 + 220, 420, 320, '#fff6d8', 0.5)
    c.drawRect(skia.Rect.MakeLTRB(x0, 1650, x1, VH), fillp('#b98a5e'))
    draw(c, rrect(x0 + 330, 700, 160, 22, 6), '#a0704a', INK, 3)
    for k in range(4):
        draw(c, rect(x0 + 345 + k * 32, 620, 24, 80), ('#e2668d', '#3f7fd0', '#f2c14e', '#6fbf5a')[k], INK, 2)


def sh_split(c, lt, dur, T):
    e = ease_out(ramp(lt, 0.0, 0.3))
    # left: camera clip of her jumping beside the bench
    c.save()
    c.translate(-(1 - e) * 560, 0)
    r = skia.Rect.MakeLTRB(0, 0, 536, VH)
    c.save()
    c.clipRect(r)
    z = lerp(1.32, 1.42, lt / dur)
    cx, cy = 565 + 6 * math.sin(lt * 0.9), 870 + 4 * math.sin(lt * 0.7)
    c.translate(268, 960)
    c.scale(z, z)
    c.translate(-cx, -cy)
    jh = jump_h(lt)
    air = jh > 6

    def actors(cc):
        girl(cc, 520, GY + 6 - jh, GIRL_H, T, d=1, legs='jump' if air else 'stand', expr='happy', facing=0.45,
             lhand=(-20, -80) if air else (-22, -62), rhand=(20, -80) if air else (22, -62), shadow=False)
        sh = 1 - jh / 160
        cc.drawOval(skia.Rect.MakeLTRB(520 - 60 * sh, GY + 2, 520 + 60 * sh, GY + 12), fillp('#000000', 0.2 * sh))
    drive_world(c, T, bench=True, actors=actors)
    c.restore()
    cam_tint(c, r, 1.0)
    cam_overlay(c, T, 1.0, r, rec=(50, 150))
    c.restore()
    # right: Maren watching on her phone, laughing
    c.save()
    c.translate((1 - e) * 560, 0)
    r2 = skia.Rect.MakeLTRB(544, 0, VW, VH)
    c.save()
    c.clipRect(r2)
    zz = lerp(1.0, 1.06, lt / dur)
    c.translate(812, 1000)
    c.scale(zz, zz)
    c.translate(-812, -1000)
    maren_room(c, 520, 1100, T)
    h = 1000
    u = h / 90.0
    shake = math.sin(T * 9) * 3 * (1 - V.speaking('MAREN', T))
    person(c, 'maren', 812, 1760 + shake, h, T, gest=None, facing=-0.15, expr='happy', nod=0.15,
           lhand=(-8, -46), rhand=(6, -47))
    # phone back (screen toward her), glow on her face
    phx, phy = 812 - 8 * u, 1760 - 50 * u
    glow(c, 812, 1760 - 70 * u, 260, '#d9ecff', 0.25)
    draw(c, rrect(phx - 4 * u, phy - 7 * u, 8 * u, 14 * u, 1.5 * u), '#2a2c33', INK, 4)
    _hand(c, phx, phy + 3 * u, u, 5, CAST['maren']['skin'])
    c.restore()
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(536, 0, 544, VH), fillp('#f4f1ea', e))


def slats(c, T, wood='#b07a48'):
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fillp('#5a4630'))
    for k in range(-2, 9):
        y0 = 260 + k * 250
        p = rrect(-300, y0, 1700, 215, 14)
        c.drawPath(p, fillp(None, 1, shader=lin(0, y0, 0, y0 + 215, [shade(wood, 0.12), wood, shade(wood, -0.12)])))
        c.drawPath(p, strokep(INK, 5))
        for g in range(5):
            gy = y0 + 30 + g * 38 + 6 * math.sin(g * 2.1 + k)
            c.drawPath(smooth_path([(-300, gy), (200, gy + 8 * math.sin(k + g)), (700, gy - 6), (1400, gy + 4)], False),
                       strokep(shade(wood, -0.2), 2.5, 0.6))
        for sx in (120, 960):
            c.drawCircle(sx, y0 + 108, 9, fillp('#6a6a70'))


def lined_paper(c, x, y, w, h, ruled=40, margin=True, a=1.0):
    p = rrect(x, y, w, h, 6)
    c.drawPath(p, fillp('#000000', 0.25 * a, blur=16))
    draw(c, p, PAPER, '#9a9488', 3, fa=a, sa=a)
    c.save()
    c.clipPath(p, doAntiAlias=True)
    k = 1
    while y + k * ruled < y + h:
        c.drawLine(x, y + k * ruled + ruled * 0.5, x + w, y + k * ruled + ruled * 0.5, strokep('#9cc0e0', max(1.5, ruled * 0.03), a))
        k += 1
    if margin:
        c.drawLine(x + w * 0.1, y, x + w * 0.1, y + h, strokep('#e88a8a', max(1.5, ruled * 0.04), a))
    c.restore()


def hand_blob(c, x, y, side, grip=0.0, sleeve='#c0645a', skin='#f0c8a4', size=1.0, arm_to=None):
    sx, sy = (arm_to or (x + side * 140, 2200))
    c.drawLine(sx, sy, x, y + 20, strokep(INK, 150 * size + 10))
    c.drawLine(sx, sy, x, y + 20, strokep(skin, 150 * size))
    mx, my = lerp(x, sx, 0.34), lerp(y, sy, 0.34)
    c.drawLine(sx, sy, mx, my, strokep(INK, 188 * size + 10, cap='butt'))
    c.drawLine(sx, sy, mx, my, strokep(sleeve, 188 * size, cap='butt'))
    palm = oval(x, y, 88 * size, 72 * size)
    draw(c, palm, skin, INK, 5)
    for k in range(4):
        fx = x - side * (50 - k * 34) * size
        fy = y - (60 - abs(k - 1.5) * 8) * size
        draw(c, oval(fx, fy - grip * 8, 24 * size, 40 * size), skin, INK, 4)
    draw(c, oval(x + side * 82 * size, y - 10 * size, 32 * size, 22 * size), skin, INK, 4)


def folded_note(c, x, y, s, rot, a=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    lined_paper(c, -170, -110, 340, 220, 34, True, a)
    c.drawLine(-170, 0, 170, 0, strokep('#c9c2b2', 3, 0.8 * a))
    c.drawPath(poly([(-170, -110), (170, -110), (170, -96), (-170, -100)]), fillp('#000000', 0.05 * a))
    c.restore()


def sh_note_pickup(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 960, 1.0), (560, 930, 1.12), 'lin', 0.5, 6)
    with vlayer(c, cam, 1.0):
        slats(c, T)
        grab = ease_io(ramp(lt, 0.15, 0.85))
        lift = ease_io(ramp(lt, 0.95, dur))
        nx, ny = 540, 1000
        hx, hy = lerp(1150, nx + 40, grab), lerp(250, ny - 20, grab)
        hx, hy = hx + lift * 260, hy - lift * 420
        if lift > 0:
            folded_note(c, nx + lift * 260, ny - lift * 420, 1.0 + 0.35 * lift, -7 + 10 * lift)
        else:
            folded_note(c, nx, ny, 1.0, -7)
        c.save()
        c.translate(hx, hy)
        c.rotate(205)
        hand_blob(c, 0, 0, 1, grab, CAST['maren']['top_col'], CAST['maren']['skin'], 0.95, arm_to=(60, 1500))
        c.restore()
    K.vvignette(c, 0.35)


NOTE_LINES = ["Hello, this is from the kid that waits for the bus at your house.",
              "Thank you so much for putting that bench there!",
              "Now I don't have to worry about dirt and bugs, I appreciate it a ton!"]


def wrap(text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if f.measureText(t) <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def note_layout():
    f = font(FONT_HAND, 50)
    rows = []
    for si, s in enumerate(NOTE_LINES):
        for ln in wrap(s, f, 700):
            rows.append((si, ln))
    return f, rows


def inset_girl(c, cx, cy, r, T, a=1.0):
    c.save()
    c.translate(cx, cy)
    c.scale(a, a)
    c.drawCircle(0, 0, r + 10, fillp('#f4f1ea'))
    c.drawCircle(0, 0, r + 10, strokep(INK, 4))
    clip = oval(0, 0, r, r)
    c.save()
    c.clipPath(clip, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(-r, -r, r, r), fillp(None, 1, shader=lin(0, -r, 0, r, ['#bcd8ea', '#eef2e6'])))
    bushes_row(c, -r * 0.1, -r - 40, r + 40, 70, 50, '#6f8f52', 4)
    c.drawRect(skia.Rect.MakeLTRB(-r, -r * 0.1, r, r), fillp('#9bb46a'))
    h = 440
    u = h / 90.0
    seat = r * 0.78 + 10 * u
    draw(c, rrect(-r, seat - 120 - 40 * u, 2 * r, 30, 6), '#b07a48', INK, 4)
    girl_bench(c, 0, seat, h, T, d=1, swing=0.0, expr='happy')
    c.restore()
    c.restore()


def sh_note_read(c, lt, dur, T):
    z = lerp(1.0, 1.05, ease_io(lt / dur))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#5a4630'))
    c.save()
    c.translate(540, 960)
    c.scale(z, z)
    c.translate(-540, -960 - 10 * ease_io(lt / dur))
    slats(c, T)
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fillp('#000000', 0.25))
    unf = ease_out(ramp(lt, 0.0, 0.5))
    x0, x1, y0, y1 = 95, 985, 540, 1350
    ym = (y0 + y1) / 2
    c.save()
    c.translate(540, ym)
    c.rotate(-1.2)
    c.translate(-540, -ym)
    hh = (y1 - y0) * lerp(0.5, 1.0, unf)
    top = y1 - hh
    lined_paper(c, x0, top, x1 - x0, hh, 76 * hh / (y1 - y0), True)
    c.drawLine(x0, top + hh / 2, x1, top + hh / 2, strokep('#c9c2b2', 3, lerp(0.7, 0.25, unf)))
    ta = ease_out(ramp(lt, 0.35, 0.7))
    if ta > 0:
        f, rows = note_layout()
        lx = x0 + (x1 - x0) * 0.1 + 26
        for i, (si, ln) in enumerate(rows):
            by = y0 + 76 * (i + 1) + 76 * 0.5 - 12 + 18 * (si > 0) + 18 * (si > 1)
            c.save()
            c.translate(lx, by)
            c.rotate(-0.6 + 0.5 * math.sin(i * 1.7))
            draw_text(c, ln, 0, 0, f, '#28408a', 'left', a=ta)
            c.restore()
    c.restore()
    c.restore()
    inset_girl(c, 250, 330, 138, T, ease_out(ramp(lt, 0.15, 0.45)))
    K.vvignette(c, 0.3)


def roadside(c, cam, T, yg=1310):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, 1000, ['#a9cde6', '#eef2e6'])))
    with vlayer(c, cam, 0.35):
        bushes_row(c, 980, -500, 1600, 120, 70, '#6f8f52', 7)
        c.drawRect(skia.Rect.MakeLTRB(-500, 975, 1600, 1060), fillp('#9bb46a'))
    with vlayer(c, cam, 0.7):
        c.drawRect(skia.Rect.MakeLTRB(-500, 1050, 1600, 1180), fillp('#6d6f73'))
        for k in range(-3, 10):
            c.drawRect(skia.Rect.MakeXYWH(k * 200, 1112, 100, 8), fillp('#e8dfa8', 0.7))
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-500, 1170, 1600, 2400), fillp(None, 1, shader=lin(0, 1170, 0, 1900, ['#a2805a', '#8e6c48'])))
        c.drawPath(smooth_path([(-500, 1430), (200, 1410), (700, 1440), (1600, 1420), (1600, 2400), (-500, 2400)], True, 0.3),
                   fillp('#86a35c'))
        pebbles(c, -400, 1500, 1180, 1420, 80, 13)
        for k in range(24):
            tuft(c, -400 + k * 90, 1440 + 300 * hash01(k, 12), 1.8)


def sh_bench_happy(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 1000, 1.0), (540, 1020, 1.1), 'io', 0.6, 7)
    roadside(c, cam, T)
    with vlayer(c, cam, 1.0):
        yg = 1310
        h = 640
        u = h / 90.0
        bench_front(c, 540, yg, 620, 30 * u, 52 * u, 5)
        girl_bench(c, 540, yg - 30 * u, h, T, d=1, swing=1.0, expr='happy')
        # bugs walking away across the dirt
        for k in range(8):
            ang = -math.pi * 0.95 + k * (math.pi * 0.9 / 7) + math.pi
            dist = 80 + (lt * 70 + 40 * hash01(k, 2)) % 400
            bx = 540 + math.cos(ang) * dist * 1.6
            by = yg + 30 + abs(math.sin(ang)) * dist * 0.25
            bug(c, bx, by, 2.2, ang, T, k)
    K.vvignette(c, 0.3)


def note_card(c, x, y, rot, kind, s=1.0, sign=False):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if kind == 'kid':
        lined_paper(c, -200, -130, 400, 260, 36, True)
        c.drawLine(-200, 0, 200, 0, strokep('#c9c2b2', 3, 0.8))
    else:
        p = rrect(-210, -140, 420, 280, 10)
        c.drawPath(p, fillp('#000000', 0.25, blur=16))
        draw(c, p, '#f6ead2', '#a8946e', 3)
        c.drawPath(rrect(-190, -120, 380, 240, 6), strokep('#d9c49a', 3))
        if sign:
            f = font(FONT_SERIF_IT, 50, 600)
            draw_text(c, 'The Bench People', 0, 20, f, '#3a2a5a', 'center')
    c.restore()


def sh_notes(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 940, 1.05), (540, 880, 1.4), 'io', 0.4, 8)
    with vlayer(c, cam, 1.0):
        slats(c, T)
        seq = [('kid', -1, 0.0, -9, 0), ('adult', 1, 0.45, 6, 0), ('kid', -1, 0.9, -4, 0), ('adult', 1, 1.35, 8, 0),
               ('kid', -1, 1.8, -12, 0), ('adult', 1, 2.3, -3, 1)]
        for i, (kind, side, t0, rot, sign) in enumerate(seq):
            e = ease_out(ramp(lt, t0, t0 + 0.4))
            if e <= 0:
                continue
            tx, ty = 540 + 18 * math.sin(i * 2.3), 900 - i * 10
            x = lerp(540 + side * 900, tx, e)
            y = lerp(ty + 300, ty, e)
            note_card(c, x, y, rot + side * 25 * (1 - e), kind, 1.0 + 0.15 * (1 - e), bool(sign))
    K.vvignette(c, 0.35)


def sh_library(c, lt, dur, T):
    cam = vcam(lt, dur, (560, 1000, 1.06), (600, 990, 1.0), 'io', 0.6, 9)
    roadside(c, cam, T)
    with vlayer(c, cam, 1.0):
        yg = 1310
        h = 600
        u = h / 90.0
        bench_front(c, 250, yg, 460, 30 * u, 52 * u, 5)
        girl_bench(c, 250, yg - 30 * u, h, T, d=1, swing=0.6, expr='smile', book=True, nod=0.35)
        library_box(c, 730, yg, 1.0, 5)
        # kid reaching into the box, kid walking off with a book
        kh = 540
        person(c, 'kid1', 545, yg + 12, kh, T, gest=None, facing=0.6, expr='smile', rhand=(17, -64), lhand=(-14, -31))
        w = ease_io(ramp(lt, 0.0, dur))
        kx = lerp(975, 925, w)
        person(c, 'kid2', kx, yg + 40, 500, T, gest=None, facing=-0.5, expr='happy', legs='walk', phase=T * 8,
               lhand=(-12, -42), rhand=(10, -42))
        bu = 500 / 90
        draw(c, rrect(kx - 9 * bu, yg + 40 - 48 * bu, 18 * bu, 12 * bu, 1.5 * bu), '#3f7fd0', INK, 4)
    K.vvignette(c, 0.3)


def book_cover(c, x, y, w, h):
    draw(c, rrect(x - w / 2 + 10, y - h / 2 + 10, w, h, 14), '#3a2a20', None, 0)
    draw(c, rrect(x - w / 2, y - h / 2, w, h, 14), '#f2c14e', INK, 6)
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 18, y - h / 2, 14, h), fillp('#d9a42a'))
    f1 = font(FONT_BLACK, 52)
    f2 = font(FONT_BLACK, 96)
    draw_text(c, 'The Adventures of', x + 10, y - h / 2 + 120, f1, '#3a2a5a', 'center')
    draw_text(c, 'Bus Kid', x + 10, y - h / 2 + 235, f2, '#c0453a', 'center', '#fff6e0', 8)
    # simple generic bench drawing
    s = w / 640
    gy = y + h * 0.36
    c.drawCircle(x + 10, gy - 150 * s, 150 * s, fillp('#fff3c8', 0.8))
    c.drawLine(x - 230 * s, gy, x + 250 * s, gy, strokep('#6f8f52', 10 * s))
    for k in range(2):
        c.drawLine(x - 160 * s, gy - (150 - k * 36) * s, x + 180 * s, gy - (150 - k * 36) * s, strokep('#7a4e2a', 16 * s))
    c.drawLine(x - 175 * s, gy - 62 * s, x + 195 * s, gy - 62 * s, strokep('#7a4e2a', 18 * s))
    for lx in (-140, 160):
        c.drawLine(x + lx * s, gy - 160 * s, x + lx * s, gy, strokep('#5a3a20', 12 * s))


def sh_book(c, lt, dur, T):
    cam = vcam(lt, dur, (540, 900, 1.0), (540, 880, 1.07), 'lin', 0.5, 10)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH, ['#f3dfc0', '#d9b88e'])))
    with vlayer(c, cam, 0.5):
        glow(c, 300, 400, 500, '#fff6d8', 0.6)
        c.drawCircle(900, 300, 160, fillp('#cfe6f2', 0.6, blur=30))
        c.drawCircle(200, 1500, 220, fillp('#c0645a', 0.3, blur=40))
    with vlayer(c, cam, 1.0):
        bx, by, bw, bh = 540, 820, 660, 760
        rise = ease_out(ramp(lt, 0.0, 0.4))
        by += (1 - rise) * 80
        for side in (-1, 1):
            hand_blob(c, bx + side * (bw / 2 - 20), by + 260, -side, 0.6, CAST['maren']['top_col'], CAST['maren']['skin'], 0.85,
                      arm_to=(bx + side * 520, 2300))
        book_cover(c, bx, by, bw, bh)
        for side in (-1, 1):
            draw(c, oval(bx + side * (bw / 2 - 8), by + 230, 30, 52), CAST['maren']['skin'], INK, 4)
    K.vvignette(c, 0.3)


def sh_loop(c, lt, dur, T):
    u = ease_io(clamp(lt / (dur - 0.05)))
    cam = VCam(lerp(720, CAM0[0], u), lerp(1010, CAM0[1], u), lerp(1.12, CAM0[2], u))
    amt = ease_io(ramp(lt, 0.15, 0.95))
    pov(c, T, cam, amt, actors=girl_sitting_actor(T))


SHOTS = [
    (0.0, 5.55, sh_hook), (5.55, 10.1, sh_shoes), (10.1, 14.4, sh_hospital), (14.4, 16.52, sh_phone_order),
    (16.52, 19.0, sh_bench_arrives), (19.0, 23.86, sh_split), (23.86, 25.84, sh_note_pickup), (25.84, 29.66, sh_note_read),
    (29.66, 34.27, sh_bench_happy), (34.27, 38.5, sh_notes), (38.5, 41.9, sh_library), (41.9, 43.25, sh_book),
    (43.25, 999, sh_loop),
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
    if 19.0 <= T < 23.86:
        K.draw_caption(c, V.caps, T, COLORS, x=270, maxw=480, y=1440)
    else:
        K.draw_caption(c, V.caps, T, COLORS)


# ------------------------------------------------------------------ audio
CUTS = [s[0] for s in SHOTS[1:]]


def sfx(n):
    from scipy.signal import lfilter, butter
    SR = K.SR
    rng = np.random.default_rng(73)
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

    def whoosh(d=0.3, g=0.04):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * g

    def beep(f0=1900, d=0.07, g=0.05):
        t = t_(d)
        return np.sin(2 * np.pi * f0 * t) * np.sin(np.pi * t / d) ** 0.5 * g

    def car_pass(d=2.6, tc=1.1):
        t = t_(d)
        prox = 1 / (1 + ((t - tc) / 0.35) ** 2)
        nz = lp(rng.standard_normal(len(t)), 700) * 0.6 + bp(rng.standard_normal(len(t)), 800, 3000) * 0.15 * prox
        f = 95 * (1 + 0.08 * np.tanh(-(t - tc) / 0.25))
        hum = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
        x = (nz / np.abs(nz).max() + hum) * prox
        return x / np.abs(x).max() * 0.22

    def rumble(d):
        t = t_(d)
        x = lp(rng.standard_normal(len(t)), 120) + 0.4 * np.sin(2 * np.pi * 52 * t)
        return x / np.abs(x).max() * 0.05

    def thunk(g=0.5):
        t = t_(0.45)
        body = np.sin(2 * np.pi * 120 * t) * np.exp(-t * 22) + 0.5 * np.sin(2 * np.pi * 245 * t) * np.exp(-t * 30)
        return (body + lp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 40) * 0.6) * g

    def step(g=0.12):
        t = t_(0.09)
        return lp(rng.standard_normal(len(t)), 1400) * np.exp(-t * 45) * g

    def rustle(d=0.3, g=0.35):
        t = t_(d)
        x = hp(rng.standard_normal(len(t)), 2200) * (rng.random(len(t)) > 0.65) * np.sin(np.pi * t / d)
        return lp(x, 9000) * g

    def tap():
        t = t_(0.05)
        return bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 120) * 0.25

    def chime(g=0.05):
        t = t_(1.4)
        s = np.zeros_like(t)
        for f0, t0 in ((784.0, 0.0), (1174.7, 0.12)):
            tt = np.clip(t - t0, 0, None)
            s += np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 4) * (t >= t0)
        return s * g

    def chirp(f0=3200, d=0.12):
        t = t_(d)
        ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.45 * np.sin(np.pi * t / d))) / SR
        return np.sin(ph) * np.sin(np.pi * t / d) ** 1.5 * 0.035

    def air(d, fc=300, g=0.012):
        x = lp(rng.standard_normal(int(d * SR)), fc)
        return x / np.abs(x).max() * g

    # outdoor air under the driveway shots, quiet room tone inside
    for a, b in ((0.0, 10.1), (16.52, 23.86), (29.66, 34.27), (38.5, 41.9), (43.25, TOTAL)):
        K.place(fx, fade(air(b - a), 0.05 if a == 0 else 0.2, 0.2), a, 1.0)
    K.place(fx, fade(air(6.4, 180, 0.008), 0.2, 0.2), 10.1, 1.0)
    for tc in CUTS:
        if tc not in (43.25,):
            K.place(fx, whoosh(), tc - 0.15, 1.0)
    K.place(fx, whoosh(0.6, 0.03), 43.2, 1.0)
    K.place(fx, beep(), 0.03, 1.0)
    K.place(fx, beep(), 16.55, 0.8)
    # shot 1: a car passes close behind her
    K.place(fx, car_pass(), 0.6, 1.0)
    # shot 2: distant bus rumble, birds
    K.place(fx, fade(rumble(4.5), 1.0, 0.6), 5.6, 1.0)
    for t0 in (3.4, 6.2, 8.9, 17.8, 30.5, 32.9, 39.0, 40.6):
        K.place(fx, chirp(3000 + 500 * rng.random()), t0, 1.0)
        K.place(fx, chirp(3400 + 400 * rng.random()), t0 + 0.18, 0.8)
    # phone: tap + soft confirm
    K.place(fx, tap(), 14.4 + 0.95, 1.0)
    K.place(fx, chime(0.04), 14.4 + 1.08, 1.0)
    # bench appears: wooden thunk on the cut, then her footsteps in the dirt
    K.place(fx, thunk(0.45), 16.53, 1.0)
    for k in range(4):
        K.place(fx, step(), 16.7 + k * 0.32, 1.0)
    # jumps: soft landings
    t = 19.0 + 0.25
    while t < 23.86:
        land = t + 0.8 * 0.74
        if land < 23.8:
            K.place(fx, step(0.16), land, 1.0)
        t += 0.74
    # notes: rustles
    K.place(fx, rustle(0.25), 24.2, 1.0)
    K.place(fx, rustle(0.35), 24.85, 1.0)
    K.place(fx, rustle(0.45, 0.4), 25.85, 1.0)
    for t0 in (0.0, 0.45, 0.9, 1.35, 1.8, 2.3):
        K.place(fx, rustle(0.18, 0.3), 34.27 + t0 + 0.3, 1.0)
    K.place(fx, chime(0.035), 34.27 + 2.65, 1.0)
    K.place(fx, thunk(0.25), 41.92, 1.0)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    B = 10 / 3
    # suspense under the hook (0-2B), tender under the bench order (to 5B), lift for reaction/jump/note (to 9B),
    # resolve (to 12B), then the end of the tender section, which leads straight into the suspense start on the loop.
    segs = [(16 * B, 18 * B), (2 * B, 5 * B), (20 * B, 24 * B), (40 * B, 43 * B), (16 * B - (TOTAL - 12 * B), 16 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.01)
    # the suspense section is ~8 dB quieter than the rest: lift it under the hook
    g = np.ones(n)
    tt = np.arange(n) / K.SR
    g *= 10 ** ((4.5 * np.clip((tt - 0.3) / 1.2, 0, 1) * (1 - np.clip((tt - 6.0) / 1.4, 0, 1))) / 20)
    # loop seam: the end is still ducked (line 11 just finished), so pre-duck the bed before line 1 starts at 0.2 s
    g *= 10 ** ((-5.0 * (1 - np.clip((tt - 0.18) / 0.12, 0, 1))) / 20)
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
        ps = K.stills(frame, [float(t) for t in sys.argv[2:]], os.path.join(WORK, 'frames'))
        K.contact(ps, os.path.join(WORK, 'contact_%s.png' % sys.argv[2]))
        print('\n'.join(ps))
    elif mode == 'video':
        K.render(frame, NF, os.path.join(WORK, 'mix.wav'), OUT_MP4, workers=2, tmpdir=WORK)
        print('rendered', OUT_MP4)
