"""Short: "The Wedding Strangers" (2026-12-wedding-strangers). Yiliang county, Yunnan: Xu Chenghong, 24 (father died when he
was 3, raised by his grandmother, who also died), asked strangers online to fill his wedding tables and expected 10 or 20.
Thousands came from across China; a farmer brought a hundred hens ("We are your family."); volunteer chefs cooked and officials
moved the feast to a square; bride Luo Chui thanked everyone.
Story-specific sets, cast and shots on top of shortkit + rig.
python3 story_weddingstrangers.py audio | still t1 t2 ... | video | caps
On-screen text is limited to: hook, "Based on a true story" and captions. No phone UI (blank screen / phone back only), no
signs, banners, characters, plates, numbers or logos. Generic modern clothes; no parents shown; the grandmother appears only as
a soft memory and fades to a glow.
"""
import os, sys, math
import numpy as np
import skia
from gfx import *
import rig
from rig import draw_person, gesture
import shortkit as K
from shortkit import VCam, vlayer, vcam, VW, VH
from sets import glow, smooth_path, ridge

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.join(REPO, 'stories', '2026-12-wedding-strangers')
AUD = os.path.join(STORY, 'vo')
MUSIC = os.path.join(REPO, 'assets', 'music_warm_folk.mp3')
OUT_MP4 = os.path.join(REPO, 'videos', '2026-12-wedding-strangers-short.mp4')
WORK = os.environ.get('OSA_WORK', '/tmp/claude-0/-home-claude-one-small-act/44393ee8-ad28-55c6-a520-a5b5a8eee4b9/scratchpad/wedding/work')
os.makedirs(WORK, exist_ok=True)

# voiceover_full.wav = 45.121 s; speech segments re-measured in the wav (within ~40 ms of timing.json).
# Total 45.833 s = 55 beats at 72 BPM, so the last line ("he once said—") hands straight back to line 1 on the loop.
B = 10 / 3
TOTAL_TARGET = 55 * (60 / 72)
V = K.Voice(os.path.join(AUD, 'voiceover_full.wav'), os.path.join(AUD, 'timing.json'), tail=TOTAL_TARGET - 45.121479)
TOTAL, NF = V.total, V.nf


def _fix_caps():
    """re-chunk a few captions to the measured phrase onsets"""
    drop = lambda cp: (3.2 < cp['start'] < 11.2) or (29.0 < cp['start'] < 31.6)
    add = [
        dict(text='Xu Chenghong,', start=3.36, end=4.62, speaker='NARRATOR'),
        dict(text='twenty-four,', start=4.62, end=5.86, speaker='NARRATOR'),
        dict(text='lost his dad at three.', start=5.86, end=7.62, speaker='NARRATOR'),
        dict(text='His grandmother raised him...', start=7.62, end=9.56, speaker='NARRATOR'),
        dict(text='then she died too.', start=9.56, end=11.12, speaker='NARRATOR'),
        dict(text='Officials moved the feast', start=29.18, end=30.55, speaker='NARRATOR'),
        dict(text='to the square.', start=30.55, end=31.62, speaker='NARRATOR'),
    ]
    caps = sorted([cp for cp in V.caps if not drop(cp)] + add, key=lambda cp: cp['start'])
    for cp in caps:
        cp['end'] = min(cp['end'], TOTAL - 0.05)
    for i in range(len(caps) - 1):
        caps[i]['end'] = min(caps[i]['end'], caps[i + 1]['start'])
    V.caps = caps


_fix_caps()
COLORS = {'NARRATOR': '#ffffff', 'XU': '#cfe4ff', 'FARMER': '#ffe2a8', 'LUO': '#ffd0d6'}

# ------------------------------------------------------------------ cast (generic modern clothes, no symbols)
XU = dict(name='xu', skin='#e8c29e', hair='short', hair_col='#1b1614', top='suit', top_col='#2c3242', inner_col='#f1efe9',
          full_sleeve=True, pants='#262a36', shoes='#1a1a1e', seed=31)
BRO = dict(name='bro', skin='#dfb58e', hair='short', hair_col='#201a17', top='jumper', top_col='#4a5f72', full_sleeve=True,
           pants='#2f3440', shoes='#222222', seed=32)
FARMER = dict(name='farmer', skin='#c9956c', hair='short', hair_col='#8d8a84', cap='#5d6b4c', top='tee', top_col='#7a7f58',
              stubble=True, pants='#4a4238', shoes='#3a2a20', seed=33)
LUO = dict(name='luo', skin='#efcaa8', hair='bun', hair_col='#1b1614', top='dress', plain=True, top_col='#c8343c',
           pants='#c8343c', shoes='#7a1e24', seed=34)
GRAN = dict(name='gran', skin='#e2b894', hair='bun', hair_col='#dad7d0', top='cardigan', top_col='#6a5a7a', inner_col='#e8e0d0',
            full_sleeve=True, pants='#3e3a44', shoes='#2a2a2a', seed=35)
KID_XU = dict(name='kidxu', skin='#ecc6a2', hair='short', hair_col='#1b1614', top='tee', top_col='#d0803a', pants='#3a4a66',
              shoes='#2a2a2a', seed=36)
KID_BRO = dict(name='kidbro', skin='#e6bd98', hair='short', hair_col='#1b1614', top='tee', top_col='#3f7fb0', pants='#3a3a48',
               shoes='#2a2a2a', seed=37)
CHEF_A = dict(name='chefa', skin='#d9a77e', hair='short', hair_col='#1d1714', top='tee', top_col='#f4f1ea', pants='#3a3a44',
              shoes='#2a2a2a', seed=38)
CHEF_B = dict(name='chefb', skin='#c99470', hair='buzz', hair_col='#2a2420', top='tee', top_col='#eeeae0', pants='#2f3440',
              shoes='#222222', seed=39, stubble=True)
SKINS = ['#e9c3a0', '#dcae85', '#c9956c', '#efcfae', '#d6a077', '#b98660']
HAIRS = ['#1b1614', '#241c18', '#2e241e', '#1b1614', '#8d8a84', '#3a2a20']
TOPS = ['#3f7fb0', '#c0504a', '#5f8a5a', '#e0b040', '#7a5a8a', '#2f4a6a', '#d9cdb4', '#b5733a', '#4a6a7a', '#a83a4a',
        '#6a7a3a', '#e8e2d4']
HAIR_STY = ['short', 'long', 'short', 'pony', 'buzz', 'bun', 'short', 'long']


def guest_spec(i):
    hs = HAIR_STY[i % len(HAIR_STY)]
    old = i % 7 == 4
    return dict(name='g%d' % i, skin=SKINS[i % 6], hair=hs, hair_col='#9a968e' if old else HAIRS[(i * 5) % 6],
                top=['jumper', 'tee', 'plaid', 'cardigan', 'blouse'][i % 5], top_col=TOPS[(i * 7) % 12],
                inner_col='#ece6d8', full_sleeve=(i % 2 == 0), pants=['#2f3440', '#3a3a48', '#4a4238', '#2a3a55'][i % 4],
                shoes='#2a2a2a', seed=100 + i)


SPK = {'xu': 'XU', 'farmer': 'FARMER', 'luo': 'LUO'}
rig.EXPR['lonely'] = (14, 0.2, 'soft', 'flat')
rig.EXPR['welling'] = (16, 0.9, 'soft', 'flat')
rig.EXPR['kind'] = (10, 0.6, 'dot', 'smile')
rig.EXPR['moved'] = (14, 0.7, 'soft', 'smile')
rig.EXPR['amazed'] = (8, 1.8, 'wide', 'o')
rig.EXPR['beam'] = (-2, 0.8, 'happy', 'grin')
rig.EXPR['proud'] = (4, 0.5, 'happy', 'smile')


def person(c, spec, x, y, h, T, gest='rhand', **st):
    s = dict(spec)
    spk = SPK.get(spec['name'])
    if spk:
        m = V.mouth(spk, T)
        if spk == 'XU' or st.get('expr') in ('lonely', 'welling', 'sad', 'moved', 'kind'):
            m = {4: 3}.get(m, m)                  # ovals only on sad / tender lines (shape 4 reads as a grin)
        st.setdefault('mouth', m)
        if V.speaking(spk, T) and gest and st.get(gest) is not None:
            gx, gy = gesture(T, s.get('seed', 0), 0.8)
            hx, hy = st[gest]
            st[gest] = (hx + gx, hy + gy)
    draw_person(c, s, x, y, h, st, T)


def arm(c, x, y, h, spec, side, elbow, hand, sleeve='full'):
    """solid, joined limb drawn over a rig person whose own hand for that side was None (u relative to the feet)."""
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


def legs_side(c, spec, x, y, h, d=1, knee=14, foot_x=15, foot_y=0.0):
    """seated legs drawn AFTER the body; (x, y) is the rig feet origin of a legs='none' person whose hips sit at y - 24u."""
    u = h / 90.0
    sw = clamp(u * 1.05, 2.2, 5.0)
    for s in (-1, 1):
        hip = (x + s * 4.5 * u, y - 24 * u)
        kn = (x + d * knee * u + s * 1.5 * u, y - 23 * u)
        ft = (x + d * foot_x * u + s * 1.5 * u, y + foot_y * u)
        p = poly([hip, kn, ft], False)
        c.drawPath(p, strokep(INK, 4.2 * u + sw * 1.6))
        c.drawPath(p, strokep(spec['pants'], 4.2 * u))
        draw(c, oval(ft[0] + d * 1.5 * u, ft[1] - 0.8 * u, 4.2 * u, 2.3 * u), spec['shoes'], INK, sw * 0.8)


def phone_slab(c, x, y, w, h, ang=0.0, glow_a=0.0):
    """plain dark phone seen from the back or with a blank glowing screen: no screen content"""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    if glow_a:
        glow(c, 0, 0, max(w, h) * 1.4, '#bcd4ff', 0.35 * glow_a)
    draw(c, rrect(-w / 2, -h / 2, w, h, w * 0.2), '#18191e', INK, max(2.0, w * 0.06))
    if glow_a:
        c.drawPath(rrect(-w * 0.4, -h * 0.43, w * 0.8, h * 0.86, w * 0.14), fillp(None, 1, shader=lin(0, -h / 2, 0, h / 2, [
            hexc('#dcebff', 0.9 * glow_a), hexc('#a8c4ee', 0.9 * glow_a)])))
    else:
        c.drawRect(skia.Rect.MakeXYWH(-w * 0.32, -h * 0.4, w * 0.18, h * 0.8), fillp('#ffffff', 0.08))
    c.restore()


