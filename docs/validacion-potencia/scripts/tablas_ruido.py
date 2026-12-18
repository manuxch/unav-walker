"""Genera ruido/tablas-ruido.tex (tablas del informe con ruido) desde proc/ruido."""
import pandas as pd
R = '/data/manuel/granular/anal-unav/proc/ruido'; O = '/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido'
S = 's0.00014_r0_unif'; U = ('1', '0.5', '0.3'); nom = lambda c: c.replace('pot-', '')
n = lambda v, d=1: f'{v:.{d}f}'.replace('-', '$-$')
L = []
for c in ('pot-053-f', 'pot-053-m'):
    s = r'\newcommand{\tabfuerza' + c[-1] + r'}{\begin{tabular}{@{}l' + 'r' * 1 + 'rrr' * 3 + r'@{}}\toprule' + '\n'
    s += r' & & \multicolumn{3}{c}{1 cm/s} & \multicolumn{3}{c}{0.5 cm/s} & \multicolumn{3}{c}{0.3 cm/s} \\' + '\n'
    s += r'\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}' + '\n'
    s += r'Región & $N$ & ex. & ex.$_v$ & inf. & ex. & ex.$_v$ & inf. & ex. & ex.$_v$ & inf. \\\midrule' + '\n'
    D = {u: pd.read_csv(f'{R}/{c}_{S}/fuerza_regiones_u{u}.csv', comment='#') for u in U}
    for i, r in D['1'].iterrows():
        if r.region == 'TOTAL': s += r'\midrule' + '\n'
        s += f'{r.region} & {r.N_medio:.0f}'
        for u in U:
            q = D[u].iloc[i]; s += f' & {n(q.F_exacta_todas, 0)} & {n(q.F_exacta_validas, 0)} & {n(q.F_inferida_validas, 0)}'
        s += r' \\' + '\n'
    L.append(s + r'\bottomrule\end{tabular}}' + '\n')
