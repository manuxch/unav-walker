"""Prueba de ida y vuelta: las tablas convertidas se leen con el paquete del coautor y reproducen las salidas originales."""
import sys, gzip, numpy as np
sys.path.insert(0, '/data/manuel/granular/anal-unav/proc/scripts')
import io_sim_gz as io
caso = sys.argv[1]; root = '/data/manuel/granular/anal-unav'
d, tg = 0.5, (0.5 / 980) ** 0.5
sim = io.leer_granos(f'{root}/tablas/{caso}/granos_{caso}.dat.gz', d, tg)
base = io.leer_base(f'{root}/tablas/{caso}/base_{caso}.dat', d, tg)
Z = np.load(f'{root}/proc/{caso}.npz')
print('frames', len(sim['frame']), 'granos', len(sim['gID']), 'meta:', {k: sim['meta'][k] for k in ('Gamma', 'rho', 'phi', 'f')})
assert len(sim['frame']) == 4000
gi = sim['gID']; ok = np.isfinite(sim['x'])
def cmp(a, b, nombre, esc):
    m = ok & np.isfinite(b[gi, :])
    e = np.nanmax(np.abs(a[m] - b[gi, :][m] * esc)); s = np.nanmax(np.abs(b[gi, :][m] * esc))
    print('%-6s max|dif| = %.2e (escala %.2e)' % (nombre, e, s)); assert e <= 1e-6 * max(s, 1)
cmp(sim['x'], Z['x'], 'x', d); cmp(sim['y'], Z['y'], 'y', d)
cmp(sim['vx'], Z['vx'], 'vx', d / tg); cmp(sim['vy'], Z['vy'], 'vy', d / tg)
cmp(sim['Cgy'], Z['Cgg_y'], 'Cgy', 980.0); cmp(sim['Cwy'], Z['Cgw_y'], 'Cwy', 980.0)
cmp(sim['Fby'], Z['Fb_y'], 'Fby', 980.0)
assert np.allclose(sim['t'], Z['t'] * tg)
# fracción de granos del silo presentes en la tabla frente al total por frame
print('granos por frame en la tabla: media %.0f' % ok.sum(0).mean())
B = np.loadtxt(f'{root}/casos/{caso}/frames_walker/base_{caso}.dat', comments='#')
assert np.allclose(base['xB'], B[:, 5] * d) and np.allclose(base['aB'], B[:, 7] * d / tg**2)
# contactos: un frame contra el original
meta, con = io.leer_contactos(f'{root}/tablas/{caso}/contactos_{caso}.dat.gz')
f0 = int(con['frame'].iloc[0]); nroi = (con['frame'] == f0).sum()
orig = [l.split() for l in gzip.open(f'{root}/casos/{caso}/frames_walker/fc_{caso}_{f0:06d}.dat.gz', 'rt') if l[0] != '#']
nr = sum(1 for p in orig if abs(float(p[2])) <= 18.6 and -20 <= float(p[3]) <= 40)
print('contactos frame %d: tabla %d, original en ROI %d, paredes (idB<0) %d' % (f0, nroi, nr, (con[con.frame == f0].idB < 0).sum()))
assert nroi == nr
print('frames de contactos:', con['frame'].nunique(), ' OK')
# celdas y flujo
cel = np.loadtxt(f'{root}/tablas/{caso}/celdas_{caso}.dat.gz', comments='#'); G = np.loadtxt(f'{root}/tablas/{caso}/flujo_{caso}.dat', comments='#')
print('celdas', cel.shape, ' flujo', G.shape, ' sum_D total celdas %.5f' % cel[:, 10].sum(), ' sum_D total flujo %.5f' % G[:, 5].sum())
assert abs(cel[:, 10].sum() / G[:, 5].sum() - 1) < 1e-3
print('TEST OK')
