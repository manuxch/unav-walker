import sys, numpy as np
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
from emular_camara import Camara, emular
from inferir_fuerzas import derivar
root = '/data/manuel/granular/anal-unav'; d_cm, g_cm = 0.5, 980.0; Tm = (d_cm / g_cm) ** 0.5; Vesc = d_cm / Tm
Z = np.load(f'{root}/proc/pot-053-f.npz'); t = Z['t']
sim = {'t': t * Tm, 'x': Z['x'] * d_cm, 'y': Z['y'] * d_cm}
tc, X, Y, idx = emular(sim, Camara(fps=2000, sigma=0.0, pixel=0.0, roi=(-9.3, 9.3, -10.0, 20.0), semilla=0))
print('dt cámara = %.4g s, pasos de sim entre frames: %s' % (np.median(np.diff(tc)), np.unique(np.diff(idx))[:5]))
d = derivar(X, Y, np.median(np.diff(tc)), 5.5)
ex = -Z['vy'][:, idx].astype(float) * Vesc; inf = -d['VY']
m = np.isfinite(inf) & np.isfinite(ex)
print('toda la ROI: media exacta %.4f inferida %.4f dif %+.4f (n=%d)' % (ex[m].mean(), inf[m].mean(), (inf - ex)[m].mean(), m.sum()))
# retardo: inf(n) frente a ex(n), ex(n+1), ex(n-1) en la misma pista
for sh in (-1, 0, 1):
    a = np.roll(ex, -sh, axis=1); mm = m & np.isfinite(a); mm[:, :2] = False; mm[:, -2:] = False
    print('shift %+d frame: rms(inf - ex_shift) = %.4f' % (sh, np.sqrt(np.mean((inf - a)[mm] ** 2))))
# derivada por diferencias finitas de las posiciones exactas contra la velocidad almacenada, un paso de simulación
yy = Z['y'].astype(float) * d_cm
dv = (-(yy[:, 1:] - yy[:, :-1]) / (np.diff(t) * Tm))[:, :]                # derivada hacia adelante entre frames de la npz (T/100)
exa = -Z['vy'].astype(float) * Vesc
for lab, a in (('v(n)', exa[:, :-1]), ('v(n+1)', exa[:, 1:]), ('(v(n)+v(n+1))/2', .5 * (exa[:, :-1] + exa[:, 1:]))):
    mm = np.isfinite(dv) & np.isfinite(a); print('npz T/100: (y_{n+1}-y_n)/dt vs %-16s rms dif %.4f  media dif %+.5f' % (lab, np.sqrt(np.mean((dv - a)[mm] ** 2)), (dv - a)[mm].mean()))
