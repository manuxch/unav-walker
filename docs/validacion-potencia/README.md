# Validación de la potencia de contacto inferida de vídeos

Informe (`validacion-potencia.tex`/`.pdf`) y scripts del experimento sintético: nueve corridas
`pot-*` (aberturas D = 5.3, 9, 12 y 23 d, paredes fijas y móviles, y una con los parámetros de
producción), con la potencia exacta de los contactos del simulador comparada con la que infiere el
análisis de vídeo (paquete `analisis_sintetico` del coautor, cámara sin ruido).

- `figuras.py <dir_anal>`: figuras y `tablas.tex` del informe. `<dir_anal>` tiene `casos/<caso>/` (salidas
  extraídas de los `.tar`) y `proc/<caso>/` (resultados de `validar.py` y `pares_resumen.py`).
- `scripts/`: `carga.py` (.fz a matrices), `validar.py` (inferencia y comparación; ROI en cm),
  `pares_resumen.py` (potencia por región desde las tablas de pares), `convertir_tablas.py` (tablas de la
  guía), `io_sim_gz.py` (lectura de tablas `.gz` con el paquete del coautor), `test_tablas.py`,
  `convertir_unidades.py` / `test_unidades.py` (tablas en unidades experimentales: cm, s, por unidad de masa),
  `clases_deslizamiento.py`, `manifiesto.py` y `pelicula.py`.
  Las rutas de datos (`/data/manuel/granular/anal-unav`) y del paquete del coautor están al
  principio de cada script.
- Compilar: `latexmk -pdf validacion-potencia.tex`.

Los datos (`.tar`, tablas convertidas, npz) no están en el repositorio.
