"""Resumen del reanálisis con ruido: cruces por cero de F sobre el eje, ajuste F = -(<v>-vD)/tau y figura.
uso: resumen_ruido.py   (lee proc/ruido/<caso>_s0.00014_r0_unif/ ; escribe docs/validacion-potencia/ruido/)"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = '/data/manuel/granular/anal-unav/proc/ruido'; O = '/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido'
def cruce(y, f, y0=-3.0):
    # cruce de + a - (al crecer y) en y >= y0; por debajo del orificio F ~ 0 y el signo es ruido
    ok = np.isfinite(f) & (y >= y0); y, f = y[ok], f[ok]
    s = np.where((f[:-1] > 0) & (f[1:] <= 0))[0]
    return [float(y[i] - f[i] * (y[i+1] - y[i]) / (f[i+1] - f[i])) for i in s]
rows = []; U = ('1', '0.5', '0.3')
fig, ax = plt.subplots(2, 2, figsize=(11, 8), sharex=True, layout='constrained')
for j, c in enumerate(('pot-053-f', 'pot-053-m')):
    for u, col in zip(U, ('C3', 'C1', 'C0')):
        A = pd.read_csv(f'{R}/{c}_s0.00014_r0_unif/eje_u{u}.csv', comment='#'); y = A.y_centro.values
        ax[0, j].plot(y, A.F_inferida_validas, color=col, label=f'inferida (válidas), umbral {u} cm/s')
        if u == '1':
            ax[0, j].plot(y, A.F_exacta_todas, 'k-', lw=2, label='exacta (todas)'); ax[0, j].plot(y, A.F_exacta_validas, 'k--', label='exacta (válidas, umbral 1)')
            ax[1, j].plot(y, A.v_exacta, 'k-', lw=2, label=r'$\langle v\rangle$ exacta'); ax[1, j].plot(y, A.v_inferida, 'C2--', label=r'$\langle v\rangle$ inferida')
        # ajuste F = (v - vD)/tau sobre bins con y>=-10 (todo el eje), F exacta(todas) vs v exacta; inferida vs v inferida
        for nom, F, v in (('exacta_todas', A.F_exacta_todas, A.v_exacta), ('exacta_validas', A.F_exacta_validas, A.v_exacta), ('inferida_validas', A.F_inferida_validas, A.v_inferida)):
            ok = np.isfinite(F) & np.isfinite(v); p = np.polyfit(v[ok], F[ok], 1); r = np.corrcoef(v[ok], F[ok])[0, 1]
            rows.append(dict(caso=c, umbral=u, serie=nom, cruce_F_y=';'.join('%.2f' % z for z in cruce(y, F.values)), pendiente=p[0], tau_ms=1e3 / p[0], vD=-p[1] / p[0], r=r))
    for a in ax[:, j]: a.axvline(0, color='gray', lw=.5); a.grid(alpha=.3)
    ax[0, j].axhline(0, color='gray', lw=.5); ax[0, j].set_title(c); ax[0, j].set_ylabel(r'$F$ a lo largo del flujo (cm/s$^2$, por masa)'); ax[1, j].set_ylabel(r'$\langle v\rangle$ a lo largo del flujo (cm/s)'); ax[1, j].set_xlabel('y (cm)')
ax[0, 0].legend(fontsize=7); ax[1, 0].legend(fontsize=8)
fig.savefig(f'{O}/eje-ruido.png', dpi=130)
D = pd.DataFrame(rows); D.to_csv(f'{O}/eje_ajuste.csv', index=False, float_format='%.4g'); print(D.round(3).to_string(index=False))
