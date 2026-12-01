"""Convierte las salidas de un caso al formato de tablas de la guía del experimento sintético.

uso: convertir_tablas.py <dir_casos> <caso> <dir_salida> [periodos_contactos=20]

Escribe en <dir_salida>/<caso>/:
  granos_<caso>.dat.gz     tabla 1 (granos del ROI por frame; columnas extra al final: potencia exacta por grano)
  base_<caso>.dat          tabla 2
  contactos_<caso>.dat.gz  tabla 3 (ROI, primeros `periodos_contactos` períodos)
  celdas_<caso>.dat.gz     tabla 4 (acumuladores exactos por celda y bin de fase)
  flujo_<caso>.dat         tabla 5 (flujo de energía T, D, Wpar entre las 8 regiones por bin de fase)
"""
import sys, os, re, gzip, glob, io, shutil
import numpy as np
from multiprocessing import Pool

CASOS, CASO, SAL = sys.argv[1], sys.argv[2], sys.argv[3]
NPER_C = int(sys.argv[4]) if len(sys.argv) > 4 else 20
cdir = f'{CASOS}/{CASO}'; fw = f'{cdir}/frames_walker'
pf = [f for f in os.listdir(cdir) if f.startswith('p-')][0]
pin = open(f'{cdir}/{pf}', encoding='utf-8', errors='replace').read()
par = lambda k: float(re.search(r'^%s:\s*([\d.eE+-]+)' % k, pin, re.M).group(1))
R = par('radio_silo'); r_out = par('radio_out_silo'); mov = 'T' if re.search(r'^paredes_moviles:\s*T', pin, re.M) else 'F'
m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M)
mu_gg, mu_s, mu_d, rest = float(m.group(5)), float(m.group(6)), float(m.group(7)), float(m.group(8))
hdrb = open(f'{fw}/base_{CASO}.dat').read(3000)
gam = float(re.search(r'Gamma = ([\d.eE+-]+)', hdrb).group(1)); rho = float(re.search(r'rho = ([\d.eE+-]+)', hdrb).group(1))
phi = float(re.search(r'phi = ([\d.eE+-]+)', hdrb).group(1)); f_red = float(re.search(r'f = ([\d.eE+-]+)', hdrb).group(1))
git = re.search(r'# git: (\S+)', open(f'{fw}/base_{CASO}.dat').read(3000)).group(1)
dt = float(re.search(r'dt: ([\d.eE+-]+)', open(f'{fw}/base_{CASO}.dat').read(3000)).group(1))
XR, YMIN, YMAX = R, -20.0, 40.0           # ROI de las tablas 1 y 3, en d
out = f'{SAL}/{CASO}'; os.makedirs(out, exist_ok=True)

def meta(extra=''):
    return (f'# codigo = unav-walkers git {git}\n# parametros = {pf}\n# caso = {CASO}\n# dt = {dt}\n# frecuencia_guardado = cada 5 pasos (2000 fps con 500 pasos por periodo)\n'
            f'# Gamma = {gam}\n# rho = {rho}\n# phi = {phi}\n# f = {f_red}\n# mu_gg = {mu_gg}\n# mu_base_s = {mu_s}\n# mu_base_d = {mu_d}\n# restitucion = {rest}\n'
            f'# radio_silo = {R}\n# radio_orificio = {r_out}\n# paredes_moviles = {mov}\n# unidades = reducidas (d = 1, m = 1, g = 1, tiempo sqrt(d/g)); fuerzas en m g por grano\n{extra}')

# ---- tabla 1
FZ = "gID type x y theta vx vy w Cgg_x Cgg_y Cgw_x Cgw_y tau_c Fb_x Fb_y tau_b P_tr_gg P_tr_gw P_rot P_lin P_piv P_par T_in D_gg D_gw".split()
OUT1 = "frame t fase periodo gID x y vx vy w Fbx Fby tau_piv Cgx Cgy Cwx Cwy tau_c z_gg z_gw P_tr_gg P_tr_gw P_rot P_lin P_piv P_par T_in D_gg D_gw".split()
FMT1 = '%d %.9g %.9g %d %d' + ' %.9g' * 13 + ' %d %d' + ' %.9g' * 9

def hdr(f):
    with gzip.open(f, 'rt') as fh:
        for l in fh:
            if l.startswith('# nStep'):
                mm = re.search(r'n_frame: (\d+) t: ([\d.eE+-]+).*fase: ([\d.eE+-]+)', l)
                return int(mm.group(1)), float(mm.group(2)), float(mm.group(3))

