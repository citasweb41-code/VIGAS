# SKYBEAM - sb_draw
# Graficos con ti_draw (pantalla 318x212): esquema, DCL, V, M, elastica.
# Teclas: flechas = cambiar vista, enter = valores en discontinuidades,
# 1-5 = ir a vista, esc = salir.
import math
import sb_core as C
import sb_base as U
try:
    import ti_draw as D
except:
    D = None
try:
    from ti_system import get_key
except:
    def get_key():
        return "esc"
try:
    from time import sleep
except:
    def sleep(t):
        pass

W = 318
H = 212
CW = 7      # ancho aprox. de caracter (px)
TH = 12     # alto aprox. de texto (px)
TY = 0      # ajuste vertical del texto si fuera necesario
X0 = 28
X1 = 298
YB = 92
YD = 182
BK = (0, 0, 0)
GR = (140, 140, 140)
LG = (210, 210, 210)
BL = (0, 70, 200)
LB = (175, 200, 255)
RD = (200, 20, 20)
LR = (255, 195, 180)
GN = (0, 130, 0)
LGN = (185, 235, 185)
OR = (220, 110, 0)
PU = (130, 0, 170)
RECT = []
VN = ("ESQUEMA", "DCL", "CORTANTE V", "MOMENTO M", "ELASTICA y")

def col(c):
    D.set_color(c[0], c[1], c[2])

def pen(s="thin", t="solid"):
    try:
        D.set_pen(s, t)
    except:
        pass

def ln(a, b, c, d):
    D.draw_line(int(round(a)), int(round(b)), int(round(c)), int(round(d)))

def txt(x, y, s):
    D.draw_text(int(round(x)), int(round(y)) + TY, s)

def fpoly(xs, ys):
    D.fill_poly([int(round(v)) for v in xs], [int(round(v)) for v in ys])

def fs(v):
    return U.fmt(v, 4)

def lab(x, y, s, c=BK, al=0):
    # texto con anti-solape; al: 0 centrado, -1 izq, 1 der (x = ancla)
    w = CW * len(s)
    if al == 0:
        x0 = x - w / 2
    elif al < 0:
        x0 = x - w
    else:
        x0 = x
    x0 = min(max(x0, 1), W - w - 1)
    for dy in (0, -TH, TH, -2 * TH, 2 * TH):
        y0 = y + dy
        if y0 < TH or y0 > H - 1:
            continue
        r = (x0, y0 - TH + 2, x0 + w, y0)
        free = True
        for q in RECT:
            if r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3]:
                free = False
                break
        if free:
            RECT.append(r)
            col(c)
            txt(x0, y0, s)
            return
    col(c)
    txt(x0, y, s)

def arrow(x1, y1, x2, y2, hs=6):
    ln(x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1)
    fpoly([x2, x2 - hs * math.cos(a - 0.45), x2 - hs * math.cos(a + 0.45)],
          [y2, y2 - hs * math.sin(a - 0.45), y2 - hs * math.sin(a + 0.45)])

def marc(cx, cy, r, ccw):
    # simbolo de momento: arco de 300 grados con punta de flecha
    a0 = -60
    px = None
    for k in range(0, 16):
        a = math.radians(a0 + 20 * k)
        x = cx + r * math.cos(a)
        y = cy - r * math.sin(a)
        if px is not None:
            ln(px, py, x, y)
        px = x
        py = y
    if ccw:
        a = math.radians(240)
        tx = -math.sin(a)
        ty = -math.cos(a)
    else:
        a = math.radians(-60)
        tx = math.sin(a)
        ty = math.cos(a)
    x = cx + r * math.cos(a)
    y = cy - r * math.sin(a)
    arrow(x - 4 * tx, y - 4 * ty, x + 2 * tx, y + 2 * ty, 7)

def bx(x):
    return X0 + (X1 - X0) * x / C.B["L"]

def head(i, n, t):
    while RECT:
        RECT.pop()
    col((255, 255, 255))
    D.fill_rect(0, 0, W, H)
    col((22, 50, 105))
    D.fill_rect(0, 0, W, 18)
    col((255, 255, 255))
    txt(3, 14, t)
    s = "< " + str(i + 1) + "/" + str(n) + " >"
    txt(W - CW * len(s) - 3, 14, s)
    RECT.append((0, 0, W, 19))

