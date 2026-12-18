"""Prueba de la sección 6 con el walker forzado por los F_k exactos (no lineal), pedido de los experimentales (2026-12-18).
dv(y) = deriva_forzada_por_fase(F_k(y)) - v0 (v0 = mismo walker sin fuerza), comparado con <v>(y) - v0 y con <v>(y) - 1.083.
uso: prediccion_forzada.py caso"""
import sys, re, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from multiprocessing import Pool
sys.path.insert(0, '/home/manuel/granular/unav-walker/tmp/analisis_sintetico')
from modelo_walker import deriva_forzada_por_fase as deriva_F
from inferir_fuerzas import ajustar_base
caso = sys.argv[1]; root = '/data/manuel/granular/anal-unav'
R = f'{root}/proc/ruido'; O = '/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido'
chi = np.array([2.74, 0.62, 0.00, 14.18, 17.71, 12.71, 17.19, 17.25, 12.25, 7.25])
d_cm, g_cm = 0.5, 980.0; Tm = (d_cm / g_cm) ** 0.5
B = np.loadtxt(f'{root}/casos/{caso}/frames_walker/base_{caso}.dat', comments='#')
t = B[:, 2] * Tm; xflujo = -B[:, 5] * d_cm                     # posición de la base en la coordenada del flujo (-y)
b = ajustar_base(t, xflujo, 20.0)
# control de convención: la fase del ajuste en la coordenada del flujo = fase del ajuste sobre y + 1/2 (la de eje_fase.csv)
bx = ajustar_base(t, B[:, 5] * d_cm, 20.0)
dif = ((b['fase'](t) - (bx['fase'](t) + 0.5)) + 0.5) % 1 - 0.5
print('gamma %.4f rho %.3f phi %.3f; max |fase_flujo - (fase_y + 0.5)| = %.2e' % (b['gamma'] / g_cm, b['rho'], b['phi'], np.abs(dif).max()))
A = pd.read_csv(f'{R}/{caso}_s0.00014_r0/eje_fase.csv', comment='#')
A['F'] = A.F_exacta.fillna(0) * A.n; A['V'] = A.v_exacta.fillna(0) * A.n; A['k10'] = A.k // 2
G = A.groupby(['y_centro', 'k10'])[['F', 'V', 'n']].sum().reset_index(); G['Fk'] = G.F / G.n
P = G.pivot(index='y_centro', columns='k10', values='Fk').fillna(0); N = G.pivot(index='y_centro', columns='k10', values='n')
y = P.index.values; vmed = (G.groupby('y_centro').V.sum() / G.groupby('y_centro').n.sum()).values
args = lambda Fk: (b['vB'], b['aB'], b['fase'], np.asarray(Fk), 0.05, 0.28, 0.28)
def job(Fk): return deriva_F(*args(Fk))
if __name__ == '__main__':
    v0 = deriva_F(*args(np.zeros(10))); print('v0 (walker sin fuerza) = %.4f cm/s' % v0, flush=True)
    with Pool(8) as p: vf = np.array(p.map(job, list(P.values)))
    dv = vf - v0; dv_obs = vmed - v0; ok = (N.min(axis=1) >= 20).values
    lin = (P.values * chi[None, :]).sum(1) * 0.1e-3; unif = (P.values * chi.mean()).sum(1) * 0.1e-3
    rms = lambda a: float(np.sqrt(np.mean(a ** 2)))
    rows = []
    for nom, pr in (('walker forzado (no lineal)', dv), ('lineal, sum chi_k F_k dphi', lin), ('chi uniforme (10.19 ms)', unif)):
        s, ic = np.polyfit(pr[ok], dv_obs[ok], 1)
        rows.append(dict(caso=caso, modelo=nom, pendiente=s, ordenada=ic, r=np.corrcoef(pr[ok], dv_obs[ok])[0, 1], rms=rms(dv_obs[ok] - pr[ok])))
    T = pd.DataFrame(rows); print(T.round(3).to_string(index=False))
    lecho = ok & (y >= 10)
    print('lecho (y>=10): <v>-v0 = %.3f; no lineal %.3f; lineal %.3f; uniforme %.3f' % (dv_obs[lecho].mean(), dv[lecho].mean(), lin[lecho].mean(), unif[lecho].mean()))
    print('<v> - 1.083 en el lecho = %.3f; v0 - 1.083 = %.3f' % ((vmed[lecho] - 1.083).mean(), v0 - 1.083))
    T.to_csv(f'{O}/prediccion_forzada_{caso}.csv', index=False, float_format='%.4g')
    pd.DataFrame(dict(y=y, v_media=vmed, dv_obs=dv_obs, dv_forzado=dv, dv_lineal=lin, dv_unif=unif, validos=ok)).to_csv(f'{O}/prediccion_forzada_perfil_{caso}.csv', index=False, float_format='%.5g')
    pd.Series(dict(v0=v0, lecho_obs=dv_obs[lecho].mean(), lecho_forzado=dv[lecho].mean(), lecho_lineal=lin[lecho].mean(), lecho_unif=unif[lecho].mean())).to_json(f'{O}/prediccion_forzada_{caso}.json')
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), layout='constrained')
    ax[0].plot(y, dv_obs, 'k-', lw=2, label=r'$\langle v\rangle-v_0$'); ax[0].plot(y, dv, 'C2-', label='walker forzado (no lineal)'); ax[0].plot(y, lin, 'C3--', label='lineal'); ax[0].plot(y, unif, 'C0:', label=r'$\bar\chi$ uniforme')
    ax[0].axhline(0, color='gray', lw=.5); ax[0].set_xlabel('y (cm)'); ax[0].set_ylabel('cm/s'); ax[0].set_title(caso); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
    ax[1].plot(dv[ok], dv_obs[ok], 'C2o', ms=4, label='no lineal'); ax[1].plot(lin[ok], dv_obs[ok], 'C3x', ms=4, label='lineal')
    l = np.array([dv_obs[ok].min(), dv_obs[ok].max()]); ax[1].plot(l, l, 'k-', lw=.8); ax[1].set_xlabel('predicción (cm/s)'); ax[1].set_ylabel(r'$\langle v\rangle-v_0$ (cm/s)'); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
    fig.savefig(f'{O}/prediccion_forzada_{caso}.png', dpi=130)