def phone_hold(glow_a=1.0):
    def f(cv, hands, u):
        if hands[0] and hands[1]:
            hx = (hands[0][0] + hands[1][0]) / 2
            hy = (hands[0][1] + hands[1][1]) / 2 - 3 * u
            phone_slab(cv, hx, hy, 7 * u, 11 * u, -8, glow_a)
            for hd in hands:                  # thumbs over the phone edge
                cv.drawCircle(hd[0], hd[1], 3.0 * u, fillp(XU['skin']))
                cv.drawCircle(hd[0], hd[1], 3.0 * u, strokep(INK, max(2.0, u * 0.8)))
    return f


def box_hold(col, rib='#f2d36b', w=16, h=11):
    def f(cv, hands, u):
        if hands[0] and hands[1]:
            hx = (hands[0][0] + hands[1][0]) / 2
            hy = (hands[0][1] + hands[1][1]) / 2
            draw(cv, rect(hx - w / 2 * u, hy - h * u * 0.7, w * u, h * u), col, INK, max(1.5, u * 0.8))
            cv.drawRect(skia.Rect.MakeXYWH(hx - 1.2 * u, hy - h * u * 0.7, 2.4 * u, h * u), fillp(rib))
            cv.drawRect(skia.Rect.MakeXYWH(hx - w / 2 * u, hy - h * u * 0.25, w * u, 2.2 * u), fillp(rib))
            for hd in hands:
                cv.drawCircle(hd[0], hd[1], 3.0 * u, fillp('#d9a77e'))
                cv.drawCircle(hd[0], hd[1], 3.0 * u, strokep(INK, max(1.5, u * 0.8)))
    return f


def basket_hold(cv, hands, u):
    if hands[0] and hands[1]:
        hx = (hands[0][0] + hands[1][0]) / 2
        hy = (hands[0][1] + hands[1][1]) / 2
        veg(cv, hx, hy - 4 * u, u)
        draw(cv, poly([(hx - 10 * u, hy - 4 * u), (hx + 10 * u, hy - 4 * u), (hx + 7.5 * u, hy + 6 * u), (hx - 7.5 * u, hy + 6 * u)]),
             '#b98a4a', INK, max(1.5, u * 0.8))
        for k in range(4):
            cv.drawLine(hx - 9 * u + k * 5 * u, hy - 3 * u, hx - 7 * u + k * 4.5 * u, hy + 5.5 * u, strokep('#8a6030', u * 0.5))


def veg(cv, x, y, u):
    for k, (dx, col, r) in enumerate(((-5, '#7fbf5a', 4.4), (1, '#a8d870', 4.8), (6, '#6aa848', 4.0), (-1, '#e07a3a', 2.6))):
        draw(cv, oval(x + dx * u, y - (2 if k < 3 else 4) * u, r * u, r * 0.85 * u), col, INK, max(1.2, u * 0.6))


def head_xy(x, y, h, nod=0.0):
    u = h / 90.0
    return x, y - 72 * u + nod * 1.2 * u


def warm_grade(c, col, a):
    p = skia.Paint()
    p.setColor(hexc(col, a))
    p.setBlendMode(skia.BlendMode.kSoftLight)
    c.drawRect(skia.Rect.MakeWH(VW, VH), p)


def soft_blur_layer(c, fn, r):
    p = skia.Paint()
    p.setImageFilter(skia.ImageFilters.Blur(r, r))
    c.saveLayer(None, p)
    fn()
    c.restore()


def sepia_layer(c, fn, amt=0.85):
    """desaturated warm memory look"""
    a = amt
    lum = [0.30, 0.59, 0.11]
    tint = [1.08, 0.95, 0.78]
    m = []
    for i in range(3):
        row = [(1 - a) * (1.0 if j == i else 0.0) + a * lum[j] * tint[i] for j in range(3)]
        m += row + [0, 0.04 * a * (1 if i == 0 else 0.5)]
    m += [0, 0, 0, 1, 0]
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Matrix(m))
    c.saveLayer(None, p)
    fn()
    c.restore()


# ------------------------------------------------------------------ props
def stool(c, x, y, u, col='#b8463e'):
    """plain round stool, seat top at y - 18u"""
    top = y - 18 * u
    for s in (-1, 1):
        c.drawLine(x + s * 5 * u, top + 1 * u, x + s * 6.5 * u, y, strokep(INK, 2.6 * u))
        c.drawLine(x + s * 5 * u, top + 1 * u, x + s * 6.5 * u, y, strokep(shade(col, -0.2), 1.4 * u))
    draw(c, rrect(x - 8 * u, top - 1.5 * u, 16 * u, 4 * u, 2 * u), col, INK, max(1.2, u * 0.7))
    c.drawLine(x - 6 * u, top - 0.6 * u, x + 4 * u, top - 0.6 * u, strokep(shade(col, 0.3), 0.7 * u, 0.7))


def table(c, x, y, u, T=0.0, cloth='#f1ebdf', stools=True, dishes=0.0, stool_col='#b8463e', tint=None, guests=None):
    """round banquet table with a plain cloth; ground at y, top at y - 30u. guests: list of (spec, angle) drawn seated"""
    rx, ry, top = 27 * u, 7.5 * u, y - 30 * u
    sw = max(1.2, u * 0.8)
    pos = [(-1.15, -0.55), (-0.45, -1.15), (0.45, -1.15), (1.15, -0.55), (-1.05, 0.75), (1.05, 0.75)]
    if stools:
        for k, (px, py) in enumerate(pos[:4]):
            stool(c, x + px * rx * 0.95, y + py * 4 * u - 4 * u, u * 0.95, stool_col)
    # cloth skirt
    sk = smooth_path([(x - rx, top), (x - rx * 1.04, y - 6 * u), (x - rx * 0.6, y - 2.5 * u), (x, y - 1.5 * u),
                      (x + rx * 0.6, y - 2.5 * u), (x + rx * 1.04, y - 6 * u), (x + rx, top)], False, 0.4)
    sk.lineTo(x - rx, top)
    sk.close()
    draw(c, sk, shade(cloth, -0.08), INK, sw)
    for k in range(-3, 4):
        xx = x + k * rx * 0.28
        c.drawLine(xx, top + ry * 0.9, xx * 1.0 + k * 0.6 * u, y - 3 * u, strokep(shade(cloth, -0.2), 0.6 * u, 0.6))
    draw(c, oval(x, top, rx, ry), cloth, INK, sw)
    if dishes > 0:
        for k in range(7):
            a = k / 7 * 2 * math.pi + 0.3
            dx, dy = math.cos(a) * rx * 0.62, math.sin(a) * ry * 0.55
            if hash01(k, x) > dishes:
                continue
            draw(c, oval(x + dx, top + dy, 4.5 * u, 1.5 * u), '#ffffff', INK, max(1.0, u * 0.5))
            draw(c, oval(x + dx, top + dy - 0.6 * u, 3 * u, 1.1 * u), ['#e0a050', '#9ac870', '#c8603a', '#f0d080'][k % 4], None, 0)
        draw(c, oval(x, top - 0.5 * u, 7 * u, 2.2 * u), '#ffffff', INK, max(1.0, u * 0.5))
        draw(c, oval(x, top - 1.6 * u, 5 * u, 1.6 * u), '#d07040', None, 0)
    if stools:
        for px, py in pos[4:]:
            stool(c, x + px * rx * 0.95, y + py * 4 * u + 2 * u, u, stool_col)
    if tint:
        pass


def string_lights(c, x0, y0, x1, y1, sag, n, T, on=1.0, col='#ffd98a', seed=0, r=7):
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((lerp(x0, x1, t), lerp(y0, y1, t) + sag * 4 * t * (1 - t)))
    c.drawPath(poly(pts, False), strokep('#2a2420', 2.2, 0.8))
    for k in range(1, n):
        x, y = pts[k]
        fl = 0.85 + 0.15 * math.sin(T * 3 + k * 1.7 + seed)
        if on > 0:
            c.drawCircle(x, y + r * 1.2, r * 4.0, fillp(None, 1, shader=rad(x, y + r * 1.2, r * 4.0, [hexc(col, 0.45 * on * fl), hexc(col, 0)])))
        c.drawCircle(x, y + r * 1.2, r, fillp(mix('#8a7a5a', '#fff2c0', on * fl)))
        c.drawCircle(x, y + r * 1.2, r, strokep(INK, 1.2, 0.6))


def pole(c, x, y0, y1, w=8):
    c.drawLine(x, y0, x, y1, strokep(INK, w + 3))
    c.drawLine(x, y0, x, y1, strokep('#6a5a4a', w))


def house_cn(c, x, y, w, h, wall='#ece6da', roof='#4c5560', seed=0, lit=0.0, floors=2):
    """plain rural concrete house: flat front, simple grey roof edge, windows (no signs)"""
    sw = max(1.5, w * 0.012)
    draw(c, rect(x - w / 2, y - h, w, h), wall, INK, sw)
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h, w * 0.12, h), fillp('#000000', 0.06))
    draw(c, poly([(x - w * 0.56, y - h), (x - w * 0.46, y - h - h * 0.16), (x + w * 0.46, y - h - h * 0.16), (x + w * 0.56, y - h)]),
         roof, INK, sw)
    for f in range(floors):
        fy = y - h + h * (0.14 + f * 0.48)
        for k in range(3):
            wx = x - w * 0.36 + k * w * 0.27
            on = lit > 0 and hash01(k + f * 3, seed) > 0.4
            draw(c, rect(wx, fy, w * 0.18, h * 0.24), mix('#3d4452', '#ffd98a', lit if on else 0.0), INK, sw * 0.7)
            if on:
                glow(c, wx + w * 0.09, fy + h * 0.12, w * 0.25, '#ffcf7a', 0.35 * lit)
        if f < floors - 1:
            c.drawLine(x - w / 2, y - h * (0.5 - 0.0), x + w / 2, y - h * 0.5, strokep(shade(wall, -0.18), sw))
    draw(c, rect(x - w * 0.08, y - h * 0.34, w * 0.16, h * 0.34), '#7a5a46', INK, sw * 0.7)


def tree_round(c, x, y, h, col='#4f7a4a', T=0.0, seed=0):
    sway = math.sin(T * 0.8 + seed) * h * 0.01
    c.drawLine(x, y, x + sway, y - h * 0.5, strokep('#5a4030', h * 0.07))
    for k, (dx, dy, r) in enumerate(((0, -0.68, 0.3), (-0.2, -0.56, 0.22), (0.2, -0.55, 0.22), (0, -0.86, 0.2))):
        draw(c, oval(x + dx * h + sway, y + dy * h, r * h, r * h * 0.9), shade(col, -0.05 * k), INK, max(1.5, h * 0.012))


