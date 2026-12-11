# SKYBEAM v1.1 - Calculadora de vigas para TI-Nspire CX II
# Programa principal (interfaz grafica con botones).
# Modulos: sb_base, sb_core, sb_ui, sb_draw, sb_proc, sb_demo
import sb_base as U
import sb_core as C
import sb_ui as I
import sb_proc as R
import sb_draw as G
import sb_demo as X

B = C.B
fmt = U.fmt

def lu():
    return U.un("L")

def ux(v):
    return fmt(U.us(v, "L"))

def Lmax():
    return U.us(B["L"], "L")

def need_beam():
    if B["L"] <= 0:
        I.msg("SIN VIGA", ["Primero cree la viga con el", "boton 'Viga'."], I.ER)
        return False
    return True

def status():
    s = U.U["sys"]
    if B["L"] > 0:
        s += " L=" + ux(B["L"]) + lu()
    if C.S.get("ok"):
        s += " OK"
    return s

# ---------------- Viga ----------------
TPL = ("Simple: articulado 0, rodillo L", "Voladizo: empotrado en 0",
       "Voladizo: empotrado en L", "Biempotrada", "Definir apoyos despues")

def template(k):
    Lv = B["L"]
    if k == 0:
        B["sup"] = [["P", 0.0], ["R", Lv]]
    elif k == 1:
        B["sup"] = [["F", 0.0]]
    elif k == 2:
        B["sup"] = [["F", Lv]]
    elif k == 3:
        B["sup"] = [["F", 0.0], ["F", Lv]]
    C.inval()

def spans():
    out = []
    for t in C.info():
        out.append(t[0] + ": " + ux(t[1]) + " a " + ux(t[2]) + " " + lu())
    return out

def new_beam():
    if B["L"] > 0 and not I.confirm("NUEVA VIGA", ["Se borraran apoyos y cargas", "de la viga actual.", "Continuar?"]):
        return
    v = I.ask("NUEVA VIGA", "Longitud total de la viga L", lu(), None, None, None, True, True)
    if v is None:
        return
    E, In, c, A = B["E"], B["I"], B["c"], B["A"]
    C.reset()
    B["E"], B["I"], B["c"], B["A"] = E, In, c, A
    B["L"] = U.si(v, "L")
    k = I.choose("APOYOS RAPIDOS", TPL, 0, "L=" + ux(B["L"]) + lu())
    if 0 <= k <= 3:
        template(k)
    I.msg("VIGA CREADA", ["L = " + ux(B["L"]) + " " + lu(),
                          str(len(B["sup"])) + " apoyo(s)"] + spans() +
          ["", "Siguiente: 'Apoyos' o 'Cargas'."])

# ---------------- Apoyos ----------------
def sup_txt(i, s):
    return C.NM[i] + "  " + C.TN[s[0]] + "  x=" + ux(s[1]) + " " + lu()

def ask_x(title, val=None):
    return I.ask(title, "Posicion x desde el extremo izq.", lu(), val, 0.0, Lmax())

def add_support(old=None):
    t = I.choose("TIPO DE APOYO", ["Articulado (Rx, Ry)", "Rodillo (Ry)", "Empotramiento (Rx, Ry, M)"],
                 "PRF".find(old[0]) if old else 0)
    if t < 0:
        return False
    x = ask_x("POSICION DEL APOYO", U.us(old[1], "L") if old else None)
    if x is None:
        return False
    x = U.si(x, "L")
    for s in B["sup"]:
        if s is not old and abs(s[1] - x) <= C.eps():
            I.msg("APOYO DUPLICADO", ["Ya hay un apoyo en x = " + ux(x)], I.ER)
            return False
    if len(B["sup"]) >= len(C.NM) and old is None:
        I.msg("LIMITE", ["Maximo " + str(len(C.NM)) + " apoyos."], I.ER)
        return False
    if old is not None:
        B["sup"].remove(old)
    B["sup"].append(["PRF"[t], x])
    C.inval()
    return True

