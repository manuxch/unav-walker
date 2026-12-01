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

# ---------------- cobertura x fidelidad
L.append('\\newcommand{\\tabcobfid}{\\begin{tabular}{@{}lrrr@{}}\\toprule\n Caso & cobertura & fidelidad & inferida / exacta \\\\\n & exacta (desl.) / exacta & inferida (desl.) / exacta (desl.) & \\\\\\midrule\n')
for c in casos:
    t = R[c]['regiones']['TOTAL']
    L.append(f"\\code{{{nombre(c)}}} & {t['exacta_desl']/t['exacta']:.2f} & {t['inf_desl']/t['exacta_desl']:.2f} & {t['inf_desl']/t['exacta']:.2f} \\\\\n")
L.append('\\bottomrule\\end{tabular}}\n')

# ---------------- umbral de deslizamiento (prueba puntual)
L.append('\\newcommand{\\tabumbral}{\\begin{tabular}{@{}lrrrrrr@{}}\\toprule\n Caso & umbral (cm/s) & deslizando & cobertura & fidelidad & inferida / exacta & $r$ por bin \\\\\\midrule\n')
for c in ('pot-090-f', 'pot-090-m', 'pot-090-p'):
    for u, suf in ((1, ''), (0.3, '_umbral0.3'), (0.1, '_umbral0.1')):
        S = json.load(open(f'{root}/proc/{c}{suf}/resumen.json')); t = S['regiones']['TOTAL']
        L.append(f"\\code{{{nombre(c)}}} & {u:g} & {100*S['frac_deslizando']:.0f}\\,\\% & {t['exacta_desl']/t['exacta']:.2f} & {t['inf_desl']/t['exacta_desl']:.2f} & {t['inf_desl']/t['exacta']:.2f} & {S['fase40']['r']:.2f} \\\\\n")
    L.append('\\addlinespace\n')
L.append('\\bottomrule\\end{tabular}}\n')

# ---------------- potencia por clase de |v - vB|
CD = json.load(open(f'{root}/proc/clases_deslizamiento.json'))
def tab_clases(nom_cmd, c):
    s = f'\\newcommand{{\\{nom_cmd}}}{{\\begin{{tabular}}{{@{{}}lrrr@{{}}}}\\toprule\n $|\\vect{{v}}-\\vect{{v}}_B|$ (cm/s) & muestras & potencia & disipación \\\\\\midrule\n'
    for q in CD[c]['clases']:
        s += f"{q['clase'].replace('-', '--')} & {100*q['frac_muestras']:.0f}\\,\\% & {100*q['frac_P']:.0f}\\,\\% & {100*q['frac_D']:.0f}\\,\\% \\\\\n"
    return s + '\\bottomrule\\end{tabular}}\n'
L.append(tab_clases('tabclasesfija', 'pot-090-f')); L.append(tab_clases('tabclasespro', 'pot-090-p'))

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


# ---------------- esquema de las ocho regiones (geometría de region_of en power_output.cpp, caso D = 9 d)
from matplotlib.patches import Polygon, Rectangle
Rs, rr, Hc, wc, yl, Lc, yf = 18.6, 4.5, 9.0, 5.0, 15.0, 15.0, -25.0   # R, r, h_cuña = 2r, costados, lecho, chorro, fuera
ytop, ybot = 46.0, -31.0
colr = {'cuña': '#c0504d', 'costados': '#f79646', 'lecho bajo': '#9bbb59', 'lecho alto': '#4bacc6', 'chorro': '#8064a2', 'aguas abajo': '#7f7f7f'}
fig, ax = plt.subplots(figsize=(6.2, 7.4), layout='constrained')
rect = lambda x0, x1, y0, y1, c, **kw: ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=c, ec='none', alpha=0.55, **kw))
rect(-Rs + wc, Rs - wc, yl, ytop, colr['lecho alto'])
rect(-Rs + wc, Rs - wc, 0, yl, colr['lecho bajo'])
for sg in (-1, 1): rect(min(sg * Rs, sg * (Rs - wc)), max(sg * Rs, sg * (Rs - wc)), 0, ytop, colr['costados'])
ax.add_patch(Polygon([(-rr, 0), (rr, 0), (rr + Hc, Hc), (-rr - Hc, Hc)], fc=colr['cuña'], ec='none', alpha=0.8))
rect(-Rs, Rs, -Lc, 0, colr['chorro'])
rect(-Rs, Rs, yf, -Lc, colr['aguas abajo'])
rect(-Rs, Rs, ybot, yf, '0.9', hatch='//')
# cotas de las franjas y paredes del silo (negro)
for y_ in (0, yl, -Lc, yf): ax.plot([-Rs - 1, Rs + 1], [y_, y_], color='0.35', lw=0.5, ls=':')
for sg in (-1, 1):
    ax.plot([sg * Rs, sg * Rs], [0, ytop], 'k', lw=2.2)
    ax.plot([sg * rr, sg * Rs], [0, 0], 'k', lw=2.2)
