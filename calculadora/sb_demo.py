# SKYBEAM - sb_demo: ejercicios de validacion (datos en SI)
# E = 200 GPa, I = 1e8 mm^4 (1e-4 m^4) en todos.
import sb_core as C

k = 1e3
# (titulo, L, apoyos, puntuales, momentos, distribuidas, esperado)
EX = (
    ("1 SA P centrada", 6.0, (("P", 0), ("R", 6)), ((3, -10 * k),), (), (),
     "Ay=By=5kN Mmax=15kN-m(x=3) ymax=2.25mm"),
    ("2 SA w uniforme", 6.0, (("P", 0), ("R", 6)), (), (), ((0, 6, -5 * k, -5 * k),),
     "Ay=By=15kN Mmax=22.5kN-m ymax=4.219mm"),
    ("3 SA triangular", 6.0, (("P", 0), ("R", 6)), (), (), ((0, 6, 0, -6 * k),),
     "Ay=6 By=12kN Mmax=13.856(x=3.464)"),
    ("4 SA trapezoidal", 6.0, (("P", 0), ("R", 6)), (), (), ((0, 6, -2 * k, -6 * k),),
     "Ay=10 By=14kN Mmax=18.123(x=3.245)"),
    ("5 Voladizo P", 3.0, (("F", 0),), ((3, -10 * k),), (), (),
     "Ay=10kN MA=30kN-m ymax=4.5mm"),
    ("6 Voladizo w", 3.0, (("F", 0),), (), (), ((0, 3, -4 * k, -4 * k),),
     "Ay=12kN MA=18kN-m ymax=2.025mm"),
    ("7 Varias P y M", 10.0, (("P", 0), ("R", 10)), ((2, -20 * k), (6, -10 * k)),
     ((8, -15 * k),), (), "Ay=18.5 By=11.5kN M(8-)=8 M(8+)=23"),
    ("8 Con voladizo", 6.0, (("P", 0), ("R", 4)), ((6, -10 * k),), (), (),
     "Ay=-5 By=15kN Mmin=-20kN-m(x=4)"),
    ("9 Empotr.-apoyada", 8.0, (("F", 0), ("R", 8)), (), (), ((0, 8, -3 * k, -3 * k),),
     "By=9 Ay=15kN MA=24kN-m"),
    ("10 Continua 2 vanos", 10.0, (("P", 0), ("R", 5), ("R", 10)), (), (),
     ((0, 10, -3 * k, -3 * k),), "Ay=Cy=5.625 By=18.75 MB=-9.375"),
    ("11 Biempotrada w", 8.0, (("F", 0), ("F", 8)), (), (), ((0, 8, -3 * k, -3 * k),),
     "MA=-MB=16kN-m Mc=8 ymax=1.6mm"),
)

def load(i):
    e = EX[i]
    C.reset()
    C.B["L"] = e[1]
    C.B["sup"] = [[s[0], float(s[1])] for s in e[2]]
    C.B["pl"] = [[float(p[0]), float(p[1])] for p in e[3]]
    C.B["ml"] = [[float(m[0]), float(m[1])] for m in e[4]]
    C.B["dl"] = [[float(d[0]), float(d[1]), float(d[2]), float(d[3])] for d in e[5]]
    C.B["E"] = 200e9
    C.B["I"] = 1e-4
    return e
