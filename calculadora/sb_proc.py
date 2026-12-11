# SKYBEAM - sb_proc
# Resultados en texto y procedimiento matematico paso a paso.
import sb_core as C
import sb_base as U
import sb_ui as I

B = C.B
S = C.S
fmt = U.fmt

def ensure():
    if not S.get("ok"):
        C.solve()
    if not S.get("ok"):
        I.msg("NO SE PUEDE RESOLVER", S.get("err", []), I.ER)
        return False
    return True

def loc(c, j):
    # posicion con +/- solo si hay discontinuidad en ese punto
    x = c[0]
    s = U.fmt(U.us(x, "L"))
    if c[2] != 0:
        d = abs(C.vat(x, 1, j) - C.vat(x, -1, j))
        sc = max(abs(S["Vmax"][1]), abs(S["Vmin"][1]), 1e-30) if j < 0 else \
            max(abs(S["Mmax"][1]), abs(S["Mmin"][1]), 1e-30)
        if d > 1e-9 * sc and 0 < x < B["L"]:
            s += "+" if c[2] > 0 else "-"
    return s

def pstr(g):
    # polinomio en x (coef. ya en unidades de usuario)
    mx = 0.0
    for c in g:
        mx = max(mx, abs(c))
    out = ""
    for i in range(len(g)):
        c = g[i]
        if abs(c) <= 1e-10 * mx or abs(c) < 1e-12:
            continue
        a = fmt(abs(c))
        t = ""
        if i == 0 or a != "1":
            t = a
        if i == 1:
            t += "x"
        elif i > 1:
            t += "x^" + str(i)
        if out == "":
            out = ("-" if c < 0 else "") + t
        else:
            out += (" - " if c < 0 else " + ") + t
    return out if out else "0"

def ugl(p, xa, fv, fl):
    g = C.glob(p, xa)
    return [g[i] * fl ** i / fv for i in range(len(g))]

def zlist(P, zs, nm):
    if not zs:
        P.p(" " + nm + "=0: ninguno")
    for z in zs:
        if z[2] == 1:
            P.p(" " + nm + "=0 en tramo " + fmt(U.us(z[0], "L")) + " a " + fmt(U.us(z[1], "L")))
        elif z[2] == 2:
            P.p(" " + nm + " cambia signo (salto) x=" + fmt(U.us(z[0], "L")))
        else:
            P.p(" " + nm + "=0 en x=" + fmt(U.us(z[0], "L")) + " " + U.un("L"))

# ================= RESULTADOS =================
def reactions():
    if not ensure():
        return
    P = I.Pg("REACCIONES")
    P.p("Estructura " + S["cls"])
    for w in S["warn"]:
        P.p("! " + w)
    for r in S["R"]:
        P.p(r[0] + " (" + C.TN[r[1]] + ") x=" + U.fu(r[2], "L"))
        if r[1] != "R":
            P.p("  " + r[0] + "x = 0 " + U.un("F"))
        P.p("  " + r[0] + "y = " + U.fu(r[4], "F") + (" (arriba)" if r[4] >= 0 else " (abajo)"))
        if r[1] == "F":
            P.p("  M" + r[0] + " = " + U.fu(r[5], "M") + (" (antihor.)" if r[5] >= 0 else " (horario)"))
    P.p("Comprobacion equilibrio:")
    P.p(" SFy = " + U.fu(S["chk"][0], "F"))
    P.p(" SM  = " + U.fu(S["chk"][1], "M"))
    P.end()

def table(P, j, cat, nm):
    P.p("Valores en puntos clave:")
    bp = S["bp"]
    for i in range(len(bp)):
        x = bp[i]
        s = " x=" + fmt(U.us(x, "L")) + ": "
        a = U.us(C.vat(x, -1, j), cat) if i > 0 else None
        b = U.us(C.vat(x, 1, j), cat) if i < len(bp) - 1 else None
        if a is None:
            s += nm + "=" + fmt(b)
        elif b is None or abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1e-30):
            s += nm + "=" + fmt(a)
        else:
            s += fmt(a) + " | " + fmt(b)
        P.p(s)

