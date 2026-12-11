# Validacion matematica de SKYBEAM contra soluciones analiticas.
# Ejecutar en PC:  python pruebas/test_motor.py
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "sim"))
sys.path.insert(0, os.path.join(HERE, "..", "calculadora"))
import sb_core as C
import sb_base as U

E = 200e9
I = 1e-4
EI = E * I
FAIL = []
NCHK = [0]

def ok(name, got, exp, rel=1e-6):
    NCHK[0] += 1
    tol = rel * max(1.0, abs(exp))
    if abs(got - exp) > tol:
        FAIL.append("%s: got %.9g exp %.9g" % (name, got, exp))
        print("  FALLA", name, got, exp)

def build(L, sup, pl=(), ml=(), dl=()):
    C.reset()
    C.B["L"] = L
    C.B["sup"] = [list(s) for s in sup]
    C.B["pl"] = [list(p) for p in pl]
    C.B["ml"] = [list(m) for m in ml]
    C.B["dl"] = [list(d) for d in dl]
    C.B["E"] = E
    C.B["I"] = I
    assert C.solve(), C.S.get("err")
    return C.S

def R(name):
    for r in C.S["R"]:
        if r[0] == name:
            return r
    raise KeyError(name)

def common(tag):
    S = C.S
    L = C.B["L"]
    # equilibrio global
    ok(tag + " SFy", S["chk"][0], 0.0)
    ok(tag + " SM", S["chk"][1], 0.0)
    # condiciones de frontera: y=0 en apoyos, th=0 en empotramientos
    for r in S["R"]:
        ok(tag + " y(" + r[0] + ")", C.vat(r[2], 1, 2) / EI * 1e3, 0.0)
        if r[1] == "F":
            ok(tag + " th(" + r[0] + ")", C.vat(r[2], 1, 1) / EI * 1e3, 0.0)
    # continuidad: M continuo salvo momentos aplicados; V salvo fuerzas
    jumpsV = {}
    jumpsM = {}
    for t in S["T"]:
        if t[2] == 1:
            jumpsV[round(t[1], 9)] = jumpsV.get(round(t[1], 9), 0) + t[0]
        if t[2] == 0:
            jumpsM[round(t[1], 9)] = jumpsM.get(round(t[1], 9), 0) + t[0]
    for x in S["bp"][1:-1]:
        dv = C.vat(x, 1, -1) - C.vat(x, -1, -1)
        dm = C.vat(x, 1, 0) - C.vat(x, -1, 0)
        ok(tag + " saltoV x=%g" % x, dv, jumpsV.get(round(x, 9), 0.0))
        ok(tag + " saltoM x=%g" % x, dm, jumpsM.get(round(x, 9), 0.0))
        ok(tag + " cont th x=%g" % x, C.vat(x, 1, 1) - C.vat(x, -1, 1), 0.0)
        ok(tag + " cont y x=%g" % x, C.vat(x, 1, 2) - C.vat(x, -1, 2), 0.0)
    # dM/dx = V (derivada numerica dentro de cada tramo)
    for s in S["seg"]:
        h = s[1] - s[0]
        t = 0.37 * h
        d = 1e-6 * h
        dm = (C.pev(s[3], t + d) - C.pev(s[3], t - d)) / (2 * d)
        ok(tag + " dM/dx=V", dm, C.pev(s[2], t), 1e-5)
    # V(L+) = 0 y M(L+) = 0 al incluir todas las reacciones
    if not tag.startswith("R"): print("  ok:", tag)

def brute_max(j, n=20000):
    L = C.B["L"]
    best = None
    for x in [L * i / n for i in range(n + 1)] + list(C.S["bp"]):
        for sd in (-1, 1):
            v = C.vat(x, sd, j)
            if best is None or v > best[1]:
                best = (x, v)
    return best

