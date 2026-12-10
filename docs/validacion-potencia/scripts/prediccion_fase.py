"""Prueba de la movilidad ponderada por la fase sobre el eje (pedido de los experimentales).
Delta v_pred(y) = sum_k chi_k <F>_k Delta_phi (fuerzas exactas, todas las muestras de la ventana), 10 ventanas de 0.1 de ciclo,
comparada con <v>(y) - v_D, con v_D = deriva del grano aislado (Karnopp, bin/grano_aislado), sin parámetros libres.
uso: prediccion_fase.py caso [vD cm/s=1.083]"""
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
chi = np.array([2.74, 0.62, 0.00, 14.18, 17.71, 12.71, 17.19, 17.25, 12.25, 7.25])        # ms
caso = sys.argv[1]; vD = float(sys.argv[2]) if len(sys.argv) > 2 else 1.083
R = '/data/manuel/granular/anal-unav/proc/ruido'; O = '/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido'
A = pd.read_csv(f'{R}/{caso}_s0.00014_r0/eje_fase.csv', comment='#')
A['F'] = A.F_exacta.fillna(0) * A.n; A['V'] = A.v_exacta.fillna(0) * A.n
A['k10'] = A.k // 2
G = A.groupby(['y_centro', 'k10'])[['F', 'V', 'n']].sum().reset_index()
G['Fk'] = G.F / G.n
P = G.pivot(index='y_centro', columns='k10', values='Fk'); N = G.pivot(index='y_centro', columns='k10', values='n')
y = P.index.values
vmed = (G.groupby('y_centro').V.sum() / G.groupby('y_centro').n.sum()).values
dv_pred = (P.fillna(0).values * chi[None, :]).sum(1) * 0.1 * 1e-3                         # cm/s
dv_uni = (P.fillna(0).values * chi.mean()).sum(1) * 0.1 * 1e-3                             # chi uniforme = media
dv_obs = vmed - vD
ok = (N.min(axis=1) >= 20).values
sl, ic = np.polyfit(dv_pred[ok], dv_obs[ok], 1); r = np.corrcoef(dv_pred[ok], dv_obs[ok])[0, 1]
sl_u, ic_u = np.polyfit(dv_uni[ok], dv_obs[ok], 1); r_u = np.corrcoef(dv_uni[ok], dv_obs[ok])[0, 1]
# pendiente de <v>-vD contra <F> (ajuste equivalente, a través del origen): tau efectivo
Fm = (P.fillna(0).values * 0.1).sum(1)
tau_ef = np.sum(dv_obs[ok] * Fm[ok]) / np.sum(Fm[ok] ** 2) * 1e3
rms = lambda a: np.sqrt(np.mean(a ** 2))
res = dict(caso=caso, vD=vD, bins=int(ok.sum()), pend_pond=sl, ord_pond=ic, r_pond=r, rms_res_pond=rms(dv_obs[ok] - dv_pred[ok]),
           pend_unif=sl_u, ord_unif=ic_u, r_unif=r_u, rms_res_unif=rms(dv_obs[ok] - dv_uni[ok]), tau_ef_ms=tau_ef, chi_media=chi.mean(), rms_dv=rms(dv_obs[ok]))
print(pd.Series(res).to_string())
pd.DataFrame(dict(y=y, v_media=vmed, dv_obs=dv_obs, dv_pred=dv_pred, dv_unif=dv_uni, F_media=Fm, validos=ok)).to_csv(f'{O}/prediccion_fase_{caso}.csv', index=False, float_format='%.5g')
pd.Series(res).to_json(f'{O}/prediccion_fase_{caso}.json')
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), layout='constrained')
ax[0].plot(y, dv_obs, 'k-', lw=2, label=r'$\langle v\rangle-v_D$'); ax[0].plot(y, dv_pred, 'C3--', label=r'$\sum_k\chi_k F_k\Delta\varphi$'); ax[0].plot(y, dv_uni, 'C0:', label=r'$\bar\chi\langle F\rangle$ (sin fase)')
ax[0].axhline(0, color='gray', lw=.5); ax[0].set_xlabel('y (cm)'); ax[0].set_ylabel('cm/s'); ax[0].set_title(caso); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
ax[1].plot(dv_pred[ok], dv_obs[ok], 'C3o', ms=4, label='ponderada'); ax[1].plot(dv_uni[ok], dv_obs[ok], 'C0s', ms=3, mfc='none', label='sin fase')
l = np.array([min(dv_obs[ok].min(), dv_pred[ok].min()), max(dv_obs[ok].max(), dv_pred[ok].max())]); ax[1].plot(l, l, 'k-', lw=.8)
ax[1].set_xlabel('predicción (cm/s)'); ax[1].set_ylabel(r'$\langle v\rangle-v_D$ (cm/s)'); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
fig.savefig(f'{O}/prediccion_fase_{caso}.png', dpi=130)
