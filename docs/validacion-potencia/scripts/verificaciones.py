"""Verificaciones del montaje de la cámara en un caso (090-f): signo de vB, velocidad suavizada, fuerza inferida contra la exacta y contra la exacta suavizada.
Todos los cuadros del simulador (UNIFORME por defecto; GRILLA=1 reproduce el muestreo anterior).  uso: verificaciones.py caso"""
import sys, os, re, numpy as np
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import emular_camara
from emular_camara import Camara, emular, emular_base
if not os.environ.get('GRILLA'): emular_camara.submuestrear = lambda t, fps: np.arange(len(t))
from comparar import analizar
from scipy.signal import savgol_filter
caso = sys.argv[1]; root = '/data/manuel/granular/anal-unav'; d_cm, g_cm = 0.5, 980.0; Tm = (d_cm / g_cm) ** 0.5
Z = np.load(f'{root}/proc/{caso}.npz'); t = Z['t']
cdir = f'{root}/casos/{caso}'; pf = [f for f in os.listdir(cdir) if f.startswith('p-')][0]; pin = open(f'{cdir}/{pf}', encoding='utf-8', errors='replace').read()
m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M); mu = float(m.group(7))
B = np.loadtxt(f'{cdir}/frames_walker/base_{caso}.dat', comments='#'); f_red = float(re.search(r'f = ([\d.eE+-]+)', open(f'{cdir}/frames_walker/base_{caso}.dat').read(2000)).group(1))
sim = {'t': t * Tm, 'x': Z['x'] * d_cm, 'y': Z['y'] * d_cm}; base = {'t': B[:, 2] * Tm, 'xB': B[:, 5] * d_cm}
tc, X, Y, idx = emular(sim, Camara(fps=2000, sigma=0.0, pixel=0.0, roi=(-9.3, 9.3, -10, 20)))
tB, xB = emular_base(base, idx, sigma=0.0)
inf = analizar(tc, X, Y, tB, xB, f0=f_red / Tm, mu=mu, eje_base='y', umbral=1.0); val = inf['valido'] & np.isfinite(X)
sel = lambda k: Z[k][:, idx].astype(np.float64)
Cy = (sel('Cgg_y') + sel('Cgw_y')) * g_cm; Cx = (sel('Cgg_x') + sel('Cgw_x')) * g_cm; Fby = sel('Fb_y') * g_cm; Vy = sel('vy') * d_cm / Tm
def corr(a, b, mk):
    mk = mk & np.isfinite(a) & np.isfinite(b); s, o = np.polyfit(b[mk], a[mk], 1); return 'n=%d pend=%.3f r=%.4f' % (mk.sum(), s, np.corrcoef(a[mk], b[mk])[0, 1])
vBv = inf['base']['vB'](tc)[None, :]
print('Fb_y exacta vs Coulomb(vB ajustada):', corr(Fby, -mu * g_cm * np.sign(inf['VY'] - vBv), val))
print('Fb_y exacta vs Coulomb(-vB)        :', corr(Fby, -mu * g_cm * np.sign(inf['VY'] + vBv), val))
print('VY SG vs vy exacta                 :', corr(inf['VY'], Vy, np.isfinite(inf['VY'])))
print('CY inferida vs Cy exacta           :', corr(inf['CY'], Cy, val))
Cys = np.full(Cy.shape, np.nan)
for i in range(Cy.shape[0]):
    ii = np.where(np.isfinite(Cy[i]) & np.isfinite(X[i]))[0]
    if len(ii) < 12: continue
    for tr in np.split(ii, np.where(np.diff(ii) > 1)[0] + 1):
        if len(tr) >= 12: Cys[i, tr] = savgol_filter(Cy[i, tr], 11, 3)
print('CY inferida vs Cy exacta suavizada :', corr(inf['CY'], Cys, val))