def hen(c, x, y, s, T, seed=0, d=1, walk=1.0, col='#f4efe4', peck=0.0):
    """cartoony hen ~70 px tall at s=1; feet at (x, y)"""
    ph = T * 9 * walk + seed * 1.3
    bob = abs(math.sin(ph)) * 3 * walk
    c.save()
    c.translate(x, y)
    c.scale(d * s, s)
    sw = 2.2 / max(s, 0.3)
    for k, off in enumerate((0, math.pi)):
        a = math.sin(ph + off) * 0.5 * walk
        lx = -4 + k * 8
        fx, fy = lx + math.sin(a) * 9, 0
        c.drawLine(lx, -14, fx, fy, strokep('#e09a30', 3.2))
        c.drawLine(fx - 3, fy, fx + 5, fy, strokep('#e09a30', 2.6))
    c.translate(0, -bob)
    body = smooth_path([(-30, -36), (-18, -44), (8, -42), (22, -30), (16, -14), (-12, -11), (-28, -20)], True, 0.5)
    tail = smooth_path([(-24, -34), (-38, -58), (-30, -40), (-40, -46), (-28, -28)], True, 0.4)
    draw(c, tail, shade(col, -0.08), INK, sw)
    draw(c, body, col, INK, sw)
    c.drawArc(skia.Rect.MakeLTRB(-16, -36, 10, -18), 10, 150, False, strokep(shade(col, -0.25), 2.4))
    hy = -50 + peck * 22
    hx = 18 + peck * 6
    c.drawLine(10, -36, hx, hy + 6, strokep(INK, 13))
    c.drawLine(10, -36, hx, hy + 6, strokep(col, 10))
    draw(c, oval(hx + 4, hy - 9, 4, 4), '#d8322a', INK, 1.5)
    draw(c, oval(hx - 1, hy - 8, 3.4, 3.4), '#d8322a', INK, 1.5)
    draw(c, oval(hx, hy, 9, 9), col, INK, sw)
    draw(c, poly([(hx + 8, hy - 2), (hx + 16, hy + 1), (hx + 8, hy + 3)]), '#f0a030', INK, 1.5)
    draw(c, oval(hx + 6, hy + 7, 2.4, 3.6), '#d8322a', None, 0)
    c.drawCircle(hx + 3, hy - 2, 1.8, fillp(INK))
    c.restore()


HEN_COLS = ['#f4efe4', '#b5733a', '#f4efe4', '#8a4a2a', '#e8c890', '#f4efe4', '#a0602a']


def car(c, x, y, s, col, T, d=1, kind=0, moving=True):
    """small side-view car (no plates, no badges); y = road contact"""
    c.save()
    c.translate(x, y)
    c.scale(s * d, s)
    if kind == 0:     # sedan
        body = smooth_path([(-160, -10), (-150, -48), (-90, -58), (-50, -100), (60, -102), (110, -60), (155, -50), (162, -12),
                            (150, 0), (-150, 0)], True, 0.25)
        win = smooth_path([(-40, -92), (52, -94), (92, -62), (-62, -60)], True, 0.2)
    elif kind == 1:   # van
        body = smooth_path([(-160, -8), (-160, -120), (60, -124), (120, -70), (160, -56), (162, -10), (150, 0), (-150, 0)], True, 0.15)
        win = smooth_path([(-40, -110), (60, -112), (104, -70), (-40, -68)], True, 0.15)
    else:             # hatchback / SUV
        body = smooth_path([(-150, -10), (-148, -96), (40, -106), (110, -64), (156, -54), (160, -12), (150, 0), (-150, 0)], True, 0.22)
        win = smooth_path([(-120, -88), (36, -96), (88, -64), (-122, -62)], True, 0.2)
    draw(c, body, col, INK, 6)
    draw(c, win, '#a8c4d8', INK, 5)
    c.drawLine(-10, -96, -12, -62, strokep(INK, 5))
    c.drawPath(body, fillp(None, 1, shader=lin(0, -120, 0, 0, [hexc('#ffffff', 0.18), hexc('#000000', 0.12)])))
    draw(c, oval(152, -34, 8, 6), '#fff6c8', INK, 3)
    for wx in (-95, 95):
        draw(c, oval(wx, 0, 30, 30), '#222226', INK, 5)
        draw(c, oval(wx, 0, 13, 13), '#9a9aa0', None, 0)
        a = (T * 14 if moving else 0)
        c.drawLine(wx, 0, wx + math.cos(a) * 12, math.sin(a) * 12, strokep('#5a5a60', 4))
    c.restore()


CAR_COLS = ['#d9d6d0', '#3a4a5e', '#b0352b', '#f2f2ee', '#5a5f66', '#2f6a8a', '#c9c2b0', '#1f2a36', '#8a8f96', '#e0b040']


def fridge_trolley(c, x, y, u):
    """plain white fridge strapped on a hand trolley (no logo)"""
    draw(c, rrect(x - 9 * u, y - 48 * u, 18 * u, 46 * u, 2.5 * u), '#f2f2ee', INK, max(1.5, u * 0.8))
    c.drawLine(x - 9 * u, y - 30 * u, x + 9 * u, y - 30 * u, strokep(INK, max(1.2, u * 0.6)))
    c.drawLine(x + 6 * u, y - 44 * u, x + 6 * u, y - 36 * u, strokep('#9a9aa0', u * 1.2))
    c.drawLine(x + 6 * u, y - 26 * u, x + 6 * u, y - 16 * u, strokep('#9a9aa0', u * 1.2))
    c.drawLine(x - 11 * u, y - 52 * u, x - 11 * u, y - 1 * u, strokep(INK, 2.6 * u))
    c.drawLine(x - 11 * u, y - 52 * u, x - 11 * u, y - 1 * u, strokep('#5a6a7a', 1.4 * u))
    c.drawLine(x - 11 * u, y - 1 * u, x + 10 * u, y - 1 * u, strokep(INK, 2 * u))
    draw(c, oval(x - 10 * u, y - 2 * u, 3 * u, 3 * u), '#222226', INK, max(1.2, u * 0.6))
    c.drawPath(rect(x - 9 * u, y - 24 * u, 18 * u, 2 * u), fillp('#d0603a'))


def gift_box(c, x, y, w, h, col, rib='#f2d36b'):
    draw(c, rect(x - w / 2, y - h, w, h), col, INK, 3)
    c.drawRect(skia.Rect.MakeXYWH(x - w * 0.06, y - h, w * 0.12, h), fillp(rib))
    draw(c, rect(x - w / 2 - w * 0.04, y - h - h * 0.14, w * 1.08, h * 0.16), shade(col, 0.1), INK, 3)
    c.drawRect(skia.Rect.MakeXYWH(x - w * 0.06, y - h - h * 0.14, w * 0.12, h * 0.16), fillp(rib))
    c.drawPath(smooth_path([(x, y - h - h * 0.14), (x - w * 0.18, y - h - h * 0.34), (x - w * 0.08, y - h - h * 0.14)]), fillp(rib))
    c.drawPath(smooth_path([(x, y - h - h * 0.14), (x + w * 0.18, y - h - h * 0.34), (x + w * 0.08, y - h - h * 0.14)]), fillp(rib))


def wok_stove(c, x, y, s, T, fire=1.0, seed=0):
    """round brick stove with a big wok and flames; y = ground"""
    sw = 3
    draw(c, rrect(x - 120 * s, y - 150 * s, 240 * s, 150 * s, 18 * s), '#9a5a42', INK, sw)
    for r in range(4):
        for k in range(5):
            bx = x - 120 * s + (k + (r % 2) * 0.5) * 48 * s
            c.drawLine(bx, y - 150 * s + r * 37 * s, bx, y - 113 * s + r * 37 * s, strokep(shade('#9a5a42', -0.25), 2))
        c.drawLine(x - 120 * s, y - 113 * s + r * 37 * s, x + 120 * s, y - 113 * s + r * 37 * s, strokep(shade('#9a5a42', -0.25), 2))
    draw(c, rrect(x - 40 * s, y - 70 * s, 80 * s, 60 * s, 30 * s), '#2a1a14', INK, sw)
    fl = 0.8 + 0.2 * math.sin(T * 13 + seed)
    glow(c, x, y - 40 * s, 90 * s, '#ff9a3a', 0.7 * fire * fl)
    for k in range(3):
        hh = (34 + 12 * math.sin(T * 11 + k * 2 + seed)) * s
        c.drawPath(smooth_path([(x - 20 * s + k * 18 * s, y - 16 * s), (x - 14 * s + k * 18 * s, y - 16 * s - hh), (x - 6 * s + k * 18 * s, y - 16 * s)]),
                   fillp('#ffb040', 0.9 * fire))
    # wok
    draw(c, smooth_path([(x - 150 * s, y - 170 * s), (x - 100 * s, y - 130 * s), (x, y - 118 * s), (x + 100 * s, y - 130 * s),
                         (x + 150 * s, y - 170 * s)], False, 0.5), '#3a3a40', INK, sw)
    draw(c, oval(x, y - 170 * s, 150 * s, 22 * s), '#2a2a30', INK, sw)
    # food tossed in the wok
    for k in range(9):
        ph = (T * 1.6 + hash01(k, seed)) % 1.0
        jump = math.sin(ph * math.pi) * 40 * s * (1 if k % 3 == 0 else 0.35)
        fx = x + (hash01(k, seed + 1) - 0.5) * 200 * s
        draw(c, oval(fx, y - 178 * s - jump, 12 * s, 7 * s), ['#e8a040', '#7fbf5a', '#d0603a', '#f2d070'][k % 4], INK, 2)
    c.drawLine(x + 150 * s, y - 172 * s, x + 220 * s, y - 182 * s, strokep(INK, 12 * s))


def steam_puffs(c, x, y, T, s=1.0, n=7, a=0.55, seed=0):
    for k in range(n):
        ph = (T * 0.55 + k / n + hash01(k, seed)) % 1.0
        px = x + math.sin(ph * 5 + k) * 34 * s + (k - n / 2) * 14 * s
        py = y - ph * 420 * s
        r = (22 + 50 * ph) * s
        c.drawCircle(px, py, r, fillp('#ffffff', a * math.sin(ph * math.pi) * 0.7))


