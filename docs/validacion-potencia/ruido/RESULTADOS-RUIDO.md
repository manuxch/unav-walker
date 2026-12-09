# Reanálisis con ruido de posición (pedido de los coautores, 2026-12-09)

**Casos:** `pot-053-f`, `pot-053-m` (D = 5.3 d). **Análisis:** el de siempre (2 kHz, Savitzky–Golay de 5.5 ms y orden 3, Coulomb con μ = 0.28, ROI del silo |x| ≤ 9.3 cm, −10 ≤ y ≤ 20 cm, 40 períodos), más ruido gaussiano de σ = 1.4×10⁻⁴ cm en cada coordenada de cada grano **y en la posición de la base** (antes del suavizado y del ajuste de la base), sin cuantización de píxel. Umbrales de deslizamiento: 1, 0.5 y 0.3 cm/s. Una semilla (0); las semillas 1 y 2 difieren en ≤ 0.01 en cobertura, fidelidad y cociente.

**Convenciones.** El flujo va hacia −y: `F` = −C_y y `v` = −v_y, es decir, positivos a lo largo del flujo. `F` es la fuerza de contacto total (grano-grano + grano-pared) por unidad de masa, en cm/s²; `v` en cm/s. Las medias son sobre muestras (grano, cuadro) de los 40 períodos. Región de cada muestra por su posición exacta (las ocho regiones del informe). "Exacta (todas)" promedia todas las muestras; "exacta (válidas)" solo las que pasan el umbral; "inferida" siempre sobre las válidas.

**Nota física.** En estas simulaciones `g` solo fija la carga normal sobre la base: los granos se mueven en un plano horizontal, sin caída libre. Por eso ⟨v⟩ bajo el orificio es ≈1 cm/s y no cientos.


## 1. Fuerza media por región (cm/s², a lo largo del flujo)


**pot-053-f, umbral 1 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 59 | 0.54 | -43.8 | -72.1 | -71.9 |
| costados | 429 | 0.45 | -71.6 | -79.6 | -75.9 |
| lecho bajo | 381 | 0.48 | -69.9 | -108.5 | -100.2 |
| lecho alto | 735 | 0.46 | -62.2 | -62.1 | -65.7 |
| chorro | 95 | 0.54 | 5.0 | 8.1 | -5.3 |
| aguas abajo | 35 | 0.53 | 0.5 | 0.4 | -13.6 |
| TOTAL | 1734 | 0.47 | -60.6 | -71.2 | -71.1 |

**pot-053-f, umbral 0.5 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 59 | 0.68 | -43.8 | -63.6 | -65.1 |
| costados | 429 | 0.66 | -71.6 | -84.9 | -82.0 |
| lecho bajo | 381 | 0.67 | -69.9 | -97.3 | -94.1 |
| lecho alto | 735 | 0.66 | -62.2 | -73.4 | -73.0 |
| chorro | 95 | 0.63 | 5.0 | 7.5 | 1.8 |
| aguas abajo | 35 | 0.62 | 0.5 | 0.4 | -5.8 |
| TOTAL | 1734 | 0.66 | -60.6 | -75.6 | -74.5 |

**pot-053-f, umbral 0.3 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 59 | 0.74 | -43.8 | -58.7 | -62.2 |
| costados | 429 | 0.74 | -71.6 | -85.6 | -86.0 |
| lecho bajo | 381 | 0.75 | -69.9 | -90.9 | -92.6 |
| lecho alto | 735 | 0.75 | -62.2 | -75.3 | -75.9 |
| chorro | 95 | 0.68 | 5.0 | 7.2 | 3.9 |
| aguas abajo | 35 | 0.67 | 0.5 | 0.5 | -3.3 |
| TOTAL | 1734 | 0.74 | -60.6 | -75.3 | -76.3 |

**pot-053-m, umbral 1 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 58 | 0.62 | -55.7 | -89.1 | -96.2 |
| costados | 426 | 0.57 | -107.0 | -153.5 | -156.7 |
| lecho bajo | 389 | 0.58 | -97.3 | -155.5 | -161.7 |
| lecho alto | 760 | 0.61 | -97.7 | -134.4 | -144.1 |
| chorro | 86 | 0.55 | 5.2 | 8.4 | -2.0 |
| aguas abajo | 31 | 0.54 | 0.2 | 0.0 | -11.4 |
| TOTAL | 1750 | 0.59 | -91.7 | -133.3 | -140.7 |

**pot-053-m, umbral 0.5 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 58 | 0.75 | -55.7 | -75.6 | -79.6 |
| costados | 426 | 0.74 | -107.0 | -134.9 | -136.6 |
| lecho bajo | 389 | 0.74 | -97.3 | -129.7 | -134.9 |
| lecho alto | 760 | 0.77 | -97.7 | -120.4 | -125.7 |
| chorro | 86 | 0.63 | 5.2 | 7.4 | 2.3 |
| aguas abajo | 31 | 0.62 | 0.2 | 0.0 | -5.8 |
| TOTAL | 1750 | 0.75 | -91.7 | -117.4 | -121.7 |