def supports():
    if not need_beam():
        return
    sel = 0
    while True:
        sp = C.sups()
        op = ["+ Agregar apoyo", "Plantilla (simple, voladizo...)", "Ver tramos y voladizos"]
        for i in range(len(sp)):
            op.append(sup_txt(i, sp[i]))
        if sp:
            op.append("Borrar todos los apoyos")
        k = I.choose("APOYOS", op, sel, str(len(sp)) + " apoyo(s)", "", 24, None)
        if k < 0:
            return
        sel = k
        if k == 0:
            add_support()
        elif k == 1:
            t = I.choose("PLANTILLA", TPL[:4], 0)
            if t >= 0:
                template(t)
        elif k == 2:
            I.msg("TRAMOS Y VOLADIZOS", spans() or ["Sin apoyos"])
        elif k == len(op) - 1 and sp:
            if I.confirm("APOYOS", "Borrar todos los apoyos?"):
                B["sup"] = []
                C.inval()
                sel = 0
        else:
            s = sp[k - 3]
            a = I.choose("APOYO " + C.NM[k - 3], ["Modificar", "Borrar", "Volver"], 0, sup_txt(k - 3, s))
            if a == 0:
                add_support(s)
            elif a == 1:
                B["sup"].remove(s)
                C.inval()

# ---------------- Cargas ----------------
def dirtxt(v):
    return "abajo" if v < 0 else "arriba"

def load_items():
    it = []
    for p in B["pl"]:
        it.append(("pl", p, "P " + fmt(U.us(abs(p[1]), "F")) + U.un("F") + " " + dirtxt(p[1]) + " x=" + ux(p[0])))
    for m in B["ml"]:
        it.append(("ml", m, "M " + fmt(U.us(abs(m[1]), "M")) + U.un("M") + (" antihor." if m[1] > 0 else " horario") + " x=" + ux(m[0])))
    for d in B["dl"]:
        it.append(("dl", d, "w " + fmt(U.us(abs(d[2]), "W")) + "-" + fmt(U.us(abs(d[3]), "W")) + U.un("W") + " " + dirtxt(d[2] + d[3]) + " " + ux(d[0]) + "-" + ux(d[1])))
    return it

def ask_dir(old=None):
    k = I.choose("DIRECCION", ["Hacia abajo", "Hacia arriba"], 1 if (old is not None and old > 0) else 0)
    if k < 0:
        return None
    return -1.0 if k == 0 else 1.0

def add_point(old=None):
    P = I.ask("FUERZA PUNTUAL", "Magnitud P", U.un("F"), U.us(abs(old[1]), "F") if old else None, None, None, True, True)
    if P is None:
        return
    x = ask_x("FUERZA PUNTUAL", U.us(old[0], "L") if old else None)
    if x is None:
        return
    s = ask_dir(old[1] if old else None)
    if s is None:
        return
    if old:
        B["pl"].remove(old)
    B["pl"].append([U.si(x, "L"), s * U.si(P, "F")])
    C.inval()

def add_moment(old=None):
    M = I.ask("MOMENTO", "Magnitud M", U.un("M"), U.us(abs(old[1]), "M") if old else None, None, None, True, True)
    if M is None:
        return
    x = ask_x("MOMENTO", U.us(old[0], "L") if old else None)
    if x is None:
        return
    k = I.choose("SENTIDO", ["Horario", "Antihorario"], 1 if (old and old[1] > 0) else 0)
    if k < 0:
        return
    if old:
        B["ml"].remove(old)
    B["ml"].append([U.si(x, "L"), (-1.0 if k == 0 else 1.0) * U.si(M, "M")])
    C.inval()

DT = ("Uniforme (w)", "Triangular creciente (0 a w)", "Triangular decreciente (w a 0)", "Trapezoidal (w1 a w2)")