print("Ejercicio 1: simplemente apoyada, P centrada")
L, P = 6.0, 10e3
build(L, [("P", 0), ("R", L)], pl=[(3, -P)])
ok("E1 Ay", R("A")[4], P / 2)
ok("E1 By", R("B")[4], P / 2)
ok("E1 Mmax", C.S["Mmax"][1], P * L / 4)
ok("E1 xMmax", C.S["Mmax"][0], 3.0)
ok("E1 Vmax", C.S["Vmax"][1], P / 2)
ok("E1 Vmin", C.S["Vmin"][1], -P / 2)
ok("E1 ymin", C.S["ymin"][1], -P * L ** 3 / (48 * EI))
ok("E1 x ymin", C.S["ymin"][0], 3.0)
ok("E1 thA", C.vat(0, 1, 1) / EI, -P * L ** 2 / (16 * EI))
common("E1")

print("Ejercicio 2: simplemente apoyada, UDL total")
w = 5e3
build(L, [("P", 0), ("R", L)], dl=[(0, L, -w, -w)])
ok("E2 Ay", R("A")[4], w * L / 2)
ok("E2 By", R("B")[4], w * L / 2)
ok("E2 Mmax", C.S["Mmax"][1], w * L ** 2 / 8)
ok("E2 xMmax", C.S["Mmax"][0], L / 2)
ok("E2 ymin", C.S["ymin"][1], -5 * w * L ** 4 / (384 * EI))
ok("E2 x V=0", C.S["V0"][0][0], L / 2)
common("E2")

print("Ejercicio 3: simplemente apoyada, triangular creciente")
w0 = 6e3
build(L, [("P", 0), ("R", L)], dl=[(0, L, 0, -w0)])
W = w0 * L / 2
ok("E3 Ay", R("A")[4], W / 3)
ok("E3 By", R("B")[4], 2 * W / 3)
ok("E3 Mmax", C.S["Mmax"][1], w0 * L ** 2 / (9 * math.sqrt(3)))
ok("E3 xMmax", C.S["Mmax"][0], L / math.sqrt(3))
yf = lambda x: -w0 * x * (7 * L ** 4 - 10 * L ** 2 * x ** 2 + 3 * x ** 4) / (360 * L * EI)
xm = L * math.sqrt(1 - math.sqrt(8.0 / 15))
ok("E3 x ymax", C.S["ymin"][0], xm)
ok("E3 ymax", C.S["ymin"][1], yf(xm))
ok("E3 y(2)", C.vat(2.0, 1, 2) / EI, yf(2.0))
common("E3")

print("Ejercicio 4: simplemente apoyada, trapezoidal 2->6")
build(L, [("P", 0), ("R", L)], dl=[(0, L, -2e3, -6e3)])
ok("E4 Ay", R("A")[4], 10e3)
ok("E4 By", R("B")[4], 14e3)
xr = -3 + math.sqrt(39)
ok("E4 xMmax", C.S["Mmax"][0], xr)
ok("E4 Mmax", C.S["Mmax"][1], 1e3 * (10 * xr - xr ** 2 - xr ** 3 / 9))
bm = brute_max(0)
ok("E4 Mmax (barrido)", C.S["Mmax"][1], bm[1], 1e-6)
common("E4")

print("Ejercicio 5: voladizo, P en el extremo")
L, P = 3.0, 10e3
build(L, [("F", 0)], pl=[(L, -P)])
ok("E5 Ay", R("A")[4], P)
ok("E5 MA", R("A")[5], P * L)
ok("E5 Mmin", C.S["Mmin"][1], -P * L)
ok("E5 ymin", C.S["ymin"][1], -P * L ** 3 / (3 * EI))
ok("E5 x ymin", C.S["ymin"][0], L)
ok("E5 th(L)", C.vat(L, -1, 1) / EI, -P * L ** 2 / (2 * EI))
common("E5")

print("Ejercicio 5b: voladizo empotrado a la DERECHA")
build(L, [("F", L)], pl=[(0, -P)])
ok("E5b By", R("A")[4], P)
ok("E5b MB", R("A")[5], -P * L)
ok("E5b ymin", C.S["ymin"][1], -P * L ** 3 / (3 * EI))
common("E5b")

