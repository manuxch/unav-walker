# Estado de la validación de la potencia de contacto (actualizado 2026-12-01)

## Hecho
- Código v3.5 y tanda de producción pushed (main = origin/main en `3dfda57`).
- 9 corridas `pot-*` terminadas en el cluster y verificadas (40 períodos, balance cerrado, caudal estacionario).
- Análisis tipo cámara (sin ruido) contra la potencia exacta: ROI |x| ≤ 9.3 cm, −10 ≤ y ≤ 20 cm.
- Tablas de la guía del coautor generadas para los 9 casos; prueba de ida y vuelta OK en `pot-090-f`, `pot-230-m`, `pot-090-p`.
- Informe `validacion-potencia.tex/.pdf` y plan v3 (`run-unav-walker/2026-12/plan-validacion-potencia.pdf`; v2 guardada como `-v2`).

## Cierre del informe (hecho el 2026-12-01)
1. [hecho] Explicación del déficit: cobertura x fidelidad (sección 5.4 del informe). Las muestras con |v−vB|<1 cm/s son ~51% de las muestras y llevan ~47% de P (no se concentra la potencia en ellas). Con umbral 0.3 cm/s (sin ruido) la inferida/exacta es 0.93/1.08/1.02 (090-f/m/p).
2. [hecho] Diagrama de flujo de energía y disipación por fase (figuras/flujo-energia.pdf, disipacion-fase.pdf).
3. [hecho] Auditoría de los números del texto contra resumen.json (corregidos 0.55→0.57, 0.82→0.81, orden de r en 090-p).
4. [hecho] Prueba de ida y vuelta OK en los 9 casos (proc/test_tablas_6casos.log + los 3 anteriores).
5. [hecho] Manifiesto `tablas/corridas.csv` y `tablas/README.md` (copia en docs/validacion-potencia/README-tablas.md).
6. [hecho] Película de muestra `/data/manuel/granular/anal-unav/proc/pelicula/pot-090-f.mp4` (2 períodos, exacta vs inferida; avance rápido fuera de los pulsos; script scripts/pelicula.py).
7. [hecho] Paquete para el coautor con los tres casos del informe (`pot-090-f/m/p`): `/data/manuel/granular/anal-unav/paquete-tablas/` con un `.tar` por caso (0.8-0.9 GB), `corridas.csv`, `io_sim_gz.py` (ruta por `ANALISIS_SINTETICO`), `LEEME.md` y `SHA256SUMS`. Descrito en la subsección 6.1 del informe (estructura y extracción). Incluye también las tablas en unidades experimentales (`<caso>-exp.tar`, ver punto 10). Aún no enviado.
8. [hecho] Esquema de las ocho regiones (figura 1 del informe, `figuras/regiones.pdf`, bloque en figuras.py; geometría de `region_of`, con el ROI de vídeo).
9. [hecho] Umbral de deslizamiento: se mantiene 1 cm/s, el de los experimentales; sin chequeo con ruido. Los resultados con 0.3 y 0.1 cm/s quedan como diagnóstico de cobertura.
10. [hecho] Tablas en unidades experimentales (CGS, por unidad de masa) de los tres casos: `/data/manuel/granular/anal-unav/tablas-exp/<caso>/` (scripts/convertir_unidades.py), verificadas contra las reducidas con scripts/test_unidades.py (error relativo <= 5e-9, mismas filas); en el paquete como `<caso>-exp.tar`; LEEME.md e informe (subsección 6.1) actualizados.
11. [hecho] Película de paredes móviles `/data/manuel/granular/anal-unav/proc/pelicula/pot-090-m.mp4` (mismo formato que la de 090-f).
Todo commiteado y pushed (main = origin/main); el pdf se ignora en git. El plan (fuera del repo) también se actualizó.

## Pendiente, con valor por defecto "no" (solo si se pide)
Película completa, rotación, 1000/500 fps, movilidad (`grano_aislado`), tablas en unidades experimentales de los otros 6 casos, parametrizar rutas de los scripts, revisión del coautor.

## Rutas
- Salidas crudas: `/data/manuel/granular/anal-unav/resultados/*.tar`; extraídas en `casos/<caso>/`.
- Procesado: `proc/<caso>/` (CSV, JSON, figuras), `proc/<caso>.npz`, scripts en `proc/scripts/` (copia en `docs/validacion-potencia/scripts/`).
- Tablas de la guía: `tablas/<caso>/`.
- Paquete del coautor: `/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico/`.

## Resultado principal
La inferencia recupera la forma de la potencia (r celda a celda 0.82–0.93 en el pulso) pero solo el 19–31% de la total con paredes fijas y el 54–62% con móviles; solo ve los instantes con |v−vB| > 1 cm/s (47–59% de las muestras).