# ---------------- Esquema / DCL ----------------
def support(t, p, nm):
    col(BK)
    pen()
    if t == "F":
        sd = -1 if p < (X0 + X1) / 2 else 1
        pen("thick")
        ln(p, YB - 16, p, YB + 16)
        pen()
        for k in range(-16, 17, 6):
            ln(p, YB + k, p + 6 * sd, YB + k + 6)
    else:
        h = 14 if t == "P" else 11
        ln(p, YB + 3, p - 8, YB + 3 + h)
        ln(p, YB + 3, p + 8, YB + 3 + h)
        ln(p - 8, YB + 3 + h, p + 8, YB + 3 + h)
        g = YB + 3 + h
        if t == "R":
            D.draw_circle(int(p - 4), int(g + 3), 3)
            D.draw_circle(int(p + 4), int(g + 3), 3)
            g += 6
        ln(p - 11, g, p + 11, g)
        for k in range(-10, 11, 5):
            ln(p + k, g, p + k - 4, g + 4)
    lab(p, YB + 36, nm, PU)

def loads(dcl):
    L = C.B["L"]
    wm = 0.0
    for d in C.B["dl"]:
        wm = max(wm, abs(d[2]), abs(d[3]))
    wu = U.un("W")
    for d in C.B["dl"]:
        p1 = bx(d[0])
        p2 = bx(d[1])
        h1 = 6 + 24 * abs(d[2]) / wm
        h2 = 6 + 24 * abs(d[3]) / wm
        if d[2] == 0:
            h1 = 0
        if d[3] == 0:
            h2 = 0
        up = (d[2] + d[3]) > 0
        yb = YB - 4
        col(LG if dcl else LB)
        fpoly([p1, p1, p2, p2], [yb, yb - h1, yb - h2, yb])
        col(GR if dcl else BL)
        ln(p1, yb - h1, p2, yb - h2)
        n = max(2, int((p2 - p1) / 14))
        for k in range(n + 1):
            x = p1 + (p2 - p1) * k / n
            hh = h1 + (h2 - h1) * k / n
            if hh > 5:
                if up:
                    arrow(x, yb, x, yb - hh, 4)
                else:
                    arrow(x, yb - hh, x, yb, 4)
        if dcl:
            F, xb = C.dres(d)
            col(OR)
            pen("thin", "dashed")
            p = bx(xb)
            if F > 0:
                ln(p, yb, p, yb - 44)
            else:
                ln(p, yb - 44, p, yb)
            pen()
            if F > 0:
                arrow(p, yb - 30, p, yb - 44, 7)
            else:
                arrow(p, yb - 14, p, yb, 7)
            lab(p, yb - 47, fs(U.us(abs(F), "F")), OR)
        else:
            if abs(d[2] - d[3]) < 1e-12 * wm:
                lab((p1 + p2) / 2, yb - h1 - 3, fs(U.us(abs(d[2]), "W")) + " " + wu, BL)
            else:
                if d[2] != 0:
                    lab(p1, yb - h1 - 3, fs(U.us(abs(d[2]), "W")), BL)
                if d[3] != 0:
                    lab(p2, yb - h2 - 3, fs(U.us(abs(d[3]), "W")), BL)
    for x, P in C.B["pl"]:
        p = bx(x)
        col(RD)
        pen("medium")
        if P < 0:
            arrow(p, YB - 44, p, YB - 3, 7)
        else:
            arrow(p, YB - 3, p, YB - 44, 7)
        pen()
        lab(p, YB - 47, fs(U.us(abs(P), "F")) + U.un("F"), RD)
    for x, M in C.B["ml"]:
        p = bx(x)
        col(PU)
        pen("medium")
        marc(p, YB, 12, M > 0)
        pen()
        lab(p, YB - 18, fs(U.us(abs(M), "M")) + U.un("M"), PU)

def dims():
    L = C.B["L"]
    xs = [0.0, L]
    for s in C.B["sup"]:
        xs.append(s[1])
    for x, P in C.B["pl"]:
        xs.append(x)
    for x, M in C.B["ml"]:
        xs.append(x)
    for d in C.B["dl"]:
        xs.append(d[0])
        xs.append(d[1])
    xs.sort()
    col(GR)
    ln(X0, YD, X1, YD)
    last = None
    for x in xs:
        if last is not None and abs(x - last) < 1e-9 * L:
            continue
        last = x
        p = bx(x)
        col(GR)
        ln(p, YD - 4, p, YD + 4)
        lab(p, YD + 15, fs(U.us(x, "L")), BK)

