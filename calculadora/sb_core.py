# SKYBEAM - sb_core
# Modelo de la viga y motor matematico (todo en SI: m, N, N*m, Pa).
# Metodo: funciones de singularidad (Macaulay) + equilibrio +
# compatibilidad (doble integracion de Euler-Bernoulli, EI constante).
# Convenciones:
#  x de izquierda a derecha; fuerzas y cargas: + hacia arriba.
#  Momentos aplicados y reacciones de momento: + antihorario.
#  V(x): suma de fuerzas a la izquierda del corte (+ arriba).
#  M(x): + flexion positiva (comprime la fibra superior).
import math

B = {"L": 0.0, "sup": [], "pl": [], "ml": [], "dl": [],
     "E": 0.0, "I": 0.0, "c": 0.0, "A": 0.0}
S = {"ok": False}
TN = {"P": "Articulado", "R": "Rodillo", "F": "Empotram."}
NM = "ABCDEFGHJK"
BIN = [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1],
       [1, 5, 10, 10, 5, 1], [1, 6, 15, 20, 15, 6, 1]]

def reset():
    B["L"] = 0.0
    B["sup"] = []
    B["pl"] = []
    B["ml"] = []
    B["dl"] = []
    B["E"] = 0.0
    B["I"] = 0.0
    B["c"] = 0.0
    B["A"] = 0.0
    inval()

def inval():
    S.clear()
    S["ok"] = False

def eps():
    return 1e-9 * max(B["L"], 1e-6)

def sups():
    return sorted(B["sup"], key=lambda s: s[1])

def dres(d):
    # resultante de carga distribuida lineal: (F, xbarra)
    x1, x2, w1, w2 = d
    a = x2 - x1
    F = 0.5 * (w1 + w2) * a
    if abs(w1 + w2) < 1e-300:
        return 0.0, 0.5 * (x1 + x2)
    return F, x1 + a * (w1 + 2.0 * w2) / (3.0 * (w1 + w2))

def dtype(d):
    w1, w2 = d[2], d[3]
    if abs(w1 - w2) <= 1e-12 * max(abs(w1), abs(w2)):
        return "Uniforme"
    if w1 == 0:
        return "Triang. creciente"
    if w2 == 0:
        return "Triang. decreciente"
    return "Trapezoidal"

# ---------- Funciones de singularidad ----------
# termino (c, a, n): c*<x-a>^n contribuye al momento M(x)
def lterms(fl=1.0, ff=1.0):
    T = []
    for x, P in B["pl"]:
        T.append((P / ff, x / fl, 1))
    for x, C in B["ml"]:
        T.append((-C / (ff * fl), x / fl, 0))
    for d in B["dl"]:
        x1 = d[0] / fl
        x2 = d[1] / fl
        w1 = d[2] * fl / ff
        w2 = d[3] * fl / ff
        k = (w2 - w1) / (x2 - x1)
        T.append((w1 / 2.0, x1, 2))
        T.append((k / 6.0, x1, 3))
        T.append((-w2 / 2.0, x2, 2))
        T.append((-k / 6.0, x2, 3))
    return T

def kf(c, n, j):
    # coeficiente tras derivar (j=-1) o integrar (j=1,2)
    if j == -1:
        return c * n
    if j == 1:
        return c / (n + 1.0)
    if j == 2:
        return c / ((n + 1.0) * (n + 2.0))
    return c

def tv(c, a, n, x, sd, j, e):
    # valor del termino en x; sd=+1 limite derecho, -1 izquierdo
    d = x - a
    if d < -e or (d <= e and sd < 0):
        return 0.0
    m = n + j
    if m < 0:
        return 0.0
    k = kf(c, n, j)
    if m == 0:
        return k
    if d <= e:
        return 0.0
    return k * d ** m

def ev(T, x, sd, j, e):
    s = 0.0
    for t in T:
        s += tv(t[0], t[1], t[2], x, sd, j, e)
    return s

def unk(sp):
    # incognitas verticales: ('R',i,x) fuerza; ('M',i,x) momento
    u = []
    for i in range(len(sp)):
        u.append(("R", i, sp[i][1]))
    for i in range(len(sp)):
        if sp[i][0] == "F":
            u.append(("M", i, sp[i][1]))
    return u

def uterm(u, fl):
    if u[0] == "R":
        return (1.0, u[2] / fl, 1)
    return (-1.0, u[2] / fl, 0)

