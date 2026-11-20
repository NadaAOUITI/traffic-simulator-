"""
Module optimisation
===================
Fonctions accélérées du simulateur.

- Numba : JIT sur les boucles numériques (positions/vitesses en tableaux).
- Cython : version compilée en C du même calcul (optionnelle, nécessite un
  compilateur C ; sinon le module retombe sur la version Numba/Python).

La fonction publique `avancer_vehicules` choisit automatiquement la meilleure
implémentation disponible : Cython > Numba > Python pur.
"""

import numpy as np

try:
    from numba import njit
except ImportError:  # pragma: no cover
    def njit(*args, **kwargs):
        def deco(fn):
            return fn
        return deco


# ---------------------------------------------------------------------------
# Sélection de l'implémentation : Cython compilé > Numba > Python pur
# ---------------------------------------------------------------------------

_IMPL = "python"
_AVANCER = None

# 1. Cython compilé (.pyd / .so) — prioritaire s'il existe
try:
    from simulateur_trafic.core import _optim_cython as _cy  # type: ignore
    _AVANCER = _cy.avancer_vehicules
    _IMPL = "cython"
except Exception:  # pragma: no cover - module Cython non compilé
    pass

# 2. Numba JIT — utilisé si Cython n'est pas compilé
if _AVANCER is None:
    try:
        from numba import njit as _njit

        @_njit(cache=True)
        def _avancer_numba(positions, vitesses, longueurs, delta_t):  # pragma: no cover
            n = positions.shape[0]
            for i in range(n):
                deplacement = vitesses[i] * (delta_t / 3600.0)
                nouvelle = positions[i] + deplacement
                if nouvelle > longueurs[i]:
                    nouvelle = longueurs[i]
                positions[i] = nouvelle
            return positions

        _AVANCER = _avancer_numba
        _IMPL = "numba"
    except ImportError:  # pragma: no cover
        pass

# 3. Python pur — dernier recours
if _AVANCER is None:
    def _avancer_python(positions, vitesses, longueurs, delta_t):  # pragma: no cover
        for i in range(positions.shape[0]):
            deplacement = vitesses[i] * (delta_t / 3600.0)
            nouvelle = positions[i] + deplacement
            if nouvelle > longueurs[i]:
                nouvelle = longueurs[i]
            positions[i] = nouvelle
        return positions

    _AVANCER = _avancer_python
    _IMPL = "python"


def avancer_vehicules(positions, vitesses, longueurs, delta_t):
    """
    Point d'entrée unique : avance tous les véhicules d'un pas de temps.

    Sélectionne automatiquement l'implémentation la plus rapide disponible :
    1. Cython compilé (si disponible)
    2. Numba JIT
    3. Boucle Python pure (dernier recours)

    Args:
        positions (array-like): positions en km, modifiées en place.
        vitesses (array-like): vitesses en km/h.
        longueurs (array-like): longueur de route par véhicule en km.
        delta_t (float): pas de temps en secondes.

    Returns:
        numpy.ndarray: tableau des nouvelles positions.
    """
    pos = np.asarray(positions, dtype=np.float64)
    vit = np.asarray(vitesses, dtype=np.float64)
    lon = np.asarray(longueurs, dtype=np.float64)
    return _AVANCER(pos, vit, lon, float(delta_t))


def implementation_utilisee():
    """Retourne le nom de l'implémentation actuellement active."""
    return _IMPL
