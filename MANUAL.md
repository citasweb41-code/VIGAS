# SKYBEAM v1.1: calculadora de vigas para TI‑Nspire CX II CAS

SKYBEAM resuelve vigas sobre apoyos articulados, rodillos y empotramientos. Admite fuerzas puntuales, momentos concentrados y cargas distribuidas (uniformes, triangulares y trapezoidales). Calcula reacciones, cortante, momento flector, pendiente y deflexión. Muestra los diagramas en pantalla y el procedimiento paso a paso. Está escrito en Python para la TI‑Nspire CX II y usa solo `math`, `ti_draw`, `ti_system` y `time`.

---

## 1. Archivos

| Archivo (carpeta `calculadora/`) | Contenido |
|---|---|
| `skybeam.py` | **Programa principal**: pantalla de inicio con botones. Es el que se abre al cargar el `.tns`. |
| `sb_ui.py` | Interfaz gráfica: botones, listas, campos numéricos, mensajes y visor de texto. |
| `sb_base.py` | Formato de números y **sistema de unidades**. |
| `sb_core.py` | **Motor matemático**: reacciones, V, M, pendiente y deflexión. |
| `sb_proc.py` | Resultados en texto y **procedimiento paso a paso**. |
| `sb_draw.py` | **Gráficos** (esquema, DCL, V, M, elástica) y la vista previa de la viga. |
| `sb_demo.py` | 11 ejercicios de validación precargados. |