- [hecho] Paso 1: las muestras con |v−vB|<1 cm/s son ~51% de las muestras y llevan ~47% de P (paredes fijas): la potencia no se concentra en ellas, es proporcional. El déficit de la inferida viene de (cobertura) x (fidelidad); con umbral 0.1 cm/s (sin ruido) la inferida/exacta total es 1.12 (090-f), 1.17 (090-m), 1.01 (090-p); con 0.3 cm/s, 0.93, 1.08, 1.02. Resultados en proc/pot-*_umbral*/ y proc/clases_deslizamiento.json. La hipótesis de "la potencia se concentra en las muestras sin deslizamiento" queda REFUTADA.
- [hecho] Paso 2: figuras `flujo-energia.pdf` y `disipacion-fase.pdf` (figuras.py). Cascada en 090-f: lecho alto → lecho bajo 5.7 → cuña 3.4 → chorro 0.7 (mgd/período); en 090-m las paredes entregan 75 (35.7 a costados, 37.5 a lecho bajo) y el lecho bajo cede 15 al lecho alto.

## Reanálisis con ruido pedido por los coautores (2026-12-09)
- [hecho] `pot-053-f` y `pot-053-m`, σ = 1.4e-4 cm en granos y base, umbrales 1, 0.5, 0.3 cm/s, semillas 0-2 (idénticas a ±0.01). Script `scripts/validar_ruido.py` (salidas en `proc/ruido/`), `resumen_ruido.py`, `informe_ruido.py`; resultados y figura en `ruido/` (`RESULTADOS-RUIDO.md`, `eje-ruido.png`, `eje_ajuste.csv`, `csv/`). Sin commitear.
- Resultado: el ruido no cambia nada; manda el umbral (inferida/exacta 053-f: 0.23, 0.60, 0.79; 053-m: 0.62, 0.91, 1.02 para 1, 0.5, 0.3 cm/s). F cambia de signo en y ≈ 1.1 cm; F ≈ (⟨v⟩−v_D)/τ con r = 0.98 (ajuste propio: τ = 15.6 / 9.8 ms, v_D = 1.19 / 1.11 cm/s).

## ROI del campo de visión y movilidad ponderada por la fase (2026-12-10)
- [hecho] ROI |x|<=3.2, -3<=y<=13 cm con ruido (053-f/m): sección 5 de `ruido/informe-ruido.tex`. `validar_ruido.py` acepta el ROI (5.º argumento) y escribe `eje_fase.csv` (20 bins de fase, fase del ajuste + 1/2).
- [hecho] Prueba Σ χ_k F_k Δφ vs <v>-v_D con los χ_k de los experimentales (10 ventanas), v_D = 1.083 cm/s (deriva del grano aislado, Karnopp; `bin/grano_aislado`). Pendiente 0.87 (053-f) y 0.99 (090-f) ponderando por fase, 1.47 y 1.71 sin ponderar. Scripts `chi_walker.py`, `prediccion_fase.py`; sección 6 del informe de ruido. Pendiente opcional: 053-m, no linealidad (F llega a 0.1–0.3 g, χ_k a 0.005 g), desvío de +0.07 cm/s.

## Walker forzado, granos libres y corrección del muestreo (2026-12-18) — SIN COMMITEAR
- [hecho] Prueba con el walker forzado por F_k exactas (`deriva_forzada_por_fase`, código en `tmp/analisis_sintetico/`): pendiente 0.97 (053-f) y 1.06 (090-f); lineal 0.87 / 0.99; χ uniforme 1.47 / 1.71. Lecho 053-f: -0.94 (no lineal), -1.04 (lineal), -0.85 observado. Scripts `prediccion_forzada.py`, `granos_libres.py`.
- [hecho] Opcional: granos libres de la simulación van a 1.084 cm/s (= v_D del grano aislado), no a 1.15 como en el experimento; el residuo respecto de la predicción no es constante (≈0.01 lejos del orificio, +0.2 en 0<y<5 cm).
- **[HALLAZGO] `submuestrear()` del paquete descarta 4–6 % de los cuadros en 8 de los 9 casos (090-f solo 0.5 %)**: paso no uniforme, el SG se sesga (velocidad inferida +0.065 cm/s en el chorro de 053-f; con todos los cuadros, 0.0000). Con `UNIFORME=1` en `validar_ruido.py` se usan todos los cuadros. Informe de ruido rehecho con eso (secciones 3–6): cambian la fidelidad (053-f u=1: 0.48→0.62; u=0.3: 0.87→1.04; 053-m u=0.3: 1.05→0.88) y el cociente (053-f u=0.3: 0.79→0.94; 053-m: 1.02→0.85). **Informe principal rehecho (2026-12-18)**: `validar.py`, `pelicula.py` y `verificaciones.py` usan todos los cuadros (`GRILLA=1` reproduce el muestreo anterior). Cifras nuevas (9 casos): paredes fijas cobertura 0.40–0.47, fidelidad 0.63–0.79, total 0.28–0.35; móviles 0.72–0.77, 0.63–0.77, 0.46–0.56; 090-p 0.93, 1.03, 0.96. Umbral 0.3 cm/s: 0.97 / 0.80 / 1.04 (090-f/m/p). Las oscilaciones de signo opuesto de la inferida en paredes fijas eran un artefacto. Resultados anteriores guardados en `/data/manuel/granular/anal-unav/proc_grilla_original/` y películas `*_grilla-original.mp4`. Tablas del simulador, paquete y tablas en unidades experimentales son exactas: no cambian.
- Consecuencia para los coautores: su explicación del punto 2 (la inferida ≈ exacta de las válidas, que llevan 20–35 % más fuerza) deja de valer en 053-f: inferida/exacta(válidas) = 0.83 con 1 cm/s (0.96 en 053-m).
