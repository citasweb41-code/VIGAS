# SKYBEAM - sb_ui
# Interfaz grafica con ti_draw: botones, listas, campos numericos,
# mensajes y visor de texto. Se maneja con flechas + enter (o el
# touchpad: mover el cursor sobre un boton y hacer clic), esc = volver.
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
    from ti_system import get_mouse
except:
    get_mouse = None
try:
    from time import sleep
except:
    def sleep(t):
        pass

W = 318
H = 212
CW = 7      # ancho aprox. de caracter
TH = 12     # alto aprox. de texto
TY = 0      # ajuste vertical del texto (si sale desplazado en la TI)
BG = (240, 243, 248)
HD = (22, 50, 105)
WH = (255, 255, 255)
BT = (222, 228, 238)
BB = (140, 152, 172)
SEL = (0, 95, 205)
TX = (20, 22, 30)
MU = (100, 106, 120)
ER = (195, 0, 0)
OK = (0, 120, 55)
GO = (190, 235, 200)
ACT = ("enter", "center", "click", "ok")
BACK = ("esc", "home", "menu")
NEG = ("-", "(-)", "neg", chr(8722))
EE = ("e", "E", "EE", "ee", chr(7431))
_M = [None]

# ---------------- dibujo basico ----------------
def col(c):
    D.set_color(c[0], c[1], c[2])

def rect(x, y, w, h, c):
    col(c)
    D.fill_rect(int(x), int(y), int(w), int(h))

def box(x, y, w, h, c):
    col(c)
    D.draw_rect(int(x), int(y), int(w), int(h))

def txt(x, y, s, c=TX):
    col(c)
    D.draw_text(int(x), int(y) + TY, s)

def tw(s):
    return CW * len(s)

def fit(s, n):
    if len(s) <= n:
        return s
    return s[:max(n - 1, 1)] + "."

def begin():
    try:
        D.use_buffer()
    except:
        pass

def show():
    try:
        D.paint_buffer()
    except:
        pass

