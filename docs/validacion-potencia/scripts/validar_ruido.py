"""Reanálisis con ruido de posición (pedido del coautor, 2026-12-09).
uso: validar_ruido.py caso [sigma_cm=1.4e-4] [semilla=0] [umbrales cm/s, separados por coma = 1,0.5,0.3] [roi xmin,xmax,ymin,ymax en cm]

Mismo análisis que validar.py (2 kHz, SG 5.5 ms orden 3, Coulomb mu_d, ROI del silo), con ruido gaussiano
de desvío sigma (cm) en cada coordenada de cada grano y en la posición de la base, antes del suavizado.
Sin cuantización de píxel. Salidas en proc/ruido/<caso>_s<sigma>_r<semilla>/:
  fuerza_regiones_u<umbral>.csv   fuerza media a lo largo del flujo (-y) por región, exacta/inferida
  eje_u<umbral>.csv               perfil sobre el eje |x|<0.5 cm, bins de 0.5 cm en y
  cobfid.csv                      cobertura y fidelidad de la potencia total por umbral
Convención: F_flujo = -C_y y v_flujo = -v_y (el flujo va hacia -y); unidades cm/s^2 y cm/s por unidad de masa."""
import sys, os, re, json
import numpy as np
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import emular_camara
from emular_camara import Camara, emular, emular_base
UNIF = bool(os.environ.get('UNIFORME'))   # todos los cuadros del simulador (ya a 2000 fps exactos), en vez de submuestrear()
if UNIF: emular_camara.submuestrear = lambda t, fps: np.arange(len(t))
from inferir_fuerzas import ajustar_base, derivar, fuerza_contacto
from mapas import potencia

caso = sys.argv[1]
sigma = float(sys.argv[2]) if len(sys.argv) > 2 else 1.4e-4
semilla = int(sys.argv[3]) if len(sys.argv) > 3 else 0
umbrales = [float(u) for u in (sys.argv[4].split(',') if len(sys.argv) > 4 else ('1', '0.5', '0.3'))]
roi = tuple(float(v) for v in sys.argv[5].split(',')) if len(sys.argv) > 5 else (-9.3, 9.3, -10.0, 20.0)   # xmin,xmax,ymin,ymax en cm
ROI_DEF = roi == (-9.3, 9.3, -10.0, 20.0)
root = '/data/manuel/granular/anal-unav'
out = f'{root}/proc/ruido/{caso}_s{sigma:g}_r{semilla}' + ('_unif' if UNIF else '') + ('' if ROI_DEF else '_roi' + '_'.join(f'{v:g}' for v in roi)); os.makedirs(out, exist_ok=True)
d_cm, g_cm = 0.5, 980.0
Tm = (d_cm / g_cm) ** 0.5
Fesc = g_cm; Pesc = g_cm * d_cm / Tm; Vesc = d_cm / Tm
Z = np.load(f'{root}/proc/{caso}.npz')
cdir = f'{root}/casos/{caso}'
pf = [f for f in os.listdir(cdir) if f.startswith('p-')][0]
pin = open(f'{cdir}/{pf}', encoding='utf-8', errors='replace').read()
par = lambda k: float(re.search(r'^%s:\s*([\d.eE+-]+)' % k, pin, re.M).group(1))
r_out, R, fuera_y = par('radio_out_silo'), par('radio_silo'), par('reg_fuera_y')
m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M)
mu_d = float(m.group(7))
t = Z['t']
B = np.loadtxt(f'{cdir}/frames_walker/base_{caso}.dat', comments='#')
assert np.allclose(B[:, 2], t)
f_red = float(re.search(r'f = ([\d.eE+-]+)', open(f'{cdir}/frames_walker/base_{caso}.dat').read(2000)).group(1))
T = 1 / f_red; f0 = f_red / Tm
sim = {'t': t * Tm, 'fase': B[:, 3] / (2 * np.pi), 'x': Z['x'] * d_cm, 'y': Z['y'] * d_cm}
base = {'t': B[:, 2] * Tm, 'xB': B[:, 5] * d_cm, 'vB': B[:, 6] * d_cm / Tm, 'aB': B[:, 7] * d_cm / Tm**2}
cam = Camara(fps=2000, sigma=sigma, pixel=0.0, roi=roi, semilla=semilla)
tc, X, Y, idx = emular(sim, cam)
tB, xB = emular_base(base, idx, sigma=sigma, semilla=semilla + 1)
bs = ajustar_base(tB, xB, f0)
dt = np.median(np.diff(tc))
d = derivar(X, Y, dt, 5.5)
vB = bs['vB'](tc)
print(caso, 'sigma', sigma, 'derivadas listas; gamma=%.4f' % (bs['gamma'] / g_cm), flush=True)