def shear():
    if not ensure():
        return
    P = I.Pg("CORTANTE V [" + U.un("F") + "]")
    a = S["Vmax"]
    b = S["Vmin"]
    P.p("Vmax = " + U.fu(a[1], "F") + " x=" + loc(a, -1))
    P.p("Vmin = " + U.fu(b[1], "F") + " x=" + loc(b, -1))
    zlist(P, S["V0"], "V")
    table(P, -1, "F", "V")
    P.p("(a | b = izquierda | derecha)")
    return P.end("diagrama")

def moment():
    if not ensure():
        return
    P = I.Pg("MOMENTO M [" + U.un("M") + "]")
    a = S["Mmax"]
    b = S["Mmin"]
    P.p("Mmax = " + U.fu(a[1], "M") + " x=" + loc(a, 0))
    P.p("Mmin = " + U.fu(b[1], "M") + " x=" + loc(b, 0))
    for c in S["crit"]:
        P.p(" V=0 en x=" + fmt(U.us(c[0], "L")) + " -> M=" + fmt(U.us(c[1], "M")))
    zlist(P, S["M0"], "M")
    P.p("Momentos en apoyos:")
    for r in S["R"]:
        x = r[2]
        ml = C.vat(x, -1, 0)
        mr = C.vat(x, 1, 0)
        if x <= 0:
            v = fmt(U.us(mr, "M"))
        elif x >= B["L"]:
            v = fmt(U.us(ml, "M"))
        elif abs(ml - mr) < 1e-9 * max(abs(ml), 1):
            v = fmt(U.us(ml, "M"))
        else:
            v = fmt(U.us(ml, "M")) + " | " + fmt(U.us(mr, "M"))
        P.p(" M(" + r[0] + ") = " + v)
    table(P, 0, "M", "M")
    P.p("(a | b = izquierda | derecha)")
    return P.end("diagrama")

def deflection():
    if not ensure():
        return
    if not S["defl"]:
        I.msg("DEFLEXION", ["Defina E e I en 'Material'", "para calcular la deflexion."])
        return False
    P = I.Pg("DEFLEXION")
    P.p("Teoria de Euler-Bernoulli")
    F, Lu, MU, WU, ff, fl = U.coh()
    P.p("EI = " + fmt(S["EI"] / (ff * fl * fl)) + " " + F + "*" + Lu + "2")
    a = S["yabs"]
    P.p("|y|max = " + U.fu(a[1], "D") + " x=" + U.fu(a[0], "L"))
    if S["ymin"][1] < -1e-15:
        P.p(" y min (abajo) = " + U.fu(S["ymin"][1], "D") + " x=" + fmt(U.us(S["ymin"][0], "L")))
    if S["ymax"][1] > 1e-15:
        P.p(" y max (arriba) = " + U.fu(S["ymax"][1], "D") + " x=" + fmt(U.us(S["ymax"][0], "L")))
    t = S["tabs"]
    P.p("|th|max = " + fmt(t[1]) + " rad x=" + fmt(U.us(t[0], "L")))
    P.p("Pendiente y deflexion:")
    for x in S["bp"]:
        P.p(" x=" + fmt(U.us(x, "L")) + " th=" + fmt(C.vat(x, 1, 1) / S["EI"]) + " y=" + fmt(U.us(C.vat(x, 1, 2) / S["EI"], "D")))
    Mabs = max(abs(S["Mmax"][1]), abs(S["Mmin"][1]))
    Vabs = max(abs(S["Vmax"][1]), abs(S["Vmin"][1]))
    if B["c"] > 0:
        P.p("Esfuerzo flexion max:")
        P.p(" s = Mmax*c/I = " + U.fu(Mabs * B["c"] / B["I"], "S"))
    if B["A"] > 0:
        P.p("Cortante medio: t = V/A")
        P.p(" = " + U.fu(Vabs / B["A"], "S"))
    return P.end("elastica")