# ------------------------------------------------------------------ simplified crowd figure (for far shots)
def tiny(c, x, y, s, i, T, walk=0.0, cheer=0.0, d=1, cup=False):
    """small guest: head + body + legs; y = feet; ~90*s tall"""
    sk = SKINS[i % 6]
    top = TOPS[(i * 7) % 12]
    hc = '#9a968e' if i % 7 == 4 else HAIRS[(i * 5) % 6]
    ph = T * 8 + i
    sw = max(1.0, 2.2 * s)
    for k, off in enumerate((0, math.pi)):
        a = math.sin(ph + off) * 0.45 * walk
        c.drawLine(x + (k - 0.5) * 8 * s, y - 26 * s, x + (k - 0.5) * 8 * s + math.sin(a) * 22 * s, y, strokep(INK, 5 * s + sw))
        c.drawLine(x + (k - 0.5) * 8 * s, y - 26 * s, x + (k - 0.5) * 8 * s + math.sin(a) * 22 * s, y,
                   strokep(['#2f3440', '#3a3a48', '#4a4238'][i % 3], 5 * s))
    bob = abs(math.sin(ph)) * 2 * s * walk
    body = smooth_path([(x - 14 * s, y - 24 * s - bob), (x - 13 * s, y - 50 * s - bob), (x, y - 56 * s - bob), (x + 13 * s, y - 50 * s - bob),
                        (x + 14 * s, y - 24 * s - bob)], True, 0.4)
    if cheer > 0:
        for side in (-1, 1) if i % 2 else (1,):
            up = cheer * (0.7 + 0.3 * math.sin(T * 6 + i))
            hx, hy = x + side * 20 * s, y - lerp(34, 80, up) * s - bob
            c.drawLine(x + side * 10 * s, y - 48 * s - bob, hx, hy, strokep(INK, 3.4 * s + sw * 0.5))
            if cup and side == 1:
                draw(c, rect(hx - 4 * s, hy - 12 * s, 8 * s, 10 * s), '#f2ead8', INK, sw * 0.6)
            c.drawCircle(hx, hy, 4.2 * s, fillp(sk))
    draw(c, body, top, INK, sw)
    hy = y - 70 * s - bob
    draw(c, oval(x + d * 1 * s, hy, 14 * s, 14 * s), sk, INK, sw)
    c.drawPath(smooth_path([(x - 14 * s, hy + 1 * s), (x - 13 * s, hy - 11 * s), (x, hy - 15 * s), (x + 13 * s, hy - 11 * s),
                            (x + 14 * s, hy + 1 * s), (x + 8 * s, hy - 7 * s), (x - 8 * s, hy - 7 * s)], True, 0.4), fillp(hc))
    if s > 0.5:
        for e in (-1, 1):
            c.drawCircle(x + d * 3 * s + e * 5 * s, hy + 1 * s, 1.4 * s, fillp(INK))


def seated_tiny(c, x, y, s, i, T, cheer=0.0, cup=False):
    """guest seen sitting at a table (upper body only above the table edge)"""
    tiny(c, x, y + 26 * s, s, i, T, 0.0, cheer, 1, cup)


# ------------------------------------------------------------------ skies / backgrounds
DUSK = ['#2f3463', '#7a5f8a', '#d98a78', '#f4b77e']
DAY = ['#79b4e0', '#a9d2ee', '#d8ecf4', '#eef6f2']
GOLD = ['#6a6a9a', '#d48a7a', '#f3b468', '#fde3b0']


def sky(c, cols, glow_sun=None):
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=lin(0, 0, 0, VH * 0.62, cols, [0, 0.4, 0.75, 1.0])))
    if glow_sun:
        x, y, r, col, a = glow_sun
        glow(c, x, y, r, col, a)


def mountains(c, cam, T, mood='dusk', base=820):
    pal = {'dusk': ('#6f6a98', '#565a82', '#434a68'), 'day': ('#a9c1d6', '#86a7a0', '#6a9270'),
           'gold': ('#b58a9a', '#8a7088', '#6a5a6a'), 'night': ('#2c3050', '#23283f', '#1b2032')}[mood]
    with vlayer(c, cam, 0.12):
        ridge(c, -600, 1700, base - 150, 160, 1.3, 1.1, pal[0], True, 2600, 2.0)
    with vlayer(c, cam, 0.25):
        ridge(c, -600, 1700, base - 60, 120, 4.1, 1.6, pal[1], True, 2600, 2.0)
    with vlayer(c, cam, 0.4):
        ridge(c, -600, 1700, base + 10, 70, 2.7, 2.2, pal[2], True, 2600, 2.0)


def sun_disc(c, x, y, r, col='#fff0c0', a=1.0):
    glow(c, x, y, r * 5, '#ffd38a', 0.5 * a)
    c.drawCircle(x, y, r, fillp(col, a))


# ------------------------------------------------------------------ the courtyard (hook + loop set)
H1 = 640
U1 = H1 / 90.0
G1 = 1560            # Xu's ground line
XU1 = 410
ROWS = [(948, 1.7, [150, 345, 540, 735, 930]), (1030, 2.4, [70, 330, 590]), (1150, 3.4, [40, 700, 1040]),
        (1300, 4.6, [-80, 1100])]
BRO_X, BRO_G, BRO_H = 860, 1036, 190


def court_bg(c, cam, T, mood='dusk', lights=0.35, lit_houses=0.3, sky_cols=None, sun=None):
    sky(c, sky_cols or {'dusk': DUSK, 'day': DAY, 'gold': GOLD}[mood])
    if sun:
        with vlayer(c, cam, 0.05):
            sun_disc(c, *sun)
    mountains(c, cam, T, mood if mood != 'gold' else 'gold')
    wall = {'dusk': '#c9c2c8', 'day': '#efe9dc', 'gold': '#f2dcc0'}[mood]
    with vlayer(c, cam, 0.6):
        for k, (hx, hw, hh) in enumerate(((60, 260, 190), (330, 220, 150), (820, 280, 200), (1080, 240, 170), (580, 200, 120))):
            house_cn(c, hx, 905, hw, hh, wall, '#4c5560' if mood != 'gold' else '#5a4a50', k, lit_houses)
        for k, x in enumerate((-80, 190, 460, 700, 980, 1180)):
            tree_round(c, x, 915, 150 + 30 * (k % 2), '#4a6a50' if mood == 'dusk' else '#5f8a5a', T, k)
    with vlayer(c, cam, 1.0):
        gcol = {'dusk': ('#8f8a98', '#6e6a7c'), 'day': ('#d6cdb8', '#c2b89f'), 'gold': ('#e2c6a0', '#c8a884')}[mood]
        c.drawRect(skia.Rect.MakeLTRB(-800, 900, 1900, 2600), fillp(None, 1, shader=lin(0, 900, 0, 1920, list(gcol))))
        for k in range(-14, 15):                       # paving joints in perspective
            c.drawLine(540 + k * 40, 900, 540 + k * 260, 2000, strokep('#000000', 1.6, 0.07))
        for k in range(12):
            yy = 900 + (k ** 1.7) * 9
            c.drawLine(-800, yy, 1900, yy, strokep('#000000', 1.4, 0.06))


def court_tables(c, T, mood='dusk', dishes=0.0):
    cloth = {'dusk': '#d8d2dc', 'day': '#f3ede2', 'gold': '#f6e6d0'}[mood]
    sc = {'dusk': '#8a4a52', 'day': '#c0504a', 'gold': '#c0504a'}[mood]
    for y, u, xs in ROWS:
        for x in xs:
            table(c, x, y, u, T, cloth, True, dishes, sc)


def court_lights(c, T, on):
    pole(c, -30, 620, 1320, 10)
    pole(c, 1110, 600, 1320, 10)
    string_lights(c, -30, 640, 1110, 620, 90, 14, T, on, seed=1)
    string_lights(c, -30, 700, 1110, 760, 140, 12, T, on, seed=2, r=8)


def brother_bg(c, tau):
    """older brother, small in the background, stacking stools beside a stack (loops with the opening)"""
    u = BRO_H / 90.0
    for k in range(4):
        stool(c, BRO_X + 58, BRO_G - k * 9 * u, u * 1.0, '#8a4a52')
    ph = (tau * 0.5) % 1.0
    lift = math.sin(ph * math.pi)
    hold_x, hold_y = lerp(-18, 4, lift) + 20, lerp(-30, -62, lift)
    draw_person(c, BRO, BRO_X, BRO_G, BRO_H, dict(facing=0.6, expr='neutral', lhand=(hold_x - 14, hold_y),
                                                  rhand=(hold_x + 6, hold_y), shadow=True), tau)
    sx, sy = BRO_X + (hold_x - 4) * u, BRO_G + hold_y * u
    stool(c, sx, sy + 10 * u, u * 0.9, '#8a4a52')


def leaf(c, tau):
    ph = (tau / 3.3) % 1.0
    x = lerp(980, 160, ph)
    y = 760 + 300 * ph + 40 * math.sin(ph * 9)
    c.save()
    c.translate(x, y)
    c.rotate(ph * 540)
    draw(c, smooth_path([(-14, 0), (0, -7), (14, 0), (0, 7)]), '#c8843a', INK, 1.5)
    c.restore()


def xu_seated(c, x, g, h, T, nod=0.3, expr='lonely', glow_a=1.0, mouth=None, look=0.0):
    u = h / 90.0
    y = g + 6 * u                                  # feet origin; hips rest on the stool at g - 18u
    stool(c, x, g, u)
    st = dict(legs='none', facing=0.35, expr=expr, nod=nod, lhand=(-5, -38), rhand=(6, -38), hold=phone_hold(glow_a),
              shadow=False, look=look)
    if mouth is not None:
        st['mouth'] = mouth
    person(c, XU, x, y, h, T, gest=None, **st)
    legs_side(c, XU, x, y, h, 1, 13, 15, 0)
    glow(c, x + 2 * u, y - 46 * u, 34 * u, '#bcd4ff', 0.18 * glow_a)


def court_scene(c, cam, tau, T, mouth=None):
    """t=0 frame: dusk, rows of EMPTY round tables, Xu alone at the front with his phone, brother far behind"""
    court_bg(c, cam, T, 'dusk', lights=0.35)
    with vlayer(c, cam, 1.0):
        court_lights(c, tau, 0.35)
        for i, (y, u, xs) in enumerate(ROWS):
            for x in xs:
                table(c, x, y, u, tau, '#d8d2dc', True, 0.0, '#8a4a52')
            if i == 1:
                brother_bg(c, tau)
        table(c, 760, G1 - 20, U1, tau, '#e2dce4', True, 0.0, '#8a4a52')
        xu_seated(c, XU1, G1, H1, tau, 0.35, 'lonely', 1.0, mouth)
        leaf(c, tau)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a2450', 0.10))
    K.vvignette(c, 0.42)


def cam_open(lt):
    return vcam(lt, 3.3, (540, 960, 1.0), (500, 1010, 1.09), 'io', 0.35, 1)


def sh_open(c, lt, dur, T):
    court_scene(c, cam_open(lt), lt, T)


def sh_name(c, lt, dur, T):
    """line 2a: close on Xu's face lit by the phone, empty tables soft behind"""
    cam = vcam(lt, dur, (540, 980, 1.0), (560, 940, 1.07), 'io', 0.35, 2)
    bg = VCam(300 + lt * 30, 1150, 1.8)
    soft_blur_layer(c, lambda: (court_bg(c, bg, T, 'dusk'), vlayer_tables(c, bg, T)), 9)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a2450', 0.12))
    with vlayer(c, cam, 1.0):
        h = 1400
        xu_seated(c, 520, 1990, h, T, 0.25 + 0.1 * math.sin(lt * 0.8), 'lonely', 1.0, 0, look=0.0)
    K.vvignette(c, 0.45)