**pot-053-m, umbral 0.3 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 58 | 0.81 | -55.7 | -70.4 | -73.8 |
| costados | 426 | 0.81 | -107.0 | -129.1 | -131.0 |
| lecho bajo | 389 | 0.81 | -97.3 | -120.8 | -125.8 |
| lecho alto | 760 | 0.83 | -97.7 | -114.7 | -118.8 |
| chorro | 86 | 0.68 | 5.2 | 7.0 | 4.3 |
| aguas abajo | 31 | 0.67 | 0.2 | 0.0 | -3.4 |
| TOTAL | 1750 | 0.81 | -91.7 | -111.4 | -115.1 |

## 2. Eje (|x| < 0.5 cm, bins de 0.5 cm en y)

Perfiles completos en `csv/<caso>_s0.00014_r0/eje_u<umbral>.csv` (columnas: y, muestras, muestras válidas, F exacta todas/válidas, F inferida, ⟨v⟩ exacta e inferida) y en la figura `eje-ruido.png`. La fuerza cambia de signo (de positiva, aceleradora, a negativa, frenadora, al subir en y) en y ≈ 1.1 cm en ambos casos (exacta y inferida; ver abajo). Ajuste lineal sobre los 60 bins, F = (⟨v⟩ − v_D)/τ (los parámetros son del ajuste, no de un modelo):

| caso | umbral | serie | y de cruce de F (cm) | τ (ms) | v_D (cm/s) | r |
|---|---|---|---:|---:|---:|---:|
| pot-053-f | 1 | exacta todas | 1.15 | 15.6 | 1.19 | 0.983 |
| pot-053-f | 1 | exacta validas | 1.18 | 13.2 | 1.17 | 0.940 |
| pot-053-f | 1 | inferida validas | 0.94 | 16.4 | 1.46 | 0.923 |
| pot-053-f | 0.5 | exacta todas | 1.15 | 15.6 | 1.19 | 0.983 |
| pot-053-f | 0.5 | exacta validas | 1.21 | 12.3 | 1.17 | 0.974 |
| pot-053-f | 0.5 | inferida validas | 1.06 | 14.1 | 1.32 | 0.967 |
| pot-053-f | 0.3 | exacta todas | 1.15 | 15.6 | 1.19 | 0.983 |
| pot-053-f | 0.3 | exacta validas | 1.19 | 12.3 | 1.17 | 0.983 |
| pot-053-f | 0.3 | inferida validas | 1.09 | 13.6 | 1.29 | 0.978 |
| pot-053-m | 1 | exacta todas | 1.11 | 9.8 | 1.11 | 0.987 |
| pot-053-m | 1 | exacta validas | 1.13 | 7.0 | 1.10 | 0.988 |
| pot-053-m | 1 | inferida validas | 1.05 | 7.3 | 1.23 | 0.985 |
| pot-053-m | 0.5 | exacta todas | 1.11 | 9.8 | 1.11 | 0.987 |
| pot-053-m | 0.5 | exacta validas | 1.11 | 7.8 | 1.10 | 0.988 |
| pot-053-m | 0.5 | inferida validas | 1.06 | 8.2 | 1.20 | 0.987 |
| pot-053-m | 0.3 | exacta todas | 1.11 | 9.8 | 1.11 | 0.987 |
| pot-053-m | 0.3 | exacta validas | 1.11 | 8.3 | 1.10 | 0.987 |
| pot-053-m | 0.3 | inferida validas | 1.07 | 8.6 | 1.19 | 0.986 |

La serie "exacta todas" no depende del umbral (se repite).

## 3. Cobertura y fidelidad de la potencia total (energía traslacional por período, m g d)

| caso | σ (cm) | umbral | frac. válidas | exacta | exacta (válidas) | inferida (válidas) | cobertura | fidelidad | inferida / exacta |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pot-053-f | 0 | 1 | 0.47 | -19.38 | -9.09 | -4.44 | 0.47 | 0.49 | 0.23 |
| pot-053-f | 1.4e-4 | 1 | 0.47 | -19.38 | -9.12 | -4.37 | 0.47 | 0.48 | 0.23 |
| pot-053-f | 1.4e-4 | 0.5 | 0.66 | -19.38 | -15.26 | -11.68 | 0.79 | 0.77 | 0.60 |
| pot-053-f | 1.4e-4 | 0.3 | 0.74 | -19.38 | -17.56 | -15.27 | 0.91 | 0.87 | 0.79 |
| pot-053-m | 0 | 1 | 0.59 | 33.11 | 24.27 | 20.36 | 0.73 | 0.84 | 0.61 |
| pot-053-m | 1.4e-4 | 1 | 0.59 | 33.11 | 24.35 | 20.60 | 0.74 | 0.85 | 0.62 |
| pot-053-m | 1.4e-4 | 0.5 | 0.75 | 33.11 | 30.16 | 30.03 | 0.91 | 1.00 | 0.91 |
| pot-053-m | 1.4e-4 | 0.3 | 0.81 | 33.11 | 32.01 | 33.63 | 0.97 | 1.05 | 1.02 |

La fila σ = 0 (umbral 1) es el análisis anterior sin ruido; a σ = 1.4×10⁻⁴ cm el ruido cambia cobertura, fidelidad y cociente en ≤ 0.01: el límite de la inferencia es el umbral, no el ruido.

