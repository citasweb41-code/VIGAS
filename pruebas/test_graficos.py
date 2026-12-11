# Genera capturas PNG de todas las vistas graficas (emulador ti_draw).
# Ejecutar en PC:  python pruebas/test_graficos.py
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "sim"))
sys.path.insert(0, os.path.join(HERE, "..", "calculadora"))
import ti_system, sb_core as C, sb_draw as G, sb_demo as X
OUT = os.path.join(HERE, "capturas")
os.makedirs(OUT, exist_ok=True)
for i in range(len(X.EX)):
    X.load(i)
    assert C.solve(), C.S.get("err")
    ti_system.SNAP["prefix"] = os.path.join(OUT, "ej%02d" % (i + 1))
    ti_system.SNAP["n"] = 0
    ti_system.KEYS[:] = ["right"] * 4 + ["enter", "esc"]
    G.show(0)
print("Capturas en", OUT)
# viga mixta con todos los tipos de carga y voladizo
C.reset(); B = C.B
B["L"] = 8.0; B["sup"] = [["P", 0.0], ["R", 6.0]]
B["pl"] = [[7.0, -12e3]]; B["ml"] = [[1.5, 5e3]]
B["dl"] = [[0, 6, -4e3, -4e3], [0, 3, 0, -6e3], [3, 6, -6e3, 0], [6, 8, -2e3, -5e3]]
B["E"] = 200e9; B["I"] = 8e-5
assert C.solve()
ti_system.SNAP["prefix"] = os.path.join(OUT, "mixta"); ti_system.SNAP["n"] = 0
ti_system.KEYS[:] = ["right"] * 4 + ["enter", "left", "esc"]
G.show(0)
