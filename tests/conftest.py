import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.vehicule import Vehicule


@pytest.fixture
def route_valide():
    return Route("N7", longueur=5, limite_vitesse=90)


@pytest.fixture
def vehicule_valide():
    return Vehicule("V01", vitesse=80)