ax.plot([-Rs, -Rs], [ytop - 1.5, ytop + 0.5], 'w', lw=3); ax.plot([Rs, Rs], [ytop - 1.5, ytop + 0.5], 'w', lw=3)
ax.text(0, ytop - 1.0, '(el silo sigue hasta $H = 80\\,d$)', ha='center', fontsize=7.5, color='0.3')
# ROI del análisis (|x| <= 9.3 cm = 18.6 d, -10 <= y <= 20 cm = -20 .. 40 d)
ax.add_patch(Rectangle((-Rs, -20), 2 * Rs, 60, fc='none', ec='k', lw=1.1, ls='--'))
ax.text(Rs + 1.2, 38.0, 'ROI del análisis\n(líneas discontinuas)', va='top', ha='left', fontsize=8)
# nombres de las regiones
et = [('lecho alto', 0, 30), ('lecho bajo', 0, 7.0), ('costados', 0, 0), ('cuña', 0, 3.0), ('chorro', 0, -7.5), ('aguas abajo', 0, -20), ('fuera', 0, -28)]
ax.text(0, 30, 'lecho alto\n$y > 15\\,d$', ha='center', va='center', fontsize=9)
ax.text(0, 11.5, 'lecho bajo\n$0 \\leq y \\leq 15\\,d$', ha='center', va='center', fontsize=9)
ax.text(0, 3.6, 'cuña', ha='center', va='center', fontsize=9, color='w', weight='bold')
ax.text(0, -7.5, 'chorro\n$-15\\,d < y < 0$', ha='center', va='center', fontsize=9)
ax.text(0, -17.6, 'aguas abajo  ($-25\\,d \\leq y < -15\\,d$)', ha='center', va='center', fontsize=8.5)
ax.text(0, -28, 'fuera ($y < -25\\,d$)', ha='center', va='center', fontsize=8.5)
for sg in (-1, 1):
    ax.text(sg * (Rs - wc / 2), 28, 'costados', rotation=90, ha='center', va='center', fontsize=9)
ax.annotate('paredes\n(contactos\ngrano-pared)', xy=(Rs, 22), xytext=(Rs + 5.5, 24), fontsize=8.5, va='center', arrowprops=dict(arrowstyle='-', lw=0.6))
# cotas
ax.annotate('', xy=(-Rs, 36), xytext=(-Rs + wc, 36), arrowprops=dict(arrowstyle='<->', lw=0.7))
ax.text(-Rs + wc / 2, 34.2, '$5\\,d$', ha='center', fontsize=8)
ax.annotate('', xy=(-rr, -2.2), xytext=(rr, -2.2), arrowprops=dict(arrowstyle='<->', lw=0.7))
ax.text(0, 12.6, '', fontsize=8)
ax.text(rr + Hc + 0.8, Hc + 0.8, '$h_c = 2r$', fontsize=8, ha='left')
ax.text(0, -3.9, '$D = 2r$', ha='center', fontsize=8)
ax.set_xlim(-Rs - 3, Rs + 13); ax.set_ylim(ybot, ytop + 1.5); ax.set_aspect('equal')
ax.set_xlabel('$x\\;(d)$'); ax.set_ylabel('$y\\;(d)$   (orificio en $y = 0$, flujo hacia $-y$)')
ax.spines['left'].set_visible(True); ax.spines['bottom'].set_visible(True)
fig.savefig(f'{out}/figuras/regiones.pdf'); plt.close(fig)

# ---------------- diagrama de flujo de energía entre regiones (por período) y disipación por fase
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
nom_reg = ['cuña', 'costados', 'lecho bajo', 'lecho alto', 'chorro', 'aguas abajo']
pos = {'lecho alto': (5.0, 8.6), 'lecho bajo': (5.0, 6.0), 'costados': (1.3, 7.2), 'cuña': (5.0, 3.5), 'chorro': (5.0, 1.4), 'aguas abajo': (5.0, -0.5), 'paredes': (1.3, 4.1)}
def caja(ax, nombre_, txt, col):
    x, y = pos[nombre_]
    ax.add_patch(FancyBboxPatch((x - 1.15, y - 0.6), 2.3, 1.2, boxstyle='round,pad=0.05', fc=col, ec='0.3', lw=1))
    ax.text(x, y + 0.22, nombre_, ha='center', va='center', fontsize=8, weight='bold'); ax.text(x, y - 0.22, txt, ha='center', va='center', fontsize=7.5)
