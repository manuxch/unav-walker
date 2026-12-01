#!/usr/bin/env python3
"""Figuras y tablas (tablas.tex) del informe validacion-potencia.tex.

uso: python3 figuras.py <dir_anal> [dir_salida=.]
  <dir_anal>: directorio con casos/<caso>/ (salidas extraídas) y proc/<caso>/ (CSV y JSON de validar.py y pares_resumen.py).
"""
import sys, os, re, json, glob, gzip, shutil
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(f'{out}/figuras', exist_ok=True)
casos = sorted(os.path.basename(p) for p in glob.glob(f'{root}/casos/pot-*'))
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
nombre = lambda c: c.replace('pot-', '')
R = {c: json.load(open(f'{root}/proc/{c}/resumen.json')) for c in casos}

def par(c, k):
    pin = open(glob.glob(f'{root}/casos/{c}/p-*.in')[0], encoding='utf-8', errors='replace').read()
    return float(re.search(r'^%s:\s*([\d.eE+-]+)' % k, pin, re.M).group(1)), pin

# ---------------- tabla de casos y control
filas = []
for c in casos:
    r, pin = par(c, 'radio_out_silo')
    m = re.search(r'^noTipoGranos:[^\n]*\n\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', pin, re.M)
    N0 = int(m.group(1)); mus, mud = float(m.group(6)), float(m.group(7))
    mov = 'sí' if re.search(r'^paredes_moviles:\s*T', pin, re.M) else 'no'
    out_txt = open(glob.glob(f'{root}/casos/{c}/flx_*.out')[0], encoding='utf-8', errors='replace').read()
    mm = re.search(r'Comienzo del registro: t = ([\d.]+) \(período (\d+)\), (\d+) granos', out_txt)
    t0, per0, ng = float(mm.group(1)), int(mm.group(2)), int(mm.group(3))
    E = np.loadtxt(f'{root}/casos/{c}/frames_walker/energy_{c}.dat', comments='#'); fu = E[E[:, 3] >= 499]
    Wcl = abs((fu[:, 8] + fu[:, 11] + fu[:, 13]).sum()) / np.abs(fu[:, 5]).sum()
    fl = np.loadtxt(f'{root}/casos/{c}/flx-{c}.dat', comments='#', ndmin=2)[:, 2]
    t1 = fu[-1, 2]; Q = ((fl >= t0) & (fl < t1)).sum() / (t1 - t0)
    S = R[c]
    filas.append(dict(c=c, r=r, N0=N0, mov=mov, G=S['gamma'], rho=S['rho'], phi=S['phi_prl'], mus=mus, mud=mud, t0=t0, per0=per0, ng=ng, Wcl=Wcl, Q=Q,
                      D=(fu[:, 16] + fu[:, 17]).mean(), Wpar=fu[:, 15].mean(), Wb=fu[:, 5].mean()))
L = []
L.append('% generado por figuras.py\n')
L.append('\\newcommand{\\tabcasos}{\\begin{tabular}{@{}lrcrrrrrr@{}}\\toprule\n Caso & $r$ & paredes & $N_0$ & $\\Gamma$ & $\\rho$ & $\\varphi$ & $\\mu_s=\\mu_d$ \\\\\\midrule\n')
for f in filas:
    L.append(f"\\code{{{nombre(f['c'])}}} & {f['r']:g} & {f['mov']} & {f['N0']} & {f['G']:.4f} & {f['rho']:.3f} & {f['phi']:.2f} & {f['mud']:.2f} \\\\\n")
L.append('\\bottomrule\\end{tabular}}\n')
L.append('\\newcommand{\\tabcontrol}{\\begin{tabular}{@{}lrrrrrrr@{}}\\toprule\n Caso & $t_\\text{ini}$ & período & granos & $Q$ & $\\ave{W_b}$ & $\\ave{D}$ & cierre \\\\\n & & & en el silo & ($1/\\sqrt{d/g}$) & \\multicolumn{2}{c}{($mgd$ por período)} & \\\\\\midrule\n')
for f in filas:
    L.append(f"\\code{{{nombre(f['c'])}}} & {f['t0']:.0f} & {f['per0']} & {f['ng']} & {f['Q']:.3f} & {f['Wb']:.1f} & {f['D']:.1f} & {f['Wcl']:.1e} \\\\\n")
L.append('\\bottomrule\\end{tabular}}\n')

# ---------------- totales exacta / inferida
L.append('\\newcommand{\\tabtotal}{\\begin{tabular}{@{}lrrrrrr@{}}\\toprule\n Caso & deslizando & exacta & exacta (desl.) & inferida (desl.) & inferida / exacta (desl.) & extrapolada / exacta \\\\\\midrule\n')
for c in casos:
    S = R[c]; t = S['regiones']['TOTAL']
    L.append(f"\\code{{{nombre(c)}}} & {100*S['frac_deslizando']:.0f}\\,\\% & {t['exacta']:.2f} & {t['exacta_desl']:.2f} & {t['inf_desl']:.2f} & {t['inf_desl']/t['exacta_desl']:.2f} & {t['inf_extrap']/t['exacta']:.2f} \\\\\n")
L.append('\\bottomrule\\end{tabular}}\n')