print("Ejercicio 6: voladizo, UDL")
w = 4e3
build(L, [("F", 0)], dl=[(0, L, -w, -w)])
ok("E6 Ay", R("A")[4], w * L)
ok("E6 MA", R("A")[5], w * L ** 2 / 2)
ok("E6 Mmin", C.S["Mmin"][1], -w * L ** 2 / 2)
ok("E6 ymin", C.S["ymin"][1], -w * L ** 4 / (8 * EI))
common("E6")

print("Ejercicio 7: varias puntuales y momento")
L = 10.0
build(L, [("P", 0), ("R", L)], pl=[(2, -20e3), (6, -10e3)], ml=[(8, -15e3)])
ok("E7 Ay", R("A")[4], 18.5e3)
ok("E7 By", R("B")[4], 11.5e3)
ok("E7 M(2)", C.vat(2, 1, 0), 37e3)
ok("E7 M(6)", C.vat(6, 1, 0), 31e3)
ok("E7 M(8-)", C.vat(8, -1, 0), 8e3)
ok("E7 M(8+)", C.vat(8, 1, 0), 23e3)
ok("E7 Mmax", C.S["Mmax"][1], 37e3)
common("E7")

print("Ejercicio 8: viga con voladizo")
build(6.0, [("P", 0), ("R", 4)], pl=[(6, -10e3)])
ok("E8 Ay", R("A")[4], -5e3)
ok("E8 By", R("B")[4], 15e3)
ok("E8 Mmin", C.S["Mmin"][1], -20e3)
ok("E8 xMmin", C.S["Mmin"][0], 4.0)
common("E8")

print("Hiperestatica 1: apoyada-empotrada (propped), UDL")
L, w = 8.0, 3e3
build(L, [("F", 0), ("R", L)], dl=[(0, L, -w, -w)])
ok("H1 By", R("B")[4], 3 * w * L / 8)
ok("H1 Ay", R("A")[4], 5 * w * L / 8)
ok("H1 MA", R("A")[5], w * L ** 2 / 8)
ok("H1 Mmax", C.S["Mmax"][1], 9 * w * L ** 2 / 128)
ok("H1 ymin", C.S["ymin"][1], -w * L ** 4 / (185 * EI), 3e-3)
common("H1")

print("Hiperestatica 2: biempotrada, UDL")
build(L, [("F", 0), ("F", L)], dl=[(0, L, -w, -w)])
ok("H2 Ay", R("A")[4], w * L / 2)
ok("H2 MA", R("A")[5], w * L ** 2 / 12)
ok("H2 MB", R("B")[5], -w * L ** 2 / 12)
ok("H2 Mmax", C.S["Mmax"][1], w * L ** 2 / 24)
ok("H2 ymin", C.S["ymin"][1], -w * L ** 4 / (384 * EI))
common("H2")

print("Hiperestatica 3: continua 2 vanos iguales, UDL")
l = 5.0
build(2 * l, [("P", 0), ("R", l), ("R", 2 * l)], dl=[(0, 2 * l, -w, -w)])
ok("H3 Ay", R("A")[4], 3 * w * l / 8)
ok("H3 By", R("B")[4], 10 * w * l / 8)
ok("H3 Cy", R("C")[4], 3 * w * l / 8)
ok("H3 MB", C.vat(l, 1, 0), -w * l ** 2 / 8)
common("H3")

print("Hiperestatica 4: biempotrada, P centrada")
build(L, [("F", 0), ("F", L)], pl=[(L / 2, -P)])
ok("H4 MA", R("A")[5], P * L / 8)
ok("H4 Mmax", C.S["Mmax"][1], P * L / 8)
ok("H4 ymin", C.S["ymin"][1], -P * L ** 3 / (192 * EI))
common("H4")

print("Inestables")
for sup in ([("R", 0)], [("P", 3)], [("R", 0), ("R", 0.0)]):
    C.reset(); C.B["L"] = 6.0; C.B["sup"] = [list(s) for s in sup]
    C.B["pl"] = [[3.0, -1e3]]
    r = C.solve()
    NCHK[0] += 1
    if r or C.S.get("cls") != "INESTABLE":
        FAIL.append("inestable no detectada " + str(sup))
