"""Película de muestra: potencia exacta e inferida por grano en el ROI, a lo largo de dos períodos.
uso: pelicula.py <caso> [frame_inicial=2000] [n_cuadros=200] [fps_salida=25]"""
import sys, os, re, subprocess, shutil
import numpy as np
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import emular_camara
from emular_camara import Camara, emular, emular_base
if not os.environ.get('GRILLA'): emular_camara.submuestrear = lambda t, fps: np.arange(len(t))   # todos los cuadros (ver validar.py)
from comparar import analizar
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.patches import Circle
from matplotlib.colors import AsinhNorm

caso = sys.argv[1]; f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
nf_ = int(sys.argv[3]) if len(sys.argv) > 3 else 200; fps_out = int(sys.argv[4]) if len(sys.argv) > 4 else 25
root = '/data/manuel/granular/anal-unav'; out = f'{root}/proc/pelicula'; os.makedirs(out, exist_ok=True)
tmp = f'{out}/_cuadros_{caso}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
d_cm, g_cm = 0.5, 980.0; Tm = (d_cm / g_cm) ** 0.5; Pesc = g_cm * d_cm / Tm
roi = (-9.3, 9.3, -10.0, 20.0)
Z = np.load(f'{root}/proc/{caso}.npz')
B = np.loadtxt(f'{root}/casos/{caso}/frames_walker/base_{caso}.dat', comments='#')
hdr = open(f'{root}/casos/{caso}/frames_walker/base_{caso}.dat').read(3000)
f_red = float(re.search(r'f = ([\d.eE+-]+)', hdr).group(1)); f0_hz = f_red / Tm
pin = open([f'{root}/casos/{caso}/' + q for q in os.listdir(f'{root}/casos/{caso}') if q.startswith('p-')][0], encoding='utf-8', errors='replace').read()
m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M); mu_d = float(m.group(7))
mov = bool(re.search(r'^paredes_moviles:\s*T', pin, re.M))
sim = {'t': Z['t'] * Tm, 'fase': B[:, 3] / (2 * np.pi), 'x': Z['x'] * d_cm, 'y': Z['y'] * d_cm}
base = {'t': B[:, 2] * Tm, 'xB': B[:, 5] * d_cm, 'vB': B[:, 6] * d_cm / Tm, 'aB': B[:, 7] * d_cm / Tm**2}
tc, X, Y, idx = emular(sim, Camara(fps=2000, sigma=0.0, pixel=0.0, roi=roi))
tB, xB = emular_base(base, idx, sigma=0.0)
inf = analizar(tc, X, Y, tB, xB, f0=f0_hz, mu=mu_d, eje_base='y')
fase = (inf['fase'] + 0.5) % 1.0                     # convención del PRL
Ptr = (Z['P_tr_gg'][:, idx] + Z['P_tr_gw'][:, idx]).astype(np.float64) * Pesc
th = Z['theta'][:, idx].astype(np.float64)
val = inf['valido'] & np.isfinite(X); Pinf = inf['P']
sl = slice(f0, f0 + nf_)
tot_ex = np.nansum(np.where(np.isfinite(X), Ptr, 0), 0); tot_exv = np.nansum(np.where(val, Ptr, 0), 0); tot_inf = np.nansum(np.where(val, Pinf, 0), 0)
vmax = np.nanpercentile(np.abs(Ptr[:, sl][np.isfinite(X[:, sl])]), 99.5)
norm = AsinhNorm(linear_width=0.03 * vmax, vmin=-vmax, vmax=vmax); cmap = plt.get_cmap('RdBu_r')
fig = plt.figure(figsize=(12.8, 7.2), dpi=100, layout='constrained')
gs = fig.add_gridspec(2, 3, height_ratios=[3.2, 1.3], width_ratios=[1, 1, 0.0001])
axE = fig.add_subplot(gs[0, 0]); axI = fig.add_subplot(gs[0, 1]); axT = fig.add_subplot(gs[1, :2])
for ax, tit in ((axE, 'potencia de contacto exacta (todos los granos)'), (axI, 'inferida del movimiento (gris: no inferible, |v − vB| < 1 cm/s)')):
    ax.set_xlim(roi[0], roi[1]); ax.set_ylim(roi[2], roi[3]); ax.set_aspect('equal'); ax.set_title(tit, fontsize=9); ax.set_xlabel('x (cm)'); ax.set_ylabel('y (cm)')
    ax.axhline(0, color='0.6', lw=0.6, ls=':')
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap); cb = fig.colorbar(sm, ax=[axE, axI], fraction=0.03, pad=0.02, shrink=0.8); cb.set_label('potencia por unidad de masa (cm²/s³)')
tt = np.arange(nf_)
axT.plot(tt, tot_ex[sl], 'k-', lw=1.0, label='exacta (todos)'); axT.plot(tt, tot_exv[sl], '-', color='tab:blue', lw=1.0, label='exacta (solo deslizando)'); axT.plot(tt, tot_inf[sl], '--', color='tab:red', lw=1.0, label='inferida')
axT.set_xlim(0, nf_ - 1); axT.set_ylabel('total en el ROI (cm²/s³)'); axT.set_xlabel('cuadro (2000 fps)'); axT.legend(fontsize=7, ncol=3, frameon=True, facecolor='white', edgecolor='none', loc='center right')
cur = axT.axvline(0, color='0.3', lw=1)
txt = fig.suptitle('', fontsize=10)
# cuadros: todos en los pulsos (potencia total > 5% del pico, con margen de 8 cuadros) y uno de cada 5 fuera
act = np.abs(tot_ex[sl]) > 0.05 * np.abs(tot_ex[sl]).max()
act = np.convolve(act.astype(float), np.ones(17), mode='same') > 0
lista = [k for k in range(nf_) if act[k] or k % 5 == 0]
for n_, k in enumerate(lista):
    j = f0 + k
    for ax in (axE, axI):
        for c in list(ax.collections): c.remove()
    ok = np.isfinite(X[:, j])
    xs, ys = X[ok, j], Y[ok, j]; ang = th[ok, j]
    pe = Ptr[ok, j]; pi_ = Pinf[ok, j]; vv = val[ok, j]
    for ax, col in ((axE, cmap(norm(pe))), (axI, np.where(vv[:, None], cmap(norm(np.where(vv, pi_, 0))), np.array([[0.85, 0.85, 0.85, 1.0]])))):
        pc = PatchCollection([Circle((x, y), d_cm / 2) for x, y in zip(xs, ys)], facecolors=col, edgecolors='0.35', linewidths=0.3); ax.add_collection(pc)
    cur.set_xdata([k, k])
    txt.set_text(f'{caso}   t = {tc[j] / Tm:.2f}   fase = {fase[j]:.2f} (período {int(np.floor(f_red * tc[j] / Tm))}; 2000 fps; ×{2000 / fps_out:.0f} más lento en los pulsos, avance rápido fuera de ellos)')
    fig.savefig(f'{tmp}/c{n_:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps_out), '-i', f'{tmp}/c%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', f'{out}/{caso}.mp4'], check=True)
shutil.rmtree(tmp)
print('listo', f'{out}/{caso}.mp4')