`SKYBEAM.tns` en la raíz del repositorio es el documento listo para la calculadora y contiene los 7 programas. GitHub Actions lo regenera automáticamente con [Luna](https://github.com/ndless-nspire/Luna) cada vez que cambia algo en `calculadora/`.

La carpeta `pruebas/` solo se usa en el PC y **no se copia a la calculadora**. Contiene las pruebas automáticas, emuladores de `ti_draw`/`ti_system` y el recorrido de la interfaz.

---

## 2. Instalación en la calculadora

Requisitos: TI‑Nspire CX II o CX II CAS con **OS 5.2 o superior**. En el computador necesitas **TI‑Nspire CX Student Software** o **TI‑Nspire Computer Link**, ambos gratuitos en education.ti.com.

1. Descarga **`SKYBEAM.tns`** del repositorio (botón *Download raw file*) o de la sección **Releases → SKYBEAM (ultima version)**.
2. Conecta la calculadora por USB, abre Computer Link o el Explorador de contenido del Student Software y **arrastra `SKYBEAM.tns`** a una carpeta de la calculadora.
3. En la calculadora: **Inicio → Mis documentos → SKYBEAM**. Se abre el editor con `skybeam.py`.
4. Pulsa **ctrl + R** (o menú → Ejecutar) y aparece la pantalla principal con botones.

Los otros 6 módulos van dentro del mismo documento, así que no hay que instalar nada más.

### Si prefieres armarlo a mano

En el Student Software crea un documento nuevo y, en el mismo problema, usa **Insertar → Python → Nuevo** una vez por archivo: `sb_base`, `sb_core`, `sb_ui`, `sb_proc`, `sb_draw`, `sb_demo` y `skybeam`. Pega en cada uno el contenido del `.py` correspondiente, guarda como `SKYBEAM.tns` y envíalo a la calculadora.

---

## 3. Uso

SKYBEAM funciona como una aplicación: **no se escribe en la consola**. Todo se hace con botones y listas.

| Tecla | Acción |
|---|---|
| **Flechas** | Mover la selección entre botones u opciones |
| **Touchpad** | Mover el cursor sobre un botón también lo selecciona |
| **enter** (o clic) | Elegir el botón seleccionado |
| **esc** | Volver a la pantalla anterior o cancelar |
| **1 a 9** | Atajo directo a una opción en listas cortas |
| **del** / **clear** | Borrar un carácter / todo el campo, al escribir un número |

### Pantalla principal

![menu](docs/menu.png)

Arriba hay una **vista previa de la viga** con sus apoyos y cargas, y en la barra de título el sistema de unidades, L y `OK` cuando ya está resuelta.

| Botón | Qué hace |
|---|---|
| **Viga** | Pide la longitud L y ofrece apoyos rápidos: simple (A=0, B=L), voladizo empotrado en 0 o en L, biempotrada, o definirlos después. Muestra los tramos y voladizos detectados. Conserva E e I. |
| **Apoyos** | Lista de apoyos (A, B, C… de izquierda a derecha) con `+ Agregar apoyo`, plantillas y `Ver tramos y voladizos`. Al elegir un apoyo se puede **modificar** o **borrar**. Tipos: articulado, rodillo, empotramiento. Máximo 10. |
| **Cargas** | `+ Fuerza puntual`, `+ Momento concentrado`, `+ Carga distribuida` (uniforme, triangular creciente, triangular decreciente, trapezoidal). Cada carga de la lista se puede **modificar** (los valores actuales aparecen prellenados) o **borrar**. Sin límite de cargas. |
| **Material** | E, I, c (fibra extrema, opcional, para σ = M·c/I) y A (opcional, para τ = V/A). Incluye E típicos: acero, concreto, aluminio, madera. |
| **Unidades** | Selector tipo SkyCiv (sección 4). |
| **Ejemplos** | Carga uno de los 11 ejercicios de validación y muestra el resultado esperado. |
| **RESOLVER** | Clasificación (isostática, hiperestática, inestable), reacciones, Vmax/Vmin, Mmax/Mmin y \|y\|max. **enter** abre los gráficos. |
| **Reacciones** | Rx, Ry y M de cada apoyo con su sentido, más la comprobación ΣFy = 0 y ΣM = 0. |
| **Gráficos** | Navegador de diagramas (abajo). |
| **Cortante V / Momento M** | Máximos, mínimos, ceros y tabla con valores **izquierda \| derecha** en cada discontinuidad. **enter** abre el diagrama. |
| **Deflexión** | EI, \|y\|max, máxima hacia abajo y hacia arriba, \|θ\|max, valores en puntos clave y esfuerzos. **enter** abre la elástica. |
| **Procedimiento** | Solución paso a paso (sección 5) en un visor con desplazamiento: ▲▼ línea a línea, ◄► por página. |
| **Reiniciar** | Borra viga, apoyos, cargas y material. Las unidades se mantienen. |
| **Salir** | Cierra el programa (pide confirmación). |

### Escribir números

![cargas](docs/cargas.png)

Al pedir un valor se abre un campo con la unidad a la derecha y el rango permitido. Se aceptan expresiones: `2.5`, `3/4`, `1e3` (tecla EE), `2*sqrt(3)`, `pi`. Si el valor no es válido aparece un aviso en rojo y no se pierde lo escrito. Las magnitudes se escriben positivas; la dirección o el sentido se eligen después en una lista.

### Gráficos

![momento](docs/momento.png)

| Vista | Contenido |
|---|---|
| 1 ESQUEMA | Viga, apoyos con su símbolo, cargas puntuales (rojo), momentos (morado), distribuidas (azul) con sus valores y cotas de posiciones. |
| 2 DCL | Reacciones con su valor (verde) y cada distribuida reemplazada por su **resultante equivalente** (naranja). |
| 3 CORTANTE V | Diagrama relleno con saltos, discontinuidades punteadas, máximo y mínimo marcados, ceros con ○, apoyos abajo. |
| 4 MOMENTO M | Igual que V. Momento positivo hacia arriba. |
| 5 ELÁSTICA y | Deflexión con \|y\|max y EI. Solo aparece si E e I están definidos. |

**Teclas:** ◄ ► cambian de vista · **1 a 5** van directo · **enter** muestra u oculta los valores en todas las discontinuidades · **esc** vuelve.

---

## 4. Sistema de unidades (botón Unidades)

```
== SISTEMA DE UNIDADES ==
1 Unidades: [Metric]
2 Longitud: [m]
3 Fuerza: [kN]
4 Momento: [kN-m]
5 Esfuerzo: [MPa (N/mm2)]
6 Carga dist.: [kN/m]
7 Modulo E: [GPa]
8 Inercia I: [mm^4]
9 Area: [mm^2]
10 Deflexion: [mm]
```

| Magnitud | Metric (predeterminada primero) | Imperial (predeterminada primero) |
|---|---|---|
| Longitud | m, mm, cm | ft, in |
| Fuerza | kN, N, kgf | kip, lbf |
| Momento | kN-m, N-m, N-mm, kN-mm | kip-ft, kip-in, lb-ft, lb-in |
| Esfuerzo | MPa (N/mm²), GPa, Pa, kPa | ksi (kip/in²), psi (lb/in²) |
| Carga distribuida | kN/m, N/m, N/mm | kip/ft, kip/in, lb/ft, lb/in |
| Módulo E | GPa, MPa, Pa | ksi, psi |
| Inercia I | mm⁴, cm⁴, m⁴ | in⁴, ft⁴ |
| Área | mm², cm², m² | in², ft² |
| Deflexión | mm, cm, m | in, ft |

- Al cambiar de sistema se aplican sus unidades predeterminadas. Después cada magnitud se puede personalizar.
- Solo se ofrecen unidades del sistema activo, así que **no se pueden mezclar** unidades métricas e imperiales. Si una unidad no pertenece a su categoría o al sistema activo, el motor de conversión la rechaza con un error (`ValueError`).
- **Internamente todo se guarda en SI** (m, N, N·m, Pa, m⁴, m², N/m). Las unidades se pueden cambiar en cualquier momento sin perder datos ni resultados: solo cambia lo que se muestra.
- El procedimiento usa **unidades coherentes** derivadas de la fuerza y la longitud elegidas (por ejemplo kN, cm, kN·cm y kN/cm), para que cada operación sea dimensionalmente consistente. Los resultados finales se muestran en las unidades elegidas.
- Factores usados: 1 ft = 0.3048 m, 1 in = 0.0254 m, 1 lbf = 4.4482216152605 N, 1 kgf = 9.80665 N.

---

## 5. Procedimiento paso a paso (botón Procedimiento)

1. **Diagrama de cuerpo libre**: apoyos, cargas, posiciones y sentidos. El gráfico está en Gráficos → DCL.
2. **Incógnitas**: Ax, Ay, By, MA…, cuántas son frente a las 3 ecuaciones, grado de indeterminación y clasificación.
3. **Cargas distribuidas → fuerzas equivalentes**: la fórmula según el tipo (w·a, w·a/2, (w1+w2)/2·a), el centroide (a/2, 2a/3, a/3, a(w1+2w2)/(3(w1+w2))) con los números sustituidos, el resultado y su posición.
4. **Ecuaciones de equilibrio**: ΣFx = 0, ΣFy = 0 y ΣM respecto al primer apoyo.
5. **Sustitución**: el aporte de cada fuerza al momento (F·d) y las sumas.
6. **Reacciones** despejadas y comprobación ΣFy = 0, ΣM = 0.
   - **Si es hiperestática**: se explica el método de doble integración con funciones de singularidad (Macaulay) más condiciones de compatibilidad (y = 0 en apoyos, y′ = 0 en empotramientos). Se muestra el sistema lineal completo con sus coeficientes numéricos y su solución por Gauss.
7. **Cortante por tramos**: V(x) en cada tramo con su **intervalo de validez** y los valores V(a+) y V(b−).
8. **Momento por tramos**: M(x) = M(a) + ∫V dx en cada tramo, con M(a+) y M(b−), que muestran la continuidad.
9. **Máximos y mínimos**: se resuelve V(x) = 0 **analíticamente** en cada tramo (lineal o cuadrática exacta; bisección entre puntos críticos para grado mayor), se evalúa M allí y se compara con los extremos de cada tramo. Incluye los cambios de signo de V por salto y los puntos M = 0.
10. **Resultados finales**.
11. **Deflexión**: EI, constantes C1 y C2, EI·y′(x) y EI·y(x) por tramos, \|y\|max.

**Convención de signos**: x de izquierda a derecha; fuerzas positivas hacia arriba; momentos aplicados y reacciones de momento positivos en sentido **antihorario**; V es la suma de fuerzas a la izquierda del corte; M es positivo cuando comprime la fibra superior (flexión positiva). Un momento horario aplicado produce un salto **hacia arriba** en el diagrama de M.

---

## 6. Cómo calcula (motor matemático)

- Cada carga y cada reacción se representa con **funciones de singularidad** c·⟨x−a⟩ⁿ. Derivar e integrar estas funciones es exacto, así que V, M, EI·θ y EI·y son polinomios exactos por tramos (grado ≤ 2, 3, 4 y 5) y no se usa ninguna tabla de puntos aproximados.
- Las reacciones salen de un sistema lineal con **ΣFy = 0, ΣM = 0, y(apoyo) = 0 y y′(empotramiento) = 0**, con C1 y C2 como incógnitas adicionales. En vigas isostáticas da exactamente el resultado de la estática. En vigas **hiperestáticas** (empotrada‑apoyada, biempotrada, continuas) da la solución correcta por compatibilidad, con EI constante. Un sistema singular indica estructura **INESTABLE** y no se entregan resultados.
- Los extremos se buscan con raíces exactas de V (para M), de w (para V), de M (para θ) y de θ (para y).

---

## 7. Ejercicios de prueba y resultados esperados

En la calculadora están en el botón **Ejemplos**. Datos: E = 200 GPa, I = 1×10⁸ mm⁴ (EI = 20 000 kN·m²), unidades kN, m y mm.

| # | Ejercicio | Reacciones | Vmax / Vmin (kN) | Mmax / Mmin (kN·m) | \|y\|max (mm) |
|---|---|---|---|---|---|
| 1 | Simplemente apoyada L=6, P=10 en x=3 | Ay=By=5 | 5 / −5 | 15 (x=3) / 0 | 2.25 (x=3) = PL³/48EI |
| 2 | Simplemente apoyada L=6, w=5 kN/m total | Ay=By=15 | 15 / −15 | 22.5 (x=3) = wL²/8 | 4.219 = 5wL⁴/384EI |
| 3 | Simplemente apoyada L=6, triangular 0→6 kN/m | Ay=6, By=12 | 6 / −12 | 13.856 (x=3.464=L/√3) | 2.536 (x=3.116) |
| 4 | Simplemente apoyada L=6, trapezoidal 2→6 kN/m | Ay=10, By=14 | 10 / −14 | 18.123 (x=√39−3=3.245) | 3.377 (x=3.058) |
| 5 | Voladizo L=3, P=10 en el extremo | Ay=10, MA=30 (antihorario) | 10 / 10 | 0 / −30 (x=0) | 4.5 (x=3) = PL³/3EI |
| 6 | Voladizo L=3, w=4 kN/m | Ay=12, MA=18 | 12 / 0 | 0 / −18 (x=0) | 2.025 = wL⁴/8EI |
| 7 | Simplemente apoyada L=10; P=20 en x=2, P=10 en x=6, M=15 horario en x=8 | Ay=18.5, By=11.5 | 18.5 / −11.5 | 37 (x=2); M(6)=31; M(8−)=8; M(8+)=23 | 17.83 (x=4.657) |
| 8 | Articulado en 0, rodillo en 4, L=6, P=10 en x=6 (voladizo) | Ay=−5, By=15 | 10 / −5 | −20 (x=4) | 4.0 (x=6) |
| 9 | Empotrada‑apoyada L=8, w=3 (hiperestática g=1) | Ay=15=5wL/8, By=9=3wL/8, MA=24=wL²/8 | 15 / −9 | 13.5 (x=5) / −24 | 3.328 (x=4.628) |
| 10 | Continua 2 vanos de 5 m, w=3 (g=1) | Ay=Cy=5.625=3wl/8, By=18.75=10wl/8 | 9.375 / −9.375 | 5.273 (x=1.875) / −9.375=−wl²/8 (x=5) | 0.508 |
| 11 | Biempotrada L=8, w=3 (g=2) | Ay=By=12, MA=16, MB=−16 (=wL²/12) | 12 / −12 | 8 (x=4)=wL²/24 / −16 | 1.6 = wL⁴/384EI |

### Validación hecha en el PC

- `python pruebas/test_motor.py` hace **12 584 comprobaciones, 0 fallas**. Revisa los ejercicios 1–8, otras 4 vigas hiperestáticas, inestables, momento puro, cargas hacia arriba, conversiones de unidades, una viga imperial (L=20 ft, w=2 kip/ft → Mmax=100 kip‑ft) y **300 vigas aleatorias**. En cada viga verifica:
  - equilibrio global;
  - y = 0 en apoyos y θ = 0 en empotramientos;
  - saltos de V iguales a las fuerzas puntuales y saltos de M iguales a los momentos aplicados;
  - continuidad de θ e y;
  - dM/dx = V;
  - que los extremos coincidan con un barrido numérico independiente.
- `python pruebas/test_interfaz.py` recorre la interfaz gráfica completa con teclas simuladas: crear viga, agregar carga puntual, trapezoidal y momento, material, resolver, gráficos, procedimiento, cambio a Imperial y salir. Guarda las 149 pantallas en `pruebas/capturas/`.
- `python pruebas/test_graficos.py` genera capturas 318×212 de todas las vistas en `pruebas/capturas/`.
- `python pruebas/lint_ti.py` verifica compatibilidad con MicroPython de TI: solo ASCII; sin f‑strings, `:=`, anotaciones, `match` ni métodos como `ljust`/`rjust`/`format`; solo módulos permitidos; coordenadas de `ti_draw` enteras.

---

## 8. Limitaciones

1. **Pendiente: probar en la calculadora física.** El programa se validó en PC: Python 3 con emuladores de `ti_draw`/`ti_system` y una revisión estática de compatibilidad con MicroPython. Al probarlo en la calculadora revisa sobre todo:
   - **Posición del texto en los gráficos**: se asumió que `draw_text(x, y)` ancla la esquina inferior izquierda. Si el texto sale desplazado, cambia la constante `TY` al inicio de `sb_draw.py`, por ejemplo `TY = 10`. `CW` (ancho de carácter) y `TH` (alto de texto) ajustan el espaciado anti‑solape.
   - **Nombres de teclas** de `get_key()` (`"left"`, `"right"`, `"enter"`, `"esc"`, `"del"`). La documentación de TI confirma `"esc"` y las teclas numéricas; el resto se asumió.
   - **Touchpad**: se usa `get_mouse()` para seleccionar el botón bajo el cursor. Si en tu OS no existe, la app funciona igual con las flechas.
   - En la interfaz, `TY`, `CW` y `TH` están al inicio de `sb_ui.py`; en los diagramas, al inicio de `sb_draw.py`.
2. Solo **cargas verticales** y momentos. No hay cargas inclinadas ni axiales, así que Rx = 0. Con solo rodillos se avisa que la viga no tiene restricción horizontal.
3. **EI constante** en toda la viga. No hay secciones variables, articulaciones internas, resortes ni asentamientos de apoyo. El motor ya resuelve por compatibilidad, que es la base para agregarlos más adelante.
4. Teoría de **Euler‑Bernoulli** (sin deformación por cortante, pequeñas deflexiones).
5. Máximo **10 apoyos** (A…K). Las cargas no tienen límite fijo.
6. En el visor de texto caben unas 43 columnas. Las líneas largas del procedimiento (polinomios) continúan en la línea siguiente con sangría.
7. Los resultados se muestran con 5 cifras significativas.
8. Los gráficos usan `ti_draw` en lugar de `ti_plotlib` porque permite dibujar apoyos, flechas, arcos de momento y rótulos en posiciones exactas. Ambos son módulos oficiales de TI.
