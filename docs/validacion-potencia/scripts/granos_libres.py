"""Velocidad media a favor del flujo de los granos sin contacto durante ciclos enteros (opcional pedido 2026-12-18).
Segmentos de frames consecutivos con fuerza de contacto nula (grano-grano y grano-pared), dentro de una banda de y;
se recorta cada segmento a un número entero de ciclos (100 frames = 1 período).  uso: granos_libres.py caso"""
import sys, numpy as np, pandas as pd
caso = sys.argv[1]; root = '/data/manuel/granular/anal-unav'
Z = np.load(f'{root}/proc/{caso}.npz'); d_cm, g_cm = 0.5, 980.0; Tm = (d_cm / g_cm) ** 0.5; Vesc = d_cm / Tm
t = Z['t']; dt = np.median(np.diff(t)); nper = int(round(1 / (0.45175395 * dt)))     # frames por período (frecuencia reducida)
y = Z['y'].astype(float) * d_cm; vy = -Z['vy'].astype(float) * Vesc; x = Z['x'].astype(float) * d_cm
C = np.abs(Z['Cgg_x']) + np.abs(Z['Cgg_y']) + np.abs(Z['Cgw_x']) + np.abs(Z['Cgw_y'])
print(caso, 'frames', len(t), 'por período', nper, ' fracción de muestras con C == 0: %.3f' % np.nanmean(C == 0))
rows = []
for nom, ylo, yhi in (('y < -15 (aguas abajo)', -35.0, -15.0), ('-25 < y < -15', -25.0, -15.0), ('-15 < y < -5 (chorro)', -15.0, -5.0)):
    libre = (C == 0) & np.isfinite(y) & (y > ylo) & (y < yhi)
    for ncic in (1, 2):
        L = ncic * nper; vs = []; ns = 0
        for i in range(libre.shape[0]):
            a = libre[i]
            if not a.any(): continue
            d = np.diff(np.concatenate([[0], a.astype(int), [0]])); ini = np.where(d == 1)[0]; fin = np.where(d == -1)[0]
            for s, e in zip(ini, fin):
                n = (e - s) // L * L
                if n >= L: vs.append(vy[i, s:s + n].mean()); ns += 1
        vs = np.array(vs)
        rows.append(dict(banda=nom, ciclos_min=ncic, segmentos=len(vs), v_media=vs.mean() if len(vs) else np.nan, error=vs.std(ddof=1) / np.sqrt(len(vs)) if len(vs) > 1 else np.nan, desv=vs.std() if len(vs) else np.nan))
T = pd.DataFrame(rows); print(T.round(4).to_string(index=False))
T.insert(0, 'caso', caso); T.to_csv(f'/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido/granos_libres_{caso}.csv', index=False, float_format='%.5g')
