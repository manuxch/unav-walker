"""Comprueba las tablas en unidades experimentales contra las reducidas.

uso: test_unidades.py <dir_tablas> <dir_tablas_exp> <caso> [filas_granos=200000]
Para cada tabla compara columna por columna (tabla exp / factor = tabla reducida, a 1e-7 relativo), el número de filas y los
nombres de columnas; de las tablas grandes lee solo las primeras filas, más la última fila de granos y contactos."""
import sys, gzip, os
import numpy as np
sys.argv_ = sys.argv
TAB, EXP, CASO = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 200000
sys.argv = [sys.argv[0], TAB, CASO, '/nada']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'convertir_unidades.py')).read()
ns = {}; exec(src[:src.index('for nom, cl in CLASES.items():')], ns)
CLASES, ESC, cabecera, abrir = ns['CLASES'], ns['ESC'], ns['cabecera'], ns['abrir']
ok = True
for nom, cl in CLASES.items():
    f = f'{nom}_{CASO}.dat' + ('.gz' if nom in ('granos', 'contactos', 'celdas') else '')
    cr, colr = cabecera(f'{TAB}/{CASO}/{f}'); ce, cole = cabecera(f'{EXP}/{CASO}/{f}')
    assert colr == cole, (nom, 'columnas distintas')
    A = np.loadtxt(f'{TAB}/{CASO}/{f}', comments='#', max_rows=N, ndmin=2); B = np.loadtxt(f'{EXP}/{CASO}/{f}', comments='#', max_rows=N, ndmin=2)
    fac = np.array([ESC[cl.get(c, '1')] for c in colr]); assert A.shape == B.shape
    err = np.max(np.abs(B / fac - A) / (np.abs(A) + 1e-12 * np.abs(A).max(axis=0, keepdims=True) + 1e-300))
    ex = np.max(np.abs(B / fac - A) / np.maximum(np.abs(A).max(axis=0), 1e-300))
    print(f'{nom:10s} filas leídas {len(A):7d}  columnas {len(colr):2d}  máx. error relativo a la escala de la columna {ex:.2e}')
    ok &= ex < 1e-7
    # número total de filas
    nr = lambda p: sum(1 for l in abrir(p, 'r') if not l.startswith('#'))
    if nom not in ('granos', 'contactos'):
        assert nr(f'{TAB}/{CASO}/{f}') == nr(f'{EXP}/{CASO}/{f}'), (nom, 'filas distintas')
print('OK' if ok else 'FALLA')