def w1(args):
    ffz, fsx = args
    nf, t, fase = hdr(ffz)
    a = np.loadtxt(ffz, comments='#', ndmin=2); s = np.loadtxt(fsx, comments='#', ndmin=2)
    zs = {int(g): (int(a1), int(b1)) for g, a1, b1 in zip(s[:, 0], s[:, 16], s[:, 17])}
    ok = (np.abs(a[:, 2]) <= XR) & (a[:, 3] >= YMIN) & (a[:, 3] <= YMAX)
    a = a[ok]
    z = np.array([zs[int(g)] for g in a[:, 0]]).reshape(-1, 2)
    per = int(np.floor(f_red * t))
    c = lambda k: a[:, FZ.index(k)]
    cols = [np.full(len(a), nf), np.full(len(a), t), np.full(len(a), fase), np.full(len(a), per), c('gID'), c('x'), c('y'), c('vx'), c('vy'), c('w'),
            c('Fb_x'), c('Fb_y'), c('tau_b'), c('Cgg_x'), c('Cgg_y'), c('Cgw_x'), c('Cgw_y'), c('tau_c'), z[:, 0], z[:, 1],
            c('P_tr_gg'), c('P_tr_gw'), c('P_rot'), c('P_lin'), c('P_piv'), c('P_par'), c('T_in'), c('D_gg'), c('D_gw')]
    M = np.column_stack(cols)
    bio = io.StringIO(); np.savetxt(bio, M, fmt=FMT1); return nf, bio.getvalue(), len(a)

def w3(f):
    nf, t, fase = hdr(f)
    rows = []
    with gzip.open(f, 'rt') as fh:
        for l in fh:
            if l[0] == '#': continue
            p = l.split()
            ia, ib = int(p[0]), int(p[1]); px, py, Fn, Ft, nx, ny = map(float, p[2:8])
            if abs(px) > XR or py < YMIN or py > YMAX: continue
            if ia < 0:                         # pared como A -> se escribe como B (id negativo), normal invertida; Fn, Ft no cambian
                ia, ib, nx, ny = ib, ia, -nx, -ny
            rows.append('%d %d %d %.9g %.9g %.9g %.9g %.9g %.9g' % (nf, ia, ib, px, py, nx, ny, Fn, Ft))
    return nf, '\n'.join(rows) + ('\n' if rows else ''), len(rows)

def escribir(ruta, cabecera, colnames, func, files, nombre_filas=None):
    n = 0
    with Pool(8) as pool, gzip.open(ruta, 'wt', compresslevel=6) as fh:
        fh.write(cabecera); fh.write('# columnas: ' + ' '.join(colnames) + '\n')
        for nf, txt, k in pool.imap(func, files, chunksize=8):
            fh.write(txt); n += k
    return n

def lista(pat):
    return sorted(glob.glob(pat), key=lambda s: int(re.search(r'_(\d+)\.', s.split('/')[-1]).group(1)))