def flecha(ax, a, b, val, escala=0.55, color='tab:blue', dy_lab=0.0):
    if abs(val) < 0.05: return
    if val < 0: a, b, val = b, a, -val
    (x0, y0), (x1, y1) = pos[a], pos[b]
    dx, dy = x1 - x0, y1 - y0; n = np.hypot(dx, dy); ux, uy = dx / n, dy / n
    t = min(1.2 / abs(ux) if abs(ux) > 1e-9 else 1e9, 0.7 / abs(uy) if abs(uy) > 1e-9 else 1e9)
    p0 = (x0 + ux * t, y0 + uy * t); p1 = (x1 - ux * t, y1 - uy * t)
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=9 + 2 * np.sqrt(val), lw=0.8 + escala * np.sqrt(val) * 1.6, color=color, alpha=0.85))
    ax.text((p0[0] + p1[0]) / 2 + 0.35, (p0[1] + p1[1]) / 2 + dy_lab, f'{val:.1f}', fontsize=7.5, color=color, ha='left', va='center')
fig, axs = plt.subplots(1, 2, figsize=(10, 6.2), layout='constrained')
for ax, c, tit in zip(axs, ('pot-090-f', 'pot-090-m'), ('090-f (paredes fijas)', '090-m (paredes móviles)')):
    T = np.loadtxt(f'{root}/proc/{c}/T_entre_regiones.csv', delimiter=',')
    reg = {n: i for i, n in enumerate(['cuña', 'costados', 'lecho bajo', 'lecho alto', 'chorro', 'aguas abajo', 'fuera'])}
    pr = [l.strip().split(',') for l in open(f'{root}/proc/{c}/pares_regiones.csv') if not l.startswith('#')][1:]
    D = {r[0]: float(r[1]) for r in pr}; W = {r[0]: float(r[2]) for r in pr}
    ax.set_xlim(-0.5, 10.5); ax.set_ylim(-1.5, 9.6); ax.axis('off'); ax.set_title(tit, fontsize=10)
    for n in nom_reg: caja(ax, n, f'D = {D[n]:.1f}', '#f4e6d6')
    for a_, b_ in (('lecho alto', 'lecho bajo'), ('lecho bajo', 'cuña'), ('cuña', 'chorro'), ('chorro', 'aguas abajo'), ('costados', 'lecho bajo'), ('costados', 'lecho alto'), ('cuña', 'costados')):
        flecha(ax, a_, b_, T[reg[a_], reg[b_]])
    Wtot = sum(v for k, v in W.items() if k in nom_reg)
    if Wtot > 0.05:
        caja(ax, 'paredes', f"W = {Wtot:.1f}", '#dbe9f6')
        for n in ('costados', 'lecho bajo', 'cuña'):
            flecha(ax, 'paredes', n, W[n], color='tab:green', dy_lab=0.3)
fig.suptitle(r'Energía por período ($mgd$): $T$ entre regiones (azul), trabajo de las paredes (verde) y disipación $D$ en cada región', fontsize=9)
fig.savefig(f'{out}/figuras/flujo-energia.pdf'); plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=False, layout='constrained')
cols = ['#c0504d', '#f79646', '#9bbb59', '#4bacc6', '#8064a2', '#7f7f7f']
for ax, c in zip(axs, ('pot-090-f', 'pot-090-m')):
    f_red = 0.45175395; T_ = 1 / f_red
    G = np.loadtxt(f'{root}/casos/{c}/frames_walker/potencia_pares_{c}.dat.gz', comments='#')
    Db = np.zeros((6, 40))
    for r in G:
        ib, a, b, d = int(r[0]), int(r[2]), int(r[3]), r[5]
        if a == 0: Db[b - 1, ib] += d if b <= 6 else 0
        else:
            if a <= 6: Db[a - 1, ib] += d / 2
            if b <= 6: Db[b - 1, ib] += d / 2
    ax.stackplot((np.arange(40) + 0.5) / 20, Db * T_ / 20, labels=nom_reg, colors=cols, lw=0)
    ax.set_title(nombre(c)); ax.set_xlabel(r'fase ($ft$ módulo 2)'); ax.set_ylabel(r'$D$ disipada en el bin ($mgd$)')
axs[0].legend(fontsize=7, frameon=False, ncol=2)
fig.savefig(f'{out}/figuras/disipacion-fase.pdf'); plt.close(fig)

print('listo:', out)