A = pd.read_csv(f'{O}/eje_ajuste.csv')
s = r'\newcommand{\tabeje}{\begin{tabular}{@{}llrrrrr@{}}\toprule' + '\n' + r'Caso & Serie & umbral & $y_0$ (cm) & $\tau$ (ms) & $v_D$ (cm/s) & $r$ \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-053-m'):
    B = A[A.caso == c]; ex = B[(B.serie == 'exacta_todas') & (B.umbral == 1)].iloc[0]
    s += f'\\code{{{nom(c)}}} & exacta (todas) & --- & {ex.cruce_F_y} & {ex.tau_ms:.1f} & {ex.vD:.2f} & {ex.r:.3f} \\\\\n'
    for nm, lab in (('exacta_validas', 'exacta (válidas)'), ('inferida_validas', 'inferida')):
        for _, r in B[B.serie == nm].iterrows():
            s += f' & {lab} & {r.umbral:g} & {r.cruce_F_y} & {r.tau_ms:.1f} & {r.vD:.2f} & {r.r:.3f} \\\\\n'
    s += r'\addlinespace' + '\n'
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
s = r'\newcommand{\tabcobfidruido}{\begin{tabular}{@{}lrrrrrr@{}}\toprule' + '\n' + r'Caso & $\sigma$ (cm) & umbral & válidas & cobertura & fidelidad & inferida / exacta \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-053-m'):
    for tag, sg in (('s0_r0_unif', '0'), (S, r'$1.4\times10^{-4}$')):
        D = pd.read_csv(f'{R}/{c}_{tag}/cobfid.csv', comment='#')
        for _, r in D.iterrows():
            if tag == 's0_r0_unif' and r.umbral != 1: continue
            s += f'\\code{{{nom(c)}}} & {sg} & {r.umbral:g} & {100*r.frac_validas:.0f}\\,\\% & {r.cobertura:.2f} & {r.fidelidad:.2f} & {r.inferida_sobre_exacta:.2f} \\\\\n'
    s += r'\addlinespace' + '\n'
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
s = r'\newcommand{\tabroi}{\begin{tabular}{@{}lrrrrrr@{}}\toprule' + '\n' + r'Caso & umbral & válidas & cobertura & fidelidad & inferida / exacta & exacta (m g d) \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-053-m'):
    D = pd.read_csv(f'{R}/{c}_{S}_roi-3.2_3.2_-3_13/cobfid.csv', comment='#')
    for _, r in D.iterrows():
        s += f'\\code{{{nom(c)}}} & {r.umbral:g} & {100*r.frac_validas:.0f}\\,\\% & {r.cobertura:.2f} & {r.fidelidad:.2f} & {r.inferida_sobre_exacta:.2f} & {n(r.exacta, 2)} \\\\\n'
    s += r'\addlinespace' + '\n'
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
import json
s = r'\newcommand{\tabpred}{\begin{tabular}{@{}lrrrrrr@{}}\toprule' + '\n' + r' & \multicolumn{3}{c}{ponderada por fase} & \multicolumn{3}{c}{$\chi_k=\bar\chi$ uniforme} \\\cmidrule(lr){2-4}\cmidrule(lr){5-7}' + '\n' + r'Caso & pendiente & $r$ & rms (cm/s) & pendiente & $r$ & rms (cm/s) \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-090-f'):
    j = json.load(open(f'{O}/prediccion_fase_{c}.json'))
    s += f"\\code{{{nom(c)}}} & {j['pend_pond']:.2f} & {j['r_pond']:.3f} & {j['rms_res_pond']:.2f} & {j['pend_unif']:.2f} & {j['r_unif']:.3f} & {j['rms_res_unif']:.2f} \\\\\n"
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
# ---- walker forzado por F_k exactas
s = r'\newcommand{\tabforzada}{\begin{tabular}{@{}llrrrr@{}}\toprule' + '\n' + r'Caso & Predicción & pendiente & $r$ & rms (cm/s) & lecho (cm/s) \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-090-f'):
    T = pd.read_csv(f'{O}/prediccion_forzada_{c}.csv'); J = json.load(open(f'{O}/prediccion_forzada_{c}.json'))
    lecho = {'walker forzado (no lineal)': J['lecho_forzado'], 'lineal, sum chi_k F_k dphi': J['lecho_lineal'], 'chi uniforme (10.19 ms)': J['lecho_unif']}
    for i, r in T.iterrows():
        nm = {'walker forzado (no lineal)': 'walker forzado (no lineal)', 'lineal, sum chi_k F_k dphi': r'lineal $\sum_k\chi_kF_k\Delta\varphi$', 'chi uniforme (10.19 ms)': r'$\chi$ uniforme'}[r.modelo]
        s += (f'\\code{{{nom(c)}}} & ' if i == 0 else ' & ') + f'{nm} & {r.pendiente:.2f} & {r.r:.3f} & {r.rms:.2f} & {n(lecho[r.modelo], 2)} \\\\\n'
    s += f' & observado $\\langle v\\rangle-v_0$ & & & & {n(J["lecho_obs"], 2)} \\\\\n' + r'\addlinespace' + '\n'
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
# residuo por franja de y (no lineal)
s = r'\newcommand{\tabresiduo}{\begin{tabular}{@{}lrrrrrr@{}}\toprule' + '\n' + r'Caso & $-10..-5$ & $-5..0$ & $0..2$ & $2..5$ & $5..10$ & $10..20$ \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-090-f'):
    P = pd.read_csv(f'{O}/prediccion_forzada_perfil_{c}.csv'); P = P[P.validos]; P['res'] = P.dv_obs - P.dv_forzado
    s += f'\\code{{{nom(c)}}}' + ''.join(f" & {n(P.res[(P.y >= a) & (P.y < b)].mean(), 2)}" for a, b in ((-10, -5), (-5, 0), (0, 2), (2, 5), (5, 10), (10, 20))) + r' \\' + '\n'
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
# granos libres
s = r'\newcommand{\tablibres}{\begin{tabular}{@{}llrrr@{}}\toprule' + '\n' + r'Caso & Banda en $y$ (cm) & segmentos & $\langle v\rangle$ (cm/s) & error \\\midrule' + '\n'
for c in ('pot-053-f', 'pot-090-f'):
    G = pd.read_csv(f'{O}/granos_libres_{c}.csv'); G = G[(G.ciclos_min == 1) & G.v_media.notna()]
    for i, (_, r) in enumerate(G.iterrows()):
        if r.banda.startswith('-25'): continue
        b = {'y < -15 (aguas abajo)': '$y<-15$', '-15 < y < -5 (chorro)': '$-15<y<-5$'}[r.banda]
        s += (f'\\code{{{nom(c)}}}' if i == 0 else '') + f' & {b} & {int(r.segmentos)} & {r.v_media:.3f} & {r.error:.4f} \\\\\n'
    s += r'\addlinespace' + '\n'
L.append(s + r'\bottomrule\end{tabular}}' + '\n')
# cuadros descartados por submuestrear()
desc = [('053-f', 5.6), ('053-m', 4.4), ('090-f', 0.5), ('090-m', 5.6), ('090-p', 5.6), ('120-f', 5.6), ('120-m', 5.6), ('230-f', 5.6), ('230-m', 5.1)]
s = r'\newcommand{\tabdescartados}{\begin{tabular}{@{}l' + 'r' * len(desc) + r'@{}}\toprule' + '\n' + 'Caso' + ''.join(f' & \\code{{{a}}}' for a, _ in desc) + r' \\\midrule' + '\n' + 'cuadros descartados' + ''.join(f' & {b:.1f}\\,\\%' for _, b in desc) + r' \\\bottomrule\end{tabular}}' + '\n'
L.append(s)
open(f'{O}/tablas-ruido.tex', 'w').write(''.join(L))
