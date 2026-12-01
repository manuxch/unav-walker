"""Potencia exacta por región (tablas de pares del simulador) y cierre contra la suma por grano de los .fz."""
import sys, os, re, gzip, numpy as np
root = '/data/manuel/granular/anal-unav'
nom = ['paredes', 'cuña', 'costados', 'lecho bajo', 'lecho alto', 'chorro', 'aguas abajo', 'fuera']
for caso in sys.argv[1:]:
    fw = f'{root}/casos/{caso}/frames_walker'
    f_red = float(re.search(r'f = ([\d.eE+-]+)', open(f'{fw}/base_{caso}.dat').read(3000)).group(1)); T = 1 / f_red
    G = np.loadtxt(f'{fw}/potencia_pares_{caso}.dat.gz', comments='#')   # ib fase2 i j T D Wpar
    i = G[:, 2].astype(int); j = G[:, 3].astype(int)
    fac = T / 40.0                       # media sobre bines x T = energía por período
    Dreg = np.zeros(8); Wp = np.zeros(8); Tout = np.zeros(8)
    Tij = np.zeros((8, 8)); Dij = np.zeros((8, 8))
    for k in range(len(G)):
        a, b, t, d, w = i[k], j[k], G[k, 4], G[k, 5], G[k, 6]
        if a == 0:                       # grano-pared: todo en el grano (región b)
            Dreg[b] += d; Wp[b] += w; Dij[0, b] += d
        else:
            Dreg[a] += d / 2; Dreg[b] += d / 2 if a != b else d / 2
            if a != b: Tij[a, b] += t; Tij[b, a] -= t; Dij[a, b] += d
            else: Dij[a, a] += d
    Tout = Tij.sum(1)
    Dreg *= fac; Wp *= fac; Tout *= fac; Tij *= fac; Dij *= fac
    Pneta = -Tout - Dreg + Wp            # potencia neta de contacto sobre los granos de la región (traslación + rotación)
    # control con la suma por grano de los .fz
    Z = np.load(f'{root}/proc/{caso}.npz')
    y = Z['y'].astype(np.float64); x = Z['x'].astype(np.float64)
    R_ = float(re.search(r'^radio_silo:\s*([\d.]+)', open(glob := f'{root}/casos/{caso}/' + [q for q in os.listdir(f'{root}/casos/{caso}') if q.startswith('p-')][0], encoding='utf-8', errors='replace').read(), re.M).group(1))
    r_out = float(re.search(r'^radio_out_silo:\s*([\d.]+)', open(glob, encoding='utf-8', errors='replace').read(), re.M).group(1))
    reg = np.full(y.shape, -1); ok = np.isfinite(y)
    reg[ok & (y < -25)] = 7; reg[ok & (y >= -25) & (y < -15)] = 6; reg[ok & (y >= -15) & (y < 0)] = 5
    sup = ok & (y >= 0); cu = sup & (y <= 2 * r_out) & (np.abs(x) <= r_out + y); reg[cu] = 1
    rest = sup & ~cu; lat = rest & (np.abs(x) > R_ - 5); reg[lat] = 2
    r2 = rest & ~lat; reg[r2 & (y <= 15)] = 3; reg[r2 & (y > 15)] = 4
    Pall = (Z['P_tr_gg'] + Z['P_tr_gw'] + Z['P_rot']).astype(np.float64)
    Pfz = np.array([np.nansum(np.where(reg == k, Pall, 0)) / y.shape[1] * T if k else 0.0 for k in range(8)])
    with open(f'{root}/proc/{caso}/pares_regiones.csv', 'w') as fh:
        fh.write('# energía por período (m g d), media de los 40 períodos registrados; D: disipación asignada a la región (mitad por contacto gg, todo al grano en gw); Wpar: trabajo de las paredes\n')
        fh.write('# T_sale: energía que la región cede a otras por contactos gg; P_neta = -T_sale - D + Wpar; P_fz: suma por grano de P_tr+P_rot de los .fz (control)\n')
        fh.write('region,D,Wpar,T_sale,P_neta,P_fz\n')
        for k in range(1, 8): fh.write('%s,%.6g,%.6g,%.6g,%.6g,%.6g\n' % (nom[k], Dreg[k], Wp[k], Tout[k], Pneta[k], Pfz[k]))
        fh.write('TOTAL,%.6g,%.6g,%.6g,%.6g,%.6g\n' % (Dreg.sum(), Wp.sum(), Tout.sum(), Pneta.sum(), Pfz.sum()))
    # D grano-grano vs grano-pared
    np.savetxt(f'{root}/proc/{caso}/T_entre_regiones.csv', Tij[1:, 1:], delimiter=',', fmt='%.6g', header='energía por período (m g d) transferida de la región fila a la columna (1..7: ' + ', '.join(nom[1:]) + ')')
    np.savetxt(f'{root}/proc/{caso}/D_entre_regiones.csv', Dij, delimiter=',', fmt='%.6g', header='disipación por período (m g d) en contactos entre regiones i<=j (0 = pared)')
    print('%-10s D=%.3f Wpar=%.3f P_neta=%.3f P_fz=%.3f  max|Pneta-Pfz|=%.4f' % (caso, Dreg.sum(), Wp.sum(), Pneta.sum(), Pfz.sum(), np.abs(Pneta[1:] - Pfz[1:]).max()))
