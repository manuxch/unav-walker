# Tablas de la validación de la potencia de contacto (tanda `pot-*`)

Nueve casos, uno por directorio. `corridas.csv` resume los parámetros, la procedencia (git, hash de parámetros) y el estado del registro de cada uno. Texto plano separado por espacios; cabecera con líneas `# clave = valor` y una línea `# columnas: ...`. Los archivos `.gz` se leen con `io_sim_gz.py` (envuelve `io_sim.py` del paquete `analisis_sintetico`) o con `pandas.read_csv(comment='#', sep=r'\s+')` (la línea de columnas hay que pasarla como `names`).

## Unidades
Reducidas: diámetro de grano `d` = 1, masa `m` = 1, `g` = 1, tiempo `sqrt(d/g)`. Con `d` = 5 mm y `m` = 0.21 g:

| magnitud | unidad reducida | valor |
|---|---|---|
| longitud | d | 0.5 cm |
| tiempo | sqrt(d/g) | 22.59 ms |
| velocidad | sqrt(g d) | 22.14 cm/s |
| fuerza | m g | 2.06 mN |
| energía | m g d | 1.03e-5 J |
| potencia | m g sqrt(g d) | 456 µW |

Un período de la excitación es T = 1/f = 2.2136 (50 ms); un cuadro son 5 pasos de integración (T/100 = 0.5 ms, 2000 fps).

## Convenciones
- Orificio en `y = 0`, silo en `y > 0`, flujo hacia `-y`; la base vibra a lo largo de `y`. Las paredes del silo están en `x = ±18.6`.
- `fase` = ω t módulo 2π (rad); `periodo` = floor(f t).
- La base: `xB`, `vB`, `aB` en el eje `y` del simulador, con `xB = -MovBase.x` y `aB = -Γ g [ρ sin(ω t) + (1-ρ) sin(2 ω t + φ)]`. Un ajuste biarmónico de `xB` da φ + π; con la fase en la convención del PRL (desplazamiento a lo largo del flujo), φ = 1.79.
- Las fuerzas, torques y potencias por grano son medias sobre los pasos previos al cuadro; la posición, el ángulo y las velocidades son los del cuadro.
- Contacto entre A y B: la normal `n` va de A a B, `t = (ny, -nx)`; la fuerza sobre B es `Fn n + Ft t` y sobre A la opuesta. Las paredes se escriben como B con `idB` = -100 (la normal está invertida respecto de la salida original; `Fn` y `Ft` no cambian).

## Tablas
**`granos_<caso>.dat.gz`** (≈ 7 millones de filas). Granos cuyo centro está en el ROI (`|x| ≤ 18.6`, `-20 ≤ y ≤ 40`, en `d`), los 4000 cuadros del registro (40 períodos).
`frame t fase periodo gID x y vx vy w Fbx Fby tau_piv Cgx Cgy Cwx Cwy tau_c z_gg z_gw` más, al final, la potencia exacta por grano: `P_tr_gg P_tr_gw P_rot P_lin P_piv P_par T_in D_gg D_gw`.
`Cg*`/`Cw*`: fuerza de contacto con granos/paredes; `Fb*`, `tau_piv`: fricción de Karnopp y pivoteo; `z_*`: contactos activos. Por grano: `P_tr_gg + P_tr_gw + P_rot = T_in - D_gg - D_gw + P_par`.

**`base_<caso>.dat`**: `frame t xB vB aB fase periodo`, un cuadro por fila (mismos cuadros que la tabla anterior).

**`contactos_<caso>.dat.gz`**: `frame idA idB px py nx ny Fn Ft`. Contactos con punto de contacto en el ROI, **solo los primeros 20 períodos** (2000 cuadros).

**`celdas_<caso>.dat.gz`** (referencia exacta, todo el sistema y todo el registro): celdas de lado 1 `d`, 40 bines de fase sobre dos períodos (respuesta de período 2). Columnas `ix iy bin n sum_Cv sum_Fbv sum_Cx sum_Cy sum_vx sum_vy sum_D fase2 xc yc P_rot P_piv P_par T_in D_gg D_gw`. **Cada valor es la suma sobre los granos de la celda del promedio temporal en el bin** (no la suma sobre muestras): `n` es el número medio de granos; dividir por `n` da la media por grano. `sum_Cv` = `P_tr_gg + P_tr_gw`, `sum_Fbv` = `P_lin`, `sum_D` = `D_gg + D_gw`.

**`flujo_<caso>.dat`**: `bin fase2 desde hacia sum_T sum_D sum_Wpar`, por bin de fase. Regiones: 0 paredes (solo `desde` = 0), 1 cuña (altura 2r frente al orificio), 2 costados (a menos de 5 `d` de las paredes), 3 lecho bajo (`y ≤ 15`), 4 lecho alto, 5 chorro (`-15 < y < 0`), 6 aguas abajo (`-25 ≤ y < -15`), 7 fuera (`y < -25`). `sum_T`: potencia neta de la región `desde` a la `hacia` por contactos grano-grano (antisimétrica; solo se listan `desde ≤ hacia`); `sum_D`: disipación de los contactos entre ambas (con `desde` = 0, grano-pared, y el grano en `hacia`); `sum_Wpar`: trabajo de las paredes sobre los granos de `hacia`.

## Datos crudos
Todos los archivos de salida del simulador de cada caso (por cuadro: `.ve`, `.fz`, `.sxy` con tensores, `fc_*` con todos los contactos; más `energy_*`, `potencia_*`, parámetros y salida estándar) están en `resultados/pot-*.tar` (2.5–3.3 GB cada uno). Las tablas de este directorio son una conversión de esos archivos (`convertir_tablas.py`); `test_tablas.py` comprueba que las reproducen.
