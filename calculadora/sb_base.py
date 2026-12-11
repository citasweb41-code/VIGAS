# SKYBEAM - sb_base
# Formato de numeros, entrada de datos y sistema de unidades.
# Compatible con MicroPython de TI-Nspire CX II (sin f-strings).
import math

# ================= FORMATO =================
def fmt(v, sig=5):
    try:
        v = float(v)
    except:
        return str(v)
    a = abs(v)
    if a < 1e-10:
        return "0"
    if a >= 1e6 or a < 1e-3:
        s = ("%." + str(sig - 1) + "e") % v
        p = s.split("e")
        m = p[0]
        if "." in m:
            m = m.rstrip("0").rstrip(".")
        return m + "e" + str(int(p[1]))
    d = sig - 1 - int(math.floor(math.log10(a)))
    if d < 0:
        d = 0
    if d > 6:
        d = 6
    s = ("%." + str(d) + "f") % v
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s == "-0":
        s = "0"
    return s

def pad(s, n):
    s = str(s)
    if len(s) < n:
        s = s + " " * (n - len(s))
    return s

# ================= ENTRADA =================
NS = {}
for _k in ("sqrt", "sin", "cos", "tan", "exp", "log", "pi"):
    try:
        NS[_k] = getattr(math, _k)
    except:
        pass

def _parse(s):
    s = s.strip().replace(chr(8722), "-").replace(chr(7431), "e")
    s = s.replace("^", "**").replace(",", ".")
    try:
        return float(s)
    except:
        pass
    return float(eval(s, NS))

# ================= UNIDADES =================
# Sistema interno SI: m, N, N*m, Pa, m^4, m^2, N/m
LBF = 4.4482216152605
FT = 0.3048
IN = 0.0254
KSI = 1000.0 * LBF / (IN * IN)
PSI = LBF / (IN * IN)
_LEN = {"m": 1.0, "mm": 1e-3, "cm": 1e-2, "ft": FT, "in": IN}
_STR = {"GPa": 1e9, "MPa": 1e6, "kPa": 1e3, "Pa": 1.0, "ksi": KSI, "psi": PSI}
FAC = {
    "L": _LEN,
    "D": _LEN,
    "F": {"kN": 1e3, "N": 1.0, "kgf": 9.80665, "kip": 1e3 * LBF, "lbf": LBF},
    "M": {"kN-m": 1e3, "N-m": 1.0, "N-mm": 1e-3, "kN-mm": 1.0,
          "kip-ft": 1e3 * LBF * FT, "kip-in": 1e3 * LBF * IN,
          "lb-ft": LBF * FT, "lb-in": LBF * IN},
    "S": _STR,
    "E": _STR,
    "W": {"kN/m": 1e3, "N/m": 1.0, "N/mm": 1e3, "kip/ft": 1e3 * LBF / FT,
          "kip/in": 1e3 * LBF / IN, "lb/ft": LBF / FT, "lb/in": LBF / IN},
    "I": {"m^4": 1.0, "cm^4": 1e-8, "mm^4": 1e-12, "in^4": IN ** 4,
          "ft^4": FT ** 4},
    "A": {"m^2": 1.0, "cm^2": 1e-4, "mm^2": 1e-6, "in^2": IN ** 2,
          "ft^2": FT ** 2},
}
# Orden del menu y nombres
CATS = ("L", "F", "M", "S", "W", "E", "I", "A", "D")
CNAME = {"L": "Longitud", "F": "Fuerza", "M": "Momento", "S": "Esfuerzo",
         "W": "Carga dist.", "E": "Modulo E", "I": "Inercia I",
         "A": "Area", "D": "Deflexion"}
SYS = {
    "Metric": {"L": ["m", "mm", "cm"], "F": ["kN", "N", "kgf"],
               "M": ["kN-m", "N-m", "N-mm", "kN-mm"],
               "S": ["MPa", "GPa", "Pa", "kPa"],
               "W": ["kN/m", "N/m", "N/mm"], "E": ["GPa", "MPa", "Pa"],
               "I": ["mm^4", "cm^4", "m^4"], "A": ["mm^2", "cm^2", "m^2"],
               "D": ["mm", "cm", "m"]},
    "Imperial": {"L": ["ft", "in"], "F": ["kip", "lbf"],
                 "M": ["kip-ft", "kip-in", "lb-ft", "lb-in"],
                 "S": ["ksi", "psi"],
                 "W": ["kip/ft", "kip/in", "lb/ft", "lb/in"],
                 "E": ["ksi", "psi"], "I": ["in^4", "ft^4"],
                 "A": ["in^2", "ft^2"], "D": ["in", "ft"]},
}
LONG = {"MPa": "MPa (N/mm2)", "ksi": "ksi (kip/in2)", "psi": "psi (lb/in2)"}
U = {"sys": "Metric"}

def setsys(s):
    if s not in SYS:
        raise ValueError("Sistema invalido")
    U["sys"] = s
    for c in CATS:
        U[c] = SYS[s][c][0]

setsys("Metric")

def f(c):
    # factor unidad actual -> SI (valida coherencia)
    u = U.get(c)
    t = FAC.get(c)
    if t is None or u not in t:
        raise ValueError("Unidad invalida: " + str(c) + "/" + str(u))
    if u not in SYS[U["sys"]][c]:
        raise ValueError("Unidad fuera del sistema: " + u)
    return t[u]

def si(v, c):
    return v * f(c)

def us(v, c):
    return v / f(c)

def un(c):
    return U[c]

def fu(v, c):
    # valor SI -> texto con unidad actual
    return fmt(us(v, c)) + " " + U[c]

def check():
    for c in CATS:
        f(c)
    return True

def coh():
    # Unidades coherentes F, L para el procedimiento
    F = U["F"]
    L = U["L"]
    ff = f("F")
    fl = f("L")
    nm = F.replace("lbf", "lb") + "-" + L
    if nm not in FAC["M"]:
        nm = F + "*" + L
    return F, L, nm, F + "/" + L, ff, fl