def add_dist(old=None):
    t0 = 0
    if old:
        t0 = ("Uniforme", "Triang. creciente", "Triang. decreciente", "Trapezoidal").index(C.dtype(old))
    t = I.choose("CARGA DISTRIBUIDA", DT, t0)
    if t < 0:
        return
    Lm = Lmax()
    x1 = I.ask("CARGA DISTRIBUIDA", "x inicial", lu(), U.us(old[0], "L") if old else 0.0, 0.0, Lm)
    if x1 is None:
        return
    if x1 >= Lm:
        I.msg("ERROR", ["x inicial debe ser menor que L"], I.ER)
        return
    x2 = I.ask("CARGA DISTRIBUIDA", "x final", lu(), U.us(old[1], "L") if old else Lm, x1, Lm)
    if x2 is None:
        return
    if x2 <= x1:
        I.msg("ERROR", ["x final debe ser mayor que x inicial"], I.ER)
        return
    wu = U.un("W")
    o1 = U.us(abs(old[2]), "W") if old else None
    o2 = U.us(abs(old[3]), "W") if old else None
    if t == 0:
        w1 = I.ask("CARGA UNIFORME", "Intensidad w", wu, o1, None, None, True, True)
        w2 = w1
    elif t == 1:
        w1 = 0.0
        w2 = I.ask("CARGA TRIANGULAR", "Intensidad final w (en x final)", wu, o2, None, None, True, True)
    elif t == 2:
        w1 = I.ask("CARGA TRIANGULAR", "Intensidad inicial w (en x inicial)", wu, o1, None, None, True, True)
        w2 = 0.0
    else:
        w1 = I.ask("CARGA TRAPEZOIDAL", "Intensidad inicial w1", wu, o1, None, None, True)
        if w1 is None:
            return
        w2 = I.ask("CARGA TRAPEZOIDAL", "Intensidad final w2", wu, o2, None, None, True)
    if w1 is None or w2 is None:
        return
    if w1 == 0 and w2 == 0:
        I.msg("ERROR", ["La carga no puede ser nula."], I.ER)
        return
    s = ask_dir((old[2] + old[3]) if old else None)
    if s is None:
        return
    if old:
        B["dl"].remove(old)
    B["dl"].append([U.si(x1, "L"), U.si(x2, "L"), s * U.si(w1, "W"), s * U.si(w2, "W")])
    C.inval()

def loads():
    if not need_beam():
        return
    sel = 0
    while True:
        it = load_items()
        op = ["+ Fuerza puntual", "+ Momento concentrado", "+ Carga distribuida"]
        for t in it:
            op.append(t[2])
        if it:
            op.append("Borrar todas las cargas")
        k = I.choose("CARGAS", op, sel, str(len(it)) + " carga(s)")
        if k < 0:
            return
        sel = k
        if k == 0:
            add_point()
        elif k == 1:
            add_moment()
        elif k == 2:
            add_dist()
        elif k == len(op) - 1 and it:
            if I.confirm("CARGAS", "Borrar todas las cargas?"):
                B["pl"] = []
                B["ml"] = []
                B["dl"] = []
                C.inval()
                sel = 0
        else:
            t = it[k - 3]
            a = I.choose("CARGA", ["Modificar", "Borrar", "Volver"], 0, "")
            if a == 0:
                if t[0] == "pl":
                    add_point(t[1])
                elif t[0] == "ml":
                    add_moment(t[1])
                else:
                    add_dist(t[1])
            elif a == 1:
                B[t[0]].remove(t[1])
                C.inval()

# ---------------- Material ----------------
MAT = (("Acero", 200e9), ("Concreto", 25e9), ("Aluminio", 69e9), ("Madera", 12e9))

def material():
    sel = 0
    while True:
        op = ["E = " + (U.fu(B["E"], "E") if B["E"] else "(sin definir)"),
              "I = " + (U.fu(B["I"], "I") if B["I"] else "(sin definir)"),
              "c fibra extrema = " + (U.fu(B["c"], "D") if B["c"] else "-"),
              "A area = " + (U.fu(B["A"], "A") if B["A"] else "-"),
              "E de un material tipico"]
        k = I.choose("MATERIAL Y SECCION", op, sel, "E, I para deflexion")
        if k < 0:
            return
        sel = k
        v = None
        if k == 0:
            v = I.ask("MODULO DE ELASTICIDAD", "E", U.un("E"), U.us(B["E"], "E") if B["E"] else None, None, None, True, True)
            if v is not None:
                B["E"] = U.si(v, "E")
        elif k == 1:
            v = I.ask("MOMENTO DE INERCIA", "I", U.un("I"), U.us(B["I"], "I") if B["I"] else None, None, None, True, True)
            if v is not None:
                B["I"] = U.si(v, "I")
        elif k == 2:
            v = I.ask("FIBRA EXTREMA", "c (0 = no usar)", U.un("D"), U.us(B["c"], "D"), None, None, True)
            if v is not None:
                B["c"] = U.si(v, "D")
        elif k == 3:
            v = I.ask("AREA", "A (0 = no usar)", U.un("A"), U.us(B["A"], "A"), None, None, True)
            if v is not None:
                B["A"] = U.si(v, "A")
        else:
            m = I.choose("MATERIAL", [t[0] + "  E=" + U.fu(t[1], "E") for t in MAT], 0)
            if m >= 0:
                B["E"] = MAT[m][1]
        C.inval()

