"""Tests unitaires pour le module models.route."""
import pytest
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.vehicule import Vehicule
from simulateur_trafic.core.exceptions import RoutePleineError


@pytest.fixture
def route_n7():
    return Route("N7", longueur=5, limite_vitesse=90)


def _vehicules(n, vitesse=80):
    return [Vehicule(f"V{i}", vitesse=vitesse) for i in range(n)]


# --- Cas nominaux ---

def test_creation_route(route_n7):
    assert route_n7.nom == "N7"
    assert route_n7.longueur == 5
    assert route_n7.limite_vitesse == 90
    assert route_n7.vehicules == []


def test_ajouter_vehicule(route_n7):
    v = Vehicule("V01", vitesse=80)
    route_n7.ajouter_vehicule(v)
    assert v in route_n7.vehicules


def test_retirer_vehicule(route_n7):
    v = Vehicule("V01", vitesse=80)
    route_n7.ajouter_vehicule(v)
    route_n7.retirer_vehicule(v)
    assert v not in route_n7.vehicules


def test_densite(route_n7):
    for v in _vehicules(10):
        route_n7.ajouter_vehicule(v)
    assert route_n7.densite() == 2.0  # 10 / 5


def test_est_congestionnee_vrai(route_n7):
    for v in _vehicules(60):  # 60/5 = 12 > seuil 10
        route_n7.ajouter_vehicule(v)
    assert route_n7.est_congestionnee() is True


def test_est_congestionnee_faux(route_n7):
    for v in _vehicules(3):  # 3/5 = 0.6 < 10
        route_n7.ajouter_vehicule(v)
    assert route_n7.est_congestionnee() is False


def test_mettre_a_jour_vehicules_plafonne_vitesse(route_n7):
    v = Vehicule("V01", vitesse=120)  # dépasse la limite 90
    route_n7.ajouter_vehicule(v)
    route_n7.mettre_a_jour_vehicules(60)
    assert v.vitesse <= route_n7.limite_vitesse


# --- Cas limites ---

def test_ajouter_vehicule_doublon(route_n7):
    v = Vehicule("V01", vitesse=80)
    route_n7.ajouter_vehicule(v)
    with pytest.raises(ValueError):
        route_n7.ajouter_vehicule(v)  # doublon → ValueError


def test_ajouter_vehicule_none(route_n7):
    with pytest.raises(ValueError):
        route_n7.ajouter_vehicule(None)


def test_retirer_vehicule_absent(route_n7):
    v = Vehicule("V01", vitesse=80)
    route_n7.retirer_vehicule(v)  # ne doit pas lever d'exception
    assert v not in route_n7.vehicules


def test_densite_route_vide(route_n7):
    assert route_n7.densite() == 0.0


def test_seuil_congestion_personnalise(route_n7):
    for v in _vehicules(6):  # 6/5 = 1.2 > seuil 1
        route_n7.ajouter_vehicule(v)
    assert route_n7.est_congestionnee(seuil=1) is True


# --- Cas invalides ---

def test_nom_vide_leve_erreur():
    with pytest.raises(ValueError):
        Route("", longueur=5, limite_vitesse=90)


def test_longueur_nulle_leve_erreur():
    with pytest.raises(ValueError):
        Route("X", longueur=0, limite_vitesse=90)


def test_longueur_negative_leve_erreur():
    with pytest.raises(ValueError):
        Route("X", longueur=-1, limite_vitesse=90)


def test_limite_vitesse_nulle_leve_erreur():
    with pytest.raises(ValueError):
        Route("X", longueur=5, limite_vitesse=0)


def test_limite_vitesse_negative_leve_erreur():
    with pytest.raises(ValueError):
        Route("X", longueur=5, limite_vitesse=-30)


# --- Cohérence ---

def test_mettre_a_jour_avance_position(route_n7):
    v = Vehicule("V01", vitesse=90)
    route_n7.ajouter_vehicule(v)
    v.route_actuelle = route_n7
    route_n7.mettre_a_jour_vehicules(3600)
    assert v.position == route_n7.longueur  # plafonné à 5 km


def test_repr_route(route_n7):
    assert "N7" in repr(route_n7)
    assert "5" in repr(route_n7)


# --- Fixture partagée depuis conftest.py ---

def test_route_valide_attributs(route_valide):
    assert route_valide.nom == "N7"
    assert route_valide.longueur == 5
    assert route_valide.limite_vitesse == 90


# --- Capacité maximale et vitesse moyenne ---

def test_ajouter_vehicule_route_pleine():
    route = Route("D12", longueur=3, limite_vitesse=50, capacite=1)
    route.ajouter_vehicule(Vehicule("V01", vitesse=40))
    with pytest.raises(RoutePleineError):
        route.ajouter_vehicule(Vehicule("V02", vitesse=40))
    assert len(route.vehicules) == 1


def test_route_sans_capacite_illimitee(route_valide):
    for i in range(50):
        route_valide.ajouter_vehicule(Vehicule(f"V{i}", vitesse=60))
    assert len(route_valide.vehicules) == 50


@pytest.mark.parametrize("capacite", [0, -3])
def test_capacite_invalide_leve_erreur(capacite):
    with pytest.raises(ValueError):
        Route("A1", longueur=10, limite_vitesse=130, capacite=capacite)


def test_vitesse_moyenne_route_vide(route_valide):
    assert route_valide.vitesse_moyenne() == 0.0


def test_vitesse_moyenne_avec_vehicules(route_valide):
    route_valide.ajouter_vehicule(Vehicule("V01", vitesse=60))
    route_valide.ajouter_vehicule(Vehicule("V02", vitesse=80))
    assert route_valide.vitesse_moyenne() == 70.0
