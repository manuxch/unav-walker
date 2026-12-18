# Reanálisis con ruido de posición (pedido de los coautores, 2026-12-09)

**Casos:** `pot-053-f`, `pot-053-m` (D = 5.3 d). **Análisis:** el de siempre (2 kHz, Savitzky–Golay de 5.5 ms y orden 3, Coulomb con μ = 0.28, ROI del silo |x| ≤ 9.3 cm, −10 ≤ y ≤ 20 cm, 40 períodos), más ruido gaussiano de σ = 1.4×10⁻⁴ cm en cada coordenada de cada grano **y en la posición de la base** (antes del suavizado y del ajuste de la base), sin cuantización de píxel. Umbrales de deslizamiento: 1, 0.5 y 0.3 cm/s. Una semilla (0); las semillas 1 y 2 difieren en ≤ 0.01 en cobertura, fidelidad y cociente.

**Convenciones.** El flujo va hacia −y: `F` = −C_y y `v` = −v_y, es decir, positivos a lo largo del flujo. `F` es la fuerza de contacto total (grano-grano + grano-pared) por unidad de masa, en cm/s²; `v` en cm/s. Las medias son sobre muestras (grano, cuadro) de los 40 períodos. Región de cada muestra por su posición exacta (las ocho regiones del informe). "Exacta (todas)" promedia todas las muestras; "exacta (válidas)" solo las que pasan el umbral; "inferida" siempre sobre las válidas.

**Nota física.** En estas simulaciones `g` solo fija la carga normal sobre la base: los granos se mueven en un plano horizontal, sin caída libre. Por eso ⟨v⟩ bajo el orificio es ≈1 cm/s y no cientos.


## 1. Fuerza media por región (cm/s², a lo largo del flujo)


**pot-053-f, umbral 1 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 59 | 0.55 | -44.3 | -74.0 | -61.4 |
| costados | 429 | 0.44 | -72.5 | -86.0 | -69.0 |
| lecho bajo | 381 | 0.48 | -70.5 | -112.8 | -90.5 |
| lecho alto | 735 | 0.45 | -62.5 | -61.8 | -54.4 |
| chorro | 95 | 0.55 | 5.0 | 7.8 | 6.9 |
| aguas abajo | 35 | 0.54 | 0.5 | 0.4 | -0.2 |
| TOTAL | 1734 | 0.46 | -61.2 | -73.6 | -61.0 |

**pot-053-f, umbral 0.5 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 59 | 0.67 | -44.3 | -65.0 | -59.5 |
| costados | 429 | 0.65 | -72.5 | -87.1 | -77.5 |
| lecho bajo | 381 | 0.66 | -70.5 | -100.3 | -89.2 |
| lecho alto | 735 | 0.65 | -62.5 | -73.6 | -67.5 |
| chorro | 95 | 0.63 | 5.0 | 7.4 | 8.0 |
| aguas abajo | 35 | 0.62 | 0.5 | 0.4 | 1.2 |
| TOTAL | 1734 | 0.65 | -61.2 | -76.8 | -69.2 |

**pot-053-f, umbral 0.3 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 59 | 0.74 | -44.3 | -60.0 | -58.1 |
| costados | 429 | 0.74 | -72.5 | -87.1 | -82.8 |
| lecho bajo | 381 | 0.75 | -70.5 | -92.5 | -88.8 |
| lecho alto | 735 | 0.74 | -62.5 | -75.8 | -72.4 |
| chorro | 95 | 0.67 | 5.0 | 7.2 | 8.7 |
| aguas abajo | 35 | 0.66 | 0.5 | 0.4 | 2.1 |
| TOTAL | 1734 | 0.74 | -61.2 | -76.2 | -72.7 |

**pot-053-m, umbral 1 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 58 | 0.61 | -55.5 | -91.3 | -86.2 |
| costados | 426 | 0.55 | -106.8 | -162.0 | -149.5 |
| lecho bajo | 389 | 0.56 | -97.3 | -161.9 | -151.6 |
| lecho alto | 760 | 0.60 | -97.9 | -138.0 | -136.7 |
| chorro | 86 | 0.55 | 5.2 | 8.3 | 7.9 |
| aguas abajo | 31 | 0.54 | 0.2 | 0.0 | -0.7 |
| TOTAL | 1750 | 0.58 | -91.7 | -138.0 | -132.1 |

**pot-053-m, umbral 0.5 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 58 | 0.75 | -55.5 | -76.1 | -74.5 |
| costados | 426 | 0.72 | -106.8 | -137.9 | -130.2 |
| lecho bajo | 389 | 0.74 | -97.3 | -131.8 | -127.6 |
| lecho alto | 760 | 0.76 | -97.9 | -121.7 | -120.1 |
| chorro | 86 | 0.63 | 5.2 | 7.4 | 8.1 |
| aguas abajo | 31 | 0.62 | 0.2 | 0.0 | 0.7 |
| TOTAL | 1750 | 0.74 | -91.7 | -119.0 | -115.5 |

**pot-053-m, umbral 0.3 cm/s**

| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |
|---|---:|---:|---:|---:|---:|
| cuña | 58 | 0.81 | -55.5 | -70.1 | -69.9 |
| costados | 426 | 0.80 | -106.8 | -130.2 | -126.2 |
| lecho bajo | 389 | 0.81 | -97.3 | -121.5 | -119.8 |
| lecho alto | 760 | 0.83 | -97.9 | -115.2 | -114.5 |
| chorro | 86 | 0.68 | 5.2 | 7.1 | 8.5 |
| aguas abajo | 31 | 0.66 | 0.2 | 0.0 | 1.6 |
| TOTAL | 1750 | 0.81 | -91.7 | -112.0 | -110.3 |

## 2. Eje (|x| < 0.5 cm, bins de 0.5 cm en y)

Perfiles completos en `csv/<caso>_s0.00014_r0/eje_u<umbral>.csv` (columnas: y, muestras, muestras válidas, F exacta todas/válidas, F inferida, ⟨v⟩ exacta e inferida) y en la figura `eje-ruido.png`. La fuerza cambia de signo (de positiva, aceleradora, a negativa, frenadora, al subir en y) en y ≈ 1.1 cm en ambos casos (exacta y inferida; ver abajo). Ajuste lineal sobre los 60 bins, F = (⟨v⟩ − v_D)/τ (los parámetros son del ajuste, no de un modelo):

| caso | umbral | serie | y de cruce de F (cm) | τ (ms) | v_D (cm/s) | r |
|---|---|---|---:|---:|---:|---:|
| pot-053-f | 1 | exacta todas | 1.13 | 15.6 | 1.19 | 0.982 |
| pot-053-f | 1 | exacta validas | 1.17 | 13.5 | 1.18 | 0.935 |
| pot-053-f | 1 | inferida validas | 1.12 | 15.6 | 1.19 | 0.932 |
| pot-053-f | 0.5 | exacta todas | 1.13 | 15.6 | 1.19 | 0.982 |
| pot-053-f | 0.5 | exacta validas | 1.16 | 12.3 | 1.18 | 0.967 |
| pot-053-f | 0.5 | inferida validas | 1.18 | 13.3 | 1.17 | 0.966 |
| pot-053-f | 0.3 | exacta todas | 1.13 | 15.6 | 1.19 | 0.982 |
| pot-053-f | 0.3 | exacta validas | 1.17 | 12.3 | 1.18 | 0.979 |
| pot-053-f | 0.3 | inferida validas | 1.18 | 12.7 | 1.16 | 0.977 |
| pot-053-m | 1 | exacta todas | 1.12 | 9.9 | 1.11 | 0.987 |
| pot-053-m | 1 | exacta validas | 1.15 | 6.8 | 1.11 | 0.986 |
| pot-053-m | 1 | inferida validas | 1.14 | 7.0 | 1.11 | 0.987 |
| pot-053-m | 0.5 | exacta todas | 1.12 | 9.9 | 1.11 | 0.987 |
| pot-053-m | 0.5 | exacta validas | 1.12 | 7.8 | 1.11 | 0.987 |
| pot-053-m | 0.5 | inferida validas | 1.12 | 7.9 | 1.10 | 0.988 |
| pot-053-m | 0.3 | exacta todas | 1.12 | 9.9 | 1.11 | 0.987 |
| pot-053-m | 0.3 | exacta validas | 1.12 | 8.3 | 1.11 | 0.987 |
| pot-053-m | 0.3 | inferida validas | 1.12 | 8.3 | 1.10 | 0.988 |

La serie "exacta todas" no depende del umbral (se repite).

## 3. Cobertura y fidelidad de la potencia total (energía traslacional por período, m g d)

| caso | σ (cm) | umbral | frac. válidas | exacta | exacta (válidas) | inferida (válidas) | cobertura | fidelidad | inferida / exacta |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pot-053-f | 0 | 1 | 0.46 | -19.62 | -9.28 | -5.86 | 0.47 | 0.63 | 0.30 |
| pot-053-f | 1.4e-4 | 1 | 0.46 | -19.62 | -9.31 | -5.79 | 0.47 | 0.62 | 0.30 |
| pot-053-f | 1.4e-4 | 0.5 | 0.65 | -19.62 | -15.25 | -13.90 | 0.78 | 0.91 | 0.71 |
| pot-053-f | 1.4e-4 | 0.3 | 0.74 | -19.62 | -17.63 | -18.39 | 0.90 | 1.04 | 0.94 |
| pot-053-m | 0 | 1 | 0.58 | 32.98 | 23.94 | 18.44 | 0.73 | 0.77 | 0.56 |
| pot-053-m | 1.4e-4 | 1 | 0.58 | 32.98 | 23.97 | 18.56 | 0.73 | 0.77 | 0.56 |
| pot-053-m | 1.4e-4 | 0.5 | 0.74 | 32.98 | 29.89 | 25.33 | 0.91 | 0.85 | 0.77 |
| pot-053-m | 1.4e-4 | 0.3 | 0.81 | 32.98 | 31.81 | 28.08 | 0.96 | 0.88 | 0.85 |

La fila σ = 0 (umbral 1) es el análisis anterior sin ruido; a σ = 1.4×10⁻⁴ cm el ruido cambia cobertura, fidelidad y cociente en ≤ 0.01: el límite de la inferencia es el umbral, no el ruido.

