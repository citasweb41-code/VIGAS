# Emulador de ti_draw para PC (solo pruebas). Dibuja en una imagen
# 318x212 con Pillow. El texto se ancla en la esquina inferior izquierda.
from PIL import Image, ImageDraw, ImageFont

W, H = 318, 212
img = Image.new("RGB", (W, H), "white")
dr = ImageDraw.Draw(img)
st = {"c": (0, 0, 0), "w": 1, "style": "solid"}
try:
    FONT = ImageFont.load_default(size=12)
except Exception:
    FONT = ImageFont.load_default()
CALLS = [0]

def _i(v):
    if not isinstance(v, int):
        raise TypeError("ti_draw requiere enteros: %r" % (v,))
    return v

def clear():
    dr.rectangle([0, 0, W, H], fill="white")

def clear_rect(x, y, w, h):
    dr.rectangle([_i(x), _i(y), x + w, y + h], fill="white")

def set_color(r, g=None, b=None):
    if g is None:
        r, g, b = r
    st["c"] = (int(r), int(g), int(b))

def set_pen(size="thin", style="solid"):
    st["w"] = {"thin": 1, "medium": 2, "thick": 3}[size]
    st["style"] = style

def draw_line(x1, y1, x2, y2):
    CALLS[0] += 1
    for v in (x1, y1, x2, y2):
        _i(v)
    if st["style"] == "solid":
        dr.line([x1, y1, x2, y2], fill=st["c"], width=st["w"])
    else:
        import math
        L = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(L / 3))
        for k in range(0, n, 2):
            a, b = k / n, min(1, (k + 1) / n)
            dr.line([x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                     x1 + (x2 - x1) * b, y1 + (y2 - y1) * b], fill=st["c"], width=st["w"])

def draw_rect(x, y, w, h):
    dr.rectangle([_i(x), _i(y), x + w, y + h], outline=st["c"], width=st["w"])

def fill_rect(x, y, w, h):
    dr.rectangle([_i(x), _i(y), x + w, y + h], fill=st["c"])

def draw_circle(x, y, r):
    dr.ellipse([_i(x) - r, _i(y) - r, x + r, y + r], outline=st["c"], width=st["w"])

def fill_circle(x, y, r):
    dr.ellipse([_i(x) - r, _i(y) - r, x + r, y + r], fill=st["c"])

def draw_text(x, y, s):
    dr.text((_i(x), _i(y)), str(s), fill=st["c"], font=FONT, anchor="ls")

def draw_poly(xl, yl):
    pts = [(_i(a), _i(b)) for a, b in zip(xl, yl)]
    dr.polygon(pts, outline=st["c"])

def fill_poly(xl, yl):
    pts = [(_i(a), _i(b)) for a, b in zip(xl, yl)]
    dr.polygon(pts, fill=st["c"])

def use_buffer():
    pass

def paint_buffer():
    pass

def get_screen_dim():
    return (W, H)

def snapshot(path):
    img.save(path)