if __name__ == '__main__':
    fz = lista(f'{fw}/{CASO}_*.fz.gz'); sx = lista(f'{fw}/{CASO}_*.sxy.gz'); fc = lista(f'{fw}/fc_{CASO}_*.dat.gz')
    assert len(fz) == len(sx) == len(fc) == 4000
    reg = f'# region_guardada = |x| <= {XR} d, {YMIN} <= y <= {YMAX} d (grano con el centro dentro)\n'
    n1 = escribir(f'{out}/granos_{CASO}.dat.gz', meta(reg + '# Tabla 1 de la guía. Las últimas 9 columnas (P_tr_gg ... D_gw) son la potencia exacta por grano (ver salidas .fz del simulador); Cg*, Cw*, Fb*, P_* son medias sobre los pasos previos al frame.\n'),
                  OUT1, w1, list(zip(fz, sx)))
    # tabla 2
    B = np.loadtxt(f'{fw}/base_{CASO}.dat', comments='#')
    with open(f'{out}/base_{CASO}.dat', 'w') as fh:
        fh.write(meta('# Tabla 2 de la guía. xB, vB, aB: eje y del simulador; xB = -MovBase.x (la base se mueve en -y); aB = -Gamma g [rho sin(w t) + (1-rho) sin(2 w t + phi)].\n'
                      '# Un ajuste biarmónico de xB da phi + pi; con -xB da phi (convención del PRL).\n'))
        fh.write('# columnas: frame t xB vB aB fase periodo\n')
        for r in B: fh.write('%d %.12g %.12g %.12g %.12g %.12g %d\n' % (r[0], r[2], r[5], r[6], r[7], r[3], r[4]))
    # tabla 3
    n3 = escribir(f'{out}/contactos_{CASO}.dat.gz', meta(reg.replace('region_guardada', 'region_guardada (punto de contacto)') +
                  f'# Tabla 3 de la guía, primeros {NPER_C} períodos del registro. idB < 0: pared (código -100; en el simulador la pared es A y aquí se escribe como B con la normal invertida; Fn y Ft no cambian).\n'
                  '# Fuerza sobre B = Fn n + Ft t, con t = (ny, -nx); sobre A, la opuesta. Fn, Ft = impulso / dt de los pasos del frame.\n'),
                  'frame idA idB px py nx ny Fn Ft'.split(), w3, fc[:NPER_C * 100])
    # tabla 4
    src = f'{fw}/potencia_celdas_{CASO}.dat.gz'
    ch = []; 
    with gzip.open(src, 'rt') as fh:
        for l in fh:
            if l[0] != '#': break
            ch.append(l)
    C = np.loadtxt(src, comments='#')
    cn = "ib fase2 ix iy xc yc n vx vy w Cgg_x Cgg_y Cgw_x Cgw_y tau_c Fb_x Fb_y tau_b P_tr_gg P_tr_gw P_rot P_lin P_piv P_par T_in D_gg D_gw".split()
    g = lambda k: C[:, cn.index(k)]
    cols = [g('ix'), g('iy'), g('ib'), g('n'), g('P_tr_gg') + g('P_tr_gw'), g('P_lin'), g('Cgg_x') + g('Cgw_x'), g('Cgg_y') + g('Cgw_y'), g('vx'), g('vy'), g('D_gg') + g('D_gw'),
            g('fase2'), g('xc'), g('yc'), g('P_rot'), g('P_piv'), g('P_par'), g('T_in'), g('D_gg'), g('D_gw')]
    names = 'ix iy bin n sum_Cv sum_Fbv sum_Cx sum_Cy sum_vx sum_vy sum_D fase2 xc yc P_rot P_piv P_par T_in D_gg D_gw'.split()
    with gzip.open(f'{out}/celdas_{CASO}.dat.gz', 'wt') as fh:
        fh.write(meta('# Tabla 4 de la guía, calculada en el simulador en cada paso sobre todo el sistema y todo el registro (referencia exacta).\n'
                      '# 40 bines de fase sobre 2 períodos (respuesta de período 2); celdas de lado 1 d. A diferencia de la guía, cada valor es la SUMA SOBRE LOS GRANOS DE LA CELDA DEL PROMEDIO TEMPORAL en el bin\n'
                      '# (por celda de área 1), no la suma sobre muestras grano-paso: n es el número medio de granos de la celda; dividir por n da la media por grano. Reducidas (m g d, sqrt(g d)).\n'
                      '# sum_Cv = P_tr_gg + P_tr_gw (potencia traslacional de contacto); sum_Fbv = P_lin (Karnopp); sum_D = D_gg + D_gw; T_in: potencia recibida de otros granos.\n'
                      + ''.join(l for l in ch if 'git:' in l)))
        fh.write('# columnas: ' + ' '.join(names) + '\n')
        np.savetxt(fh, np.column_stack(cols), fmt='%d %d %d' + ' %.9g' * 17)
    # tabla 5
    src = f'{fw}/potencia_pares_{CASO}.dat.gz'
    G = np.loadtxt(src, comments='#')
    with open(f'{out}/flujo_{CASO}.dat', 'w') as fh:
        fh.write(meta('# Tabla 5 de la guía, con las 8 regiones del simulador: 0 paredes, 1 cuña, 2 costados, 3 lecho bajo, 4 lecho alto, 5 chorro (-15 < y < 0), 6 aguas abajo, 7 fuera.\n'
                      '# desde, hacia (desde <= hacia): sum_T = potencia neta de la región `desde` a la `hacia` por contactos grano-grano (antisimétrica, T_ji = -T_ij; T_ii = 0); sum_D = disipación de los contactos entre ambas\n'
                      '# (desde = 0: grano-pared, con el grano en `hacia`); sum_Wpar = trabajo de las paredes sobre los granos de `hacia` (solo desde = 0). Potencia media en el bin, reducida.\n'))
        fh.write('# columnas: bin fase2 desde hacia sum_T sum_D sum_Wpar\n')
        np.savetxt(fh, G, fmt='%d %.9g %d %d %.9g %.9g %.9g')
    print(CASO, 'granos', n1, 'contactos', n3, 'celdas', len(C), 'flujo', len(G))
