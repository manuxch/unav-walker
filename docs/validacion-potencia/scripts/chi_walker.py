"""Recalcula los chi_k (10 ventanas de fase) con el walker de Coulomb del paquete, para fijar la convención de fase.
Ventana k = [k/10,(k+1)/10) de la fase de ajustar_base sobre la posición de la base. Fuerza solo dentro de la ventana
(media sobre el ciclo 0.005 g); chi_k = (deriva(f) - deriva(0)) / fuerza media."""
import sys, numpy as np
sys.path.insert(0, '/home/manuel/granular/run-unav-walker/2026-12/analisis_sintetico')
import modelo_walker as mw
from inferir_fuerzas import ajustar_base
g = 980.0; f0 = 20.0; om = 2 * np.pi * f0; gam = 994.0; rho = 0.495; phi = 1.786; mu = 0.28   # base experimental (cm, s)
vB, aB = mw.base_biarmonica(gam, rho, phi, om)
T = 1 / f0
t = np.arange(0, 40 * T, T / 400); xB = np.cumsum(vB(t)) * (T / 400)           # posición de la base en la coordenada del walker
fase = ajustar_base(t, xB, f0)['fase']
def integrar_ventana(k, F, nper=40, pasos=2000):
    """walker con fuerza F (cm/s2) aplicada solo cuando la fase del ajuste cae en la ventana k; devuelve la deriva."""
    h = T / pasos; v = vB(0.0); pegado = True; vs = []
    for i in range(1, nper * pasos + 1):
        tt = i * h; a, vb = aB(tt), vB(tt)
        f = F if (k is not None and k / 10 <= float(fase(tt)) % 1 < (k + 1) / 10) else 0.0
        if pegado:
            if abs(a - f) <= mu * g: v = vb
            else: pegado = False; v += (np.sign(a - f) * mu * g + f) * h
        else:
            vr = v - vB(tt - h); vn = v + (-np.sign(vr) * mu * g + f) * h
            if np.sign(vn - vb) != np.sign(vr) and abs(a - f) <= mu * g: vn = vb; pegado = True
            v = vn
        if i > 30 * pasos: vs.append(v)
    return np.mean(vs)
v0 = integrar_ventana(None, 0.0); print('v_D (coordenada del walker) = %.4f cm/s' % v0)
Fm = 0.005 * g
chi = [(integrar_ventana(k, Fm * 10) - v0) / Fm * 1e3 for k in range(10)]     # fuerza 10x dentro de la ventana -> media 0.005 g
print('chi_k (ms):', np.round(chi, 2), ' media', np.mean(chi).round(2))