def sketch(dcl, i, n):
    L = C.B["L"]
    if dcl:
        head(i, n, "DCL  [" + U.un("F") + ", " + U.un("M") + "]")
    else:
        head(i, n, "ESQUEMA  L=" + fs(U.us(L, "L")) + " " + U.un("L"))
    col((90, 90, 90))
    D.fill_rect(int(X0), YB - 2, int(X1 - X0), 5)
    loads(dcl)
    if dcl:
        for r in C.S["R"]:
            p = bx(r[2])
            col(GN)
            pen("medium")
            if r[4] >= 0:
                arrow(p, YB + 42, p, YB + 4, 7)
            else:
                arrow(p, YB + 4, p, YB + 42, 7)
            pen()
            lab(p, YB + 55, r[0] + "y=" + fs(U.us(r[4], "F")), GN)
            if r[1] == "F":
                col(GN)
                marc(p, YB, 18, r[5] > 0)
                lab(p, YB + 68, "M" + r[0] + "=" + fs(U.us(r[5], "M")), GN)
            if r[1] != "R":
                lab(p, YB + 81, r[0] + "x=0", GN)
    else:
        for i2, s in enumerate(C.sups()):
            support(s[0], bx(s[1]), C.NM[i2])
    dims()

# ---------------- Diagramas ----------------
PX0 = 44
PX1 = 306
PY0 = 26
PY1 = 150

def diag(k, i, n, full):
    L = C.B["L"]
    seg = C.S["seg"]
    if k == 2:
        j, cat, c1, c2, ex = -1, "F", BL, LB, ("Vmax", "Vmin")
    elif k == 3:
        j, cat, c1, c2, ex = 0, "M", RD, LR, ("Mmax", "Mmin")
    else:
        j, cat, c1, c2, ex = 2, "D", GN, LGN, ("ymax", "ymin")
    sc = 1.0 / C.S["EI"] if k == 4 else 1.0
    fc = U.f(cat)
    head(i, n, VN[k] + " [" + U.un(cat) + "]")
    pts = []
    for s in seg:
        h = s[1] - s[0]
        p = s[3 + j]
        m = max(2, int(h / L * (PX1 - PX0) / 2))
        for q in range(m + 1):
            t = h * q / m
            pts.append((s[0] + t, pev(p, t) * sc / fc))
    vals = [v[1] for v in pts]
    for nm in ex:
        vals.append(C.S[nm][1] / fc)
    hi = max(vals + [0.0])
    lo = min(vals + [0.0])
    if hi - lo < 1e-12:
        hi = 1.0
        lo = -1.0
    r = hi - lo
    top = hi + 0.16 * r
    bot = lo - 0.16 * r

    def py(v):
        return PY0 + (top - v) / (top - bot) * (PY1 - PY0)

    def px(x):
        return PX0 + (PX1 - PX0) * x / L
    y0 = py(0)
    col(c2)
    lastc = None
    for x, v in pts:
        c = int(round(px(x)))
        if c != lastc:
            ln(c, y0, c, py(v))
            lastc = c
    col(LG)
    pen("thin", "dotted")
    for b in C.S["bp"]:
        ln(px(b), PY0, px(b), PY1)
    pen()
    col(BK)
    ln(PX0, PY0, PX0, PY1)
    ln(PX0, y0, PX1, y0)
    if hi > 0:
        lab(PX0 - 2, py(hi) + 4, fs(hi), BK, -1)
    if lo < 0:
        lab(PX0 - 2, py(lo) + 4, fs(lo), BK, -1)
    lab(PX0 - 2, y0 + 4, "0", BK, -1)
    col(c1)
    pen("medium")
    for q in range(len(pts) - 1):
        ln(px(pts[q][0]), py(pts[q][1]), px(pts[q + 1][0]), py(pts[q + 1][1]))
    pen()
    if full:
        for q in range(len(C.S["bp"])):
            b = C.S["bp"][q]
            vl = C.vat(b, -1, j) * sc / fc if q > 0 else None
            vr = C.vat(b, 1, j) * sc / fc if q < len(C.S["bp"]) - 1 else None
            if vl is not None and vr is not None and abs(vl - vr) <= 1e-9 * r:
                vr = None
            for v, al in ((vl, -1), (vr, 1)):
                if v is not None:
                    yy = py(v) - 3 if v >= 0 else py(v) + TH
                    lab(px(b) + 2 * al, yy, fs(v), BK, al)
    for nm in ex:
        e = C.S[nm]
        v = e[1] * (1.0 if k == 4 else 1.0) / fc
        if abs(v) < 1e-12 * r:
            continue
        col(BK)
        D.fill_circle(int(round(px(e[0]))), int(round(py(v))), 3)
        yy = py(v) - 5 if v >= 0 else py(v) + TH + 3
        lab(px(e[0]), yy, fs(v), c1)
    zs = C.S["V0"] if k == 2 else (C.S["M0"] if k == 3 else [])
    col(PU)
    for z in zs:
        if z[2] == 0 and 0 < z[0] < L:
            D.draw_circle(int(round(px(z[0]))), int(round(y0)), 2)
    # franja de referencia con apoyos
    yr = PY1 + 10
    col(GR)
    ln(PX0, yr, PX1, yr)
    for q, s in enumerate(C.sups()):
        p = px(s[1])
        col(PU)
        fpoly([p, p - 4, p + 4], [yr, yr + 7, yr + 7])
    col(BK)
    txt(PX0 - 4, yr + 19, "0")
    s = fs(U.us(L, "L")) + U.un("L")
    txt(PX1 - CW * len(s) + 3, yr + 19, s)
    lu = U.un("L")
    col(c1)
    if k == 4:
        a = C.S["yabs"]
        txt(2, H - 16, "|y|max " + fs(a[1] / fc) + " x=" + fs(U.us(a[0], "L")) + lu)
        F, Lu, nm, wn, ff, fl = U.coh()
        col(BK)
        txt(2, H - 3, "EI=" + fs(C.S["EI"] / (ff * fl * fl)) + " " + F + "*" + Lu + "2")
        return
    a = C.S[ex[0]]
    b = C.S[ex[1]]
    txt(2, H - 16, "max " + fs(a[1] / fc) + " x=" + fs(U.us(a[0], "L")) + lu)
    txt(2, H - 3, "min " + fs(b[1] / fc) + " x=" + fs(U.us(b[0], "L")) + lu)