def system(fl=1.0, ff=1.0):
    # Sistema lineal: [V(L+)=0, M(L+)=0, y(apoyos)=0, y'(empotr.)=0]
    # Incognitas: reacciones verticales, momentos, C1, C2 (EI=1)
    L = B["L"] / fl
    e = 1e-9 * max(L, 1e-9)
    sp = sups()
    T = lterms(fl, ff)
    uk = unk(sp)
    n = len(uk) + 2
    A = []
    b = []
    tag = []
    for j in (-1, 0):
        r = [ev([uterm(u, fl)], L, 1, j, e) for u in uk] + [0.0, 0.0]
        A.append(r)
        b.append(-ev(T, L, 1, j, e))
        tag.append("SFy" if j < 0 else "SM")
    for i in range(len(sp)):
        x = sp[i][1] / fl
        r = [ev([uterm(u, fl)], x, 1, 2, e) for u in uk] + [x, 1.0]
        A.append(r)
        b.append(-ev(T, x, 1, 2, e))
        tag.append("y" + NM[i])
    for i in range(len(sp)):
        if sp[i][0] == "F":
            x = sp[i][1] / fl
            r = [ev([uterm(u, fl)], x, 1, 1, e) for u in uk] + [1.0, 0.0]
            A.append(r)
            b.append(-ev(T, x, 1, 1, e))
            tag.append("th" + NM[i])
    return A, b, uk, tag

def gauss(A, b):
    # Eliminacion gaussiana con pivoteo parcial y equilibrado
    n = len(b)
    if n == 0 or len(A) != n:
        return None
    M = [list(A[i]) + [b[i]] for i in range(n)]
    cs = []
    for j in range(n):
        m = max([abs(M[i][j]) for i in range(n)])
        if m == 0:
            return None
        cs.append(m)
        for i in range(n):
            M[i][j] /= m
    for i in range(n):
        m = max([abs(v) for v in M[i][:n]])
        if m == 0:
            return None
        for j in range(n + 1):
            M[i][j] /= m
    for c in range(n):
        p = c
        for r in range(c + 1, n):
            if abs(M[r][c]) > abs(M[p][c]):
                p = r
        if abs(M[p][c]) < 1e-9:
            return None
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            q = M[r][c] / M[c][c]
            if q != 0:
                for k in range(c, n + 1):
                    M[r][k] -= q * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = M[i][n]
        for k in range(i + 1, n):
            s -= M[i][k] * x[k]
        x[i] = s / M[i][i]
    return [x[i] / cs[i] for i in range(n)]

# ---------- Polinomios ----------
def pev(p, t):
    s = 0.0
    for i in range(len(p) - 1, -1, -1):
        s = s * t + p[i]
    return s

def pder(p):
    return [p[i] * i for i in range(1, len(p))] or [0.0]

def pdeg(p, h):
    n = len(p) - 1
    mx = 0.0
    for i in range(len(p)):
        mx = max(mx, abs(p[i]) * h ** i)
    while n > 0 and abs(p[n]) * h ** n <= 1e-12 * mx:
        n -= 1
    return n

def pzero(p, h, tol):
    for i in range(len(p)):
        if abs(p[i]) * h ** i > tol:
            return False
    return True

def bis(p, a, b, fa):
    for _ in range(64):
        m = 0.5 * (a + b)
        fm = pev(p, m)
        if fm == 0:
            return m
        if (fm < 0) == (fa < 0):
            a = m
            fa = fm
        else:
            b = m
    return 0.5 * (a + b)

def proots(p, a, b):
    # raices reales de p en [a,b] (exactas para grado<=2,
    # biseccion entre puntos criticos para grado mayor)
    h = max(b - a, 1e-30)
    n = pdeg(p, h)
    if n <= 0:
        return []
    tx = 1e-10 * h
    out = []
    if n == 1:
        out = [-p[0] / p[1]]
    elif n == 2:
        A = p[2]
        Bq = p[1]
        Cq = p[0]
        D = Bq * Bq - 4 * A * Cq
        if D < 0:
            if D > -1e-12 * Bq * Bq:
                D = 0.0
            else:
                return []
        sq = math.sqrt(D)
        q = -0.5 * (Bq + (sq if Bq >= 0 else -sq))
        if q != 0:
            out = [q / A, Cq / q]
        else:
            out = [0.0]
    else:
        cr = [c for c in proots(pder(p[:n + 1]), a, b) if a < c < b]
        pts = [a] + cr + [b]
        fv = [pev(p, t) for t in pts]
        tol = 1e-10 * max([abs(v) for v in fv] + [1e-300])
        for i in range(len(pts) - 1):
            if abs(fv[i]) <= tol:
                out.append(pts[i])
            elif fv[i] * fv[i + 1] < 0 and abs(fv[i + 1]) > tol:
                out.append(bis(p, pts[i], pts[i + 1], fv[i]))
        if abs(fv[-1]) <= tol:
            out.append(b)
    r = []
    for x in sorted(out):
        if a - tx <= x <= b + tx:
            x = min(max(x, a), b)
            if not r or abs(x - r[-1]) > tx:
                r.append(x)
    return r

