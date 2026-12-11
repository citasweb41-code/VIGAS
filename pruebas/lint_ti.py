# Verificacion estatica de compatibilidad con MicroPython de TI-Nspire CX II.
# Ejecutar en PC:  python pruebas/lint_ti.py
import ast, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CALC = os.path.join(HERE, "..", "calculadora")
OK_MODS = {"math", "ti_draw", "ti_system", "time", "sb_base", "sb_core",
           "sb_draw", "sb_proc", "sb_demo", "sb_ui"}
BAD_ATTR = {"ljust", "rjust", "center", "zfill", "format_map", "casefold",
            "expandtabs", "partition", "rpartition", "isclose", "isfinite",
            "copy", "removeprefix", "removesuffix", "translate", "maketrans",
            "title", "swapcase", "splitlines", "isinf", "isnan", "fsum",
            "prod", "comb", "perm", "dist"}
probs = []
total = 0
for f in sorted(os.listdir(CALC)):
    if not f.endswith(".py"):
        continue
    p = os.path.join(CALC, f)
    raw = open(p, "rb").read()
    total += len(raw)
    try:
        raw.decode("ascii")
    except UnicodeDecodeError:
        probs.append(f + ": contiene caracteres no ASCII")
    if b"\t" in raw:
        probs.append(f + ": contiene tabuladores")
    tree = ast.parse(raw.decode("utf-8"))
    for n in ast.walk(tree):
        ln = getattr(n, "lineno", "?")
        if isinstance(n, ast.JoinedStr):
            probs.append("%s:%s f-string" % (f, ln))
        if isinstance(n, ast.NamedExpr):
            probs.append("%s:%s operador :=" % (f, ln))
        if isinstance(n, (ast.AsyncFunctionDef, ast.Await, ast.Nonlocal)):
            probs.append("%s:%s async/nonlocal" % (f, ln))
        if isinstance(n, ast.AnnAssign) or (isinstance(n, ast.arg) and n.annotation):
            probs.append("%s:%s anotacion de tipo" % (f, ln))
        if isinstance(n, ast.FunctionDef) and n.returns:
            probs.append("%s:%s anotacion de retorno" % (f, ln))
        if isinstance(n, ast.Match):
            probs.append("%s:%s match" % (f, ln))
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module]
            for m in mods:
                if m not in OK_MODS:
                    probs.append("%s:%s import no permitido %s" % (f, ln, m))
        if isinstance(n, ast.Attribute) and n.attr in BAD_ATTR:
            probs.append("%s:%s metodo poco soportado .%s" % (f, ln, n.attr))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "format":
            probs.append("%s:%s str.format (evitar)" % (f, ln))
        if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Del) and isinstance(n.slice, ast.Slice):
            probs.append("%s:%s del lista[a:b]" % (f, ln))
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "round" and len(n.args) > 1:
            probs.append("%s:%s round con decimales" % (f, ln))
    print("%-12s %6d bytes  %4d lineas" % (f, len(raw), raw.count(b"\n")))
print("Total %d bytes" % total)
for p in probs:
    print("PROBLEMA", p)
print("LINT OK" if not probs else "LINT: %d problemas" % len(probs))
sys.exit(1 if probs else 0)
