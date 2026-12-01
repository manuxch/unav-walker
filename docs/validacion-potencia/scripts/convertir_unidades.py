"""Convierte las tablas de la guía (unidades reducidas) a unidades experimentales.

uso: convertir_unidades.py <dir_tablas> <caso> <dir_salida> [d_cm=0.5] [g_cm=980]

Lee <dir_tablas>/<caso>/{granos,base,contactos,celdas,flujo}_<caso>.dat[.gz] y escribe, con los mismos nombres
y columnas, <dir_salida>/<caso>/. Unidades de salida (CGS, como en el análisis de vídeo):
  longitud cm, tiempo s, velocidad cm/s, velocidad angular 1/s,
  fuerza y aceleración POR UNIDAD DE MASA (cm/s^2), torque por unidad de masa (cm^2/s^2),
  potencia por unidad de masa (cm^2/s^3).
Para fuerzas y potencias absolutas, multiplicar por la masa del grano (m = 0.21 g: dyn y erg/s).
Las columnas sin dimensión (índices, fase, normales, conteos) no cambian. Se lee en bloques: no carga las tablas enteras.
"""
import sys, os, gzip, re
import numpy as np
import pandas as pd

TAB, CASO, SAL = sys.argv[1], sys.argv[2], sys.argv[3]
D = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
G = float(sys.argv[5]) if len(sys.argv) > 5 else 980.0
T = (D / G) ** 0.5
ESC = {'1': 1.0, 'L': D, 'T': T, 'V': D / T, 'W': 1 / T, 'A': D / T**2, 'K': D**2 / T**2, 'P': D**2 / T**3}
UNI = {'1': '', 'L': 'cm', 'T': 's', 'V': 'cm/s', 'W': '1/s', 'A': 'cm/s^2', 'K': 'cm^2/s^2', 'P': 'cm^2/s^3'}

def cls(spec):
    return dict((c, k) for k, v in spec.items() for c in v.split())
POT = 'P_tr_gg P_tr_gw P_rot P_lin P_piv P_par T_in D_gg D_gw'
CLASES = {
 'granos': cls({'T': 't', 'L': 'x y', 'V': 'vx vy', 'W': 'w', 'A': 'Fbx Fby Cgx Cgy Cwx Cwy', 'K': 'tau_piv tau_c', 'P': POT}),
 'base': cls({'T': 't', 'L': 'xB', 'V': 'vB', 'A': 'aB'}),
 'contactos': cls({'L': 'px py', 'A': 'Fn Ft'}),
 'celdas': cls({'P': 'sum_Cv sum_Fbv sum_D P_rot P_piv P_par T_in D_gg D_gw', 'A': 'sum_Cx sum_Cy', 'V': 'sum_vx sum_vy', 'L': 'xc yc'}),
 'flujo': cls({'P': 'sum_T sum_D sum_Wpar'}),
}
ENTEROS = {'frame', 'periodo', 'gID', 'z_gg', 'z_gw', 'idA', 'idB', 'ix', 'iy', 'bin', 'desde', 'hacia'}

def abrir(ruta, modo):
    return gzip.open(ruta, modo + 't', compresslevel=6) if ruta.endswith('.gz') else open(ruta, modo)

def cabecera(ruta):
    cab, cols = [], None
    with abrir(ruta, 'r') as fh:
        for l in fh:
            if not l.startswith('#'): break
            if l.lstrip('# ').startswith('columnas:'): cols = l.split(':', 1)[1].split()
            else: cab.append(l.rstrip('\n'))
    return cab, cols

def cab_nueva(cab, cls_):
    """Reescribe las líneas de la cabecera que llevan unidades reducidas."""
    sal = []
    for l in cab:
        k = l[1:].split('=', 1)[0].strip()
        v = l.split('=', 1)[1].strip() if '=' in l else ''
        if k == 'unidades':
            sal.append(f'# unidades = experimentales (CGS): longitud cm, tiempo s, velocidad cm/s, velocidad angular 1/s; fuerza y aceleración por unidad de masa (cm/s^2), '
                       f'torque por unidad de masa (cm^2/s^2), potencia por unidad de masa (cm^2/s^3); multiplicar por la masa del grano para magnitudes absolutas')
            sal.append('# unidades_de_la_cabecera = dt en s, f en Hz, radio_silo y radio_orificio en cm; Gamma, rho, phi, mu y restitucion sin dimensión')
            sal.append(f'# escalas = d = {D} cm, g = {G} cm/s^2, tiempo reducido sqrt(d/g) = {T:.9g} s (reducido -> experimental: L x {D}, T x {T:.9g}, V x {D/T:.9g}, A x {D/T**2:.9g}, K x {D**2/T**2:.9g}, P x {D**2/T**3:.9g})')
        elif k == 'dt': sal.append(f'# dt = {float(v) * T:.9g}')
        elif k == 'f': sal.append(f'# f = {float(v) / T:.9g}')
        elif k in ('radio_silo', 'radio_orificio'): sal.append(f'# {k} = {float(v) * D:.9g}')
        elif k == 'region_guardada':
            sal.append('# region_guardada = ' + re.sub(r'(-?\d+\.?\d*) d\b', lambda m: f'{float(m.group(1)) * D:.4g} cm', v))
        else: sal.append(l)
    return sal

for nom, cl in CLASES.items():
    rin = next(f'{TAB}/{CASO}/{nom}_{CASO}.dat{s}' for s in ('.gz', '') if os.path.exists(f'{TAB}/{CASO}/{nom}_{CASO}.dat{s}'))
    rout = f'{SAL}/{CASO}/' + os.path.basename(rin); os.makedirs(f'{SAL}/{CASO}', exist_ok=True)
    cab, cols = cabecera(rin)
    fac = np.array([ESC[cl.get(c, '1')] for c in cols])
    dtype = {i: (np.int64 if c in ENTEROS else np.float64) for i, c in enumerate(cols)}
    asoc = ', '.join(f'{c} [{UNI[cl[c]]}]' for c in cols if c in cl)
    n = 0
    with abrir(rout, 'w') as fo:
        fo.write('\n'.join(cab_nueva(cab, cl)) + f'\n# unidades_por_columna: {asoc}\n# columnas: {" ".join(cols)}\n')
        for ch in pd.read_csv(rin, sep=r'\s+', comment='#', header=None, dtype=dtype, chunksize=1_000_000):
            for i, c in enumerate(cols):
                if fac[i] != 1.0: ch[i] = ch[i] * fac[i]
            ch.to_csv(fo, sep=' ', header=False, index=False, float_format='%.9g'); n += len(ch)
    print(f'{CASO} {nom}: {n} filas -> {rout}', flush=True)
