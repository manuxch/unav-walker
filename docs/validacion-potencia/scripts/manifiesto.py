"""Manifiesto de la tanda: una fila por caso con parámetros, procedencia y estado del registro.
uso: manifiesto.py <dir_anal>  ->  <dir_anal>/tablas/corridas.csv"""
import sys, os, re, glob, gzip, numpy as np
root = sys.argv[1]
rows = []
for c in sorted(os.path.basename(p) for p in glob.glob(f'{root}/casos/pot-*')):
    cd = f'{root}/casos/{c}'; fw = f'{cd}/frames_walker'
    pin = open(glob.glob(f'{cd}/p-*.in')[0], encoding='utf-8', errors='replace').read()
    num = lambda k: float(re.search(r'^%s:\s*([\d.eE+-]+)' % k, pin, re.M).group(1))
    m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M)
    N0, mu_gg, mu_s, mu_d, rest = int(m.group(1)), float(m.group(5)), float(m.group(6)), float(m.group(7)), float(m.group(8))
    hb = open(f'{fw}/base_{c}.dat').read(3000)
    g = lambda k: float(re.search(r'%s = ([\d.eE+-]+)' % k, hb).group(1))
    fz0 = sorted(glob.glob(f'{fw}/{c}_*.fz.gz'))[0]
    with gzip.open(fz0, 'rt') as fh: h = [next(fh) for _ in range(3)]
    git = re.search(r'git: (\S+) params: (\S+) params_hash: (\S+)', h[2]); pf = git.group(2)
    out = open(glob.glob(f'{cd}/flx_*.out')[0], encoding='utf-8', errors='replace').read()
    mm = re.search(r'Comienzo del registro: t = ([\d.]+) \(período (\d+)\), (\d+) granos', out)
    E = np.loadtxt(f'{fw}/energy_{c}.dat', comments='#'); fu = E[E[:, 3] >= 499]
    fl = np.loadtxt(f'{cd}/flx-{c}.dat', comments='#', ndmin=2)[:, 2]
    t0, t1 = float(mm.group(1)), fu[-1, 2]
    rows.append([c, 2 * num('radio_out_silo'), num('radio_out_silo'), 'T' if re.search(r'^paredes_moviles:\s*T', pin, re.M) else 'F', N0, int(num('altura_silo')),
                 '%.7g' % g('Gamma'), g('rho'), g('phi'), g('f'), mu_s, mu_d, mu_gg, rest, int(num('rand_seed')), git.group(1), git.group(3), pf,
                 t0, int(mm.group(2)), int(mm.group(3)), len(fu), '%.4f' % (((fl >= t0) & (fl < t1)).sum() / (t1 - t0)), len(fl)])
cab = 'caso,D_d,r_orificio_d,paredes_moviles,N0,H_d,Gamma,rho,phi,f_reducida,mu_base_s,mu_base_d,mu_gg,restitucion,semilla,git,params_hash,archivo_parametros,t_inicio_registro,periodo_inicio,granos_silo_inicio,periodos_completos,caudal_ventana,granos_descargados_total'
with open(f'{root}/tablas/corridas.csv', 'w') as fh:
    fh.write('# Manifiesto de la tanda pot-* (unav-walkers). Unidades reducidas (d = 1, m = 1, g = 1, tiempo sqrt(d/g)); caudal en granos por unidad de tiempo reducida.\n')
    fh.write(cab + '\n')
    for r in rows: fh.write(','.join(str(v) for v in r) + '\n')
print(open(f'{root}/tablas/corridas.csv').read()[:1500])