def vlayer_tables(c, cam, T):
    with vlayer(c, cam, 1.0):
        court_lights(c, T, 0.4)
        for y, u, xs in ROWS:
            for x in xs:
                table(c, x, y, u, T, '#d8d2dc', True, 0.0, '#8a4a52')


# ------------------------------------------------------------------ memory: two boys and their grandmother (soft, sepia)
def memory_set(c, cam, T):
    sky(c, ['#9ab8d8', '#c8dcea', '#eef0e6', '#f4eedc'])
    mountains(c, cam, T, 'day', 900)
    with vlayer(c, cam, 1.0):
        c.drawPath(smooth_path([(-600, 1180), (200, 1120), (700, 1150), (1700, 1100), (1700, 2600), (-600, 2600)]), fillp('#9ab87a'))
        house_cn(c, 260, 1180, 420, 300, '#efe8da', '#5a6068', 7, 0.0, 1)
        tree_round(c, 900, 1190, 360, '#5f8a5a', T, 3)
        for k in range(18):
            x = -200 + k * 90
            c.drawLine(x, 1600 + (k % 3) * 60, x + 8, 1570 + (k % 3) * 60, strokep('#6f9a52', 5))


def sh_memory(c, lt, dur, T):
    """line 2b: grandmother with the two little boys outside a simple hillside house; on 'then she died too' she fades
    into a soft warm glow and the boys are left holding hands"""
    cam = vcam(lt, dur, (470, 900, 1.06), (600, 930, 1.14), 'lin', 0.3, 3)
    fade = ease_io(ramp(T, 9.7, 10.9))

    def scene():
        memory_set(c, cam, T)
        with vlayer(c, cam, 1.0):
            g = 1250
            gx, hg = 640, 480
            ug = hg / 90.0
            xk, xb, hk, hb = gx - 150, gx - 280, 250, 330
            gk, gb = g + 30, g + 20
            uk, ub = hk / 90.0, hb / 90.0
            pg = (gx - 92, g - 150)                    # little Xu's right hand in grandma's left hand
            pb = (xk - 58, g - 108)                    # brother's right hand holds little Xu's left hand
            loc = lambda P, x0, g0, uu: ((P[0] - x0) / uu, (P[1] - g0) / uu)
            if fade < 1:
                c.saveLayerAlpha(None, int(255 * (1 - fade)))
                draw_person(c, GRAN, gx, g, hg, dict(facing=-0.25, expr='kind', rot=-5, nod=0.35, lhand=loc(pg, gx, g, ug),
                                                    rhand=(19, -38), shadow=True), T)
                c.drawLine(gx + 21 * ug, g - 37 * ug, gx + 25 * ug, g, strokep(INK, 7))
                c.drawLine(gx + 21 * ug, g - 37 * ug, gx + 25 * ug, g, strokep('#8a6040', 4.5))
                c.restore()
            if fade > 0:
                glow(c, gx, g - 260, 300, '#ffe6b0', 0.75 * math.sin(math.pi * min(1.0, fade * 1.15)) + 0.25 * fade)
                for k in range(10):
                    ph = (T * 0.35 + k / 10) % 1
                    c.drawCircle(gx + math.sin(k * 2.3 + T) * 110, g - 100 - ph * 480, 6 + 4 * hash01(k, 5),
                                 fillp('#fff4d0', fade * 0.8 * math.sin(ph * math.pi)))
            draw_person(c, KID_BRO, xb, gb, hb, dict(facing=0.3, expr='sad' if fade > 0.3 else 'smile',
                                                    lhand=(-15, -31), rhand=loc(pb, xb, gb, ub)), T)
            rh_k = loc(pg, xk, gk, uk) if fade < 0.4 else (15, -31)
            draw_person(c, KID_XU, xk, gk, hk, dict(facing=0.25 - 0.55 * fade, expr='sad' if fade > 0.3 else 'smile',
                                                   lhand=loc(pb, xk, gk, uk), rhand=rh_k, look=0.5 * fade), T)
    sepia_layer(c, scene, 0.8)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(540, 1000, 1100, [hexc('#000000', 0), hexc('#3a2a1a', 0.55)])))


# ------------------------------------------------------------------ line 3: he records a video asking strangers to come
def sh_post(c, lt, dur, T):
    cam = vcam(lt, dur, (470, 1000, 1.08), (620, 980, 1.12), 'lin', 0.35, 4)
    court_bg(c, cam, T, 'dusk')
    with vlayer(c, cam, 1.0):
        court_lights(c, T, 0.35)
        for y, u, xs in ROWS:
            for x in xs:
                table(c, x, y, u, T, '#d8d2dc', True, 0.0, '#8a4a52')
        table(c, 900, 1500, 6.0, T, '#e2dce4', True, 0.0, '#8a4a52')
        h = 720
        u = h / 90.0
        x, g = 440, 1640
        up = ease_out(ramp(lt, 0.15, 0.7))
        open_ = ease_io(ramp(lt, 1.1, 1.8)) * (1 - 0.4 * ease_io(ramp(lt, 3.4, 4.0)))
        draw_person(c, XU, x, g, h, dict(facing=0.35, expr='moved' if lt > 1.0 else 'lonely', lhand=None, rhand=None,
                                         nod=-0.2), T)
        # left arm: open hand toward the empty tables
        sway = 1.5 * math.sin(lt * 2.0)
        arm(c, x, g, h, XU, -1, (lerp(-15, -22, open_), lerp(-40, -46, open_)), (lerp(-14, -36, open_) + sway, lerp(-30, -48, open_)))
        # right arm: phone held up at arm's length facing him (we see the back of the phone)
        hx, hy = arm(c, x, g, h, XU, 1, (lerp(16, 22, up), lerp(-40, -58, up)), (lerp(10, 20, up), lerp(-36, -72, up)))
        phone_slab(c, hx + 2 * u, hy - 4 * u, 7 * u, 12 * u, 10, 0.0)
        glow(c, x + 6 * u, g - 72 * u, 26 * u, '#bcd4ff', 0.25 * up)
        # tiny "recording" light: a plain red dot on the phone back
        if up > 0.8 and (lt * 2) % 1 < 0.6:
            c.drawCircle(hx + 4 * u, hy - 8.5 * u, 0.9 * u, fillp('#ff4040'))
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a2450', 0.08))
    K.vvignette(c, 0.4)


# ------------------------------------------------------------------ "He expected ten, maybe twenty": days pass, sky time-lapse
def sh_timelapse(c, lt, dur, T):
    u_ = clamp(lt / dur)
    cam = vcam(lt, dur, (540, 1000, 1.12), (540, 960, 1.02), 'io', 0.3, 5)
    k = (u_ * 1.6) % 1.0                    # one fast sun arc, then the next day starting
    day = math.sin(k * math.pi)
    cols = [mix(DUSK[i], DAY[i], day) for i in range(4)]
    sun = (lerp(-60, 1140, k), 900 - 620 * math.sin(k * math.pi), 46, '#fff0c0', 1.0)
    court_bg(c, cam, T, 'dusk' if day < 0.5 else 'day', sky_cols=cols, sun=sun)
    with vlayer(c, cam, 1.0):
        court_lights(c, T, 0.35 * (1 - day))
        for y, u, xs in ROWS:
            for x in xs:
                table(c, x, y, u, T, mix('#d8d2dc', '#f3ede2', day), True, 0.0, mix('#8a4a52', '#c0504a', day))
                sx = (k - 0.5) * 160 * u / 4
                c.drawOval(skia.Rect.MakeLTRB(x - 30 * u + sx, y - 3 * u, x + 30 * u + sx, y + 4 * u), fillp('#000000', 0.12))
        table(c, 760, G1 - 20, U1, T, mix('#e2dce4', '#f3ede2', day), True, 0.0, mix('#8a4a52', '#c0504a', day))
        xu_seated(c, XU1, G1, H1, T, 0.1 + 0.2 * math.sin(lt * 3), 'lonely', 1.0 - 0.5 * day, look=0.6)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#2a2450', 0.10 * (1 - day)))
    K.vvignette(c, 0.38)


# ------------------------------------------------------------------ line 4: the cars kept coming (winding mountain road)
ROAD = [(1300, 2150), (760, 1900), (240, 1720), (420, 1560), (900, 1440), (820, 1290), (340, 1180), (380, 1060), (700, 980),
        (640, 900), (560, 860)]


def _road_pts():
    p = smooth_path(ROAD, False, 0.6)
    meas = skia.PathMeasure(p, False)
    L = meas.getLength()
    return p, meas, L


ROAD_P, ROAD_M, ROAD_L = _road_pts()


def road_at(s):
    pos, tan = ROAD_M.getPosTan(clamp(s, 0, ROAD_L - 1))
    return (pos.x(), pos.y()), (tan.x(), tan.y())


def road_scene(c, cam, T, lt, n_cars=60, cars_on=True):
    sky(c, DAY)
    with vlayer(c, cam, 0.05):
        sun_disc(c, 860, 300, 50)
    mountains(c, cam, T, 'day', 760)
    with vlayer(c, cam, 1.0):
        c.drawPath(smooth_path([(-700, 860), (200, 820), (700, 840), (1800, 800), (1800, 2800), (-700, 2800)]),
                   fillp(None, 1, shader=lin(0, 820, 0, 2200, ['#8fb070', '#6a9a50'])))
        # terraces
        for k in range(9):
            y0 = 940 + k * 140
            c.drawPath(smooth_path([(-700, y0), (0, y0 - 30 + 20 * math.sin(k)), (600, y0 + 10), (1800, y0 - 20)], False),
                       strokep('#5f8a48', 4, 0.6))
        # village at the top
        for k, (hx, hw, hh) in enumerate(((420, 120, 80), (560, 140, 100), (700, 110, 70), (300, 90, 60), (820, 100, 70))):
            house_cn(c, hx, 880, hw, hh, '#efe9dc', '#4c5560', k, 0.0, 1)
        for k in range(14):
            tree_round(c, -100 + k * 95, 900 + (k % 3) * 300 + 60 * math.sin(k), 90 + 30 * (k % 2), '#4f7a48', T, k)
        # road
        c.drawPath(ROAD_P, strokep('#5a5650', 96))
        c.drawPath(ROAD_P, strokep('#8a8680', 84))
        dash = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4)
        dash.setColor(hexc('#f2ead0', 0.8))
        dash.setPathEffect(skia.DashPathEffect.Make([30, 30], 0))
        c.drawPath(ROAD_P, dash)
        if cars_on:
            gap, v = 105, 600.0
            cars = []
            for k in range(n_cars):
                s = ROAD_L - 380 - lt * 0 - (k * gap) + lt * v - 1000 + (0 if k else 0)
                s = lt * v + 900 - k * gap
                if s < 0 or s > ROAD_L - 40:
                    continue
                (x, y), (tx, ty) = road_at(s)
                sc = lerp(0.07, 0.34, clamp((y - 860) / 1250))
                d = 1 if tx >= 0 else -1
                cars.append((y, x, sc, d, k))
            for y, x, sc, d, k in sorted(cars):
                car(c, x, y + 10 * sc, sc, CAR_COLS[k % len(CAR_COLS)], T + k, d, k % 3)
                if k % 4 == 1:
                    pass
    K.vvignette(c, 0.3)