def frame(title, sub="", hint=""):
    rect(0, 0, W, H, BG)
    rect(0, 0, W, 20, HD)
    txt(4, 15, title, WH)
    if sub:
        sub = fit(sub, (W - tw(title) - 16) // CW)
        txt(W - tw(sub) - 4, 15, sub, (190, 205, 235))
    if hint:
        txt(4, H - 3, fit(hint, W // CW - 1), MU)

def button(b, sel, c=None):
    x, y, w, h, s = b
    rect(x, y, w, h, SEL if sel else (c or BT))
    box(x, y, w, h, SEL if sel else BB)
    s = fit(s, int(w - 6) // CW)
    txt(x + (w - tw(s)) / 2, y + (h + TH) / 2 - 2, s, WH if sel else TX)

# ---------------- eventos ----------------
def mouse():
    if get_mouse is None:
        return None
    try:
        m = get_mouse()
        return (int(m[0]), int(m[1]))
    except:
        return None

def mreset():
    _M[0] = mouse()

def ev():
    # devuelve una tecla (str) o una posicion del touchpad (tupla)
    while True:
        k = get_key()
        if k:
            return k
        m = mouse()
        if m is not None and m != _M[0]:
            _M[0] = m
            if m[0] >= 0:
                return m
        sleep(0.03)

def hit(bs, m):
    for i in range(len(bs)):
        b = bs[i]
        if b[0] <= m[0] <= b[0] + b[2] and b[1] <= m[1] <= b[1] + b[3]:
            return i
    return -1

# ---------------- botones en cuadricula ----------------
def grid(title, labels, cols, sel=0, sub="", hint="", top=26, pre=None, cl=None, bot=16):
    n = len(labels)
    rows = (n + cols - 1) // cols
    gap = 4
    bw = (W - 8 - gap * (cols - 1)) / cols
    bh = min(28, (H - bot - top - gap * (rows - 1)) / rows)
    bs = []
    for i in range(n):
        bs.append((4 + (i % cols) * (bw + gap), top + (i // cols) * (bh + gap), bw, bh, labels[i]))
    if not hint:
        hint = "Flechas/touchpad, enter=elegir, esc=volver"
    sel = min(max(sel, 0), n - 1)
    mreset()
    begin()
    while True:
        frame(title, sub, hint)
        if pre:
            pre()
        for i in range(n):
            button(bs[i], i == sel, cl[i] if cl else None)
        show()
        k = ev()
        if type(k) is tuple:
            j = hit(bs, k)
            if j >= 0:
                sel = j
            continue
        if k in ACT:
            return sel
        if k in BACK:
            return -1
        if k == "right":
            sel = (sel + 1) % n
        elif k == "left":
            sel = (sel - 1) % n
        elif k == "down":
            sel = sel + cols if sel + cols < n else sel % cols
        elif k == "up":
            if sel - cols >= 0:
                sel -= cols
            else:
                sel = min(n - 1, (rows - 1) * cols + sel % cols)
        elif n <= 9 and len(k) == 1 and "1" <= k <= "9" and int(k) <= n:
            return int(k) - 1

# ---------------- lista vertical ----------------
def choose(title, opts, sel=0, sub="", hint="", top=24, pre=None):
    n = len(opts)
    if n == 0:
        return -1
    rh = 22
    vis = max(1, (H - 16 - top) // rh)
    sel = min(max(sel, 0), n - 1)
    off = 0
    if not hint:
        hint = "Flechas, enter=elegir, esc=volver"
    mreset()
    begin()
    while True:
        if sel < off:
            off = sel
        if sel >= off + vis:
            off = sel - vis + 1
        frame(title, sub, hint)
        if pre:
            pre()
        bs = []
        for i in range(off, min(n, off + vis)):
            y = top + (i - off) * rh
            lb = (str(i + 1) + "  " if n <= 9 else "") + opts[i]
            bs.append((6, y, W - 20, rh - 3, lb))
        for j in range(len(bs)):
            b = bs[j]
            s = off + j == sel
            rect(b[0], b[1], b[2], b[3], SEL if s else BT)
            box(b[0], b[1], b[2], b[3], SEL if s else BB)
            txt(b[0] + 6, b[1] + 15, fit(b[4], (b[2] - 10) // CW), WH if s else TX)
        if n > vis:
            hh = H - 16 - top
            rect(W - 9, top, 4, hh, BT)
            rect(W - 9, top + hh * off / n, 4, max(6, hh * vis / n), SEL)
        show()
        k = ev()
        if type(k) is tuple:
            j = hit(bs, k)
            if j >= 0:
                sel = off + j
            continue
        if k in ACT:
            return sel
        if k in BACK:
            return -1
        if k == "down":
            sel = (sel + 1) % n
        elif k == "up":
            sel = (sel - 1) % n
        elif k == "right":
            sel = min(n - 1, sel + vis)
        elif k == "left":
            sel = max(0, sel - vis)
        elif n <= 9 and len(k) == 1 and "1" <= k <= "9" and int(k) <= n:
            return int(k) - 1

# ---------------- campo numerico ----------------
def ask(title, label, unit="", val=None, lo=None, hi=None, pos=False, nz=False):
    s = "" if val is None else U.fmt(val)
    err = ""
    begin()
    while True:
        frame(title, "", "enter=aceptar  del=borrar  esc=cancelar")
        txt(12, 46, label)
        rect(12, 56, W - 24, 28, WH)
        box(12, 56, W - 24, 28, SEL)
        box(13, 57, W - 26, 26, SEL)
        sh = s + "_"
        mx = (W - 40 - tw(unit)) // CW
        if len(sh) > mx:
            sh = sh[len(sh) - mx:]
        txt(18, 75, sh)
        if unit:
            txt(W - 18 - tw(unit), 75, unit, MU)
        y = 104
        if lo is not None or hi is not None:
            r = "Rango: " + (U.fmt(lo) if lo is not None else "-inf") + " a " + (U.fmt(hi) if hi is not None else "inf")
            txt(12, y, r + " " + unit, MU)
            y += 16
        elif pos:
            txt(12, y, "Valor positivo" + (" (no 0)" if nz else ""), MU)
            y += 16
        if err:
            txt(12, y, err, ER)
        txt(12, 170, "Acepta: 2.5  3/4  1e3  2*sqrt(3)  pi", MU)
        show()
        k = ev()
        if type(k) is tuple:
            continue
        if k == "enter" or k == "ok":
            if s.strip() == "":
                err = "Escriba un valor"
                continue
            try:
                v = U._parse(s)
            except:
                err = "Valor no valido"
                continue
            if pos and v < 0:
                err = "Debe ser >= 0"
            elif nz and v == 0:
                err = "No puede ser 0"
            elif lo is not None and v < lo - 1e-12:
                err = "Minimo: " + U.fmt(lo)
            elif hi is not None and v > hi + 1e-12:
                err = "Maximo: " + U.fmt(hi)
            else:
                return v
        elif k in BACK:
            return None
        elif k == "del" or k == "backspace":
            s = s[:-1]
            err = ""
        elif k == "clear":
            s = ""
            err = ""
        elif k in NEG:
            s += "-"
        elif k in EE:
            s += "e"
        elif k in ("pi", chr(960)):
            s += "pi"
        elif k == "sqrt":
            s += "sqrt("
        elif k == ",":
            s += "."
        elif len(k) == 1 and k in "0123456789.+*/()^":
            s += k
            err = ""

# ---------------- dialogos ----------------
def lines(y0, ls, c=TX):
    y = y0
    for l in ls:
        for w in wrap(l, (W - 20) // CW):
            txt(10, y, w, c)
            y += 14
    return y

def confirm(title, msg, yes="Si", no="No"):
    k = grid(title, [yes, no], 2, 1, "", "enter=elegir  esc=no", 150,
             lambda: lines(46, msg if type(msg) is list else [msg]), None, 30)
    return k == 0

def msg(title, ls, c=TX, btn="OK"):
    grid(title, [btn], 1, 0, "", "enter / esc = continuar", 172,
         lambda: lines(42, ls, c), None, 16)

def wrap(s, n):
    # corta lineas largas en palabras; continuacion con sangria
    out = []
    ind = ""
    first = True
    while len(s) > n:
        p = s.rfind(" ", len(ind) + 1, n)
        if p <= len(ind):
            p = n
        out.append(s[:p])
        if first:
            q = 0
            while q < len(s) and s[q] == " ":
                q += 1
            ind = " " * (q + 2)
            first = False
        s = ind + s[p:].strip()
    out.append(s)
    return out

def view(title, ls, en="", sub=""):
    # visor de texto con desplazamiento; devuelve True si se pulso enter
    nc = (W - 16) // CW
    L = []
    for l in ls:
        L += wrap(l, nc)
    top = 24
    lh = 13
    vis = (H - 18 - top) // lh
    off = 0
    hint = "flechas=mover"
    hint += ("  enter=" + en if en else "") + "  esc=volver"
    begin()
    while True:
        frame(title, sub, hint)
        rect(2, top - 2, W - 4, vis * lh + 4, WH)
        for i in range(off, min(len(L), off + vis)):
            l = L[i]
            c = TX
            if l[:1] != " " and l[:2] != "  " and (l.endswith(":") or l[:1].isdigit() or l.isupper()):
                c = HD
            if l.startswith("!"):
                c = ER
            txt(6, top + (i - off + 1) * lh - 2, l, c)
        if len(L) > vis:
            hh = vis * lh
            rect(W - 7, top, 4, hh, BT)
            rect(W - 7, top + hh * off / len(L), 4, max(6, hh * vis / len(L)), SEL)
        show()
        k = ev()
        if type(k) is tuple:
            continue
        if k == "down":
            off = min(off + 1, max(0, len(L) - vis))
        elif k == "up":
            off = max(0, off - 1)
        elif k in ("right", "tab", "pagedown"):
            off = min(off + vis - 1, max(0, len(L) - vis))
        elif k in ("left", "pageup"):
            off = max(0, off - vis + 1)
        elif k in ACT:
            return bool(en)
        elif k in BACK:
            return False

class Pg:
    # acumula lineas de texto y las muestra en el visor
    def __init__(s, title=""):
        s.t = title
        s.L = []

    def p(s, t=""):
        s.L.append(t)

    def end(s, en="", sub=""):
        return view(s.t, s.L, en, sub)
