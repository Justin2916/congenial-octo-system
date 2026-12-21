# Phase 3: shaded decor art, drawn at the exact screen spots the game already uses,
import os as _os; _ROOT = _os.environ.get('SFM_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
# so the animated parts (fish, clock hands, TV/arcade screens, flames, the bird...) still line up.
import math, random, sys
sys.path.insert(0, _ROOT + '/gen')
from critters import Canvas, ramp, mix, clamp, OUTLINE
import volume
volume.Canvas3.MODE = 'soft'; volume.Canvas3.LINES = True

class SC(volume.Canvas3):
    def __init__(s):
        s.k = 1.0; s.N = 240
        s.mat = [[None]*240 for _ in range(240)]; s.tone = [[2]*240 for _ in range(240)]; s.flat = [[None]*240 for _ in range(240)]
        s.d = [[0.0]*240 for _ in range(240)]; s.pid = [[0]*240 for _ in range(240)]; s.part = 0; s.patches = set()
    def rgb(s, ramps, ground=False): return super().rgb(ramps, ground=False)
TONE_D = {0: 0.9, 1: 0.65, 2: 0.32, 3: 0.02, 4: -0.3}

def tp(c, x, y, m, t):
    if 0 <= x < 240 and 0 <= y < 160:
        t = max(0, min(4, t)); c.mat[y][x] = m; c.tone[y][x] = t; c.flat[y][x] = None
        c.d[y][x] = TONE_D[t]; c.pid[y][x] = c.part
def rect(c, x, y, w, h, m, t=2):
    c.part += 1
    for yy in range(y, y+h):
        for xx in range(x, x+w): tp(c, xx, yy, m, t)
def bevel(c, x, y, w, h, m, t=2, r=0, hi=1, lo=1):
    """flat-faced panel: lit top/left edge, shaded bottom/right edge, optional rounded corners"""
    c.part += 1
    for yy in range(y, y+h):
        for xx in range(x, x+w):
            dx = min(xx-x, x+w-1-xx); dy = min(yy-y, y+h-1-yy)
            if r and dx < r and dy < r and (r-dx-0.5)**2+(r-dy-0.5)**2 > r*r: continue
            tt = t
            if yy-y < hi or xx-x < hi: tt = t-1
            if y+h-1-yy < lo or x+w-1-xx < lo: tt = t+1
            tp(c, xx, yy, m, tt)
def line(c, x0, y0, x1, y1, col):
    n = int(max(abs(x1-x0), abs(y1-y0)))+1
    for i in range(n+1):
        t = i/n; c.px(int(round(x0+(x1-x0)*t)), int(round(y0+(y1-y0)*t)), col)
def hline(c, x0, x1, y, col):
    for x in range(x0, x1+1): c.px(x, y, col)
def vline(c, x, y0, y1, col):
    for y in range(y0, y1+1): c.px(x, y, col)
def _sync(c, x, y):
    c.d[y][x] = TONE_D[c.tone[y][x]]
def grain(c, x, y, w, h, m, seed, amt=0.10, streak=5):
    rnd = random.Random(seed)
    for yy in range(y, y+h):
        for xx in range(x, x+w):
            if c.mat[yy][xx] == m and rnd.random() < amt:
                for k in range(rnd.randint(1, streak)):
                    if xx+k < x+w and c.mat[yy][xx+k] == m: c.tone[yy][xx+k] = min(4, c.tone[yy][xx+k]+1); c.d[yy][xx+k] -= 0.22
def speckle(c, x, y, w, h, m, seed, amt=0.08, d=1):
    rnd = random.Random(seed)
    for yy in range(y, y+h):
        for xx in range(x, x+w):
            if 0 <= yy < 160 and c.mat[yy][xx] == m and rnd.random() < amt: c.tone[yy][xx] = max(0, min(4, c.tone[yy][xx]+d)); c.d[yy][xx] -= 0.22*d
def disc(c, cx, cy, r, m, t=None, shade=True):
    if t is None: return c.ellipse(cx, cy, r, r, m, shade=shade)
    for yy in range(int(cy-r)-1, int(cy+r)+2):
        for xx in range(int(cx-r)-1, int(cx+r)+2):
            if (xx+0.5-cx)**2+(yy+0.5-cy)**2 <= r*r: tp(c, xx, yy, m, t)

D = {}   # name -> (draw fn, ramps)
def item(name, ramps):
    def deco(fn): D[name] = (fn, ramps); return fn
    return deco
WOOD = ramp((196, 136, 84)); DKWOOD = ramp((140, 92, 60))

# ================================================================== slot 0: floor, left
# v8.3: the bed stands with its head against the back wall, under the window (3/4 size, its foot toward you): the
# headboard stays below the sill. (Before, it stood by the door, at the left edge of the room.)
def _floor_trap(c, y0, y1, xa0, xa1, xb0, xb1, m, tone_at):
    """a shape lying flat, seen from above: x range a at y0 widening to range b at y1"""
    c.part += 1
    for y in range(y0, y1+1):
        f = (y-y0)/max(1, y1-y0); x0 = round(xa0+(xb0-xa0)*f); x1 = round(xa1+(xb1-xa1)*f)
        for x in range(x0, x1+1): tp(c, x, y, m, tone_at(x, y))
@item('BED', {'wood': WOOD, 'mat': ramp((246, 238, 222)), 'quilt': ramp((236, 120, 140)), 'q2': ramp((250, 196, 120)), 'pil': ramp((250, 250, 250))})
def BED(c):
    # v8.3i: bigger, about the window's width (x 10-79): drawn at this size so its pixels stay crisp
    bevel(c, 14, 80, 62, 17, 'wood', 2, r=5)                    # headboard (it covers the bottom of the window a little)
    rect(c, 19, 84, 52, 1, 'wood', 1); rect(c, 19, 93, 52, 1, 'wood', 3)
    _floor_trap(c, 99, 111, 17, 73, 13, 77, 'quilt', lambda x, y: 2 if ((x//7)+(y > 105)) % 2 else 1)   # the quilt
    _floor_trap(c, 96, 99, 19, 71, 18, 72, 'mat', lambda x, y: 1)                                     # the turned-down sheet
    c.ellipse(32, 96, 9, 3.2, 'pil'); c.ellipse(58, 96, 9, 3.2, 'pil')                                # two pillows
    bevel(c, 11, 112, 68, 5, 'mat', 2)                          # the mattress's front
    bevel(c, 10, 116, 70, 4, 'wood', 2)                         # the frame
    rect(c, 11, 120, 4, 2, 'wood', 3); rect(c, 75, 120, 4, 2, 'wood', 3)
    grain(c, 10, 80, 70, 42, 'wood', 1)

# v8.3: the firefly jar's stand (it comes with the first firefly caught): in the middle under the window when nothing
# stands on the left, or just right of what does (the bed or another left piece). Not a decor piece: ext.c draws it
# in the room's own colours (STAND_PIX), so it needs no palette band.
STAND_X = (37, 87)                                   # its left edge: under the window / right of the left piece (v8.3j: clear of the canopy's posts)
STAND_RAMPS = {'wood': WOOD, 'mat': ramp((246, 238, 222))}
def stand(X):
    def f(c):
        for x in range(X, X+16): tp(c, x, 92, 'wood', 0)       # the top: lit, 2 px deep (the jar stands on y 91)
        for x in range(X, X+16): tp(c, x, 93, 'wood', 1)
        bevel(c, X+1, 94, 14, 13, 'wood', 2, r=1)              # the body
        bevel(c, X+3, 97, 10, 5, 'wood', 3, r=1)               # a drawer
        tp(c, X+7, 99, 'mat', 0); tp(c, X+8, 99, 'mat', 0)     # its knob
        rect(c, X+1, 107, 2, 3, 'wood', 3); rect(c, X+13, 107, 2, 3, 'wood', 3)
        grain(c, X, 92, 16, 18, 'wood', 7)
    return f
def render_fn(fn, ramps):
    c = SC(); fn(c); return c.rgb(ramps)

@item('FISHBOWL', {'wood': WOOD, 'glass': ramp((196, 232, 250)), 'water': ramp((110, 186, 236)), 'sand': ramp((240, 214, 150)), 'weed': ramp((90, 180, 110)), 'peb': ramp((170, 160, 200))})
def FISHBOWL(c):
    bevel(c, 10, 116, 30, 11, 'wood', 2, r=1)
    rect(c, 12, 120, 26, 1, 'wood', 3); rect(c, 23, 122, 4, 2, 'wood', 1)
    for yy in range(89, 116):
        for xx in range(12, 39):
            d = math.hypot(xx+0.5-25, yy+0.5-102)
            if d <= 13 and yy >= 89:
                if yy < 95: tp(c, xx, yy, 'glass', 1 if d > 11.5 else 0)
                else:
                    t = 1 + (yy-95)//6
                    tp(c, xx, yy, 'water', t if d < 11.5 else t+1)
    rect(c, 13, 89, 25, 2, 'glass', 1); hline(c, 14, 36, 88, (255, 255, 255))
    hline(c, 15, 35, 95, (230, 246, 255))               # water surface
    for yy in range(110, 115):
        for xx in range(14, 37):
            if math.hypot(xx+0.5-25, yy+0.5-102) <= 11.5: tp(c, xx, yy, 'sand', 2 if (xx+yy) % 3 else 3)
    for (x, y) in ((18, 111), (31, 110), (28, 112)): disc(c, x, y, 1.5, 'peb')
    for k, (x, h) in enumerate(((19, 9), (21, 6), (32, 8))):
        for i in range(h): tp(c, x+(1 if (i//2) % 2 else 0), 110-i, 'weed', 2 if i % 3 else 1)
    for (x, y) in ((17, 98), (16, 101), (17, 104)): c.px(x, y, (255, 255, 255))
    c.px(33, 99, (230, 246, 255))

@item('TOYBOX', {'box': ramp((222, 84, 84)), 'trim': ramp((250, 200, 80)), 'ball': ramp((90, 150, 240)), 'bear': ramp((200, 150, 100)), 'rkt': ramp((240, 240, 246))})
def TOYBOX(c):
    c.ellipse(16, 101, 5.5, 5.5, 'ball')
    for x in range(11, 22): tp(c, x, 101, 'trim', 1)
    c.ellipse(34, 99, 4.5, 4.5, 'bear'); disc(c, 30, 95.5, 2, 'bear'); disc(c, 38, 95.5, 2, 'bear')
    c.px(33, 99, OUTLINE); c.px(35, 99, OUTLINE); c.px(34, 101, OUTLINE)
    c.poly([(24, 104), (26, 92), (28, 104)], 'rkt')
    bevel(c, 6, 106, 40, 21, 'box', 2, r=1)
    bevel(c, 5, 103, 42, 5, 'trim', 2)
    for x in (10, 41): rect(c, x, 110, 2, 14, 'trim', 2)
    c.poly([(26, 110), (27.6, 113.5), (31.4, 113.8), (28.5, 116.2), (29.5, 120), (26, 118), (22.5, 120), (23.5, 116.2), (20.6, 113.8), (24.4, 113.5)], 'trim', tone=1)
    rect(c, 6, 124, 40, 1, 'box', 4)

@item('BEANBAG', {'bag': ramp((90, 140, 236)), 'seam': ramp((60, 100, 200))})
def BEANBAG(c):
    def ins(u, v):
        y = (v-104)/22
        if not 0 <= y <= 1: return False
        half = 13+8*math.sin(min(1, y*1.25)*math.pi/2) - (3*(y-0.85)/0.15 if y > 0.85 else 0)
        return abs(u-26) <= half
    c.shape(ins, (4, 103, 48, 127), 'bag', (26, 112, 20, 14))
    for yy in range(106, 113):                          # dimple where it's been sat on
        for xx in range(18, 34):
            if ((xx-26)/8)**2+((yy-109)/3.5)**2 <= 1: c.tone[yy][xx] = min(4, c.tone[yy][xx]+1); c.d[yy][xx] -= 0.25
    for (x0, y0, x1, y1) in ((26, 104, 22, 126), (14, 112, 10, 125), (38, 112, 42, 125)): line(c, x0, y0, x1, y1, mix((60, 100, 200), OUTLINE, 0.3))
    for x in range(8, 45): c.px(x, 126, mix((40, 70, 150), OUTLINE, 0.5))

@item('PIANO', {'wood': ramp((150, 70, 60)), 'key': ramp((250, 248, 240)), 'sheet': ramp((250, 244, 220)), 'brass': ramp((240, 196, 90))})
def PIANO(c):
    bevel(c, 5, 91, 42, 4, 'wood', 1, r=1)
    bevel(c, 6, 94, 40, 13, 'wood', 2)
    bevel(c, 15, 96, 22, 9, 'sheet', 1)
    for y in (98, 100, 102): hline(c, 17, 34 if y != 102 else 27, y, (150, 140, 170))
    for (x, y) in ((20, 99), (25, 97), (31, 101)): c.px(x, y, OUTLINE)
    bevel(c, 5, 107, 42, 3, 'wood', 1)
    bevel(c, 6, 110, 40, 5, 'key', 1)
    for x in range(9, 45, 4): vline(c, x, 112, 114, (190, 186, 200))
    for x in range(10, 44, 4):
        if ((x-10) >> 2) % 7 not in (2, 6): rect(c, x, 110, 2, 3, 'wood', 4)
    bevel(c, 6, 115, 40, 8, 'wood', 3)
    rect(c, 9, 118, 34, 1, 'wood', 2)
    rect(c, 8, 123, 3, 4, 'wood', 4); rect(c, 41, 123, 3, 4, 'wood', 4)
    disc(c, 40, 93, 1.2, 'brass', 1)
    grain(c, 6, 94, 40, 30, 'wood', 7, 0.05)

# ================================================================== slot 1: floor, right
def pot(c):
    bevel(c, 205, 108, 24, 4, 'terra', 1)
    for yy in range(112, 126):
        inset = (yy-112)//6
        for xx in range(206+inset, 228-inset): tp(c, xx, yy, 'terra', 2 if xx < 222-inset else 3)
    hline(c, 207, 227, 112, mix((210, 110, 70), OUTLINE, 0.4))
def leafy(c, x, y, ang, L, m='leaf'):
    for i in range(L):
        t = i/(L-1); w = math.sin(t*math.pi)*2.0
        cx = x+math.cos(ang)*i; cy = y+math.sin(ang)*i
        for o in range(-int(w), int(w)+1):
            tp(c, int(round(cx-math.sin(ang)*o)), int(round(cy+math.cos(ang)*o)), m, 1 if o < 0 else 2 if o == 0 else 3)
for g in range(3):
    def PLANT(c, g=g):
        top = (100, 88, 76)[g]
        for y in range(top, 109): tp(c, 216, y, 'stem', 2); tp(c, 217, y, 'stem', 3)
        n = (1, 3, 5)[g]
        for i in range(n):
            y = 106-i*5
            leafy(c, 216, y, math.pi+0.5-(i % 2)*0.2, 8+i % 3); leafy(c, 217, y-2, -0.5+(i % 2)*0.2, 8+(i+1) % 3)
        if g == 0: leafy(c, 216, top+3, -1.3, 5); leafy(c, 217, top+3, -1.9, 5)
        if g >= 1: c.ellipse(216.5, top, 2.6, 3.2, 'bud' if g == 1 else 'petal')
        if g == 2:
            for k in range(6):
                a = k*math.pi/3; c.ellipse(216.5+3.5*math.cos(a), top+3.5*math.sin(a), 2.6, 2.6, 'petal')
            disc(c, 216.5, top, 2, 'ctr', 1)
            for (x, y) in ((208, top+12), (225, top+16)):
                for k in range(5):
                    a = k*2*math.pi/5; disc(c, x+2*math.cos(a), y+2*math.sin(a), 1.3, 'petal', 1)
                c.px(x, y, (255, 214, 80))
        pot(c)
    item('PLANT%d' % g, {'terra': ramp((210, 110, 70)), 'stem': ramp((70, 140, 70)), 'leaf': ramp((100, 190, 90)), 'bud': ramp((120, 200, 100)), 'petal': ramp((250, 150, 190)), 'ctr': ramp((255, 210, 80))})(PLANT)

@item('RADIO', {'body': ramp((220, 80, 80)), 'grill': ramp((236, 220, 196)), 'dial': ramp((255, 236, 170)), 'knob': ramp((240, 196, 90)), 'metal': ramp((190, 196, 210))})
def RADIO(c):
    line(c, 229, 104, 238, 92, (190, 196, 210)); c.px(238, 91, (255, 255, 255))
    bevel(c, 200, 104, 34, 20, 'body', 2, r=3)
    bevel(c, 203, 107, 14, 14, 'grill', 2, r=2)
    for y in range(109, 120, 2): hline(c, 205, 214, y, mix((236, 220, 196), OUTLINE, 0.5))
    bevel(c, 220, 108, 10, 5, 'dial', 1)
    for x in range(221, 229, 2): c.px(x, 112, (200, 150, 90))
    c.ellipse(225, 117.5, 2.6, 2.6, 'knob')
    rect(c, 203, 124, 3, 3, 'metal', 3); rect(c, 228, 124, 3, 3, 'metal', 3)

@item('TV', {'case': ramp((140, 104, 76)), 'bezel': ramp((80, 84, 110)), 'knob': ramp((240, 196, 90)), 'metal': ramp((190, 196, 210))})
def TV(c):
    # v8.3l: bigger, for the film (its screen x 166-197, y 72-95: 32x24), standing under the painting on short legs
    line(c, 184, 67, 176, 60, (190, 196, 210)); line(c, 186, 67, 194, 60, (190, 196, 210))
    c.px(176, 59, (255, 255, 255)); c.px(194, 59, (255, 255, 255)); c.ellipse(185, 67, 4, 1.6, 'metal')
    bevel(c, 160, 68, 49, 34, 'case', 2, r=3)
    bevel(c, 163, 70, 38, 29, 'bezel', 3, r=2)
    rect(c, 165, 71, 34, 26, 'bezel', 4)
    c.ellipse(204.5, 76, 2.2, 2.2, 'knob'); c.ellipse(204.5, 83, 2.2, 2.2, 'metal')
    for y in range(88, 98, 2): hline(c, 202, 207, y, mix((140, 104, 76), OUTLINE, 0.5))
    grain(c, 160, 68, 49, 34, 'case', 3, 0.06)
    for x in (164, 203): rect(c, x, 102, 3, 4, 'case', 4)

@item('ARCADE', {'cab': ramp((80, 90, 210)), 'side': ramp((120, 150, 240)), 'mq': ramp((250, 200, 80)), 'pan': ramp((70, 76, 110)), 'btn': ramp((236, 80, 100))})
def ARCADE(c):
    bevel(c, 206, 74, 26, 53, 'cab', 2, r=2)
    rect(c, 206, 76, 2, 50, 'side', 1); rect(c, 230, 76, 2, 50, 'side', 3)
    bevel(c, 209, 76, 20, 7, 'mq', 1, r=1)
    for x in range(211, 228, 3): c.px(x, 79, (236, 80, 100)); c.px(x+1, 79, (90, 150, 240))
    bevel(c, 207, 83, 24, 20, 'pan', 3, r=1)
    rect(c, 208, 84, 22, 18, 'pan', 4)
    c.poly([(204, 103), (234, 103), (232, 110), (206, 110)], 'pan', tone=2)
    hline(c, 204, 234, 103, (150, 160, 200))
    vline(c, 212, 100, 105, OUTLINE); c.ellipse(212, 100, 1.8, 1.8, 'btn')
    for x, col in ((219, (236, 80, 100)), (223, (250, 200, 80)), (227, (120, 220, 170))): disc(c, x+1, 106, 1.3, 'btn', 1); c.px(x, 105, col); c.px(x+1, 105, col)
    bevel(c, 214, 113, 10, 9, 'pan', 2, r=1)
    rect(c, 218, 116, 2, 3, 'mq', 1)
    for y in range(88, 124, 6): c.px(207, y, (180, 200, 255))

# v8.3: on the back wall under the picture, at 3/4 size, facing straight out. It stands out from the wall by its mantel
# (lit top, dark underside), a hearth slab on the floor and a soft shadow round it on the wall (FP_SHADOW, applied by
# ext.c to the wall's own colours). Green stockings hang just inside the corners, toes to the right.
FP_X0, FP_Y0, FP_W, FP_H = 181, 72, 30, 30          # the front face (x 181-210, y 72-101); the floor starts at y 101
FP_SOCKS = (182, 204)
def _fp_sock_at(x, y): return y < 80 and any(sx-1 <= x <= sx+6 for sx in FP_SOCKS)
@item('FIREPLACE', {'brick': ramp((200, 100, 80)), 'brickin': ramp((120, 60, 52)), 'stone': ramp((210, 200, 190)), 'mantel': ramp((180, 120, 76)),
                    'soot': ramp((60, 52, 70)), 'log': ramp((140, 90, 60)), 'sock': ramp((70, 170, 90)), 'glow': ramp((255, 170, 90))})
def FIREPLACE(c):
    X0, Y0, W, H = FP_X0, FP_Y0, FP_W, FP_H; mort = mix((200, 100, 80), (240, 220, 200), 0.45)
    bevel(c, X0, Y0, W, H, 'brick', 2)
    for r_, y in enumerate(range(Y0+2, Y0+H, 3)):                 # brick courses (smaller bricks: it's further back)
        for x in range(X0+1, X0+W-1):
            if not _fp_sock_at(x, y): c.px(x, y, mort)
        for x in range(X0+1+(r_ & 1)*3, X0+W-1, 6):
            for yy in (y+1, y+2):
                if not _fp_sock_at(x, yy): c.px(x, yy, mort)
    speckle(c, X0, Y0, W, H, 'brick', 4, 0.12)
    bevel(c, 186, 79, 20, 23, 'stone', 2, r=3)                     # the stone arch
    for yy in range(82, 101):                                      # the recess: its inner right wall and a sooty back
        for xx in range(188, 204):
            if yy < 84 and (xx < 190 or xx > 201): continue
            inner = xx >= 201-(yy-82)//8
            tp(c, xx, yy, 'brickin' if inner else 'soot', 3 if inner else (4 if yy < 92 else 3))
    bevel(c, 190, 96, 13, 3, 'log', 2, r=1); bevel(c, 192, 94, 9, 2, 'log', 1, r=1)
    for x in range(176, 216): tp(c, x, 64, 'mantel', 0)            # the mantel: lit top, 2 px deep
    for x in range(176, 216): tp(c, x, 65, 'mantel', 1)
    bevel(c, 176, 66, 40, 4, 'mantel', 1, r=1); grain(c, 176, 66, 40, 4, 'mantel', 9, 0.15)
    for x in range(176, 216): tp(c, x, 70, 'mantel', 4)            # its underside
    for x in FP_SOCKS:                                             # stockings
        c.part += 1
        for y in range(71, 79):
            for xx in range(x, x+4): tp(c, xx, y, 'sock', 1 if xx == x else 2)
        for xx in range(x+4, x+6):
            for y in (77, 78): tp(c, xx, y, 'sock', 2)
        for xx in range(x, x+4): tp(c, xx, 71, 'stone', 0); tp(c, xx, 72, 'stone', 1); tp(c, xx, 75, 'stone', 1)
        tp(c, x, 77, 'stone', 1); tp(c, x+5, 78, 'stone', 1)
    for yy, (a, b) in zip(range(101, 105), ((178, 213), (177, 214), (176, 215), (175, 216))):   # the hearth slab
        for xx in range(a, b+1): tp(c, xx, yy, 'stone', 1)
    for xx in range(189, 204): tp(c, xx, 101, 'glow', 1); tp(c, xx, 102, 'glow', 2)
    for yy in (105, 106):
        for xx in range(175, 217): tp(c, xx, yy, 'stone', 3 if yy == 105 else 4)
def object_shadow(img, floor=False):
    """(x, y, level 0-2): a soft, even shadow on the wall round an object standing against it (both sides alike, a
    little deeper under it), and with floor=True one on the floor just under its front"""
    m = [[img[y][x] is not None for x in range(240)] for y in range(160)]
    ys = [y for y in range(160) for x in range(240) if m[y][x]]; xs = [x for y in range(160) for x in range(240) if m[y][x]]
    def ok(x, y): return 0 <= y < 160 and 0 <= x < 240 and m[y][x]
    out = []
    for y in range(max(28, min(ys)-4), min(134, max(ys)+5)):
        for x in range(max(0, min(xs)-4), min(240, max(xs)+5)):
            if m[y][x]: continue
            for lv, d in enumerate((1, 2, 3)):
                if y < 101 and ((ok(x-d, y) and y-0 < 101) or ok(x+d, y) or (ok(x, y-d-1) and y-d-1 < 101)): out.append((x, y, lv)); break
                if floor and y >= 101 and ok(x, y-d) and not (y-d < 101): out.append((x, y, lv)); break
    return out
def fireplace_shadow(img): return object_shadow(img)

# ================================================================== slot 2: wall, centre
@item('CLOCK', {'frame': WOOD, 'face': ramp((250, 244, 226)), 'bell': ramp((240, 196, 90))})
def CLOCK(c):
    for sx in (-1, 1): c.ellipse(146+sx*7, 37.5, 3, 2.4, 'bell')
    c.ellipse(146, 48, 11.5, 11.5, 'frame')
    for yy in range(36, 61):
        for xx in range(134, 159):
            if math.hypot(xx+0.5-146, yy+0.5-48) <= 9: tp(c, xx, yy, 'face', 1 if yy < 48 else 2)
    for h in range(12):
        a = h*math.pi/6
        c.px(int(round(146+7.5*math.sin(a)-0.5)), int(round(48-7.5*math.cos(a)-0.5)), OUTLINE if h % 3 == 0 else (190, 180, 200))
    for yy in range(37, 60):
        for xx in range(135, 158):
            d = math.hypot(xx+0.5-146, yy+0.5-48)
            if 9 < d <= 10.2: tp(c, xx, yy, 'frame', 3)

@item('BOOKSHELF', {'wood': WOOD, 'b1': ramp((220, 80, 90)), 'b2': ramp((90, 140, 230)), 'b3': ramp((250, 200, 80)), 'b4': ramp((110, 190, 120)), 'pot': ramp((210, 110, 70)), 'cac': ramp((110, 180, 100))})
def BOOKSHELF(c):
    bevel(c, 126, 58, 44, 4, 'wood', 1)
    for x in (129, 164):
        c.poly([(x, 62), (x+4, 62), (x, 67)], 'wood', tone=3)
    books = (('b1', 14), ('b2', 12), ('b3', 15), ('b4', 11), ('b1', 13), ('b2', 15))
    x = 130
    for i, (m, h) in enumerate(books):
        w = 5 if i != 2 else 6
        bevel(c, x, 58-h, w, h, m, 2)
        rect(c, x+1, 60-h, w-2, 1, m, 0); rect(c, x+1, 54-h//3, w-2, 1, m, 0)
        x += w
    c.poly([(x, 58), (x+3, 58), (x+9, 47), (x+6, 46)], 'b4')        # a leaning book
    bevel(c, 160, 52, 7, 6, 'pot', 2)
    c.ellipse(163.5, 47.5, 2.6, 4.5, 'cac'); c.ellipse(160.8, 48.5, 1.2, 2.2, 'cac'); c.ellipse(166, 47, 1.2, 2, 'cac')
    c.px(163, 42, (250, 150, 190))

@item('PORTRAIT', {'gold': ramp((240, 196, 90)), 'rose': ramp((240, 170, 190))})
def PORTRAIT(c):   # v8.3n: a rose backdrop with a soft vignette, three little hearts and sparkles (was plain cream)
    bevel(c, 127, 36, 30, 28, 'gold', 2, r=2)
    for (x, y) in ((127, 36), (153, 36), (127, 60), (153, 60)): bevel(c, x, y, 4, 4, 'gold', 1, r=1)
    bevel(c, 130, 39, 24, 22, 'gold', 3)
    for yy in range(40, 60):
        for xx in range(131, 153):
            e = max(abs(xx+0.5-142)/11, abs(yy+0.5-50)/10)
            tp(c, xx, yy, 'rose', 1 if e < 0.55 else 2 if e < 0.85 else 3)
    for (hx, hy) in ((134, 43), (149, 52), (135, 56)):
        for dx, dy in ((0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)): c.px(hx+dx-1, hy+dy-1, (255, 236, 244))
    for (sx, sy) in ((150, 42), (133, 50), (146, 57)): c.px(sx, sy, (255, 255, 236))
    for x in range(131, 153, 2): c.px(x, 36, (255, 246, 200))

@item('MIRROR', {'gold': ramp((240, 196, 90)), 'glass': ramp((200, 226, 246))})
def MIRROR(c):
    vline(c, 146, 29, 31, OUTLINE)
    c.ellipse(146, 47, 12.5, 16.5, 'gold')
    c.ellipse(146, 31.5, 3, 2.2, 'gold')
    for yy in range(33, 62):
        for xx in range(136, 157):
            if ((xx+0.5-146)/9.5)**2+((yy+0.5-47)/13.5)**2 <= 1:
                tp(c, xx, yy, 'glass', 1 + (yy-33)//10)
    for k in range(7): c.px(139+k, 45-k, (255, 255, 255)); c.px(143+k, 52-k, (255, 255, 255)); c.px(144+k, 52-k, (255, 255, 255))

@item('GUITAR', {'body': ramp((232, 160, 80)), 'neck': DKWOOD, 'gold': ramp((240, 196, 90))})
def GUITAR(c):
    hline(c, 143, 153, 29, OUTLINE)
    bevel(c, 145, 30, 7, 6, 'neck', 2, r=1)
    for (x, y) in ((144, 31), (152, 31), (144, 34), (152, 34)): c.px(x, y, (240, 196, 90))
    rect(c, 147, 36, 3, 14, 'neck', 2); rect(c, 147, 36, 1, 14, 'neck', 1)
    for y in range(38, 48, 3): hline(c, 147, 149, y, (240, 196, 90))
    c.ellipse(148.5, 51.5, 5, 4.5, 'body'); c.ellipse(148.5, 59.5, 7, 6, 'body', nc=(148.5, 56, 7, 10))
    c.ellipse(148.5, 55.5, 2.2, 2.2, 'neck', shade=False)
    for yy in range(54, 58):
        for xx in range(147, 151):
            if math.hypot(xx+0.5-148.5, yy+0.5-55.5) <= 1.6: c.px(xx, yy, OUTLINE)
    rect(c, 145, 60, 7, 2, 'neck', 3)
    for x in (147, 149): vline(c, x+1 if x == 149 else x, 37, 60, (250, 240, 220))

# ================================================================== slot 3: ceiling
@item('MOBILE', {'wood': WOOD})
def MOBILE(c):
    vline(c, 101, 28, 33, OUTLINE)
    c.ellipse(101, 34.5, 14, 1.8, 'wood')
    for x in (88, 114): c.ellipse(x, 34.5, 1.6, 1.6, 'wood')
@item('LANTERN', {'paper': ramp((236, 84, 84)), 'cap': ramp((60, 52, 70)), 'gold': ramp((250, 200, 80))})
def LANTERN(c):
    vline(c, 101, 28, 35, OUTLINE)
    bevel(c, 97, 35, 9, 3, 'cap', 2)
    c.ellipse(101.5, 46, 9.5, 9, 'paper')
    for y in range(39, 55, 4):
        for xx in range(92, 112):
            if c.mat[y][xx] == 'paper': c.tone[y][xx] = min(4, c.tone[y][xx]+1); c.d[y][xx] -= 0.3
    for x in (97, 101, 106):
        for yy in range(38, 55):
            if c.mat[yy][x] == 'paper' and yy % 2: c.tone[yy][x] = max(0, c.tone[yy][x]-1); c.d[yy][x] += 0.25
    bevel(c, 97, 54, 9, 3, 'cap', 2)
    for y in range(57, 64): c.px(101, y, (250, 200, 80)); c.px(102, y, (240, 170, 60) if y > 59 else (250, 200, 80))
@item('DISCO', {'mir': ramp((200, 206, 226)), 'tint': ramp((170, 200, 250))})
def DISCO(c):
    vline(c, 101, 28, 34, OUTLINE)
    c.ellipse(101.5, 42.5, 8, 8, 'mir')
    for yy in range(34, 51):
        for xx in range(93, 110):
            if c.mat[yy][xx] == 'mir':
                if (yy-35) % 3 == 0 or (xx-94) % 3 == 0: c.tone[yy][xx] = min(4, c.tone[yy][xx]+1); c.d[yy][xx] -= 0.3
                elif ((xx//3)+(yy//3)) % 4 == 0: c.mat[yy][xx] = 'tint'
@item('PLANE', {})
def PLANE(c): vline(c, 101, 28, 31, OUTLINE)

# ================================================================== slot 4: yard, left
@item('SWING', {'rope': ramp((214, 190, 140)), 'bark': ramp((150, 100, 70))})
def SWING(c):
    # v8.3i: the tree has its own branch now (gen/bgfx.py); the swing only adds the ropes' knots round it (ext.c
    # draws the ropes and the seat at x 36 and 56, from y 63)
    for x in (36, 56):
        for y in (61, 62): tp(c, x, y, 'rope', 1 if y == 61 else 2); tp(c, x+1, y, 'rope', 2)
        tp(c, x, 63, 'rope', 3)
@item('SANDBOX', {'wood': WOOD, 'sand': ramp((240, 214, 150)), 'pail': ramp((236, 80, 90)), 'flag': ramp((236, 80, 90))})
def SANDBOX(c):
    for yy in range(115, 127):
        for xx in range(22, 66): tp(c, xx, yy, 'sand', 2)
    speckle(c, 22, 115, 44, 12, 'sand', 3, 0.18, 1); speckle(c, 22, 115, 44, 12, 'sand', 4, 0.10, -1)
    bevel(c, 20, 112, 48, 3, 'wood', 1); bevel(c, 20, 126, 48, 3, 'wood', 2)
    rect(c, 20, 115, 2, 11, 'wood', 2); rect(c, 66, 115, 2, 11, 'wood', 3)
    for (x, w, h) in ((34, 4, 12), (46, 4, 12)):
        bevel(c, x, 116-h, w, h, 'sand', 1)
        for k in range(0, w, 2): tp(c, x+k, 115-h, 'sand', 1)
    bevel(c, 37, 108, 10, 8, 'sand', 2)
    rect(c, 41, 112, 3, 4, 'sand', 4)
    vline(c, 42, 97, 107, OUTLINE); rect(c, 43, 97, 5, 3, 'flag', 1)
    c.poly([(54, 116), (62, 116), (61, 124), (55, 124)], 'pail')
    hline(c, 54, 62, 116, (255, 200, 200))
    line(c, 54, 116, 58, 112, OUTLINE); line(c, 58, 112, 62, 116, OUTLINE)
@item('TRAMPOLINE', {'frame': ramp((90, 140, 236)), 'mat': ramp((60, 64, 96)), 'leg': ramp((180, 186, 206))})
def TRAMPOLINE(c):
    for x in (21, 43, 65): bevel(c, x, 113, 3, 15, 'leg', 2)
    c.ellipse(44, 109, 27.5, 6.5, 'frame', shade=False)
    for yy in range(102, 117):
        for xx in range(16, 73):
            if c.mat[yy][xx] == 'frame':
                c.tone[yy][xx] = 1 if yy < 107 else 2 if yy < 112 else 3; c.d[yy][xx] = TONE_D[c.tone[yy][xx]]
    for yy in range(104, 114):
        for xx in range(20, 69):
            if ((xx+0.5-44)/22.5)**2+((yy+0.5-108.6)/3.6)**2 <= 1: tp(c, xx, yy, 'mat', 3 if yy < 108 else 2)
    for k in range(0, 360, 20):
        a = math.radians(k); x = 44+25*math.cos(a); y = 109+5.2*math.sin(a)
        c.px(int(x), int(y), (240, 246, 255))
@item('SLIDE', {'slide': ramp((250, 200, 70)), 'pole': ramp((120, 160, 220)), 'plat': ramp((236, 84, 84))})
def SLIDE(c):
    for x in (22, 31): bevel(c, x, 84, 2, 44, 'pole', 2)
    for y in range(90, 126, 6): rect(c, 24, y, 7, 1, 'pole', 1)
    bevel(c, 20, 81, 18, 4, 'plat', 1)
    for k in range(38):
        tp(c, 36+k, 82+k, 'slide', 0)
        for j in range(1, 5): tp(c, 36+k, 82+k+j, 'slide', 1 if j < 2 else 2 if j < 4 else 3)
    bevel(c, 74, 119, 10, 6, 'slide', 2)
    bevel(c, 56, 104, 2, 24, 'pole', 2)

# ================================================================== slot 5: yard, right
@item('BIRDBATH', {'stone': ramp((196, 196, 210)), 'water': ramp((120, 190, 240))})
def BIRDBATH(c):
    bevel(c, 184, 104, 7, 21, 'stone', 2)
    for y in range(107, 123, 5): hline(c, 185, 189, y, mix((196, 196, 210), OUTLINE, 0.3))
    c.ellipse(187.5, 125, 8.5, 2.8, 'stone')
    c.ellipse(187.5, 100, 16.5, 4.8, 'stone')
    for yy in range(96, 102):
        for xx in range(174, 202):
            if ((xx+0.5-187.5)/13.5)**2+((yy+0.5-98.5)/2.6)**2 <= 1: tp(c, xx, yy, 'water', 1 if yy < 98 else 2)
    c.px(180, 98, (255, 255, 255)); c.px(181, 98, (255, 255, 255))
@item('GARDEN', {'soil': ramp((130, 86, 60)), 'leaf': ramp((90, 180, 80)), 'tom': ramp((236, 70, 70)), 'fence': ramp((250, 250, 246))})
def GARDEN(c):
    bevel(c, 166, 113, 44, 13, 'soil', 2, r=1)
    speckle(c, 166, 114, 44, 12, 'soil', 6, 0.25, 1)
    for i in range(5):
        x = 170+i*8
        vline(c, x+1, 104, 114, (70, 130, 60))
        leafy(c, x+1, 110, math.pi+0.6, 5, 'leaf'); leafy(c, x+1, 107, -0.6, 5, 'leaf'); leafy(c, x+1, 105, -1.6, 4, 'leaf')
        c.ellipse(x+1.5, 111, 2.4, 2.4, 'tom' if i % 2 else 'leaf')
    for x in range(166, 210, 4):
        bevel(c, x, 120, 2, 8, 'fence', 1); c.px(x, 119, (250, 250, 246))
    rect(c, 166, 122, 44, 1, 'fence', 2); rect(c, 166, 125, 44, 1, 'fence', 3)
@item('POND', {'rock': ramp((180, 176, 190)), 'water': ramp((90, 160, 230)), 'pad': ramp((100, 190, 100)), 'reed': ramp((120, 100, 70)), 'stalk': ramp((90, 150, 70))})
def POND(c):
    c.ellipse(188, 120, 23.5, 8.5, 'rock')
    for yy in range(112, 129):
        for xx in range(166, 211):
            if ((xx+0.5-188)/21)**2+((yy+0.5-120)/6.2)**2 <= 1: tp(c, xx, yy, 'water', 2 if yy > 118 else 3)
    for yy in range(116, 121):
        for xx in range(172, 202):
            if ((xx+0.5-186)/13)**2+((yy+0.5-118.5)/1.8)**2 <= 1: tp(c, xx, yy, 'water', 1)
    for (x, y) in ((170, 113), (178, 128), (198, 112), (205, 126), (186, 112)): c.ellipse(x, y, 2.8, 1.8, 'rock')
    c.ellipse(176.5, 121.5, 3.5, 2, 'pad', shade=False); c.px(177, 121, (90, 160, 230)); c.px(178, 121, (90, 160, 230))
    c.ellipse(198, 124, 2.6, 1.4, 'pad', shade=False)
    for (x, top) in ((206, 102), (209, 105), (203, 107)):
        vline(c, x, top+4, 117, (90, 150, 70)); rect(c, x, top, 2, 4, 'reed', 2)
    c.px(196, 118, (255, 255, 255)); c.px(197, 118, (255, 255, 255))
@item('FLOWERS', {'box': WOOD, 'soil': ramp((110, 76, 56)), 'stem': ramp((80, 160, 80)), 'p1': ramp((250, 140, 180)), 'p2': ramp((255, 210, 80)), 'p3': ramp((176, 150, 240)), 'p4': ramp((250, 250, 250))})
def FLOWERS(c):
    pal = ('p1', 'p2', 'p3', 'p4', 'p1', 'p3', 'p2')
    for i in range(7):
        x = 170+i*6; top = 106+(i & 1)*4
        vline(c, x, top, 119, (80, 160, 80))
        leafy(c, x, top+8, -0.5, 4, 'stem'); leafy(c, x, top+10, math.pi+0.5, 4, 'stem')
        for k in range(5):
            a = k*2*math.pi/5-math.pi/2; disc(c, x+0.5+2*math.cos(a), top+0.5+2*math.sin(a), 1.4, pal[i], 1 if k < 2 else 2)
        c.px(x, top, (255, 214, 80) if pal[i] != 'p2' else (220, 120, 60))
    bevel(c, 166, 119, 44, 9, 'box', 2, r=1)
    rect(c, 167, 119, 42, 2, 'soil', 3)
    grain(c, 166, 121, 44, 7, 'box', 12, 0.15)

# ------------------------------------------------------------------ render
# ------------------------------------------------------------------ v8.3: where each indoor piece stands
# The room has five themed spots: under the window (comfort: bed, beanbag; the toy box goes at the bed's foot), under
# the picture (fun and cozy: fireplace, TV on a low cabinet, radio on a side table, arcade, piano), the right-hand
# corner (nature: the plant, or the fishbowl on a little table), the wall and the ceiling. The pieces were drawn for
# the old spots, so here each one is resampled (its material map, then shaded) to its new size and place.
# PLACE[name] = (scale, centre x, bottom y, stand or None, source rows to drop from y)  -- or ('shift', dx, dy)
PIC_DX = -12                                         # the picture and the spot under it moved 12 px left
WALL_DX = -8                                         # the wall spot moved 8 px left
STAND_R = {'stw': WOOD, 'stm': ramp((246, 238, 222))}
def cabinet(X, Wd, top, bot):                        # a low TV cabinet: lit top, two doors with small round knobs
    def f(c):
        for x in range(X, X+Wd): tp(c, x, top, 'stw', 0); tp(c, x, top+1, 'stw', 1)
        bevel(c, X+1, top+2, Wd-2, bot-top-3, 'stw', 2, r=1)
        h = (Wd-7)//2
        bevel(c, X+3, top+4, h, bot-top-8, 'stw', 3, r=1); bevel(c, X+4+h, top+4, h, bot-top-8, 'stw', 3, r=1)
        for kx in (X+3+h-2, X+4+h+1): tp(c, kx, top+6, 'stm', 1)
        rect(c, X+1, bot-1, 2, 2, 'stw', 3); rect(c, X+Wd-3, bot-1, 2, 2, 'stw', 3)
        grain(c, X, top, Wd, bot-top+1, 'stw', 3)
    return f
def side_table(X, Wd, top, bot):                     # a little side table: top, a low shelf, thin legs
    def f(c):
        for x in range(X, X+Wd): tp(c, x, top, 'stw', 0); tp(c, x, top+1, 'stw', 1)
        bevel(c, X, top+2, Wd, 2, 'stw', 2)
        for lx in (X+1, X+Wd-3): rect(c, lx, top+4, 2, bot-top-4, 'stw', 3)
        bevel(c, X+2, bot-5, Wd-4, 2, 'stw', 2)
        grain(c, X, top, Wd, bot-top+1, 'stw', 5)
    return f
PCX = 196 + PIC_DX                                    # the centre of the spot under the picture
NCX = 222                                             # the centre of the right-hand corner
PLACE = {
    'BEANBAG':   (0.75, 45, 108, None, None),
    'RADIO':     (0.75, PCX, 93, side_table(PCX-13, 27, 93, 106), None),
    'ARCADE':    (0.75, PCX, 106, None, None),
    'PIANO':     (0.75, PCX, 106, None, None),
    'FIREPLACE': ('shift', PIC_DX, 0),
    'PLANT0':    (0.75, NCX, 106, None, None), 'PLANT1': (0.75, NCX, 106, None, None), 'PLANT2': (0.75, NCX, 106, None, None),
    'FISHBOWL':  (0.75, NCX, 93, side_table(NCX-10, 21, 93, 106), 116),    # (its own wooden base is dropped: it has a table)
    'CLOCK': ('shift', WALL_DX, 0), 'BOOKSHELF': ('shift', WALL_DX, 0), 'PORTRAIT': ('shift', WALL_DX, 0),
    'MIRROR': ('shift', WALL_DX, 12), 'GUITAR': ('shift', WALL_DX, 12),    # (they hung higher than the others)
    # v8.3e: the yard's pieces stand back by the fence at 3/4 size, like the room's (the swing stays on its branch;
    # the toys stay in the middle of the yard); by the tree x 52, by the house x 186, their feet at y 104
    'SANDBOX': (0.75, 52, 104, None, None), 'TRAMPOLINE': (0.75, 52, 104, None, None), 'SLIDE': (0.75, 54, 104, None, None),
    'BIRDBATH': (0.75, 186, 104, None, None), 'GARDEN': (0.75, 186, 104, None, None), 'POND': (0.75, 186, 105, None, None),
    'FLOWERS': (0.75, 186, 104, None, None),
}
XF = {}                                               # name -> (source x0, y0, new x0, y0, scale x4): for ext.c's animations
def _bbox(c):
    pts = [(x, y) for y in range(160) for x in range(240) if c.mat[y][x] is not None]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)
def _copy(c, c2, sx, sy, X, Y, pid_add=0):
    c2.mat[Y][X] = c.mat[sy][sx]; c2.tone[Y][X] = c.tone[sy][sx]; c2.flat[Y][X] = c.flat[sy][sx]
    c2.d[Y][X] = c.d[sy][sx]; c2.pid[Y][X] = c.pid[sy][sx] + pid_add
# v8.3n: the spot under the picture (and the picture) 16 px further left, the wall spot 8 px, the corner 4 px, so the
# corner pieces don't crowd the TV's spot or hug the corner (ext.c's S1DX/SWDX/SCDX must match; bgfx.py moves the frame)
SPOT_DX = {**{n: -16 for n in ('RADIO', 'TV', 'PIANO', 'ARCADE', 'FIREPLACE', 'RECORD', 'DOLLHOUSE')},
           **{n: -12 for n in ('CLOCK', 'BOOKSHELF', 'PORTRAIT', 'MIRROR', 'GUITAR', 'STARCHART', 'DREAM')},   # (v8.3q: was -8)
           **{n: -8 for n in ('MOBILE', 'LANTERN', 'DISCO', 'PLANE', 'LIGHTS', 'CHIMES')},   # v8.3q: the ceiling, clear of the wall spot
           **{n: -4 for n in ('FISHBOWL', 'PLANT0', 'PLANT1', 'PLANT2', 'TERRARIUM', 'SAKURA')}}
def placed_canvas(name):
    c, ramps = _placed_canvas(name); dx = SPOT_DX.get(name, 0)
    if not dx: return c, ramps
    c2 = SC()
    for y in range(160):
        for x in range(240):
            if c.mat[y][x] is not None and 0 <= x+dx < 240: _copy(c, c2, x, y, x+dx, y)
    c2.part = c.part; a, b, nx, ny, s = XF[name]; XF[name] = (a, b, nx+dx, ny, s)
    return c2, ramps
def _placed_canvas(name):
    """the piece's canvas at its new place (and its ramps), with any stand drawn under it"""
    fn, ramps = D[name]; c = SC(); fn(c); ramps = dict(ramps or {'_': ramp((0, 0, 0))})
    pl = PLACE.get(name)
    if pl is None: XF[name] = (0, 0, 0, 0, 4); return c, ramps
    c2 = SC()
    if pl[0] == 'shift':
        _, dx, dy = pl
        for y in range(160):
            for x in range(240):
                if c.mat[y][x] is not None and 0 <= x+dx < 240 and 0 <= y+dy < 160: _copy(c, c2, x, y, x+dx, y+dy)
        c2.part = c.part; XF[name] = (0, 0, dx, dy, 4); return c2, ramps
    scale, cx, base, stand, drop = pl
    if drop is not None:
        for y in range(drop, 160):
            for x in range(240): c.mat[y][x] = None
    x0, y0, x1, y1 = _bbox(c); w = x1-x0+1; h = y1-y0+1; W = round(w*scale); H = round(h*scale); nx = cx-W//2; ny = base-H+1
    off = 0
    if stand: stand(c2); ramps.update(STAND_R); off = c2.part + 1
    for y in range(H):
        for x in range(W):
            sx = x0+min(w-1, int((x+0.5)/scale)); sy = y0+min(h-1, int((y+0.5)/scale))
            if c.mat[sy][sx] is None: continue
            X, Y = nx+x, ny+y
            if 0 <= X < 240 and 0 <= Y < 160: _copy(c, c2, sx, sy, X, Y, off)
    c2.part = off + c.part
    XF[name] = (x0, y0, nx, ny, round(scale*4)); return c2, ramps
def render(name):
    if name == 'BEDTOY':                              # the bed with the toy box at its foot (half size), one palette
        c, ramps = placed_canvas('BED'); t, tr = D['TOYBOX'][1], None
        tc = SC(); D['TOYBOX'][0](tc); x0, y0, x1, y1 = _bbox(tc); w = x1-x0+1; h = y1-y0+1
        W = round(w*0.5); H = round(h*0.5); nx = 45-W//2; ny = 131-H+1; off = c.part + 1   # (v8.3i: in front of the bigger bed)
        for y in range(H):
            for x in range(W):
                sx = x0+min(w-1, int((x+0.5)/0.5)); sy = y0+min(h-1, int((y+0.5)/0.5))
                if tc.mat[sy][sx] is not None: _copy(tc, c, sx, sy, nx+x, ny+y, off)
        ramps = dict(ramps); ramps.update(D['TOYBOX'][1]); XF['BEDTOY'] = (0, 0, 0, 0, 4)
        return c.rgb(ramps)
    c, ramps = placed_canvas(name)
    return c.rgb(ramps)
if __name__ == '__main__':
    from PIL import Image
    room = Image.open('/tmp/m_room.ppm').convert('RGB') if len(sys.argv) < 2 else None
    names = list(D)
    sets = [['BED', 'PLANT2', 'CLOCK', 'MOBILE'], ['FISHBOWL', 'RADIO', 'BOOKSHELF', 'LANTERN'], ['TOYBOX', 'TV', 'PORTRAIT', 'DISCO'],
            ['BEANBAG', 'ARCADE', 'MIRROR', 'PLANE'], ['PIANO', 'FIREPLACE', 'GUITAR', 'MOBILE'], ['PLANT0', 'PLANT1']]
    out = Image.new('RGB', (240*3, 160*2))
    base = Image.open('/tmp/m_roombg.png').convert('RGB')
    for i, s in enumerate(sets):
        im = base.copy(); p = im.load()
        for n in s:
            img = render(n)
            for y in range(160):
                for x in range(240):
                    if img[y][x] is not None: p[x, y] = img[y][x]
        out.paste(im, ((i % 3)*240, (i//3)*160))
    out.resize((out.width*2, out.height*2), Image.NEAREST).save('/tmp/decor_room.png')
    yb = Image.open('/tmp/m_yardbg.png').convert('RGB')
    out = Image.new('RGB', (240*2, 160*2))
    for i, s in enumerate((['SWING', 'BIRDBATH'], ['SANDBOX', 'GARDEN'], ['TRAMPOLINE', 'POND'], ['SLIDE', 'FLOWERS'])):
        im = yb.copy(); p = im.load()
        for n in s:
            img = render(n)
            for y in range(160):
                for x in range(240):
                    if img[y][x] is not None: p[x, y] = img[y][x]
        out.paste(im, ((i % 2)*240, (i//2)*160))
    out.resize((out.width*2, out.height*2), Image.NEAREST).save('/tmp/decor_yard.png')

# ================================================================== yard toys (small sprites, drawn every frame)
T = {}   # name -> (ramps, [frame fns])
def ball_frame(k):
    def f(c):
        c.ellipse(55, 55, 5.2, 5.2, 'w')
        for yy in range(49, 61):
            for xx in range(49, 61):
                if c.mat[yy][xx] == 'w':
                    a = (math.atan2(yy+0.5-55, xx+0.5-55)+k*math.pi/3) % (2*math.pi)
                    seg = int(a/(math.pi/3)) % 3
                    c.mat[yy][xx] = ('w', 'r', 'b')[seg]
        disc(c, 55, 55, 1.2, 'y', 1)
        c.px(53, 52, (255, 255, 255))
    return f
T['BALL'] = ({'w': ramp((250, 250, 246)), 'r': ramp((236, 80, 90)), 'b': ramp((90, 150, 240)), 'y': ramp((255, 210, 80))}, [ball_frame(k) for k in range(3)])
def kite_frame(k):
    def f(c):
        c.poly([(60, 41), (69, 51), (60, 64), (51, 51)], 'k1', nc=(60, 52, 12, 14))
        for yy in range(40, 65):
            for xx in range(50, 70):
                if c.mat[yy][xx] == 'k1' and ((xx >= 60) != (yy >= 51)): c.mat[yy][xx] = 'k2'
        line(c, 60, 41, 60, 64, (120, 90, 70)); line(c, 51, 51, 69, 51, (120, 90, 70))
        for i, (x, y) in enumerate(((60+k, 66), (59-k, 69))):
            c.poly([(x-2, y-1), (x+2, y+1), (x+2, y-1), (x-2, y+1)], 'k2' if i else 'k1', tone=2)
    return f
T['KITE'] = ({'k1': ramp((236, 84, 96)), 'k2': ramp((255, 210, 80))}, [kite_frame(k) for k in range(2)])
def fris(flying):
    def f(c):
        if flying:
            c.ellipse(55, 56, 5.5, 2.2, 'f')
            for xx in range(50, 61): tp(c, xx, 55, 'f', 1)
            c.ellipse(55, 55.6, 2.6, 0.9, 'f2', shade=False)
        else:
            c.ellipse(55, 57, 5.5, 1.6, 'f'); c.ellipse(55, 56.6, 2.6, 0.7, 'f2', shade=False)
    return f
T['FRISBEE'] = ({'f': ramp((236, 84, 96)), 'f2': ramp((255, 200, 210))}, [fris(1), fris(0)])
def spr(c):
    bevel(c, 50, 57, 10, 6, 'base', 2, r=2)
    rect(c, 52, 59, 6, 1, 'base', 3)
    bevel(c, 53, 54, 4, 3, 'met', 1); c.ellipse(55, 53.6, 1.6, 1.2, 'met')
T['SPRINKLER'] = ({'base': ramp((100, 190, 100)), 'met': ramp((196, 200, 214))}, [spr])
def pin(k):
    def f(c):
        cols = ('p1', 'p2', 'p3', 'p4')
        for i in range(4):
            a = k*math.pi/4 + i*math.pi/2
            p0 = (55, 55); p1 = (55+8*math.cos(a), 55+8*math.sin(a)); p2 = (55+7*math.cos(a+1.15)*0.8, 55+7*math.sin(a+1.15)*0.8)
            c.poly([p0, p1, p2], cols[i], tone=1 if i % 2 else 2)
        disc(c, 55, 55, 1.3, 'pin', 1)
    return f
T['PINWHEEL'] = ({'p1': ramp((236, 84, 96)), 'p2': ramp((255, 210, 80)), 'p3': ramp((100, 170, 240)), 'p4': ramp((250, 150, 190)), 'pin': ramp((250, 250, 250))}, [pin(k) for k in range(2)])
def render_toy(name, k):
    ramps, fr = T[name]; c = SC(); fr[k](c); return c.rgb(ramps)
TOY_ANCHOR = {'BALL': (50, 50), 'KITE': (50, 44), 'FRISBEE': (50, 54), 'SPRINKLER': (50, 54), 'PINWHEEL': (55, 55)}

# ================================================================== v8.3j: the new pieces (drawn where they stand)
def _bed_body(c, quilt='quilt'):
    _floor_trap(c, 99, 111, 17, 73, 13, 77, quilt, lambda x, y: 2 if ((x//6)+(y//3)) % 2 else 1)
    _floor_trap(c, 96, 99, 19, 71, 18, 72, 'mat', lambda x, y: 1)
    c.ellipse(32, 96, 9, 3.2, 'pil'); c.ellipse(58, 96, 9, 3.2, 'pil')
    bevel(c, 11, 112, 68, 5, 'mat', 2); bevel(c, 10, 116, 70, 4, 'wood', 2)
    rect(c, 11, 120, 4, 2, 'wood', 3); rect(c, 75, 120, 4, 2, 'wood', 3)
@item('CANOPY', {'wood': WOOD, 'mat': ramp((246, 238, 222)), 'quilt': ramp((170, 140, 230)), 'pil': ramp((250, 250, 250)),
                 'drape': ramp((250, 214, 226)), 'trim': ramp((240, 196, 90))})
def CANOPY(c):
    for x in (13, 75): rect(c, x, 70, 2, 28, 'wood', 2)                # the back posts
    bevel(c, 15, 82, 60, 15, 'wood', 2, r=4)                           # headboard
    _bed_body(c)
    for x in (8, 80): bevel(c, x, 66, 3, 55, 'wood', 2)                # the front posts
    for x in (8, 80): c.ellipse(x+1.5, 65, 2.2, 2.2, 'trim')
    bevel(c, 7, 66, 77, 4, 'drape', 1)                                 # the canopy's scalloped valance
    for k in range(13): c.ellipse(10+k*6, 70, 3.2, 2.2, 'drape')
    for x in range(7, 84, 2): c.px(x, 66, (255, 240, 246))
    for side, x0 in ((0, 11), (1, 73)):                                # drapes, tied back at the front posts
        for y in range(72, 96):
            w = max(1, 7 - abs(y-86)//2)
            for i in range(w): tp(c, x0+i if side == 0 else x0+6-i, y, 'drape', 1 if i == 0 else 2)
        rect(c, x0+(0 if side == 0 else 3), 86, 4, 2, 'trim', 1)
    grain(c, 10, 82, 70, 40, 'wood', 1)

@item('HAMMOCK', {'wood': WOOD, 's1': ramp((236, 96, 96)), 's2': ramp((250, 206, 90)), 's3': ramp((100, 180, 230)), 'rope': ramp((230, 214, 170))})
def HAMMOCK(c):
    for x0, d in ((8, 1), (82, -1)):                                   # the stand's ends: a slanted post each
        line(c, x0, 119, x0+7*d, 82, (150, 100, 66)); line(c, x0+d, 119, x0+d+7*d, 82, (196, 140, 92))
        c.ellipse(x0+7*d+0.5, 82, 1.8, 1.8, 'wood')
    bevel(c, 6, 117, 79, 4, 'wood', 2)                                 # its base bar
    for x in range(17, 74):                                            # the striped bed of the hammock, sagging
        t = (x-17)/56; top = int(86+math.sin(t*math.pi)*14)
        for y in range(top, top+6):
            tp(c, x, y, ('s1', 's2', 's3')[((x-17)//5) % 3], 1 if y == top else 2 if y < top+5 else 3)
    line(c, 17, 87, 15, 83, (230, 214, 170)); line(c, 73, 87, 75, 83, (230, 214, 170))
    for x in range(19, 73, 3):                                         # a fringe along its edge
        t = (x-17)/56; y = int(92+math.sin(t*math.pi)*14); c.px(x, y, (250, 240, 220)); c.px(x, y+1, (230, 214, 170))
    grain(c, 6, 117, 79, 4, 'wood', 4)

@item('RECORD', {'wood': ramp((150, 80, 60)), 'brass': ramp((240, 196, 90)), 'disc': ramp((50, 46, 60)), 'lbl': ramp((236, 84, 84)), 'stw': WOOD, 'stm': ramp((246, 238, 222))})
def RECORD(c):
    side_table(171, 27, 93, 106)(c)
    bevel(c, 173, 85, 23, 8, 'wood', 2, r=1); rect(c, 176, 88, 17, 1, 'wood', 3)
    c.ellipse(184.5, 84.5, 9, 2.2, 'disc'); c.ellipse(184.5, 84.3, 2.2, 0.8, 'lbl', shade=False)
    c.ellipse(195, 89, 1.5, 1.5, 'brass'); line(c, 196, 89, 199, 91, (200, 160, 80))
    line(c, 190, 84, 187, 79, (200, 160, 70)); line(c, 191, 84, 188, 79, (240, 196, 90))
    for k in range(10):                                                # the horn, flaring up and left (it stays under y 64)
        t = k/9; cx = 187-t*9; cy = 78-t*5; r = 1.4+t*6
        c.ellipse(cx, cy, r*0.55, r, 'brass', shade=True)
    c.ellipse(177.5, 73, 2.8, 6.4, 'brass'); c.ellipse(177.3, 73, 1.6, 4.4, 'disc', shade=False)
    grain(c, 173, 85, 23, 8, 'wood', 6)

@item('DOLLHOUSE', {'wall': ramp((250, 190, 200)), 'roof': ramp((90, 170, 170)), 'wood': WOOD, 'win': ramp((255, 226, 130)), 'door': ramp((150, 100, 200))})
def DOLLHOUSE(c):
    X, W = 168, 33
    c.poly([(X-2, 82), (X+W//2, 68), (X+W+1, 82)], 'roof', nc=(X+W//2, 74, 20, 10))
    rect(c, X+24, 69, 4, 8, 'wood', 3)
    bevel(c, X, 82, W, 24, 'wall', 2)
    hline(c, X, X+W-1, 93, mix((250, 190, 200), OUTLINE, 0.5))
    for (wx, wy) in ((X+4, 85), (X+22, 85), (X+22, 96)):
        bevel(c, wx, wy, 7, 6, 'win', 1); vline(c, wx+3, wy, wy+5, mix((255, 226, 130), OUTLINE, 0.5))
    bevel(c, X+5, 96, 7, 10, 'door', 2, r=1); c.px(X+10, 101, (240, 196, 90))
    c.ellipse(X+W//2+0.5, 76, 2.2, 2.2, 'win')
    bevel(c, X-2, 106, W+4, 2, 'wood', 2)

@item('STARCHART', {'gold': ramp((240, 196, 90)), 'night': ramp((44, 54, 110))})
def STARCHART(c):
    bevel(c, 124, 35, 29, 28, 'gold', 2, r=1)
    for yy in range(38, 60):
        for xx in range(127, 150): tp(c, xx, yy, 'night', 3 if yy < 45 else 2 if yy < 53 else 3)
    stars = ((131, 42), (136, 45), (141, 41), (146, 46), (144, 52), (134, 55), (139, 50), (129, 49))
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 4), (6, 5), (6, 1)): line(c, *stars[a], *stars[b], (120, 140, 200))
    for (x, y) in stars: c.px(x, y, (255, 250, 200))
    c.ellipse(146, 56.5, 2.2, 2.2, 'gold')
    vline(c, 138, 29, 34, OUTLINE)

@item('DREAM', {'hoop': WOOD, 'web': ramp((246, 238, 222)), 'f1': ramp((250, 250, 250)), 'f2': ramp((170, 140, 230)), 'bead': ramp((100, 180, 230))})
def DREAM(c):
    vline(c, 138, 29, 33, OUTLINE)
    for k in range(64):
        a = k*2*math.pi/64
        for r in (9.5, 10.2): tp(c, int(round(138+r*math.cos(a)-0.5)), int(round(43+r*math.sin(a)-0.5)), 'hoop', 1 if a > math.pi else 3)
    for k in range(8):
        a = k*math.pi/4 + 0.2
        line(c, 138+8.8*math.cos(a), 43+8.8*math.sin(a), 138+3*math.cos(a+0.4), 43+3*math.sin(a+0.4), (236, 226, 206))
    c.ellipse(138, 43, 1.4, 1.4, 'bead')
    for i, x in enumerate((131, 138, 145)):
        top = 53 if i != 1 else 54
        vline(c, x, top, top+3, (190, 160, 120)); c.ellipse(x+0.5, top+4, 1.2, 1.2, 'bead')
        c.ellipse(x+0.5, top+10, 2.2, 5.2, 'f2' if i == 1 else 'f1'); vline(c, x, top+6, top+14, mix((170, 140, 230), OUTLINE, 0.4))

LIGHT_X = list(range(88, 124, 6))                                     # the bulbs (ext.c pulses them in turn)
def _light_y(x): return int(29 + math.sin((((x-84) % 21)/21)*math.pi)*6)
@item('LIGHTS', {'b1': ramp((255, 120, 120)), 'b2': ramp((255, 220, 110)), 'b3': ramp((120, 220, 150)), 'b4': ramp((130, 180, 255))})
def LIGHTS(c):
    for x in range(84, 127): c.px(x, _light_y(x), (70, 64, 80))      # two swags, x 84-126 (clear of the wall spot)
    for i, x in enumerate(LIGHT_X):
        y = _light_y(x); c.px(x, y+1, (60, 60, 70))
        c.ellipse(x+0.5, y+3.5, 1.6, 2.2, ('b1', 'b2', 'b3', 'b4')[i % 4])

@item('CHIMES', {'wood': WOOD, 'tube': ramp((200, 206, 226)), 'sail': ramp((100, 180, 120))})
def CHIMES(c):
    vline(c, 101, 28, 34, OUTLINE); c.ellipse(101.5, 35.5, 8, 1.8, 'wood')
    for (x, L) in ((95, 12), (98, 16), (101, 19), (104, 15), (107, 11)):
        vline(c, x, 37, 39, (120, 110, 130)); bevel(c, x-1, 40, 2, L, 'tube', 2)
    vline(c, 101, 37, 60, (120, 110, 130)); c.ellipse(101.5, 50, 2.2, 1, 'wood')
    c.poly([(101, 60), (104, 63), (101, 68), (98, 63)], 'sail', tone=2)

@item('TERRARIUM', {'glass': ramp((200, 236, 246)), 'soil': ramp((120, 84, 60)), 'moss': ramp((110, 190, 100)), 'fern': ramp((80, 160, 90)), 'peb': ramp((190, 186, 200)), 'cap': ramp((60, 52, 70)), 'stw': WOOD, 'stm': ramp((246, 238, 222))})
def TERRARIUM(c):
    side_table(211, 22, 93, 106)(c)
    for yy in range(74, 93):
        for xx in range(210, 234):
            if yy < 78 and ((xx+0.5-221.5)/12)**2 + ((yy+0.5-78)/4)**2 > 1: continue
            edge = xx in (210, 233) or yy == 92
            if yy >= 86: tp(c, xx, yy, 'soil', 2 if yy < 89 else 3)
            elif yy >= 84: tp(c, xx, yy, 'moss', 1 if (xx+yy) % 3 else 2)
            else: tp(c, xx, yy, 'glass', 0 if edge else 1)
    for (x, y) in ((214, 87), (225, 88), (229, 86)): disc(c, x, y, 1.2, 'peb', 1)
    for (x, h, a) in ((217, 9, -1.9), (219, 11, -1.4), (223, 8, -1.1), (226, 10, -1.7)): leafy(c, x, 84, a, h, 'fern')
    c.ellipse(229, 83, 1.6, 1.2, 'peb')
    for k in range(6): c.px(212, 79+k, (255, 255, 255))
    c.px(214, 77, (255, 255, 255)); bevel(c, 219, 72, 6, 2, 'cap', 2)

@item('SAKURA', {'pot': ramp((80, 120, 200)), 'bark': ramp((120, 84, 70)), 'bl': ramp((250, 176, 206)), 'bl2': ramp((255, 226, 236)), 'moss': ramp((120, 190, 100)), 'stw': WOOD, 'stm': ramp((246, 238, 222))})
def SAKURA(c):
    side_table(210, 24, 98, 106)(c)
    bevel(c, 208, 92, 28, 6, 'pot', 2, r=1); c.ellipse(222, 92, 12, 1.4, 'moss')
    pts = [(221, 92), (220, 88), (222, 85), (225, 82), (224, 78), (221, 75), (218, 73)]
    for i in range(len(pts)-1):
        (x0, y0), (x1, y1) = pts[i], pts[i+1]
        for k in range(6):
            t = k/5; x = x0+(x1-x0)*t; y = y0+(y1-y0)*t; w = 2.2-i*0.25
            for o in range(-int(w), int(w)+1): tp(c, int(round(x+o)), int(round(y)), 'bark', 1 if o < 0 else 3 if o > 0 else 2)
    line(c, 224, 81, 231, 79, (120, 84, 70)); line(c, 222, 86, 214, 84, (120, 84, 70))
    rnd = random.Random(3)
    for (cx, cy, rx, ry) in ((217, 71, 7.5, 3.6), (229, 77, 6.5, 3.2), (212, 82, 6, 3), (224, 66, 5.5, 2.8)):
        c.ellipse(cx, cy, rx, ry, 'bl')
        for k in range(int(rx*ry*0.9)):
            x = int(cx + rnd.uniform(-rx+1, rx-1)); y = int(cy + rnd.uniform(-ry+1, ry-1))
            if c.mat[y][x] == 'bl': c.mat[y][x] = 'bl2'

@item('SEESAW', {'plank': ramp((236, 96, 96)), 'base': ramp((250, 206, 90)), 'grip': ramp((90, 150, 240))})
def SEESAW(c):
    c.poly([(46, 104), (52, 92), (58, 104)], 'base', nc=(52, 98, 8, 8)); c.ellipse(52, 92, 2.2, 2.2, 'grip')
    for x in range(28, 77):
        y = 98 - (x-28)*0.26
        for k in range(3): tp(c, x, int(y)+k-1, 'plank', 1 if k == 0 else 2 if k == 1 else 3)
    for x0 in (31, 72):
        y = 98 - (x0-28)*0.26
        vline(c, x0, int(y)-6, int(y)-2, (60, 100, 200)); hline(c, x0-2, x0+2, int(y)-6, (90, 150, 240))
    rect(c, 26, 100, 4, 2, 'base', 3)

@item('KPOOL', {'ring': ramp((120, 190, 250)), 'ring2': ramp((250, 250, 250)), 'water': ramp((110, 200, 236)), 'duck': ramp((255, 220, 80)), 'wall': ramp((90, 160, 230))})
def KPOOL(c):
    cx, cy, RX, RY, rx, ry, H = 52, 95, 23, 7, 19, 5, 6
    for yy in range(84, 110):
        for xx in range(cx-RX, cx+RX+1):
            u = (xx+0.5-cx)/RX
            if abs(u) > 1: continue
            yb = cy + RY*math.sqrt(1-u*u)
            if yb <= yy+0.5 <= yb+H: tp(c, xx, yy, 'ring' if int((xx-cx+RX)/5) % 2 else 'ring2', 2 if abs(u) < 0.7 else 3)
    for yy in range(84, 104):
        for xx in range(cx-RX, cx+RX+1):
            if ((xx+0.5-cx)/RX)**2 + ((yy+0.5-cy)/RY)**2 > 1: continue
            if ((xx+0.5-cx)/rx)**2 + ((yy+0.5-cy)/ry)**2 > 1:
                seg = int((math.atan2((yy+0.5-cy)*3, xx+0.5-cx)+math.pi)/(math.pi/6)) % 2
                tp(c, xx, yy, 'ring' if seg else 'ring2', 0 if yy < cy-2 else 1)
            elif ((xx+0.5-cx)/rx)**2 + ((yy+0.5-cy-2.2)/ry)**2 > 1: tp(c, xx, yy, 'wall', 2)
            else: tp(c, xx, yy, 'water', 1 if yy < cy+1 else 2)
    c.ellipse(59, 96, 3, 2, 'duck'); c.ellipse(61, 93, 1.8, 1.8, 'duck'); c.px(63, 93, (250, 140, 60)); c.px(61, 92, OUTLINE)

@item('BIRDHOUSE', {'wood': WOOD, 'roof': ramp((236, 96, 96)), 'house': ramp((250, 214, 150)), 'bird': ramp((100, 160, 240))})
def BIRDHOUSE(c):
    bevel(c, 185, 76, 3, 29, 'wood', 2)
    c.poly([(177, 66), (186.5, 58), (196, 66)], 'roof', nc=(186, 62, 10, 6))
    bevel(c, 179, 66, 15, 12, 'house', 2)
    for yy in range(69, 73):
        for xx in range(185, 189):
            if math.hypot(xx+0.5-186.5, yy+0.5-70.5) <= 1.7: c.px(xx, yy, (40, 30, 30))
    rect(c, 186, 74, 2, 1, 'wood', 3)
    grain(c, 179, 66, 15, 12, 'house', 2, 0.08)

@item('GNOME', {'hat': ramp((236, 70, 70)), 'beard': ramp((250, 250, 250)), 'coat': ramp((90, 130, 220)), 'skin': ramp((250, 200, 170)), 'boot': ramp((120, 84, 60)), 'shroom': ramp((236, 80, 80)), 'stalk': ramp((246, 238, 222)), 'lamp': ramp((255, 220, 110)), 'iron': ramp((70, 64, 80))})
def GNOME(c):
    c.poly([(180, 85), (186, 69), (192, 85)], 'hat', nc=(186, 79, 6, 10))
    bevel(c, 182, 85, 9, 4, 'skin', 1, r=1); c.px(184, 86, OUTLINE); c.px(188, 86, OUTLINE)
    c.px(186, 87, (236, 120, 110)); c.px(187, 87, (236, 120, 110))
    bevel(c, 181, 92, 11, 9, 'coat', 2, r=2)
    c.poly([(181, 89), (186, 99), (192, 89)], 'beard', nc=(186, 92, 6, 6))
    for (x0, y0, x1, y1) in ((181, 93, 177, 98), (192, 93, 195, 97)):
        line(c, x0, y0, x1, y1, (60, 100, 200)); line(c, x0, y0+1, x1, y1+1, (90, 130, 220)); line(c, x0, y0+2, x1, y1+2, (60, 100, 200))
    disc(c, 177, 99, 1.4, 'skin', 1); disc(c, 195, 98, 1.4, 'skin', 1)
    vline(c, 177, 100, 101, (70, 64, 80))
    bevel(c, 175, 102, 5, 5, 'lamp', 0); rect(c, 175, 102, 5, 1, 'iron', 2); rect(c, 175, 106, 5, 1, 'iron', 2)
    rect(c, 181, 97, 11, 1, 'boot', 2); bevel(c, 181, 101, 5, 3, 'boot', 2); bevel(c, 187, 101, 5, 3, 'boot', 2)
    rect(c, 199, 98, 2, 6, 'stalk', 1); c.ellipse(200, 97, 4.2, 2.6, 'shroom')
    for (x, y) in ((198, 96), (201, 95)): c.px(x, y, (255, 255, 255))

# the new yard toys (frames round (55,55), like the others)
def top_frame(k):
    def f(c):
        if k == 3:                                                     # wobbled over, resting on its side
            c.poly([(46, 58), (62, 54), (60, 60)], 't1', nc=(55, 58, 8, 4)); c.ellipse(47, 58, 2.2, 3, 't2'); return
        rect(c, 54, 46, 2, 3, 'pin', 2)
        c.poly([(47, 49), (63, 49), (55, 59)], 't1', nc=(55, 52, 8, 6)); c.ellipse(55, 49, 8, 2, 't2')
        for xx in range(48, 63):
            for yy in range(49, 59):
                if c.mat[yy][xx] == 't1' and ((xx-48+k*2)//3) % 2: c.mat[yy][xx] = 't2'
    return f
T['TOP'] = ({'t1': ramp((236, 96, 96)), 't2': ramp((255, 220, 110)), 'pin': WOOD}, [top_frame(k) for k in range(4)])
def balloon_frame(k):
    def f(c):
        dx = (0, 1, 0, -1)[k]
        c.ellipse(55+dx, 41, 5, 6, 'b'); c.poly([(54+dx, 47), (56+dx, 47), (55+dx, 49)], 'b', tone=3)
        c.px(53+dx, 38, (255, 220, 230)); c.px(52+dx, 39, (255, 220, 230))
        for y in range(49, 64): c.px(55 + (dx if y < 56 else 0) + (1 if (y//4) % 2 else 0), y, (230, 230, 240))
        hline(c, 53, 57, 64, (230, 230, 240))
    return f
T['BALLOON'] = ({'b': ramp((236, 70, 90))}, [balloon_frame(k) for k in range(4)])
def jack_frame(pop):
    def f(c):
        bevel(c, 48, 55, 14, 10, 'box', 2)
        rect(c, 48, 55, 14, 1, 'trim', 1); c.poly([(55, 57), (57, 60), (55, 63), (53, 60)], 'trim', tone=1)
        if pop == 0: bevel(c, 47, 52, 16, 3, 'box', 1); return
        bevel(c, 44, 48, 3, 7, 'box', 1)
        top = (54, 45, 40)[pop]
        for y in range(top+6, 55): c.px(55 + (1 if (y % 3) == 0 else -1 if (y % 3) == 1 else 0), y, (200, 200, 220))
        for k in range(6):
            a = k*math.pi/3; c.ellipse(55.5+3.6*math.cos(a), top+5+1.0*math.sin(a), 1.6, 1.1, 'ruff' if k % 2 else 'ruff2')
        c.ellipse(55.5, top+1, 3.6, 3.6, 'clown')
        c.ellipse(51.5, top-1, 1.6, 1.8, 'hair'); c.ellipse(59.5, top-1, 1.6, 1.8, 'hair')
        c.px(54, top, OUTLINE); c.px(57, top, OUTLINE); disc(c, 55.5, top+1.8, 0.9, 'nose', 1)
        c.ellipse(55.5, top-3, 1.8, 1.0, 'ruff2')
    return f
T['JACK'] = ({'box': ramp((170, 140, 230)), 'trim': ramp((255, 210, 80)), 'clown': ramp((250, 226, 206)), 'hair': ramp((250, 150, 60)),
             'nose': ramp((236, 60, 70)), 'ruff': ramp((120, 210, 200)), 'ruff2': ramp((250, 250, 250))}, [jack_frame(p) for p in range(3)])
TOY_ANCHOR.update({'TOP': (55, 59), 'BALLOON': (55, 64), 'JACK': (55, 65)})