sel = lambda k: Z[k][:, idx].astype(np.float64)
Ptr = (sel('P_tr_gg') + sel('P_tr_gw')) * Pesc
Fx = -(sel('Cgg_y') + sel('Cgw_y')) * Fesc            # fuerza exacta a lo largo del flujo (-y)
vx_ = -sel('vy') * Vesc                                # velocidad exacta a lo largo del flujo
inroi = np.isfinite(X); nfr = X.shape[1]

# regiones por posición exacta (igual que validar.py)
xr = Z['x'][:, idx].astype(np.float64); yr = Z['y'][:, idx].astype(np.float64)
ok = np.isfinite(xr); reg = np.full(xr.shape, -1)
reg[ok & (yr < fuera_y)] = 7
reg[ok & (yr >= fuera_y) & (yr < -15)] = 6
reg[ok & (yr >= -15) & (yr < 0)] = 5
sup = ok & (yr >= 0); cu = sup & (yr <= 2 * r_out) & (np.abs(xr) <= r_out + yr); reg[cu] = 1
rest = sup & ~cu; lat = rest & (np.abs(xr) > R - 5.0); reg[lat] = 2
rest2 = rest & ~lat; reg[rest2 & (yr <= 15)] = 3; reg[rest2 & (yr > 15)] = 4
nombres = {1: 'cuña', 2: 'costados', 3: 'lecho bajo', 4: 'lecho alto', 5: 'chorro', 6: 'aguas abajo', 7: 'fuera'}
to_E = T / Pesc
mean = lambda a, mk: float(np.sum(a[mk]) / mk.sum()) if mk.sum() else np.nan

# perfil sobre el eje: posiciones de cámara
eje = inroi & (np.abs(X) < 0.5)
yb = np.arange(roi[2], roi[3] + 1e-9, 0.5)
Vinf = -d['VY']

# perfil exacto sobre el eje resuelto en fase (fase del ajuste de la base en la coordenada a favor del flujo, = fase del ajuste sobre y + 1/2), 20 bins por período
ph = (bs['fase'](tc) + 0.5) % 1.0; NF = 20; kb = np.minimum((ph * NF).astype(int), NF - 1)
with open(f'{out}/eje_fase.csv', 'w') as fh:
    fh.write('# eje |x|<0.5 cm; bins de 0.5 cm en y y %d bins de fase (ajuste, coordenada del flujo) por período; F y v a lo largo del flujo (-y), exactas, todas las muestras\n' % NF)
    fh.write('y_centro,k,fase_centro,n,F_exacta,v_exacta\n')
    for j in range(len(yb) - 1):
        mj = eje & (Y >= yb[j]) & (Y < yb[j + 1])
        for k in range(NF):
            mk = mj & (kb[None, :] == k); nn = int(mk.sum())
            fh.write('%.2f,%d,%.5f,%d,%s,%s\n' % ((yb[j] + yb[j + 1]) / 2, k, (k + .5) / NF, nn, '%.6g' % np.mean(Fx[mk]) if nn >= 5 else 'nan', '%.6g' % np.mean(vx_[mk]) if nn >= 5 else 'nan'))
