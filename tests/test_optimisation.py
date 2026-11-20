"""Tests unitaires pour core.optimisation (Numba / Cython / fallback)."""
import numpy as np
import pytest

from simulateur_trafic.core.optimisation import avancer_vehicules, implementation_utilisee


def test_avancer_vehicules_deplacement_simple():
    positions = np.array([0.0, 1.0])
    vitesses = np.array([90.0, 36.0])   # vitesses en km/h
    longueurs = np.array([10.0, 10.0])
    resultat = avancer_vehicules(positions, vitesses, longueurs, delta_t=60)
    # 60 s -> 90 km/h * 60/3600 = 1.5 km ; 36 km/h -> 0.6 km
    assert resultat[0] == pytest.approx(1.5)
    assert resultat[1] == pytest.approx(1.6)


def test_avancer_vehicules_plafonne_a_la_longueur():
    positions = np.array([9.9])
    vitesses = np.array([200.0])
    longueurs = np.array([10.0])
    resultat = avancer_vehicules(positions, vitesses, longueurs, delta_t=3600)
    assert resultat[0] == 10.0  # plafonné


def test_avancer_vehicules_vitesse_nulle():
    positions = np.array([3.0])
    vitesses = np.array([0.0])
    longueurs = np.array([10.0])
    resultat = avancer_vehicules(positions, vitesses, longueurs, delta_t=60)
    assert resultat[0] == 3.0


def test_avancer_vehicules_tableau_vide():
    resultat = avancer_vehicules(
        np.array([]), np.array([]), np.array([]), delta_t=60
    )
    assert resultat.shape == (0,)


def test_avancer_vehicules_accepte_listes():
    resultat = avancer_vehicules([0.0], [72.0], [5.0], delta_t=60)
    assert isinstance(resultat, np.ndarray)
    assert resultat[0] == pytest.approx(1.2)  # 72 km/h * 60 s = 1.2 km


def test_implementation_utilisee_connue():
    assert implementation_utilisee() in {"cython", "numba", "python"}
