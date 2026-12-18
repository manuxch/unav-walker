"""Diagnóstico: velocidad media a favor del flujo exacta vs inferida (SG) en granos libres del chorro, con y sin ruido.
uso: sesgo_velocidad.py caso"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import emular_camara
from emular_camara import Camara, emular
import os
if os.environ.get('UNIFORME'): emular_camara.submuestrear = lambda t, fps: np.arange(len(t))
from inferir_fuerzas import derivar
caso = sys.argv[1]; root = '/data/manuel/granular/anal-unav'; d_cm, g_cm = 0.5, 980.0; Tm = (d_cm / g_cm) ** 0.5; Vesc = d_cm / Tm
Z = np.load(f'{root}/proc/{caso}.npz'); t = Z['t']
sim = {'t': t * Tm, 'x': Z['x'] * d_cm, 'y': Z['y'] * d_cm}
for sigma in (1.4e-4,):
    roi = (-9.3, 9.3, -10.0, 20.0)
    tc, X, Y, idx = emular(sim, Camara(fps=2000, sigma=sigma, pixel=0.0, roi=roi, semilla=0))
    d = derivar(X, Y, np.median(np.diff(tc)), 5.5)
    ex = -Z['vy'][:, idx].astype(float) * Vesc; inf = -d['VY']
    C = (np.abs(Z['Cgg_x']) + np.abs(Z['Cgg_y']) + np.abs(Z['Cgw_x']) + np.abs(Z['Cgw_y']))[:, idx]
    yy = Y if sigma == 0 else None
    ye = (Z['y'][:, idx] * d_cm).astype(float)
    for nom, lo, hi in (('-10<y<-5', -10, -5), ('-10<y<0', -10, 0), ('y>5', 5, 20)):
        for lab, mk in (('todos', np.isfinite(ex)), ('libres (C=0)', C == 0)):
            m = np.isfinite(X) & np.isfinite(inf) & (ye > lo) & (ye < hi) & mk
            print('sigma=%-7g %-9s %-13s n=%7d  v_exacta=%.4f  v_inferida=%.4f  dif=%+.4f' % (sigma, nom, lab, m.sum(), ex[m].mean(), inf[m].mean(), inf[m].mean() - ex[m].mean()))