print("  ok: inestables")

print("Momento puro y carga hacia arriba")
build(6.0, [("P", 0), ("R", 6)], ml=[(0, 12e3)], pl=[(4, 3e3)])
ok("MP Ay+By", R("A")[4] + R("B")[4], -3e3)
common("MP")


print("Aleatorias: 300 vigas (equilibrio, frontera, extremos vs barrido)")
import random
random.seed(7)
nb = 0
for it in range(300):
    L = random.choice([3.0, 5.0, 7.5, 10.0, 12.0])
    kind = random.randint(0, 6)
    xs = lambda: round(random.uniform(0, L), 2)
    if kind == 0: sup = [("P", 0), ("R", L)]
    elif kind == 1: sup = [("P", xs()), ("R", xs())]
    elif kind == 2: sup = [("F", 0)]
    elif kind == 3: sup = [("F", L)]
    elif kind == 4: sup = [("F", 0), ("R", xs())]
    elif kind == 5: sup = [("P", 0), ("R", xs()), ("R", L)]
    else: sup = [("F", 0), ("F", L)]
    if len(set(round(s[1], 6) for s in sup)) < len(sup):
        continue
    pl = [(xs(), random.choice([-1, 1]) * random.uniform(1e3, 3e4)) for _ in range(random.randint(0, 3))]
    ml = [(xs(), random.choice([-1, 1]) * random.uniform(1e3, 3e4)) for _ in range(random.randint(0, 2))]
    dl = []
    for _ in range(random.randint(0, 3)):
        a, b = sorted([xs(), xs()])
        if b - a < 0.05: continue
        sg = random.choice([-1, 1])
        dl.append((a, b, sg * random.choice([0, random.uniform(1e3, 2e4)]), sg * random.uniform(1e3, 2e4)))
    build(L, sup, pl, ml, dl)
    nb += 1
    tag = "R%d" % it
    common(tag)
    for j, nm in ((0, "Mmax"), (-1, "Vmax")):
        bm = brute_max(j, 4000)
        ok(tag + " " + nm + ">=barrido", min(C.S[nm][1] - bm[1], 0.0), 0.0, 1e-9)
        sc = max(abs(C.S[nm][1]), abs(C.S[nm[0] + "min"][1]), 1.0)
        ok(tag + " " + nm + "~barrido", (C.S[nm][1] - bm[1]) / sc, 0.0, 1e-4)
    for z in C.S["M0"]:
        if z[2] == 0:
            ok(tag + " M(x0)=0", C.vat(z[0], 1, 0) / max(1.0, abs(C.S["Mmax"][1]), abs(C.S["Mmin"][1])), 0.0, 1e-7)
print("  vigas probadas:", nb)

print("Unidades")
U.setsys("Metric")
ok("kN->N", U.si(1, "F"), 1000)
U.U["M"] = "N-mm"
ok("N-mm", U.si(1, "M"), 1e-3)
U.setsys("Imperial")
ok("kip-ft", U.si(1, "M"), 1355.8179483314)
ok("ksi", U.si(1, "S"), 6894757.2931684, 1e-9)
ok("kip/ft", U.si(1, "W"), 14593.902937206, 1e-9)
ok("in4", U.si(1, "I"), 4.162314256e-7, 1e-9)
# viga imperial: L=20 ft, w=2 kip/ft
build(U.si(20, "L"), [("P", 0), ("R", U.si(20, "L"))], dl=[(0, U.si(20, "L"), -U.si(2, "W"), -U.si(2, "W"))])
ok("IMP R", U.us(R("A")[4], "F"), 20.0)
ok("IMP Mmax", U.us(C.S["Mmax"][1], "M"), 100.0)
try:
    U.U["L"] = "m"
    U.si(1, "L")
    FAIL.append("mezcla m en Imperial no detectada")
except ValueError:
    pass
U.setsys("Metric")

print()
print("Comprobaciones:", NCHK[0], " Fallas:", len(FAIL))
for f in FAIL:
    print(" ", f)
sys.exit(1 if FAIL else 0)
