# cython: language_level=3, boundscheck=False, wraparound=False
# distutils: language=c
"""
Module Cython _optim_cython
===========================
Version compilée en C du calcul d'avancement des véhicules.

Compilation (nécessite un compilateur C, ex. MSVC ou MinGW) :

    pip install cython setuptools
    python setup_build.py build_ext --inplace

Sans compilateur, le fichier .py de même nom fournit une implémentation
Python équivalente (fallback).
"""

import numpy as np
cimport numpy as np


cpdef np.ndarray avancer_vehicules(
    double[::1] positions,
    double[::1] vitesses,
    double[::1] longueurs,
    double delta_t,
):
    """
    Avance tous les véhicules d'un pas delta_t secondes (version C).

    Modifie `positions` en place et la retourne sous forme de tableau NumPy.
    """
    cdef:
        Py_ssize_t i, n = positions.shape[0]
        double deplacement, nouvelle

    with nogil:
        for i in range(n):
            deplacement = vitesses[i] * (delta_t / 3600.0)
            nouvelle = positions[i] + deplacement
            if nouvelle > longueurs[i]:
                nouvelle = longueurs[i]
            positions[i] = nouvelle
    return np.asarray(positions)