cob = []
for u in umbrales:
    CX, CY, val = fuerza_contacto(d['VX'], d['VY'], d['AX'], d['AY'], vB, mu_d, g_cm, u, 'y')
    val = val & inroi
    Pinf = potencia(CX, CY, d['VX'], d['VY'])
    Finf = -CY
    # 1) por región
    rows = []
    for rr, nom in list(nombres.items()) + [(0, 'TOTAL')]:
        mi = inroi & ((reg == rr) if rr else (reg > 0))
        if mi.sum() == 0: continue
        mv = mi & val
        rows.append([nom, mi.sum() / nfr, mv.sum() / mi.sum(), mean(Fx, mi), mean(Fx, mv), mean(Finf, mv)])
    with open(f'{out}/fuerza_regiones_u{u:g}.csv', 'w') as fh:
        fh.write(f'# fuerza de contacto media por unidad de masa a lo largo del flujo (-y), cm/s2; media sobre muestras (grano,frame) de las 40 periodos dentro del ROI {roi} cm\n')
        fh.write(f'# caso {caso}, sigma={sigma:g} cm, semilla {semilla}, umbral {u:g} cm/s\n')
        fh.write('region,N_medio,frac_validas,F_exacta_todas,F_exacta_validas,F_inferida_validas\n')
        for r in rows: fh.write(r[0] + ',' + ','.join('%.6g' % v for v in r[1:]) + '\n')
    # 2) eje
    with open(f'{out}/eje_u{u:g}.csv', 'w') as fh:
        fh.write(f'# eje |x|<0.5 cm (posición de cámara), bins de 0.5 cm en y; fuerza (cm/s2) y velocidad (cm/s) a lo largo del flujo (-y), por unidad de masa; media sobre las 40 periodos\n')
        fh.write(f'# caso {caso}, sigma={sigma:g} cm, semilla {semilla}, umbral {u:g} cm/s; bins con menos de 30 muestras: nan\n')
        fh.write('y_centro,n_todas,n_validas,F_exacta_todas,F_exacta_validas,F_inferida_validas,v_exacta,v_inferida\n')
        for k in range(len(yb) - 1):
            mk = eje & (Y >= yb[k]) & (Y < yb[k + 1]); mv = mk & val
            f = lambda a, q: mean(a, q) if q.sum() >= 30 else np.nan
            fh.write('%.2f,%d,%d,%.6g,%.6g,%.6g,%.6g,%.6g\n' % ((yb[k] + yb[k + 1]) / 2, mk.sum(), mv.sum(), f(Fx, mk), f(Fx, mv), f(Finf, mv), f(vx_, mk), f(Vinf, mk & np.isfinite(Vinf))))
    # 3) cobertura y fidelidad de la potencia total
    mi = inroi; mv = mi & val
    ex = np.nansum(np.where(mi, Ptr, 0)) / nfr * to_E
    exv = np.nansum(np.where(mv, Ptr, 0)) / nfr * to_E
    iv = np.nansum(np.where(mv, Pinf, 0)) / nfr * to_E
    cob.append(dict(umbral=u, frac_validas=float(mv.sum() / mi.sum()), exacta=ex, exacta_validas=exv, inferida_validas=iv,
                    cobertura=exv / ex, fidelidad=iv / exv, inferida_sobre_exacta=iv / ex))
    print('u=%.2f val=%.2f cob=%.2f fid=%.2f inf/ex=%.2f' % (u, mv.sum() / mi.sum(), exv / ex, iv / exv, iv / ex), flush=True)
with open(f'{out}/cobfid.csv', 'w') as fh:
    fh.write('# energía de contacto traslacional por período (m g d), total en el ROI; cobertura = exacta_validas/exacta; fidelidad = inferida_validas/exacta_validas\n')
    fh.write('umbral,frac_validas,exacta,exacta_validas,inferida_validas,cobertura,fidelidad,inferida_sobre_exacta\n')
    for c in cob: fh.write('%g,%.4f,%.6g,%.6g,%.6g,%.4f,%.4f,%.4f\n' % (c['umbral'], c['frac_validas'], c['exacta'], c['exacta_validas'], c['inferida_validas'], c['cobertura'], c['fidelidad'], c['inferida_sobre_exacta']))
json.dump(dict(caso=caso, sigma=sigma, semilla=semilla, mu=mu_d, cobfid=cob), open(f'{out}/resumen.json', 'w'), indent=1)