def lpoly(T, xa, j, e):
    # polinomio local en t = x - xa valido en el tramo que inicia en xa
    p = [0.0] * 6
    for c, a, n in T:
        if a <= xa + e:
            m = n + j
            if m < 0:
                continue
            k = kf(c, n, j)
            d0 = xa - a
            if d0 < 0:
                d0 = 0.0
            for i in range(m + 1):
                p[i] += k * BIN[m][i] * d0 ** (m - i)
    return p

def glob(p, xa):
    # local (t=x-xa) -> global en x
    g = [0.0] * len(p)
    for k in range(len(p)):
        if p[k] == 0:
            continue
        for i in range(k + 1):
            g[i] += p[k] * BIN[k][i] * (-xa) ** (k - i)
    return g

# ---------- Validacion ----------
def errors():
    er = []
    L = B["L"]
    if L <= 0:
        er.append("Defina la longitud (menu 1)")
        return er
    if not B["sup"]:
        er.append("No hay apoyos (menu 2)")
    for s in B["sup"]:
        if s[1] < -eps() or s[1] > L + eps():
            er.append("Apoyo fuera de la viga")
    for x, P in B["pl"]:
        if x < 0 or x > L + eps():
            er.append("Carga fuera de la viga")
    for x, C in B["ml"]:
        if x < 0 or x > L + eps():
            er.append("Momento fuera de la viga")
    for d in B["dl"]:
        if d[0] < 0 or d[1] > L + eps() or d[1] <= d[0]:
            er.append("Carga distrib. invalida")
    return er

# ---------- Resolucion ----------
def solve():
    inval()
    er = errors()
    S["err"] = er
    if er:
        return False
    L = B["L"]
    e = eps()
    sp = sups()
    S["sp"] = sp
    nh = 0
    for s in sp:
        if s[0] != "R":
            nh += 1
    uk = unk(sp)
    nv = len(uk)
    S["nv"] = nv
    S["nh"] = nh
    S["gi"] = nv + nh - 3
    S["gv"] = nv - 2
    w = []
    if nh == 0:
        w.append("Sin restriccion horizontal: valido solo con cargas verticales")
    if nh > 1:
        w.append("Rx indeterminadas axialmente: Rx=0 (sin cargas horizontales)")
    A, b, uk, tag = system()
    x = gauss(A, b)
    if x is None or nv < 2:
        S["cls"] = "INESTABLE"
        S["err"] = ["Estructura inestable (mecanismo)", "Agregue o cambie apoyos"]
        return False
    if S["gv"] == 0:
        S["cls"] = "ISOSTATICA"
    else:
        S["cls"] = "HIPERESTATICA g=" + str(S["gv"])
        w.append("Resuelta por compatibilidad (EI constante)")
    S["warn"] = w
    T = lterms()
    fs = 0.0
    for t in T:
        fs += abs(t[0]) * max(L, 1.0) ** t[2]
    fs = max(fs, 1e-30)
    for i in range(nv):
        if abs(x[i]) * max(L, 1.0) < 1e-11 * fs:
            x[i] = 0.0
    R = []
    for i in range(len(sp)):
        R.append([NM[i], sp[i][0], sp[i][1], 0.0, 0.0, 0.0])
    for i in range(nv):
        u = uk[i]
        if u[0] == "R":
            R[u[1]][4] = x[i]
        else:
            R[u[1]][5] = x[i]
    S["R"] = R
    S["C1"] = x[nv]
    S["C2"] = x[nv + 1]
    S["A"] = A
    S["b"] = b
    S["x"] = x
    S["uk"] = uk
    S["tag"] = tag
    FT = list(T)
    for i in range(nv):
        t = uterm(uk[i], 1.0)
        FT.append((x[i] * t[0], t[1], t[2]))
    S["T"] = FT
    # puntos de quiebre y tramos
    pts = [0.0, L]
    for t in FT:
        if -e <= t[1] <= L + e:
            pts.append(min(max(t[1], 0.0), L))
    pts.sort()
    bp = []
    for p in pts:
        if not bp or p - bp[-1] > e:
            bp.append(p)
    if L - bp[-1] > e:
        bp.append(L)
    bp[-1] = L
    S["bp"] = bp
    seg = []
    for i in range(len(bp) - 1):
        xa = bp[i]
        xb = bp[i + 1]
        pv = lpoly(FT, xa, -1, e)
        pm = lpoly(FT, xa, 0, e)
        pt = lpoly(FT, xa, 1, e)
        py = lpoly(FT, xa, 2, e)
        pt[0] += S["C1"]
        py[0] += S["C1"] * xa + S["C2"]
        py[1] += S["C1"]
        seg.append([xa, xb, pv, pm, pt, py])
    S["seg"] = seg
    S["chk"] = (ev(FT, L, 1, -1, e), ev(FT, L, 1, 0, e))
    S["ok"] = True
    extremes()
    return True

