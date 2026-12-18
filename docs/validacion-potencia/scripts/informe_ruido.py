"""Genera ruido/RESULTADOS-RUIDO.md y copia los CSV (proc/ruido -> docs/validacion-potencia/ruido/csv/)."""
import pandas as pd, shutil, os, glob
R = '/data/manuel/granular/anal-unav/proc/ruido'; O = '/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido'
S = 's0.00014_r0_unif'; casos = ('pot-053-f', 'pot-053-m'); U = ('1', '0.5', '0.3')
for c in casos:
    for tag in (S, 's0_r0_unif'):
        d = f'{O}/csv/{c}_{tag}'; os.makedirs(d, exist_ok=True)
        for f in glob.glob(f'{R}/{c}_{tag}/*.csv') + glob.glob(f'{R}/{c}_{tag}/*.json'): shutil.copy(f, d)
md = ['# Reanálisis con ruido de posición (pedido de los coautores, 2026-12-09)\n',
 '**Casos:** `pot-053-f`, `pot-053-m` (D = 5.3 d). **Análisis:** el de siempre (2 kHz, Savitzky–Golay de 5.5 ms y orden 3, Coulomb con μ = 0.28, ROI del silo |x| ≤ 9.3 cm, −10 ≤ y ≤ 20 cm, 40 períodos), '
 'más ruido gaussiano de σ = 1.4×10⁻⁴ cm en cada coordenada de cada grano **y en la posición de la base** (antes del suavizado y del ajuste de la base), sin cuantización de píxel. '
 'Umbrales de deslizamiento: 1, 0.5 y 0.3 cm/s. Una semilla (0); las semillas 1 y 2 difieren en ≤ 0.01 en cobertura, fidelidad y cociente.\n',
 '**Convenciones.** El flujo va hacia −y: `F` = −C_y y `v` = −v_y, es decir, positivos a lo largo del flujo. `F` es la fuerza de contacto total (grano-grano + grano-pared) por unidad de masa, en cm/s²; `v` en cm/s. '
 'Las medias son sobre muestras (grano, cuadro) de los 40 períodos. Región de cada muestra por su posición exacta (las ocho regiones del informe). '
 '"Exacta (todas)" promedia todas las muestras; "exacta (válidas)" solo las que pasan el umbral; "inferida" siempre sobre las válidas.\n',
 '**Nota física.** En estas simulaciones `g` solo fija la carga normal sobre la base: los granos se mueven en un plano horizontal, sin caída libre. Por eso ⟨v⟩ bajo el orificio es ≈1 cm/s y no cientos.\n']
def ft(df, cols, fmts):
    return df[cols].to_markdown(index=False, floatfmt=fmts) if False else df[cols].to_string(index=False)
md.append('\n## 1. Fuerza media por región (cm/s², a lo largo del flujo)\n')
for c in casos:
    for u in U:
        D = pd.read_csv(f'{R}/{c}_{S}/fuerza_regiones_u{u}.csv', comment='#')
        md.append(f'\n**{c}, umbral {u} cm/s**\n\n| región | N medio | frac. válidas | exacta (todas) | exacta (válidas) | inferida (válidas) |\n|---|---:|---:|---:|---:|---:|')
        for _, r in D.iterrows():
            md.append(f'| {r.region} | {r.N_medio:.0f} | {r.frac_validas:.2f} | {r.F_exacta_todas:.1f} | {r.F_exacta_validas:.1f} | {r.F_inferida_validas:.1f} |')
md.append('\n## 2. Eje (|x| < 0.5 cm, bins de 0.5 cm en y)\n\nPerfiles completos en `csv/<caso>_s0.00014_r0/eje_u<umbral>.csv` (columnas: y, muestras, muestras válidas, F exacta todas/válidas, F inferida, ⟨v⟩ exacta e inferida) y en la figura `eje-ruido.png`. '
 'La fuerza cambia de signo (de positiva, aceleradora, a negativa, frenadora, al subir en y) en y ≈ 1.1 cm en ambos casos (exacta y inferida; ver abajo). '
 'Ajuste lineal sobre los 60 bins, F = (⟨v⟩ − v_D)/τ (los parámetros son del ajuste, no de un modelo):\n\n| caso | umbral | serie | y de cruce de F (cm) | τ (ms) | v_D (cm/s) | r |\n|---|---|---|---:|---:|---:|---:|')
A = pd.read_csv(f'{O}/eje_ajuste.csv')
for _, r in A.iterrows():
    md.append(f'| {r.caso} | {r.umbral:g} | {r.serie.replace("_", " ")} | {r.cruce_F_y} | {r.tau_ms:.1f} | {r.vD:.2f} | {r.r:.3f} |')
md.append('\nLa serie "exacta todas" no depende del umbral (se repite).\n\n## 3. Cobertura y fidelidad de la potencia total (energía traslacional por período, m g d)\n\n'
 '| caso | σ (cm) | umbral | frac. válidas | exacta | exacta (válidas) | inferida (válidas) | cobertura | fidelidad | inferida / exacta |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
for c in casos:
    for tag, sg in (('s0_r0_unif', '0'), (S, '1.4e-4')):
        D = pd.read_csv(f'{R}/{c}_{tag}/cobfid.csv', comment='#')
        for _, r in D.iterrows():
            if tag == 's0_r0_unif' and r.umbral != 1: continue
            md.append(f'| {c} | {sg} | {r.umbral:g} | {r.frac_validas:.2f} | {r.exacta:.2f} | {r.exacta_validas:.2f} | {r.inferida_validas:.2f} | {r.cobertura:.2f} | {r.fidelidad:.2f} | {r.inferida_sobre_exacta:.2f} |')
md.append('\nLa fila σ = 0 (umbral 1) es el análisis anterior sin ruido; a σ = 1.4×10⁻⁴ cm el ruido cambia cobertura, fidelidad y cociente en ≤ 0.01: el límite de la inferencia es el umbral, no el ruido.\n')
open(f'{O}/RESULTADOS-RUIDO.md', 'w').write('\n'.join(md) + '\n')
