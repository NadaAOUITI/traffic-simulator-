import time
import numpy as np
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.vehicule import Vehicule
from simulateur_trafic.core.optimisation import avancer_vehicules, implementation_utilisee

NB_ROUTES = 50
NB_VEHICULES = 20000
NB_TOURS = 2000
DELTA_T = 1

routes = [Route(f"R{i}", 100, 90) for i in range(NB_ROUTES)]

for i in range(NB_VEHICULES):
    route = routes[i % NB_ROUTES]
    v = Vehicule(f"V{i}", 50, route)
    route.ajouter_vehicule(v)

# --- Version objet (Python pur, chemin historique) ---
debut = time.perf_counter()
for _ in range(NB_TOURS):
    for route in routes:
        route.mettre_a_jour_vehicules(DELTA_T)
        route.est_congestionnee()
fin = time.perf_counter()
temps_objets = fin - debut
print(f"[objets Python]   Temps total : {temps_objets:.2f} secondes")

# --- Boucle pure Python sur tableaux (référence) ---
positions = np.zeros(NB_VEHICULES)
vitesses = np.full(NB_VEHICULES, 50.0)
longueurs = np.full(NB_VEHICULES, 100.0)

def _avancer_python(positions, vitesses, longueurs, delta_t):
    for i in range(positions.shape[0]):
        deplacement = vitesses[i] * (delta_t / 3600.0)
        nouvelle = positions[i] + deplacement
        if nouvelle > longueurs[i]:
            nouvelle = longueurs[i]
        positions[i] = nouvelle
    return positions

# Pré-chauffe JIT (compile la version Numba/Cython si applicable)
avancer_vehicules(positions.copy(), vitesses, longueurs, DELTA_T)

debut = time.perf_counter()
for _ in range(NB_TOURS):
    _avancer_python(positions, vitesses, longueurs, DELTA_T)
fin = time.perf_counter()
temps_python = fin - debut
print(f"[boucle Python]   Temps total : {temps_python:.2f} secondes")

# --- Version optimisée (Numba / Cython) ---
debut = time.perf_counter()
for _ in range(NB_TOURS):
    avancer_vehicules(positions, vitesses, longueurs, DELTA_T)
fin = time.perf_counter()
temps_optimise = fin - debut
print(f"[optimise {implementation_utilisee()}]  Temps total : {temps_optimise:.2f} secondes")
print(f"Speedup vs objets : {temps_objets / temps_optimise:.1f}x")
print(f"Speedup vs python : {temps_python / temps_optimise:.1f}x")

# --- Comparaison Cython / Numba sur la même boucle ---
print("\nComparaison des implémentations (même boucle, {} tours) :".format(NB_TOURS))
resultats = {"Python pur": temps_python}


def _chronometrer(fonction):
    pos = np.zeros(NB_VEHICULES)
    fonction(pos, vitesses, longueurs, DELTA_T)  # pré-chauffe
    debut = time.perf_counter()
    for _ in range(NB_TOURS):
        fonction(pos, vitesses, longueurs, DELTA_T)
    return time.perf_counter() - debut


try:
    from numba import njit
    resultats["Numba"] = _chronometrer(njit(cache=True)(_avancer_python))
except ImportError:
    print("  Numba non disponible.")

try:
    from simulateur_trafic.core import _optim_cython
    resultats["Cython"] = _chronometrer(_optim_cython.avancer_vehicules)
except ImportError:
    print("  Cython non compilé (python setup_build.py build_ext --inplace).")

for nom, temps in resultats.items():
    print(f"  {nom:<11}: {temps:8.4f} s   (x{temps_python / temps:,.0f} vs Python pur)")
