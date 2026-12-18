"""Validación de la potencia de contacto inferida (emulación de cámara, sin ruido) contra la exacta.
uso: validar.py caso [roi xmin,xmax,ymin,ymax en cm]"""
import sys, os, re, json
import numpy as np
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import emular_camara
from emular_camara import Camara, emular, emular_base
# Todos los cuadros del simulador (ya a 2000 fps exactos). submuestrear() del paquete descarta 4-6 % de los cuadros y deja un paso no uniforme
# (GRILLA=1 reproduce el análisis anterior, con ese defecto).
if not os.environ.get('GRILLA'): emular_camara.submuestrear = lambda t, fps: np.arange(len(t))
from comparar import analizar, comparar_celdas
from mapas import malla, promedio_celdas, ventana_fase, VENTANAS_ESTANDAR
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

caso = sys.argv[1]
roi = tuple(float(v) for v in (sys.argv[2].split(',') if len(sys.argv) > 2 else (-14, 14, -10, 20)))
umbral = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0   # cm/s; la guía usa 1
root = '/data/manuel/granular/anal-unav'
out = f'{root}/proc/{caso}' + ('' if umbral == 1.0 else f'_umbral{umbral:g}'); os.makedirs(out, exist_ok=True)
d_cm, g_cm = 0.5, 980.0
Tm = (d_cm / g_cm) ** 0.5
Fesc = g_cm; Pesc = g_cm * d_cm / Tm          # por unidad de masa: cm/s2 y cm2/s3
Z = np.load(f'{root}/proc/{caso}.npz')
cdir = f'{root}/casos/{caso}'
pf = [f for f in os.listdir(cdir) if f.startswith('p-')][0]
pin = open(f'{cdir}/{pf}', encoding='utf-8', errors='replace').read()
par = lambda k: float(re.search(r'^%s:\s*([\d.eE+-]+)' % k, pin, re.M).group(1))
r_out, R, fuera_y = par('radio_out_silo'), par('radio_silo'), par('reg_fuera_y')
m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M)
mu_d = float(m.group(7))
mov = bool(re.search(r'^paredes_moviles:\s*T', pin, re.M))
t = Z['t']
B = np.loadtxt(f'{cdir}/frames_walker/base_{caso}.dat', comments='#')
assert np.allclose(B[:, 2], t)
f_red = float(re.search(r'f = ([\d.eE+-]+)', open(f'{cdir}/frames_walker/base_{caso}.dat').read(2000)).group(1))
T = 1 / f_red; f0 = f_red / Tm
sim = {'t': t * Tm, 'fase': B[:, 3] / (2 * np.pi), 'x': Z['x'] * d_cm, 'y': Z['y'] * d_cm}
base = {'t': B[:, 2] * Tm, 'xB': B[:, 5] * d_cm, 'vB': B[:, 6] * d_cm / Tm, 'aB': B[:, 7] * d_cm / Tm**2}
cam = Camara(fps=2000, sigma=0.0, pixel=0.0, roi=roi)
tc, X, Y, idx = emular(sim, cam)
tB, xB = emular_base(base, idx, sigma=0.0)
inf = analizar(tc, X, Y, tB, xB, f0=f0, mu=mu_d, eje_base='y', umbral=umbral)
bf = inf['base']
# convención del PRL: la fase se define con el desplazamiento de la base a lo largo del flujo (-y) -> fase + 1/2
inf['fase'] = (inf['fase'] + 0.5) % 1.0
sel = lambda k: Z[k][:, idx].astype(np.float64)
Ptr = (sel('P_tr_gg') + sel('P_tr_gw')) * Pesc
Cx = (sel('Cgg_x') + sel('Cgw_x')) * Fesc; Cy = (sel('Cgg_y') + sel('Cgw_y')) * Fesc
val = inf['valido'] & np.isfinite(X); Pinf = inf['P']
inroi = np.isfinite(X); nfr = X.shape[1]

def stat(a, b, mk):
    mk = mk & np.isfinite(a) & np.isfinite(b); s, o = np.polyfit(b[mk], a[mk], 1)
    return dict(n=int(mk.sum()), pendiente=float(s), ordenada=float(o), r=float(np.corrcoef(a[mk], b[mk])[0, 1]))