def sh_cars(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(lerp(560, 540, e) + 3 * math.sin(lt * 0.9), lerp(1380, 1080, e), lerp(1.35, 1.0, e))
    road_scene(c, cam, T, lt + 0.4)


# ------------------------------------------------------------------ guests walk in with gifts; the farmer and his hens
CARRY = ['box', 'basket', 'box', 'fridge', 'box', 'basket', 'none', 'box', 'basket', 'box']
BOX_COLS = ['#c8343c', '#e0b040', '#3f7fb0', '#c8343c', '#5f8a5a', '#e8743a']


def walker(c, i, x, g, h, T, d=-1):
    sp = guest_spec(i)
    kind = CARRY[i % len(CARRY)]
    st = dict(facing=0.55 * d, legs='walk', phase=T * 9 + i, expr=['smile', 'happy', 'smile', 'kind'][i % 4])
    u = h / 90.0
    gy = g - abs(math.sin(T * 9 + i)) * 1.2 * u
    if kind == 'box':
        st.update(lhand=(-6, -40), rhand=(6, -40), hold=box_hold(BOX_COLS[i % 6]))
    elif kind == 'basket':
        st.update(lhand=(-8, -38), rhand=(8, -38), hold=basket_hold)
    elif kind == 'fridge':
        fridge_trolley(c, x + d * 20 * u, g, u)
        st.update(lhand=(d * 14, -50), rhand=(d * 16, -48))
        st['legs'] = 'walk'
    else:
        st.update(lhand=(-15, -31), rhand=(d * -2 + 20, -56))
    draw_person(c, sp, x, gy, h, st, T)


def arrival_bg(c, cam, T):
    court_bg(c, cam, T, 'day', lights=0.0, lit_houses=0.0)
    with vlayer(c, cam, 1.0):
        court_lights(c, T, 0.0)
        for y, u, xs in ROWS[:3]:
            for x in xs:
                table(c, x, y, u, T, '#f3ede2', True, 0.0, '#c0504a')


def sh_crowd(c, lt, dur, T):
    """'Thousands of strangers, from all over China': guests stream in carrying gifts; Xu turns, amazed"""
    cam = vcam(lt, dur, (600, 1000, 1.0), (520, 1000, 1.06), 'lin', 0.3, 6)
    arrival_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        # far stream (tiny figures) then two lanes of walkers moving left
        for k in range(26):
            x = 1250 - ((lt * 70 + k * 55) % 1500)
            tiny(c, x, 1090 + (k % 3) * 14, 0.55 + 0.05 * (k % 3), k, T, 1.0, 0, -1)
        for k in range(7):
            x = 1300 - ((lt * 150 + k * 210) % 1500) - 80
            walker(c, k + 10, x, 1380, 300, T)
        for k in range(5):
            x = 1350 - ((lt * 190 + k * 300) % 1700) - 60
            if x < 300:
                continue
            walker(c, k, x, 1610, 420, T)
        turn = ease_io(ramp(lt, 0.2, 0.7))
        person(c, XU, 210, 1700, 600, T, gest=None, facing=lerp(-0.3, 0.6, turn), expr='amazed', lhand=(-13, -36),
               rhand=(22, -50))
    K.vvignette(c, 0.3)


HEN_N = 46


def hens_flock(c, cx, g, T, lt, spread=1.0, s=1.0, d=-1, walk=1.0):
    items = []
    for k in range(HEN_N):
        hx = cx + (hash01(k, 7) - 0.3) * 640 * spread + math.sin(T * 1.3 + k) * 10
        hy = g + (hash01(k, 8) - 0.5) * 260 * spread
        items.append((hy, hx, k))
    for hy, hx, k in sorted(items):
        sc = s * lerp(0.75, 1.25, clamp((hy - g + 130 * spread) / (260 * spread)))
        hen(c, hx, hy, sc, T, k, d, walk, HEN_COLS[k % len(HEN_COLS)], peck=max(0.0, math.sin(T * 2.2 + k * 1.7)) ** 6 * 0.9)


def sh_hens(c, lt, dur, T):
    """'One farmer brought a hundred hens': the farmer walks in leading a big waddling flock; Xu, amazed"""
    cam = vcam(lt, dur, (560, 1000, 1.02), (480, 1010, 1.08), 'lin', 0.3, 7)
    arrival_bg(c, cam, T)
    with vlayer(c, cam, 1.0):
        fx = lerp(980, 700, ease_out(clamp(lt / dur)))
        person(c, FARMER, fx, 1560, 560, T, gest=None, facing=-0.55, legs='walk', phase=T * 7, expr='proud',
               lhand=(-24, -48), rhand=(14, -30))
        person(c, XU, 200, 1640, 580, T, gest=None, facing=0.6, expr='amazed', lhand=(-14, -32), rhand=(18, -58))
        hens_flock(c, fx - 40, 1770, T, lt, 0.85, 1.5, -1)
    K.vvignette(c, 0.3)


def sh_farmer(c, lt, dur, T):
    """FARMER: 'We are your family.' Hand on Xu's shoulder, other hand back toward the hens; Xu bows, hand to chest"""
    cam = vcam(lt, dur, (560, 1030, 1.0), (560, 990, 1.08), 'io', 0.3, 8)
    bg = VCam(700 + lt * 20, 1000, 1.25)
    soft_blur_layer(c, lambda: arrival_bg(c, bg, T), 7)
    with vlayer(c, cam, 1.0):
        hens_flock(c, 900, 1640, T, lt, 0.45, 2.2, -1, 0.3)
        h = 820
        u = h / 90.0
        xx, xf, g = 320, 730, 1730
        nod = 0.5 + 0.15 * math.sin(lt * 2)
        person(c, XU, xx, g, h, T, gest=None, facing=0.45, expr='moved', nod=nod, lhand=(-15, -31), rhand=None)
        arm(c, xx, g, h, XU, 1, (17, -39), (4, -48))
        tgt = ((xx + 12 * u - xf) / u, -54)
        person(c, FARMER, xf, g, h, T, gest=None, facing=-0.5, expr='kind', lhand=None, rhand=None)
        gx_, gy_ = gesture(T, 33, 0.8) if V.speaking('FARMER', T) else (0, 0)
        arm(c, xf, g, h, FARMER, -1, (-17, -42), tgt, sleeve='skin')
        arm(c, xf, g, h, FARMER, 1, (20, -40), (29 + gx_, -50 + gy_), sleeve='skin')
    K.vvignette(c, 0.32)


# ------------------------------------------------------------------ line 6: volunteer chefs; the feast moves to the square
def sh_chefs(c, lt, dur, T):
    cam = vcam(lt, dur, (500, 1020, 1.08), (600, 980, 1.0), 'lin', 0.35, 9)
    court_bg(c, cam, T, 'day', lights=0.0, lit_houses=0.0)
    with vlayer(c, cam, 1.0):
        for y, u, xs in ROWS[:2]:
            for x in xs:
                table(c, x, y, u, T, '#f3ede2', True, 0.8, '#c0504a')
        for k in range(8):
            tiny(c, 120 + k * 120, 1040 + (k % 2) * 30, 0.7, k + 40, T, 0.6 if k % 3 == 0 else 0.0, 0, 1)
        g = 1620
        wok_stove(c, 360, g, 0.95, T, 1.0, 1)
        wok_stove(c, 760, g - 10, 0.95, T + 0.4, 1.0, 2)
        steam_puffs(c, 360, g - 200, T, 1.0, 7, 0.6, 1)
        steam_puffs(c, 760, g - 210, T, 1.0, 7, 0.6, 2)
        h = 620
        u = h / 90.0
        st_a = math.sin(T * 6)
        person(c, CHEF_A, 190, g + 30, h, T, gest=None, facing=0.6, expr='happy',
               lhand=(-12, -34), rhand=(24 + 3 * st_a, -40 + 2 * math.cos(T * 6)))
        ha = (190 + (24 + 3 * st_a) * u, g + 30 + (-40 + 2 * math.cos(T * 6)) * u)
        c.drawLine(ha[0], ha[1], ha[0] + 70, ha[1] + 70, strokep(INK, 9))
        c.drawLine(ha[0], ha[1], ha[0] + 70, ha[1] + 70, strokep('#8a8a90', 5))
        draw(c, oval(ha[0] + 80, ha[1] + 78, 18, 10), '#8a8a90', INK, 3)
        toss = max(0.0, math.sin(T * 4.5))
        person(c, CHEF_B, 960, g + 20, h, T, gest=None, facing=-0.6, expr='beam', lhand=(-24, -42 - 6 * toss), rhand=(15, -31))
    K.vvignette(c, 0.3)


def square_tables():
    """grid of round tables on the big square, back to front: (x, y, u, order)"""
    out = []
    rows = [(1000, 1.6, 9), (1080, 2.0, 8), (1180, 2.5, 7), (1300, 3.1, 6), (1450, 3.8, 5), (1640, 4.6, 4), (1860, 5.5, 4)]
    o = 0
    for r, (y, u, n) in enumerate(rows):
        span = 62 * u * n
        for j in range(n):
            x = 540 - span / 2 + (j + 0.5) * span / n + (r % 2) * 20 * u
            out.append((x, y, u, o))
            o += 1
    return out


SQ_TABLES = square_tables()


def square_bg(c, cam, T, mood='gold'):
    sky(c, GOLD if mood == 'gold' else DAY)
    with vlayer(c, cam, 0.05):
        sun_disc(c, 860, 640, 60, '#fff0c0', 0.9)
    mountains(c, cam, T, 'gold' if mood == 'gold' else 'day', 880)
    with vlayer(c, cam, 1.0):
        c.drawRect(skia.Rect.MakeLTRB(-1400, 940, 2500, 3200), fillp(None, 1, shader=lin(0, 940, 0, 2000, ['#d8bf9a', '#c8a880'])))
        for k in range(-30, 31):
            c.drawLine(540 + k * 60, 940, 540 + k * 400, 2400, strokep('#000000', 1.4, 0.06))
        for k in range(16):
            yy = 940 + (k ** 1.8) * 6
            c.drawLine(-1400, yy, 2500, yy, strokep('#000000', 1.3, 0.05))
        wall = '#f2dcc0' if mood == 'gold' else '#efe9dc'
        for k in range(9):
            house_cn(c, -500 + k * 260, 945, 230, 150 + 30 * (k % 3), wall, '#5a4a50', k, 0.5 if mood == 'gold' else 0.0)


def square_lights(c, T, on, z=1.0):
    for k in range(5):
        string_lights(c, -500 + k * 80, 760 + k * 40, 1600 - k * 80, 760 + k * 40, 60 + 20 * k, 18, T, on, seed=k, r=6 + k)


def square_fill(c, T, fill, cheer=0.0, guests=1.0):
    """tables appear back-to-front as `fill` goes 0..1; guests sit at each"""
    n = len(SQ_TABLES)
    for x, y, u, o in SQ_TABLES:
        a = clamp(fill * n * 1.2 - (n - 1 - o) * 1.0) if fill < 1 else 1.0
        a = clamp(fill * 1.35 * n - o * 1.0 * 0.95) if True else a
        if a <= 0:
            continue
        pop = ease_out(clamp(a))
        if guests > 0:
            for k in range(4):
                gx = x + (k - 1.5) * 15 * u
                if a > 0.3 + 0.15 * k:
                    seated_tiny(c, gx, y - 30 * u - 4 * u * (k % 2 == 0), 0.36 * u, int(x * 7 + k) % 97, T, cheer,
                                cup=True)
        table(c, x, y + (1 - pop) * 12 * u, u * (0.6 + 0.4 * pop), T, '#f6ece0', False, 1.0, '#c0504a')


def sh_square(c, lt, dur, T):
    """'Officials moved the feast to the square': a big open square fills with tables and guests; helpers carry a table"""
    e = ease_io(clamp(lt / dur))
    cam = VCam(540 + 4 * math.sin(lt * 0.9), lerp(1250, 1180, e), lerp(1.3, 1.0, e))
    square_bg(c, cam, T, 'day')
    with vlayer(c, cam, 1.0):
        square_lights(c, T, 0.0)
        square_fill(c, T, 0.04 + 0.96 * ease_io(clamp(lt / (dur * 0.85))), 0.0)
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ the bride; Luo Chui's thanks
def couple_bg(c, cam, T, blur=8, cheer=0.0):
    def bgf():
        square_bg(c, cam, T, 'gold')
        with vlayer(c, cam, 1.0):
            square_lights(c, T, 0.8)
            square_fill(c, T, 1.0, cheer)
    soft_blur_layer(c, bgf, blur)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(760, 500, 1200, [hexc('#ffd9a0', 0.25), hexc('#ffd9a0', 0)])))