# ================= PROCEDIMIENTO =================
def proc():
    if not ensure():
        return
    P = I.Pg("PROCEDIMIENTO")
    F, Lu, MU, WU, ff, fl = U.coh()
    mu = ff * fl
    wf = ff / fl
    L = B["L"]

    def X(v):
        return fmt(v / fl)

    def Fv(v):
        return fmt(v / ff)

    def Mv(v):
        return fmt(v / mu)

    def Wv(v):
        return fmt(v / wf)
    P.p("Unidades: " + F + ", " + Lu + ", " + MU)
    P.p("Signos: F + arriba; M aplicado")
    P.p("+ antihorario; M interno +")
    P.p("cuando comprime fibra sup.")
    # 1
    P.p("")
    P.p("1) DIAGRAMA DE CUERPO LIBRE")
    P.p(" Viga L = " + X(L) + " " + Lu)
    for r in S["R"]:
        P.p(" " + r[0] + ": " + C.TN[r[1]] + " x=" + X(r[2]))
    i = 1
    for x, v in B["pl"]:
        P.p(" P" + str(i) + "=" + Fv(abs(v)) + F + (" abajo" if v < 0 else " arriba") + " x=" + X(x))
        i += 1
    i = 1
    for x, v in B["ml"]:
        P.p(" C" + str(i) + "=" + Mv(abs(v)) + MU + (" antihor." if v > 0 else " horario") + " x=" + X(x))
        i += 1
    i = 1
    for d in B["dl"]:
        P.p(" w" + str(i) + ": " + C.dtype(d) + (" abajo" if d[2] + d[3] < 0 else " arriba"))
        P.p("   " + Wv(abs(d[2])) + " a " + Wv(abs(d[3])) + " " + WU + ", x=" + X(d[0]) + " a " + X(d[1]))
        i += 1
    P.p(" (grafico DCL: boton Graficos)")
    # 2
    P.p("")
    P.p("2) INCOGNITAS")
    nm = []
    for r in S["R"]:
        if r[1] == "P":
            nm += [r[0] + "x", r[0] + "y"]
        elif r[1] == "R":
            nm += [r[0] + "y"]
        else:
            nm += [r[0] + "x", r[0] + "y", "M" + r[0]]
    P.p(" " + ", ".join(nm))
    P.p(" n=" + str(len(nm)) + " incognitas, 3 ecuaciones")
    P.p(" Grado indeterminacion = " + str(S["gi"]))
    P.p(" Vertical: " + str(S["nv"]) + " incog., 2 ec. -> " + S["cls"])
    for w in S["warn"]:
        P.p(" ! " + w)
    # 3
    P.p("")
    P.p("3) CARGAS DISTRIB. -> EQUIV.")
    items = []
    i = 1
    for x, v in B["pl"]:
        items.append(("P" + str(i), v, x))
        i += 1
    if not B["dl"]:
        P.p(" No hay cargas distribuidas")
    i = 1
    for d in B["dl"]:
        Fe, xb = C.dres(d)
        a = d[1] - d[0]
        t = C.dtype(d)
        w1 = Wv(abs(d[2]))
        w2 = Wv(abs(d[3]))
        P.p(" w" + str(i) + " (" + t + "), a=" + X(a))
        if t == "Uniforme":
            P.p("  F = w*a = " + w1 + "*" + X(a))
            P.p("  x = x1 + a/2")
        elif t == "Triang. creciente":
            P.p("  F = w*a/2 = " + w2 + "*" + X(a) + "/2")
            P.p("  x = x1 + 2a/3")
        elif t == "Triang. decreciente":
            P.p("  F = w*a/2 = " + w1 + "*" + X(a) + "/2")
            P.p("  x = x1 + a/3")
        else:
            P.p("  F = (w1+w2)/2*a")
            P.p("    = (" + w1 + "+" + w2 + ")/2*" + X(a))
            P.p("  x = x1+a(w1+2w2)/(3(w1+w2))")
            P.p("    = " + X(d[0]) + "+" + X(a) + "(" + w1 + "+2*" + w2 + ")/(3(" + w1 + "+" + w2 + "))")
        P.p("  F" + str(i) + " = " + Fv(abs(Fe)) + " " + F + (" abajo" if Fe < 0 else " arriba"))
        P.p("  en x = " + X(xb) + " " + Lu)
        items.append(("F" + str(i), Fe, xb))
        i += 1
    mom = []
    i = 1
    for x, v in B["ml"]:
        mom.append(("C" + str(i), v))
        i += 1
    R = S["R"]
    sF = 0.0
    for it in items:
        sF += it[1]
    # 4-6
    P.p("")
    if S["gv"] == 0:
        P.p("4) ECUACIONES DE EQUILIBRIO")
        hx = [r[0] + "x" for r in R if r[1] != "R"]
        if hx:
            P.p(" SFx=0: " + " + ".join(hx) + " = 0")
            P.p("  (sin cargas horizontales)")
        else:
            P.p(" SFx: sin restriccion horiz.")
        rv = [r[0] + "y" for r in R]
        P.p(" SFy=0: " + " + ".join(rv) + " + SUM(Fi) = 0")
        A = R[0]
        xa = A[2]
        P.p(" SM_" + A[0] + "=0 (antihorario +):")
        if len(R) == 2:
            Bn = R[1]
            P.p("  " + Bn[0] + "y*d + SUM Fi*(xi-x" + A[0] + ") + SUM Ci = 0")
        else:
            P.p("  M" + A[0] + " + SUM Fi*(xi-x" + A[0] + ") + SUM Ci = 0")
        P.p("")
        P.p("5) SUSTITUCION (" + F + ", " + Lu + ")")
        P.p(" SUM Fi = " + " + ".join(["(" + Fv(it[1]) + ")" for it in items] or ["0"]))
        P.p("        = " + Fv(sF) + " " + F)
        sm = 0.0
        P.p(" Momentos respecto a " + A[0] + ":")
        for it in items:
            m = it[1] * (it[2] - xa)
            sm += m
            P.p("  " + it[0] + ": (" + Fv(it[1]) + ")(" + X(it[2] - xa) + ") = " + Mv(m))
        for c in mom:
            sm += c[1]
            P.p("  " + c[0] + ": " + Mv(c[1]))
        P.p("  SUM = " + Mv(sm) + " " + MU)
        P.p("")
        P.p("6) REACCIONES")
        if len(R) == 2:
            Bn = R[1]
            d = Bn[2] - xa
            P.p(" " + Bn[0] + "y*(" + X(d) + ") + (" + Mv(sm) + ") = 0")
            P.p(" " + Bn[0] + "y = " + Fv(Bn[4]) + " " + F)
            P.p(" " + A[0] + "y = -(" + Fv(Bn[4]) + ") - (" + Fv(sF) + ")")
            P.p("    = " + Fv(A[4]) + " " + F)
        else:
            P.p(" " + A[0] + "y = -SUM Fi = " + Fv(A[4]) + " " + F)
            P.p(" M" + A[0] + " = -SUM = " + Mv(A[5]) + " " + MU)
        for r in R:
            if r[1] != "R":
                P.p(" " + r[0] + "x = 0")
    else:
        P.p("4) HIPERESTATICA: COMPATIBILIDAD")
        P.p(" Equilibrio no basta (" + str(S["gv"]) + " redund.)")
        P.p(" Doble integracion (Macaulay):")
        P.p(" EI y'' = M(x)")
        P.p(" EI y'  = int M dx + C1")
        P.p(" EI y   = int int M + C1 x + C2")
        P.p(" M(x) incluye reacciones incog.")
        P.p(" <x-a>^n = (x-a)^n si x>a, 0 si no")
        P.p(" Condiciones:")
        P.p("  SFy=0 y SM=0 (equilibrio)")
        for r in R:
            P.p("  y(" + r[0] + ")=0" + ("  y'(" + r[0] + ")=0" if r[1] == "F" else ""))
        P.p("")
        P.p("5) SISTEMA (" + F + ", " + Lu + ", EI=1)")
        A, b, uk, tag = C.system(fl, ff)
        un = []
        for u in uk:
            un.append((R[u[1]][0] + "y") if u[0] == "R" else ("M" + R[u[1]][0]))
        un += ["C1", "C2"]
        for i in range(len(b)):
            s = ""
            for j in range(len(un)):
                c = A[i][j]
                if abs(c) > 1e-12:
                    s += (" + " if c > 0 and s else (" - " if c < 0 else "")) + fmt(abs(c)) + un[j]
            P.p(" " + tag[i] + ": " + s + " = " + fmt(b[i]))
        P.p("")
        P.p("6) SOLUCION (Gauss)")
        for r in R:
            P.p(" " + r[0] + "y = " + Fv(r[4]) + " " + F)
            if r[1] == "F":
                P.p(" M" + r[0] + " = " + Mv(r[5]) + " " + MU)
            if r[1] != "R":
                P.p(" " + r[0] + "x = 0")
    P.p(" Comprobacion: SFy=" + Fv(S["chk"][0]) + ", SM=" + Mv(S["chk"][1]))
    # 7-8
    for k in (0, 1):
        P.p("")
        if k == 0:
            P.p("7) CORTANTE POR TRAMOS [" + F + "]")
            P.p(" V(x) = SUM fuerzas a la izq.")
            P.p(" dV/dx = w(x)")
        else:
            P.p("8) MOMENTO POR TRAMOS [" + MU + "]")
            P.p(" M(x) = M(a) + int_a^x V dx")
            P.p(" dM/dx = V(x)")
        fv = ff if k == 0 else mu
        nmv = "V" if k == 0 else "M"
        i = 1
        for s in S["seg"]:
            p = s[2 + k]
            h = s[1] - s[0]
            P.p(" T" + str(i) + ": " + X(s[0]) + " <= x <= " + X(s[1]) + " " + Lu)
            P.p("  " + nmv + "(x) = " + pstr(ugl(p, s[0], fv, fl)))
            P.p("  " + nmv + "(" + X(s[0]) + "+)=" + fmt(C.pev(p, 0) / fv) + "  " + nmv + "(" + X(s[1]) + "-)=" + fmt(C.pev(p, h) / fv))
            i += 1
    # 9
    P.p("")
    P.p("9) MAXIMOS Y MINIMOS")
    a = S["Vmax"]
    b = S["Vmin"]
    P.p(" Vmax = " + Fv(a[1]) + " " + F + " x=" + loc(a, -1))
    P.p(" Vmin = " + Fv(b[1]) + " " + F + " x=" + loc(b, -1))
    P.p(" dM/dx = V = 0 (extremos de M):")
    if not S["crit"]:
        P.p("  V no se anula dentro de tramos")
    i = 1
    for s in S["seg"]:
        for t in C.proots(s[2], 0.0, s[1] - s[0]):
            if 0 < t < s[1] - s[0]:
                P.p("  T" + str(i) + ": V(x)=0 -> x=" + X(s[0] + t))
                P.p("   M = " + Mv(C.pev(s[3], t)) + " " + MU)
        i += 1
    for z in S["V0"]:
        if z[2] == 2:
            P.p("  V cambia signo en x=" + X(z[0]) + " (salto)")
    P.p(" Comparando con extremos de tramo:")
    a = S["Mmax"]
    b = S["Mmin"]
    P.p(" Mmax = " + Mv(a[1]) + " " + MU + " x=" + loc(a, 0))
    P.p(" Mmin = " + Mv(b[1]) + " " + MU + " x=" + loc(b, 0))
    zlist(P, S["M0"], " M")
    # 10
    P.p("")
    P.p("10) RESULTADOS FINALES")
    for r in R:
        s = " " + r[0] + "y=" + U.fu(r[4], "F")
        if r[1] == "F":
            s += " M" + r[0] + "=" + U.fu(r[5], "M")
        P.p(s)
    P.p(" Vmax=" + U.fu(S["Vmax"][1], "F") + " Vmin=" + U.fu(S["Vmin"][1], "F"))
    P.p(" Mmax=" + U.fu(S["Mmax"][1], "M") + " x=" + loc(S["Mmax"], 0))
    P.p(" Mmin=" + U.fu(S["Mmin"][1], "M") + " x=" + loc(S["Mmin"], 0))
    # 11
    P.p("")
    P.p("11) DEFLEXION (Euler-Bernoulli)")
    if not S["defl"]:
        P.p(" Defina E e I (boton Material)")
    else:
        ei = ff * fl * fl
        P.p(" EI = " + fmt(S["EI"] / ei) + " " + F + "*" + Lu + "2")
        P.p(" Cond.: y=0 en apoyos;")
        P.p(" y'=0 en empotramientos")
        P.p(" C1 = " + fmt(S["C1"] / ei) + " " + F + "*" + Lu + "2")
        P.p(" C2 = " + fmt(S["C2"] / (ei * fl)) + " " + F + "*" + Lu + "3")
        i = 1
        for s in S["seg"]:
            P.p(" T" + str(i) + ": " + X(s[0]) + " <= x <= " + X(s[1]))
            P.p("  EIy'=" + pstr(ugl(s[4], s[0], ei, fl)))
            P.p("  EIy =" + pstr(ugl(s[5], s[0], ei * fl, fl)))
            i += 1
        a = S["yabs"]
        P.p(" |y|max = " + U.fu(a[1], "D") + " x=" + X(a[0]) + " " + Lu)
        P.p(" (y'=0 en ese punto o extremo)")
    P.end()