S = dict(caso=caso, paredes_moviles=mov, roi_cm=roi, gamma=float(bf['gamma'] / g_cm), rho=float(bf['rho']), phi_ajuste=float(bf['phi']), phi_prl=float((bf['phi'] - np.pi) % (2 * np.pi)),
         frames=int(nfr), frac_deslizando=float(val.sum() / inroi.sum()),
         CY=stat(inf['CY'], Cy, val), P_vs_Ptr=stat(Pinf, Ptr, val))

# regiones por posición exacta (mismas definiciones que el simulador, valores por defecto)
xr = Z['x'][:, idx].astype(np.float64); yr = Z['y'][:, idx].astype(np.float64)
ok = np.isfinite(xr); reg = np.full(xr.shape, -1)
reg[ok & (yr < fuera_y)] = 7
reg[ok & (yr >= fuera_y) & (yr < -15)] = 6
reg[ok & (yr >= -15) & (yr < 0)] = 5
sup = ok & (yr >= 0); cu = sup & (yr <= 2 * r_out) & (np.abs(xr) <= r_out + yr); reg[cu] = 1
rest = sup & ~cu; lat = rest & (np.abs(xr) > R - 5.0); reg[lat] = 2
rest2 = rest & ~lat; reg[rest2 & (yr <= 15)] = 3; reg[rest2 & (yr > 15)] = 4
nombres = {1: 'cuña', 2: 'costados', 3: 'lecho bajo', 4: 'lecho alto', 5: 'chorro', 6: 'aguas abajo', 7: 'fuera'}
# conversión a energía por período en m g d: P(cm2/s3 por masa) -> / Pesc * T
to_E = T / Pesc
rows = []
for rr, nom in nombres.items():
    mi = inroi & (reg == rr)
    if mi.sum() == 0: continue
    mv = mi & val
    N = mi.sum() / nfr
    ex = np.nansum(np.where(mi, Ptr, 0)) / nfr
    exv = np.nansum(np.where(mv, Ptr, 0)) / nfr
    iv = np.nansum(np.where(mv, Pinf, 0)) / nfr
    ext = np.nansum(np.where(mv, Pinf, 0)) / max(mv.sum(), 1) * N
    rows.append([nom, N, mv.sum() / nfr / N, ex * to_E, exv * to_E, iv * to_E, ext * to_E])
tot = ['TOTAL'] + [sum(r[i] for r in rows) for i in (1,)] + [np.nan] + [sum(r[i] for r in rows) for i in (3, 4, 5, 6)]
with open(f'{out}/regiones.csv', 'w') as fh:
    fh.write('# energía de contacto traslacional por período, m g d, suma sobre los granos de la región dentro del ROI %s cm\n' % (roi,))
    fh.write('region,N_medio,frac_deslizando,exacta,exacta_solo_desl,inferida_desl,inferida_extrapolada\n')
    for r in rows + [tot]:
        fh.write(','.join([r[0]] + ['%.6g' % v for v in r[1:]]) + '\n')
S['regiones'] = {r[0]: dict(N=r[1], f_desl=r[2], exacta=r[3], exacta_desl=r[4], inf_desl=r[5], inf_extrap=r[6]) for r in rows + [tot]}

# fase (40 bines = 2 períodos)
ph = inf['fase']; kc = np.concatenate([[0], np.cumsum(np.diff(ph) < -0.5)])
ib = (((kc % 2) + ph) * 20).astype(int).clip(0, 39)
tab = np.zeros((40, 6))
for b in range(40):
    fm = ib == b; nn = fm.sum()
    mm = inroi[:, fm]; mv = (inroi & val)[:, fm]
    tab[b] = [b, (b + 0.5) / 20, nn, np.nansum(np.where(mm, Ptr[:, fm], 0)) / nn * to_E, np.nansum(np.where(mv, Ptr[:, fm], 0)) / nn * to_E,
              np.nansum(np.where(mv, Pinf[:, fm], 0)) / nn * to_E]