def flower(c, x, y, r):
    for k in range(5):
        a = k / 5 * 2 * math.pi
        draw(c, oval(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, r * 0.55, r * 0.55), '#e0404a', INK, max(1.0, r * 0.12))
    c.drawCircle(x, y, r * 0.35, fillp('#f2d36b'))


def groom(c, x, g, h, T, **st):
    person(c, XU, x, g, h, T, **st)
    u = h / 90.0
    if st.get('flower', True):
        flower(c, x - 7 * u, g - 50 * u, 2.6 * u)


def bride(c, x, g, h, T, **st):
    person(c, LUO, x, g, h, T, **st)
    u = h / 90.0
    hx, hy = head_xy(x, g, h, st.get('nod', 0.0))
    flower(c, hx - 11 * u, hy - 15 * u, 2.8 * u)


def sh_bride(c, lt, dur, T):
    """'His bride, Luo Chui:' the couple at the front of the square, golden light"""
    cam = vcam(lt, dur, (540, 1080, 1.0), (560, 1040, 1.07), 'io', 0.3, 11)
    bg = VCam(560 - lt * 20, 1120, 1.15)
    couple_bg(c, bg, T, 7)
    with vlayer(c, cam, 1.0):
        h = 900
        turn = ease_io(ramp(lt, 0.5, 1.2))
        groom(c, 360, 1820, h, T, gest=None, facing=0.5, expr='moved', lhand=(-15, -31), rhand=(16, -30))
        bride(c, 700, 1820, h * 0.95, T, gest=None, facing=lerp(-0.6, -0.1, turn), expr='moved', lhand=(-15, -31), rhand=(14, -32))
    K.vvignette(c, 0.3)


def sh_luo(c, lt, dur, T):
    """LUO: 'We have never met, yet everyone is so warm-hearted. Thank you all.' Hand on heart, slight bow; Xu wipes an eye;
    guests behind at the tables raise cups toward them"""
    cam = vcam(lt, dur, (520, 1060, 1.0), (545, 1010, 1.08), 'io', 0.3, 12)
    bg = VCam(600 + lt * 15, 1100, 1.25)
    couple_bg(c, bg, T, 6, ease_io(ramp(lt, 0.5, 1.5)))
    with vlayer(c, cam, 1.0):
        h = 1100
        u = h / 90.0
        g = 2040
        xx, xl = 300, 700
        wipe = ease_io(ramp(lt, 1.6, 2.1)) * (1 - ease_io(ramp(lt, 3.5, 3.9)))
        groom(c, xx, g, h, T, gest=None, facing=0.4, expr='moved', nod=0.25, lhand=(-15, -31),
              rhand=None if wipe > 0 else (11, -32), flower=True)
        if wipe > 0:
            jig = math.sin(lt * 14) * 0.8 * wipe
            arm(c, xx, g, h, XU, 1, (lerp(16, 19, wipe), lerp(-32, -60, wipe)), (lerp(16, 9, wipe), lerp(-31, -73 + jig, wipe)))
        bow = ease_io(ramp(lt, 3.75, 4.25)) * (1 - ease_io(ramp(lt, 4.7, 5.1)))
        heart = ease_io(ramp(lt, 0.1, 0.6))
        bride(c, xl, g + bow * 2 * u, h * 0.95, T, gest=None, facing=-0.15, expr='moved', nod=0.1 + 0.6 * bow,
              tear=True, lhand=None, rhand=(15, -31))
        uu = h * 0.95 / 90.0
        arm(c, xl, g + bow * 2 * u, h * 0.95, LUO, -1, (lerp(-16, -14, heart), lerp(-32, -40, heart)),
            (lerp(-15, -3, heart), lerp(-31, -47, heart)))
    K.vvignette(c, 0.3)


# ------------------------------------------------------------------ line 8: no one came empty-handed; aerial; loop
def gift_pile(c, x, g, T):
    for k, (dx, w, h, col) in enumerate(((-260, 170, 130, '#c8343c'), (-90, 150, 110, '#e0b040'), (60, 190, 150, '#3f7fb0'),
                                        (230, 150, 100, '#5f8a5a'), (-170, 130, 100, '#e8743a'), (10, 140, 110, '#c8343c'),
                                        (150, 120, 90, '#e0b040'))):
        yy = g if k < 4 else g - [130, 110, 150][k - 4] - 20
        xx = x + dx + (0 if k < 4 else 30)
        gift_box(c, xx, yy, w, h, col)
    # sacks of rice / produce (plain), vegetable baskets
    for k in range(2):
        sx = x + 360 + k * 110
        draw(c, smooth_path([(sx - 50, g), (sx - 55, g - 90), (sx - 30, g - 130), (sx + 30, g - 130), (sx + 55, g - 90), (sx + 50, g)]),
             '#e6dcc4', INK, 3)
        c.drawLine(sx - 30, g - 120, sx + 30, g - 120, strokep('#b0a080', 5))
    for k in range(2):
        bx = x - 420 + k * 140
        veg(c, bx, g - 70, 7)
        draw(c, poly([(bx - 70, g - 70), (bx + 70, g - 70), (bx + 52, g), (bx - 52, g)]), '#b98a4a', INK, 3)


