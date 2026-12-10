"""Genera ruido/tablas-ruido.tex (tablas del informe con ruido) desde proc/ruido."""
import pandas as pd
R = '/data/manuel/granular/anal-unav/proc/ruido'; O = '/home/manuel/granular/unav-walker/docs/validacion-potencia/ruido'
S = 's0.00014_r0'; U = ('1', '0.5', '0.3'); nom = lambda c: c.replace('pot-', '')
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
    for tag, sg in (('s0_r0', '0'), (S, r'$1.4\times10^{-4}$')):
        D = pd.read_csv(f'{R}/{c}_{tag}/cobfid.csv', comment='#')
        for _, r in D.iterrows():
            if tag == 's0_r0' and r.umbral != 1: continue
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
open(f'{O}/tablas-ruido.tex', 'w').write(''.join(L))