with open(f'{out}/fase40.csv', 'w') as fh:
    fh.write('# energía de contacto traslacional por período (m g d), total en el ROI, por bin de fase de 2 períodos (período 2 del ciclo)\n')
    fh.write('bin,fase2,n_frames,exacta,exacta_solo_desl,inferida_desl\n')
    for r in tab: fh.write('%d,%.4f,%d,%.6g,%.6g,%.6g\n' % tuple(r))
S['fase40'] = dict(r=float(np.corrcoef(tab[:, 4], tab[:, 5])[0, 1]), pendiente=float(np.polyfit(tab[:, 4], tab[:, 5], 1)[0]))

# celda a celda (paquete del coautor), referencia = P_tr
bx, by = malla(roi[0], roi[1], roi[2], roi[3], 0.5)
exa = {'X': X, 'Y': Y, 'P': Ptr}
plegado = np.abs(tab[:20, 3]) + np.abs(tab[20:, 3])
cbin = int(np.argmax(plegado)); fc_ = (cbin + 0.5) / 20
vent = dict(VENTANAS_ESTANDAR); vent['evento'] = ((fc_ - 0.075) % 1.0, (fc_ + 0.075) % 1.0)
S['ventana_evento'] = vent['evento']
fil = comparar_celdas(inf, exa, bx, by, vent)
S['celdas'] = fil
with open(f'{out}/celdas_ventanas.csv', 'w') as fh:
    fh.write('ventana,pendiente,ordenada,r,rms,escala,sesgo_solo_desl,celdas\n')
    for f in fil: fh.write('%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d\n' % (f['ventana'], f['pendiente'], f['ordenada'], f['r'], f['rms'], f['escala'], f['sesgo_solo_deslizamiento'], f['celdas']))

# figura: mapas de la ventana de compresión y curva de fase
F = np.broadcast_to(inf['fase'][None, :], Pinf.shape)
fig, ax = plt.subplots(1, 3, figsize=(16, 4.8), layout='constrained')
w = ventana_fase(F, *vent['evento']) & val
Pi, _ = promedio_celdas(X, Y, Pinf, w, bx, by, 30); Pe, _ = promedio_celdas(X, Y, Ptr, w, bx, by, 30)
lim = np.nanpercentile(np.abs(Pe), 95)
for a, P, tit in ((ax[0], Pe, 'exacta'), (ax[1], Pi, 'inferida')):
    im = a.pcolormesh(bx, by, P, cmap='RdBu_r', vmin=-lim, vmax=lim); a.set_aspect('equal'); a.set_title(f'{caso}: potencia {tit} (fase %.2f–%.2f)' % vent['evento']); plt.colorbar(im, ax=a, fraction=0.04)
    a.set_xlabel('x (cm)'); a.set_ylabel('y (cm)')
ax[2].plot(tab[:, 1], tab[:, 3], 'k-', label='exacta (todos)'); ax[2].plot(tab[:, 1], tab[:, 4], 'b-', label='exacta (solo deslizando)'); ax[2].plot(tab[:, 1], tab[:, 5], 'r--', label='inferida')
ax[2].set_xlabel('fase (períodos)'); ax[2].set_ylabel('potencia en el ROI (m g d / período)'); ax[2].legend(fontsize=8)
fig.savefig(f'{out}/comparacion.png', dpi=120); plt.close(fig)
json.dump(S, open(f'{out}/resumen.json', 'w'), indent=1, default=float)
tg = S['regiones']['TOTAL']
print('%-10s desl=%.3f  r(P)=%.3f pend=%.3f | total m g d/per: exacta=%.2f ex_desl=%.2f inf_desl=%.2f inf_extrap=%.2f | inf/ex_desl=%.3f inf_extrap/ex=%.3f | fase40 r=%.3f' % (
    caso, S['frac_deslizando'], S['P_vs_Ptr']['r'], S['P_vs_Ptr']['pendiente'], tg['exacta'], tg['exacta_desl'], tg['inf_desl'], tg['inf_extrap'], tg['inf_desl'] / tg['exacta_desl'], tg['inf_extrap'] / tg['exacta'], S['fase40']['r']))
