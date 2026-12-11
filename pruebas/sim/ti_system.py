# Emulador de ti_system para PC (solo pruebas).
# get_key() toma teclas de KEYS; al pedir una tecla guarda la pantalla
# grafica actual como PNG (si SNAP tiene prefijo).
KEYS = []
SNAP = {"prefix": None, "n": 0, "strict": False}

class SinTeclas(Exception):
    pass

def get_key(wait=0):
    if SNAP["prefix"]:
        import ti_draw
        SNAP["n"] += 1
        ti_draw.snapshot("%s_%03d.png" % (SNAP["prefix"], SNAP["n"]))
    if KEYS:
        return KEYS.pop(0)
    if SNAP["strict"]:
        raise SinTeclas()
    return "esc"

def get_mouse():
    return (-1, -1)

def disp_clr():
    pass
