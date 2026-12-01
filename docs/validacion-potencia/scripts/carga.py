"""Carga los .fz.gz de un caso en matrices (grano, frame) y las guarda en npz."""
import sys, glob, gzip, re, os
import numpy as np
from multiprocessing import Pool

COLS = "gID type x y theta vx vy w Cgg_x Cgg_y Cgw_x Cgw_y tau_c Fb_x Fb_y tau_b P_tr_gg P_tr_gw P_rot P_lin P_piv P_par T_in D_gg D_gw".split()
KEEP64 = ("x", "y")

def leer(f):
    with gzip.open(f, 'rt') as fh:
        t = fase = None
        for l in fh:
            if l.startswith('# nStep'):
                m = re.search(r'n_frame: (\d+) t: ([\d.eE+-]+).*fase: ([\d.eE+-]+)', l)
                nf, t, fase = int(m.group(1)), float(m.group(2)), float(m.group(3))
                break
    a = np.loadtxt(f, comments='#', ndmin=2)
    return nf, t, fase, a

def main(root, caso, out):
    fs = glob.glob(f'{root}/{caso}/frames_walker/{caso}_*.fz.gz')
    with Pool(8) as p:
        R = p.map(leer, fs, chunksize=20)
    R.sort(key=lambda r: r[0])
    ng = int(max(r[3][:, 0].max() for r in R)) + 1
    nf = len(R)
    M = {c: np.full((ng, nf), np.nan, dtype=np.float64 if c in KEEP64 else np.float32) for c in COLS[2:]}
    tipo = np.full(ng, -1, dtype=np.int8)
    for j, (n, t, fa, a) in enumerate(R):
        g = a[:, 0].astype(int)
        tipo[g] = a[:, 1].astype(np.int8)
        for k, c in enumerate(COLS[2:], start=2):
            M[c][g, j] = a[:, k]
    np.savez(out, frame=np.array([r[0] for r in R]), t=np.array([r[1] for r in R]),
             fase_rad=np.array([r[2] for r in R]), tipo=tipo, **M)

if __name__ == '__main__':
    main(*sys.argv[1:4])
