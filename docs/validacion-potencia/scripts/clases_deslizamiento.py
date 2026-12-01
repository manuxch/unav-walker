"""Potencia exacta de contacto por clases de |v - vB| (velocidad relativa a la base), dentro del ROI."""
import sys, json, numpy as np
root = '/data/manuel/granular/anal-unav'
d, g = 0.5, 980.0; Tm = (d / g) ** 0.5; Pesc = g * d / Tm
cls = [0, 0.1, 0.5, 1, 2, 5, 1e9]            # cm/s
res = {}
for caso in sys.argv[1:]:
    Z = np.load(f'{root}/proc/{caso}.npz')
    B = np.loadtxt(f'{root}/casos/{caso}/frames_walker/base_{caso}.dat', comments='#')
    f_red = 0.45175395; T = 1 / f_red
    x = Z['x'].astype(np.float64) * d; y = Z['y'].astype(np.float64) * d
    roi = (np.abs(x) <= 9.3) & (y >= -10) & (y <= 20)
    vx = Z['vx'].astype(np.float64) * d / Tm; vy = Z['vy'].astype(np.float64) * d / Tm
    u = np.hypot(vx, vy - (B[:, 6] * d / Tm)[None, :])
    P = (Z['P_tr_gg'] + Z['P_tr_gw']).astype(np.float64) * Pesc
    Dd = (Z['D_gg'] + Z['D_gw']).astype(np.float64) * Pesc
    nfr = x.shape[1]; to_E = T / Pesc
    r = []
    for a, b in zip(cls[:-1], cls[1:]):
        m = roi & (u >= a) & (u < b)
        r.append(dict(clase=f'{a:g}-{b:g}' if b < 1e8 else f'>{a:g}', frac_muestras=float(m.sum() / roi.sum()), P=float(np.nansum(np.where(m, P, 0)) / nfr * to_E),
                      D=float(np.nansum(np.where(m, Dd, 0)) / nfr * to_E)))
    Ptot = sum(q['P'] for q in r); Dtot = sum(q['D'] for q in r)
    for q in r: q['frac_P'] = q['P'] / Ptot; q['frac_D'] = q['D'] / Dtot
    res[caso] = dict(clases=r, P_total=Ptot, D_total=Dtot)
    print('\n%s  P_total=%.2f mgd/período  D_total=%.2f' % (caso, Ptot, Dtot))
    print('  %-8s %10s %10s %10s' % ('|u| cm/s', 'muestras', 'frac. P', 'frac. D'))
    for q in r: print('  %-8s %9.1f%% %9.1f%% %9.1f%%' % (q['clase'], 100 * q['frac_muestras'], 100 * q['frac_P'], 100 * q['frac_D']))
json.dump(res, open(f'{root}/proc/clases_deslizamiento.json', 'w'), indent=1)