def vat(x, sd, j):
    # valor en x (sd=+1 derecha, -1 izquierda); j=-1 V, 0 M, 1 EI*th, 2 EI*y
    for s in S["seg"]:
        if (sd > 0 and s[0] - 1e-12 <= x < s[1]) or (sd <= 0 and s[0] < x <= s[1] + 1e-12):
            return pev(s[3 + j], x - s[0])
    s = S["seg"][0] if x <= S["seg"][0][0] else S["seg"][-1]
    return pev(s[3 + j], min(max(x - s[0], 0.0), s[1] - s[0]))

def _ext(k, rk):
    # candidatos: extremos de tramo y raices de la derivada
    c = []
    for s in S["seg"]:
        h = s[1] - s[0]
        p = s[3 + k]
        c.append((s[0], pev(p, 0.0), 1))
        c.append((s[1], pev(p, h), -1))
        if rk is not None:
            q = pder(p) if rk == -2 else s[3 + rk]
            for t in proots(q, 0.0, h):
                if 0 < t < h:
                    c.append((s[0] + t, pev(p, t), 0))
    return c

def _zeros(k):
    # posiciones donde la funcion vale 0 (y cambios de signo en saltos)
    sc = 0.0
    for s in S["seg"]:
        h = s[1] - s[0]
        for t in (0.0, h):
            sc = max(sc, abs(pev(s[3 + k], t)))
    tol = 1e-9 * sc + 1e-12
    out = []
    prev = None
    for s in S["seg"]:
        h = s[1] - s[0]
        p = s[3 + k]
        if prev is not None and prev * pev(p, 0.0) < 0 and abs(prev) > tol and abs(pev(p, 0.0)) > tol:
            out.append((s[0], s[0], 2))
        zero = True
        for i in range(5):
            if abs(pev(p, h * i / 4.0)) > tol:
                zero = False
        if zero:
            out.append((s[0], s[1], 1))
        else:
            for t in proots(p, 0.0, h):
                out.append((s[0] + t, s[0] + t, 0))
        prev = pev(p, h)
    r = []
    for z in out:
        dup = False
        for q in r:
            if abs(q[0] - z[0]) < 1e-9 * B["L"] and abs(q[1] - z[1]) < 1e-9 * B["L"]:
                dup = True
            elif q[2] == 1 and q[0] - 1e-9 <= z[0] <= q[1] + 1e-9:
                dup = True
        if not dup:
            r.append(z)
    return r

def extremes():
    cv = _ext(-1, -2)
    cm = _ext(0, -1)
    S["Vmax"] = max(cv, key=lambda c: c[1])
    S["Vmin"] = min(cv, key=lambda c: c[1])
    S["Mmax"] = max(cm, key=lambda c: c[1])
    S["Mmin"] = min(cm, key=lambda c: c[1])
    S["V0"] = _zeros(-1)
    S["M0"] = _zeros(0)
    crit = []
    for s in S["seg"]:
        for t in proots(s[2], 0.0, s[1] - s[0]):
            if 0 < t < s[1] - s[0]:
                crit.append((s[0] + t, pev(s[3], t)))
    S["crit"] = crit
    EI = B["E"] * B["I"]
    S["EI"] = EI
    S["defl"] = EI > 0
    if EI > 0:
        cy = [(c[0], c[1] / EI, c[2]) for c in _ext(2, 1)]
        ct = [(c[0], c[1] / EI, c[2]) for c in _ext(1, 0)]
        S["ymax"] = max(cy, key=lambda c: c[1])
        S["ymin"] = min(cy, key=lambda c: c[1])
        S["yabs"] = max(cy, key=lambda c: abs(c[1]))
        S["tabs"] = max(ct, key=lambda c: abs(c[1]))

def info():
    # tramos y voladizos: lista (tipo, x1, x2)
    L = B["L"]
    sp = sups()
    out = []
    if not sp:
        return out
    e = eps()
    if sp[0][1] > e:
        out.append(("Voladizo izq", 0.0, sp[0][1]))
    for i in range(len(sp) - 1):
        out.append(("Tramo " + NM[i] + "-" + NM[i + 1], sp[i][1], sp[i + 1][1]))
    if sp[-1][1] < L - e:
        out.append(("Voladizo der", sp[-1][1], L))
    return out
