"""Envoltorio de io_sim.py (paquete analisis_sintetico) que admite tablas comprimidas (.gz).
Uso: import io_sim_gz  (antes de importar io_sim) o  from io_sim_gz import leer_granos, ..."""
import gzip, sys
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import io_sim

def leer_cabecera(ruta):
    meta, cols = {}, None
    op = gzip.open if str(ruta).endswith('.gz') else open
    with op(ruta, 'rt') as fh:
        for linea in fh:
            if not linea.startswith('#'): break
            txt = linea[1:].strip()
            if txt.lower().startswith('columnas:'): cols = txt.split(':', 1)[1].split()
            elif '=' in txt:
                k, v = txt.split('=', 1); v = v.strip()
                try: v = float(v)
                except ValueError: pass
                meta[k.strip()] = v
    return meta, cols

io_sim.leer_cabecera = leer_cabecera
from io_sim import leer_granos, leer_base, leer_contactos, leer_celdas, leer_flujo
