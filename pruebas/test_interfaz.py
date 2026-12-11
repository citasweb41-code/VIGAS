# Recorre la interfaz grafica completa con teclas simuladas y guarda
# capturas en pruebas/capturas/ui_XXX.png
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "sim"))
sys.path.insert(0, os.path.join(HERE, "..", "calculadora"))
import ti_system
OUT = os.path.join(HERE, "capturas")
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "ui_*.png")):
    os.remove(f)
K = []
cur = [0]
def go(i):           # mover la seleccion del menu principal al boton i
    d = (i - cur[0]) % 15
    K.extend(["right"] * d); K.append("enter"); cur[0] = i
def t(s):            # teclear un numero
    K.extend(list(s)); K.append("enter")
go(0); t("6"); K += ["enter", "enter"]                          # viga simple L=6
go(2); K += ["enter"]; t("10"); t("3"); K += ["enter"]           # P=10 abajo en x=3
K += ["down", "down", "enter", "down", "down", "down", "enter", "clear"]; t("0")
K += ["enter"]; t("2"); t("6"); K += ["enter"]                   # trapezoidal 2-6
K += ["up", "enter"]; t("4"); t("5"); K += ["enter"]            # momento 4 kN-m horario x=5
K += ["esc"]
go(3); K += ["down"] * 4 + ["enter", "enter", "up", "up", "up", "enter"]; t("1e8"); K += ["esc"]
go(6); K += ["down", "enter", "right", "right", "esc"]           # resolver -> graficos
go(12); K += ["down"] * 30 + ["right", "esc"]                    # procedimiento
go(9); K += ["enter", "esc"]                                     # cortante -> diagrama
go(4); K += ["enter", "down", "enter", "esc"]                    # unidades -> imperial
go(7); K += ["esc"]                                              # reacciones (imperial)
go(14); K += ["left", "enter"]                                   # salir
ti_system.KEYS[:] = K
ti_system.SNAP.update(prefix=os.path.join(OUT, "ui"), n=0, strict=True)
import skybeam
print("OK: interfaz recorrida,", ti_system.SNAP["n"], "pantallas; teclas sin usar:", len(ti_system.KEYS))
import sb_core as C
print("Reacciones:", [(r[0], round(r[4], 3)) for r in C.S["R"]], "cargas:", len(C.B["pl"]), len(C.B["ml"]), len(C.B["dl"]))