def sh_gifts(c, lt, dur, T):
    """'He'd told everyone to bring nothing.' The couple beside a heap of gifts: boxes, baskets, sacks, a fridge, hens in a pen"""
    cam = vcam(lt, dur, (500, 1080, 1.0), (580, 1040, 1.07), 'lin', 0.3, 13)
    couple_bg(c, VCam(560, 1100, 1.1), T, 7, 0.4)
    with vlayer(c, cam, 1.0):
        g = 1640
        c.save()
        c.translate(720, g - 20)
        c.scale(0.85, 0.85)
        for k in range(10):                     # hen pen (low fence) behind the heap
            hen(c, -40 + (k % 5) * 70 + (k // 5) * 30, -150 + (k // 5) * 40, 0.95, T, k + 50, -1 if k % 2 else 1, 0.2,
                HEN_COLS[k % 7], peck=max(0.0, math.sin(T * 2 + k)) ** 6)
        for k in range(9):
            px = -80 + k * 45
            c.drawLine(px, -80, px, -170, strokep(INK, 9))
            c.drawLine(px, -80, px, -170, strokep('#c8a070', 5))
        c.drawLine(-90, -150, 290, -150, strokep('#c8a070', 6))
        c.drawLine(-90, -110, 290, -110, strokep('#c8a070', 6))
        fridge_trolley(c, -330, -40, 6.2)
        gift_pile(c, 0, 60, T)
        c.restore()
        h = 600
        bride(c, 170, g + 60, h * 0.95, T, gest=None, facing=0.55, expr='beam', lhand=(-15, -31), rhand=(15, -31))
        groom(c, 390, g + 60, h, T, gest=None, facing=0.55, expr='moved', lhand=(-15, -31), rhand=(25, -27))
    K.vvignette(c, 0.3)


def sh_aerial(c, lt, dur, T):
    e = ease_io(clamp(lt / dur))
    cam = VCam(540, lerp(1180, 1000, e), lerp(1.45, 0.92, e))
    square_bg(c, cam, T, 'gold')
    with vlayer(c, cam, 1.0):
        square_lights(c, T, 1.0)
        square_fill(c, T, 1.0, 0.5 + 0.5 * math.sin(T * 1.5) ** 2)
    c.drawRect(skia.Rect.MakeWH(VW, VH), fillp(None, 1, shader=rad(540, 700, 1300, [hexc('#ffd9a0', 0.2), hexc('#ffd9a0', 0)])))
    K.vvignette(c, 0.32)


def sh_loop(c, lt, dur, T):
    """match-cut back to the dusk courtyard; settles exactly on the opening frame (t=0 composition)"""
    u = ease_out(clamp(lt / dur))
    tau = T - TOTAL
    a = cam_open(0)
    cam = VCam(lerp(470, a.cx, u), lerp(1050, a.cy, u), lerp(1.2, a.z, u))
    court_scene(c, cam, tau, tau, mouth=0)
    if lt < 0.25:
        c.drawRect(skia.Rect.MakeWH(VW, VH), fillp('#fff4e0', 0.6 * (1 - lt / 0.25)))


# ------------------------------------------------------------------ overlays
def draw_hook(c, T):
    """0..2.2 s: bold two-line hook, left of centre in the upper band (clear of the top-right UI and of faces)"""
    if T >= 2.25:
        return
    a = 1 - ramp(T, 1.95, 2.25)
    l1, l2 = 'HE EXPECTED 20', 'WEDDING GUESTS…'
    sz = 96
    while True:
        f = font(FONT_SUB, sz)
        w1, w2 = f.measureText(l1), f.measureText(l2)
        if max(w1, w2) <= 720 or sz <= 50:
            break
        sz -= 2
    cx, cy = 460, 300
    pulse = 1 + 0.012 * math.sin(T * 7) + 0.05 * math.exp(-T * 6)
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
        x, y = 56, 462
        draw(c, rrect(x - 18, y - 26, w + 36, 52, 26), '#000000', None, 0, fa=0.42 * a)
        draw_text(c, text, x, y + 10, f, '#f4f1ea', 'left', a=0.95 * a)


# ------------------------------------------------------------------ shot list
SHOTS = [
    (0.0, 3.30, sh_open), (3.30, 5.86, sh_name), (5.86, 11.26, sh_memory), (11.26, 15.50, sh_post),
    (15.50, 17.93, sh_timelapse), (17.93, 21.33, sh_cars), (21.33, 23.13, sh_crowd), (23.13, 25.50, sh_hens),
    (25.50, 27.36, sh_farmer), (27.36, 29.16, sh_chefs), (29.16, 31.63, sh_square), (31.63, 33.38, sh_bride),
    (33.38, 38.49, sh_luo), (38.49, 41.06, sh_gifts), (41.06, 43.13, sh_aerial), (43.13, 999, sh_loop),
]
CUTS = [s[0] for s in SHOTS[1:]]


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
def sfx(n):
    from scipy.signal import lfilter, butter
    from scipy.ndimage import uniform_filter1d
    SR = K.SR
    rng = np.random.default_rng(1031)
    fx = np.zeros(n)
    t_ = lambda d: np.arange(int(d * SR)) / SR

    def bp(x, lo, hi):
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
        return lfilter(b, a, x)

    def lp(x, fc):
        b, a = butter(2, fc / (SR / 2))
        return lfilter(b, a, x)

    def fade(x, fi=0.3, fo=0.3):
        x = x.copy()
        a, b = int(fi * SR), int(fo * SR)
        if a:
            x[:a] *= np.linspace(0, 1, a)
        if b:
            x[-b:] *= np.linspace(1, 0, b)
        return x

    def crickets(d, seed=0):
        r2 = np.random.default_rng(seed)
        out = np.zeros(int(d * SR))
        for _ in range(int(d * 3)):
            t0 = r2.uniform(0, d - 0.3)
            f0 = r2.uniform(4200, 5200)
            for j in range(r2.integers(3, 6)):
                t = t_(0.025)
                K.place(out, np.sin(2 * np.pi * f0 * t) * np.sin(np.pi * t / 0.025) * 0.03, t0 + j * 0.045)
        return out

    def whoosh(d=0.3, g=0.03):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 500, 4500)
        return x * np.sin(np.pi * t / d) ** 2 / np.abs(x).max() * g

    def chime(g=0.05):
        t = t_(1.8)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) * a for f, dcy, a in ((1318.5, 2.6, 1.0), (1975.5, 3.2, 0.5), (2637, 4.5, 0.25)))
        return x / np.abs(x).max() * g

    def engine(d, f0=55, g=0.06, seed=0):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        nz = lp(r2.standard_normal(len(t)), 180)
        x = nz / np.abs(nz).max() + 0.5 * np.sin(2 * np.pi * f0 * t * (1 + 0.03 * np.sin(2 * np.pi * 0.7 * t))) + \
            0.25 * np.sin(4 * np.pi * f0 * t)
        return x / np.abs(x).max() * g

    def horn(d=0.12, f=420, g=0.03):
        t = t_(d)
        x = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * 1.26 * t) * 0.5
        x = lp(x, 2200)
        env = np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.02)
        return x * env / np.abs(x).max() * g

    def murmur(d, seed=0, nvoices=22):
        t = t_(d)
        r2 = np.random.default_rng(seed)
        x = bp(r2.standard_normal(len(t)), 250, 2200)
        voices = np.zeros(len(t))
        for _ in range(nvoices):
            f0 = r2.uniform(150, 360)
            ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.08 * np.sin(2 * np.pi * r2.uniform(2, 5) * t + r2.uniform(0, 6)))) / SR
            voices += np.sin(ph) * (0.5 + 0.5 * np.sin(2 * np.pi * r2.uniform(0.3, 1.2) * t + r2.uniform(0, 6))) ** 2
        x = x / np.abs(x).max() * 0.6 + bp(voices, 250, 1300) / (np.abs(voices).max() + 1e-9)
        return x / np.abs(x).max()

    def cluck(g=0.05, seed=0):
        """gentle hen 'buk-buk': two or three short pitched-down noisy blips"""
        r2 = np.random.default_rng(seed)
        out = np.zeros(int(0.6 * SR))
        n_ = r2.integers(2, 4)
        f0 = r2.uniform(600, 820)
        for j in range(n_):
            d = r2.uniform(0.05, 0.08)
            t = t_(d)
            f = f0 * (1.15 - 0.35 * t / d) * (1.0 if j < n_ - 1 else 1.25)
            ph = 2 * np.pi * np.cumsum(f) / SR
            x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * (1 + 0.4 * r2.standard_normal(len(t)) * 0.3)
            x = bp(x, 400, 3200) * np.sin(np.pi * t / d) ** 1.5
            K.place(out, x / (np.abs(x).max() + 1e-9) * g * (0.8 if j < n_ - 1 else 1.0), j * r2.uniform(0.1, 0.14))
        return out

    def sizzle(d, g=0.03):
        t = t_(d)
        x = bp(rng.standard_normal(len(t)), 2500, 9000)
        pops = np.zeros(len(t))
        for _ in range(int(d * 40)):
            i = rng.integers(0, len(t) - 200)
            pops[i:i + 200] += rng.standard_normal(200) * np.exp(-np.arange(200) / 30) * rng.uniform(0.2, 0.8)
        x = x / np.abs(x).max() * (0.7 + 0.3 * np.sin(2 * np.pi * 0.6 * t)) + 0.4 * pops
        return x / np.abs(x).max() * g

    def clang(g=0.03):
        t = t_(0.5)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, dcy in ((910, 9), (1530, 11), (2470, 14)))
        return x / np.abs(x).max() * g

    def claps(d, rate=14.0, g=0.05):
        out = np.zeros(int(d * SR) + SR)
        for _ in range(int(d * rate)):
            t0 = rng.uniform(0, d)
            t = t_(0.03)
            K.place(out, bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 160) * g * rng.uniform(0.4, 1.0), t0)
        return out[:int(d * SR)]

    def step(g=0.03):
        t = t_(0.07)
        return (bp(rng.standard_normal(len(t)), 300, 2500) * np.exp(-t * 80) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 60) * 0.5) * g

    def tick(g=0.03):
        t = t_(0.06)
        return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) * g

    tt = np.arange(n) / SR
    # dusk courtyard ambience: crickets + faint air, same level at both ends of the loop
    amb = bp(np.random.default_rng(4).standard_normal(n), 200, 1200)
    amb = amb / np.abs(amb).max() * 0.006
    lvl = np.where((tt < 17.6) | (tt >= 43.13), 1.0, 0.0)
    lvl = np.where((tt >= 5.86) & (tt < 11.26), 0.4, lvl)
    lvl = uniform_filter1d(lvl, int(0.3 * SR))
    lvl[:int(0.2 * SR)] = 1.0
    lvl[-int(0.2 * SR):] = 1.0
    fx += (amb + crickets(TOTAL + 1, 3)[:n] * 0.7) * lvl
    # memory: soft chime as grandma fades
    K.place(fx, chime(0.045), 9.75)
    # phone recording tick
    K.place(fx, tick(0.025), 11.95)
    # time-lapse whoosh
    K.place(fx, whoosh(1.6, 0.03), 15.6)
    # cars: engines + a few friendly horn taps
    K.place(fx, fade(engine(5.0, 55, 0.05, 1), 0.6, 1.2), 17.9)
    K.place(fx, fade(engine(3.0, 70, 0.025, 2), 0.4, 1.0), 18.6)
    for t0, f in ((19.0, 420), (19.16, 420), (20.3, 380), (20.85, 460)):
        K.place(fx, horn(0.11, f, 0.022), t0)
    # crowd arriving: murmur + steps
    mur = murmur(25.0, 9)
    K.place(fx, fade(mur * 0.02, 0.8, 1.0), 21.2)
    for k in range(18):
        K.place(fx, step(0.025 * (0.7 + 0.3 * rng.random())), 21.35 + k * 0.1 + 0.02 * rng.standard_normal())
    # hens
    for k, t0 in enumerate((23.25, 23.9, 24.45, 25.0, 25.35, 26.1, 26.9, 27.2, 38.7, 39.6, 40.4)):
        K.place(fx, cluck(0.032 if t0 < 25.5 or t0 > 38 else 0.018, k), t0)
    # chefs: sizzle + ladle clang
    K.place(fx, fade(sizzle(2.2, 0.03), 0.15, 0.5), 27.3)
    K.place(fx, clang(0.02), 27.8)
    K.place(fx, clang(0.018), 28.5)
    # feast: warm murmur to the end of the aerial, applause on "Thank you all"
    K.place(fx, fade(murmur(14.0, 12) * 0.018, 1.0, 1.2), 29.0)
    K.place(fx, fade(claps(3.2, 26, 0.05), 0.3, 1.6), 37.4)
    for tc in CUTS:
        K.place(fx, whoosh(0.28, 0.022), tc - 0.14)
    return fx


def build_audio():
    n = int(round(TOTAL * K.SR))
    voice = np.zeros(n)
    voice[:min(n, len(V.x))] = V.x[:n]
    x = K.load_track(MUSIC)
    # video bars 0-5 tender (track bars 0-5: lonely tables, memory, the post) -> 5-8 lift (track 20-23: the cars, the crowd,
    # the hens) -> 8-11 folk (track 28-31: chefs, the square, the bride) -> 11-end resolve (track 40-: Luo's thanks, the gifts,
    # the loop back to the empty tables)
    segs = [(0.0, 5 * B), (20 * B, 23 * B), (28 * B, 31 * B), (40 * B, 44 * B)]
    mus, spl = K.fit_music(x, segs, n, start=0.0, xf=1.5, fade_out=0.6)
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