# ---------------- regiones de un caso
def tab_regiones(nom_cmd, c):
    S = R[c]
    s = f'\\newcommand{{\\{nom_cmd}}}{{\\begin{{tabular}}{{@{{}}lrrrrrr@{{}}}}\\toprule\n Región & $N$ & desl. & exacta & exacta (desl.) & inferida (desl.) & extrapolada \\\\\\midrule\n'
    for k, v in S['regiones'].items():
        if k == 'TOTAL': continue
        s += f"{k} & {v['N']:.0f} & {100*v['f_desl']:.0f}\\,\\% & {v['exacta']:.3f} & {v['exacta_desl']:.3f} & {v['inf_desl']:.3f} & {v['inf_extrap']:.3f} \\\\\n"
    t = S['regiones']['TOTAL']
    s += f"\\midrule\nTotal & {t['N']:.0f} & & {t['exacta']:.2f} & {t['exacta_desl']:.2f} & {t['inf_desl']:.2f} & {t['inf_extrap']:.2f} \\\\\n\\bottomrule\\end{{tabular}}}}\n"
    return s
L.append(tab_regiones('tabregfija', 'pot-090-f')); L.append(tab_regiones('tabregmovil', 'pot-090-m'))

# ---------------- pares: disipación y transferencia por región
def tab_pares(nom_cmd, c):
    rows = [l.strip().split(',') for l in open(f'{root}/proc/{c}/pares_regiones.csv') if not l.startswith('#')][1:]
    s = f'\\newcommand{{\\{nom_cmd}}}{{\\begin{{tabular}}{{@{{}}lrrrr@{{}}}}\\toprule\n Región & $D$ & $W_\\text{{par}}$ & cedida a otras regiones & $P$ neta \\\\\\midrule\n'
    for r in rows:
        if r[0] in ('fuera',): continue
        if r[0] == 'TOTAL': s += '\\midrule\n'
        s += f"{r[0] if r[0] != 'TOTAL' else 'Total'} & {float(r[1]):.2f} & {float(r[2]):.2f} & {float(r[3]):.2f} & {float(r[4]):.2f} \\\\\n"
    return s + '\\bottomrule\\end{tabular}}\n'
L.append(tab_pares('tabparesfija', 'pot-090-f')); L.append(tab_pares('tabparesmovil', 'pot-090-m'))

# ---------------- celda a celda
L.append('\\newcommand{\\tabceldas}{\\begin{tabular}{@{}lrrrrrr@{}}\\toprule\n Caso & ventana & fase & pendiente & ordenada & $r$ & celdas \\\\\\midrule\n')
for c in casos:
    S = R[c]
    for f in S['celdas']:
        if f['ventana'] not in ('ciclo', 'evento'): continue
        w = {'ciclo': '0--1', 'evento': '%.2f--%.2f' % tuple(S['ventana_evento'])}[f['ventana']]
        L.append(f"\\code{{{nombre(c)}}} & {f['ventana']} & {w} & {f['pendiente']:.2f} & {f['ordenada']:.1f} & {f['r']:.2f} & {f['celdas']} \\\\\n")
    L.append('\\addlinespace\n')
L.append('\\bottomrule\\end{tabular}}\n')
txt = ''.join(L)
txt = re.sub(r'(?<![\w\\-])-(?=\d)', '$-$', txt).replace('$-$0.00 ', '0.00 ').replace('$-$0.00\\', '0.00\\')
open(f'{out}/tablas.tex', 'w').write(txt)

# ---------------- figura: curvas de fase
fig, axs = plt.subplots(3, 3, figsize=(10, 7.5), sharex=True, layout='constrained')
orden = ['pot-053-f', 'pot-090-f', 'pot-120-f', 'pot-053-m', 'pot-090-m', 'pot-120-m', 'pot-230-f', 'pot-230-m', 'pot-090-p']
for ax, c in zip(axs.flat, orden):
    d = np.loadtxt(f'{root}/proc/{c}/fase40.csv', delimiter=',', skiprows=2)
    ax.plot(d[:, 1], d[:, 3], 'k-', lw=1.2, label='exacta (todos)')
    ax.plot(d[:, 1], d[:, 4], '-', color='tab:blue', lw=1.2, label='exacta (solo deslizando)')
    ax.plot(d[:, 1], d[:, 5], '--', color='tab:red', lw=1.2, label='inferida')
    ax.set_title(nombre(c)); ax.axhline(0, color='0.8', lw=0.6, zorder=0)
for ax in axs[:, 0]: ax.set_ylabel(r'$mgd$ / período')
for ax in axs[-1]: ax.set_xlabel(r'fase ($ft$ módulo 2)')
axs[0, 0].legend(fontsize=7, frameon=False)
fig.savefig(f'{out}/figuras/fase-casos.pdf'); plt.close(fig)

# ---------------- figura: totales normalizados
fig, ax = plt.subplots(figsize=(8, 3.4), layout='constrained')
x = np.arange(len(casos)); w = 0.2
for k, (clave, etq, col) in enumerate([('exacta', 'exacta (todos)', 'k'), ('exacta_desl', 'exacta (solo deslizando)', 'tab:blue'), ('inf_desl', 'inferida (deslizando)', 'tab:red'), ('inf_extrap', 'inferida extrapolada', 'tab:orange')]):
    v = [R[c]['regiones']['TOTAL'][clave] / R[c]['regiones']['TOTAL']['exacta'] for c in casos]
    ax.bar(x + (k - 1.5) * w, v, w, label=etq, color=col)
ax.axhline(1, color='0.5', lw=0.7, ls=':')
ax.set_xticks(x); ax.set_xticklabels([nombre(c) for c in casos]); ax.set_ylabel('potencia total en el ROI\n/ exacta'); ax.legend(fontsize=7, ncol=2, frameon=False)
fig.savefig(f'{out}/figuras/totales.pdf'); plt.close(fig)

# ---------------- mapas: copiar las figuras de validar.py
for c in ('pot-090-f', 'pot-090-m', 'pot-090-p'):
    shutil.copy(f'{root}/proc/{c}/comparacion.png', f'{out}/figuras/mapas-{nombre(c)}.png')
print('listo:', out)
