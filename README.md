# SKYBEAM: calculadora de vigas para TI‑Nspire CX II

Aplicación en Python para la **TI‑Nspire CX II / CX II CAS** (OS 5.2 o superior), inspirada en SkyCiv Beam. Resuelve vigas con apoyos articulados, rodillos y empotramientos, y cargas puntuales, momentos y cargas distribuidas (uniformes, triangulares y trapezoidales). Calcula reacciones, cortante, momento, pendiente y deflexión, dibuja los diagramas y muestra el procedimiento paso a paso. También resuelve vigas **hiperestáticas** (empotrada‑apoyada, biempotrada, continuas).

| Pantalla principal | Diagrama de momento | Procedimiento |
|---|---|---|
| ![](docs/menu.png) | ![](docs/momento.png) | ![](docs/procedimiento.png) |

## Descargar e instalar

1. Descarga **[SKYBEAM.tns](SKYBEAM.tns)** (botón *Download raw file*) o desde **Releases**.
2. Envíalo a la calculadora con **TI‑Nspire Computer Link** o con **TI‑Nspire CX Student Software** (arrastrar el archivo).
3. En la calculadora abre **Mis documentos → SKYBEAM** y pulsa **ctrl + R**.

Se maneja con **flechas + enter** (o el touchpad); **esc** vuelve atrás. No hay que escribir comandos.

## Documentación

- [MANUAL.md](MANUAL.md): uso de cada botón, unidades, procedimiento, ejercicios de prueba con resultados esperados y limitaciones.
- `calculadora/`: código fuente (7 módulos; solo `math`, `ti_draw`, `ti_system` y `time`).
- `pruebas/`: validación en PC con 12 584 comprobaciones contra soluciones analíticas, más un recorrido completo de la interfaz.

`SKYBEAM.tns` se genera automáticamente con [Luna](https://github.com/ndless-nspire/Luna) (GitHub Actions) cada vez que cambia `calculadora/`.

> Estado: validado en PC con emuladores de `ti_draw` y `ti_system`. Falta confirmar en la calculadora física la posición del texto y los nombres de las teclas (ver *Limitaciones* en el manual).