def pev(p, t):
    return C.pev(p, t)

def views():
    v = [0]
    if C.S.get("ok"):
        v += [1, 2, 3]
        if C.S.get("defl"):
            v.append(4)
    return v

def draw(k, i, n, full):
    if k <= 1:
        sketch(k == 1, i, n)
    else:
        diag(k, i, n, full)

def waitkey():
    while True:
        k = get_key()
        if k:
            return k
        sleep(0.02)

def show(start=0):
    if D is None or C.B["L"] <= 0:
        return
    v = views()
    i = v.index(start) if start in v else 0
    full = False
    try:
        D.use_buffer()
    except:
        pass
    while True:
        draw(v[i], i, len(v), full)
        try:
            D.paint_buffer()
        except:
            pass
        k = waitkey()
        if k in ("right", "down", "tab"):
            i = (i + 1) % len(v)
        elif k in ("left", "up"):
            i = (i - 1) % len(v)
        elif k == "enter":
            full = not full
        elif k in ("1", "2", "3", "4", "5"):
            q = int(k) - 1
            if q in v:
                i = v.index(q)
        elif k in ("esc", "q", "0", "home", "menu", "del"):
            break
    try:
        D.clear()
    except:
        pass

def mini():
    # vista previa de la viga en la pantalla principal (y = 24..62)
    L = C.B["L"]
    col((255, 255, 255))
    D.fill_rect(4, 24, W - 8, 38)
    col((200, 205, 215))
    D.draw_rect(4, 24, W - 8, 38)
    if L <= 0:
        col((100, 106, 120))
        txt(14, 48, "Sin viga: elija 'Viga' para empezar")
        return
    a = 22
    b = W - 22
    yb = 50

    def mx(x):
        return a + (b - a) * x / L
    wm = 0.0
    for d in C.B["dl"]:
        wm = max(wm, abs(d[2]), abs(d[3]))
    for d in C.B["dl"]:
        h1 = 2 + 9 * abs(d[2]) / wm
        h2 = 2 + 9 * abs(d[3]) / wm
        col(LB)
        fpoly([mx(d[0]), mx(d[0]), mx(d[1]), mx(d[1])], [yb - 2, yb - 2 - h1, yb - 2 - h2, yb - 2])
        col(BL)
        ln(mx(d[0]), yb - 2 - h1, mx(d[1]), yb - 2 - h2)
    col((90, 90, 90))
    D.fill_rect(a, yb - 1, b - a, 3)
    for s in C.B["sup"]:
        p = mx(s[1])
        col(PU)
        if s[0] == "F":
            D.fill_rect(int(p) - 1, yb - 8, 3, 17)
        else:
            fpoly([p, p - 5, p + 5], [yb + 2, yb + 10, yb + 10])
            if s[0] == "R":
                ln(p - 6, yb + 12, p + 6, yb + 12)
    for x, P in C.B["pl"]:
        p = mx(x)
        col(RD)
        if P < 0:
            arrow(p, yb - 16, p, yb - 2, 4)
        else:
            arrow(p, yb - 2, p, yb - 16, 4)
    for x, M in C.B["ml"]:
        col(PU)
        D.draw_circle(int(mx(x)), yb, 6)
    col(BK)
    s = "L=" + fs(U.us(L, "L")) + U.un("L")
    txt(W - 8 - CW * len(s), 36, s)