# ---------------- Unidades ----------------
def units():
    sel = 0
    while True:
        op = ["Sistema: " + U.U["sys"]]
        for c in U.CATS:
            op.append(U.CNAME[c] + ": " + U.LONG.get(U.U[c], U.U[c]))
        k = I.choose("SISTEMA DE UNIDADES", op, sel, "")
        if k < 0:
            return
        sel = k
        if k == 0:
            s = I.choose("SISTEMA", ["Metric (SI)", "Imperial (US)"], 0 if U.U["sys"] == "Metric" else 1)
            if s >= 0:
                U.setsys("Metric" if s == 0 else "Imperial")
        else:
            c = U.CATS[k - 1]
            ls = U.SYS[U.U["sys"]][c]
            j = I.choose(U.CNAME[c], [U.LONG.get(u, u) for u in ls], ls.index(U.U[c]))
            if j >= 0:
                U.U[c] = ls[j]
        U.check()

# ---------------- Resultados ----------------
def solve():
    if not need_beam():
        return
    if not C.solve():
        I.msg("NO RESUELTA", [C.S.get("cls", "")] + C.S.get("err", []), I.ER)
        return
    S = C.S
    P = I.Pg("RESULTADOS")
    P.p("Estructura " + S["cls"])
    P.p("Grado de indeterminacion: " + str(S["gi"]))
    for w in S["warn"]:
        P.p("! " + w)
    P.p("Reacciones:")
    for r in S["R"]:
        s = " " + r[0] + "y = " + U.fu(r[4], "F")
        if r[1] == "F":
            s += "   M" + r[0] + " = " + U.fu(r[5], "M")
        P.p(s)
    P.p("Cortante:")
    P.p(" Vmax = " + U.fu(S["Vmax"][1], "F") + "  Vmin = " + U.fu(S["Vmin"][1], "F"))
    P.p("Momento:")
    P.p(" Mmax = " + U.fu(S["Mmax"][1], "M") + " x=" + ux(S["Mmax"][0]))
    P.p(" Mmin = " + U.fu(S["Mmin"][1], "M") + " x=" + ux(S["Mmin"][0]))
    if S["defl"]:
        P.p("Deflexion:")
        P.p(" |y|max = " + U.fu(S["yabs"][1], "D") + " x=" + ux(S["yabs"][0]))
    else:
        P.p("(Sin E e I: no se calcula deflexion)")
    if P.end("graficos"):
        graphics(1)

def ready():
    if not need_beam():
        return False
    return R.ensure()

def graphics(start=0):
    if need_beam():
        if not C.S.get("ok"):
            C.solve()
        G.show(start)

def reactions():
    if ready():
        R.reactions()

def shear():
    if ready() and R.shear():
        G.show(2)

def moment():
    if ready() and R.moment():
        G.show(3)

def defl():
    if ready() and R.deflection():
        G.show(4)

def proc():
    if ready():
        R.proc()

def examples():
    k = I.choose("EJEMPLOS DE VALIDACION", [e[0] for e in X.EX], 0, "E=200GPa I=1e8mm4")
    if k < 0:
        return
    if B["L"] > 0 and not I.confirm("EJEMPLOS", "Reemplazar la viga actual?"):
        return
    e = X.load(k)
    C.solve()
    I.msg("EJEMPLO CARGADO", [e[0], "", "Resultado esperado (kN, m, mm):", e[6], "",
                              "Use Resolver, Graficos o", "Procedimiento para comparar."])

def reset():
    if I.confirm("REINICIAR", ["Borrar viga, apoyos, cargas y", "material? (las unidades", "se mantienen)"]):
        C.reset()

MAIN = ("Viga", "Apoyos", "Cargas", "Material", "Unidades", "Ejemplos",
        "RESOLVER", "Reacciones", "Graficos", "Cortante V", "Momento M",
        "Deflexion", "Procedimiento", "Reiniciar", "Salir")
FN = (new_beam, supports, loads, material, units, examples, solve,
      reactions, graphics, shear, moment, defl, proc, reset)
CL = [None] * 6 + [I.GO] + [None] * 8

def main():
    sel = 0
    while True:
        k = I.grid("SKYBEAM", MAIN, 3, sel, status(),
                   "Flechas/touchpad + enter | esc=salir", 66, G.mini, CL, 14)
        if k < 0 or k == 14:
            if I.confirm("SALIR", "Cerrar SKYBEAM?"):
                break
            continue
        sel = k
        try:
            FN[k]()
        except Exception as ex:
            I.msg("ERROR", [str(ex)], I.ER)

main()
