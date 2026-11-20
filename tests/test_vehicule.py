"""Tests unitaires pour le module models.vehicule."""
import pytest
from simulateur_trafic.models.vehicule import Vehicule
from simulateur_trafic.models.route import Route


@pytest.fixture
def route_a1():
    return Route("A1", longueur=10, limite_vitesse=130)


@pytest.fixture
def vehicule_sur_route(route_a1):
    v = Vehicule("V01", vitesse=120)
    v.changer_de_route(route_a1)
    return v


# --- Cas nominaux ---

def test_creation_vehicule():
    v = Vehicule("V01", vitesse=90)
    assert v.identifiant == "V01"
    assert v.vitesse == 90
    assert v.position == 0.0
    assert v.temps_parcours == 0.0
    assert v.route_actuelle is None


def test_avancer_deplacement(vehicule_sur_route):
    vehicule_sur_route.avancer(3600)  # 1h à 120 km/h = 120 km, plafonné à 10
    assert vehicule_sur_route.position == 10.0


def test_avancer_partiel(vehicule_sur_route):
    vehicule_sur_route.avancer(60)  # 60s à 120 km/h = 2 km
    assert pytest.approx(vehicule_sur_route.position, abs=1e-6) == 2.0


def test_avancer_incremente_temps(vehicule_sur_route):
    vehicule_sur_route.avancer(60)
    assert vehicule_sur_route.temps_parcours == 60


def test_changer_de_route(vehicule_sur_route):
    route2 = Route("N7", longueur=5, limite_vitesse=90)
    vehicule_sur_route.changer_de_route(route2)
    assert vehicule_sur_route.route_actuelle is route2
    assert vehicule_sur_route.position == 0.0
    assert vehicule_sur_route in route2.vehicules


def test_est_arrive_vrai(vehicule_sur_route, route_a1):
    vehicule_sur_route.position = route_a1.longueur
    assert vehicule_sur_route.est_arrive() is True


def test_est_arrive_faux(vehicule_sur_route):
    vehicule_sur_route.position = 5.0
    assert vehicule_sur_route.est_arrive() is False


# --- Cas limites ---

def test_vitesse_zero():
    v = Vehicule("V00", vitesse=0)
    assert v.vitesse == 0


def test_avancer_vitesse_zero(vehicule_sur_route):
    vehicule_sur_route.vitesse = 0
    vehicule_sur_route.avancer(3600)
    assert vehicule_sur_route.position == 0.0


def test_est_arrive_sans_route():
    v = Vehicule("V99")
    assert v.est_arrive() is False


def test_changer_de_route_retire_ancienne(vehicule_sur_route, route_a1):
    route2 = Route("N7", longueur=5, limite_vitesse=90)
    vehicule_sur_route.changer_de_route(route2)
    assert vehicule_sur_route not in route_a1.vehicules


# --- Cas invalides ---

def test_vitesse_negative_leve_erreur():
    with pytest.raises(ValueError):
        Vehicule("V01", vitesse=-10)


def test_identifiant_vide_leve_erreur():
    with pytest.raises(ValueError):
        Vehicule("")


def test_avancer_delta_t_nul_leve_erreur(vehicule_sur_route):
    with pytest.raises(ValueError):
        vehicule_sur_route.avancer(0)


def test_avancer_delta_t_negatif_leve_erreur(vehicule_sur_route):
    with pytest.raises(ValueError):
        vehicule_sur_route.avancer(-60)


def test_changer_de_route_none_leve_erreur(vehicule_sur_route):
    with pytest.raises(ValueError):
        vehicule_sur_route.changer_de_route(None)


# --- Cohérence ---

def test_position_ne_depasse_pas_longueur(vehicule_sur_route, route_a1):
    vehicule_sur_route.avancer(7200)  # très long, doit être plafonné
    assert vehicule_sur_route.position <= route_a1.longueur


def test_repr_vehicule():
    v = Vehicule("V01", vitesse=90)
    assert "V01" in repr(v)
    assert "90" in repr(v)


# --- Fixture partagée depuis conftest.py ---

def test_vehicule_valide_attributs(vehicule_valide):
    assert vehicule_valide.identifiant == "V01"
    assert vehicule_valide.vitesse == 80
    assert vehicule_valide.position == 0.0


# --- Tests paramétrés : validation de la vitesse ---
#
# Colonne 1 : vitesse passée au constructeur
# Colonne 2 : None  → cas valide, on vérifie que la vitesse est bien stockée
#             ValueError → cas invalide, on vérifie que l'exception est levée

@pytest.mark.parametrize("vitesse, erreur_attendue", [
    (90,   None),        # cas normal : vitesse courante
    (0,    None),        # cas normal : vitesse minimale autorisée
    (130,  None),        # cas limite : vitesse élevée (typique autoroute)
    (-1,   ValueError),  # cas invalide : légèrement négatif
    (-100, ValueError),  # cas invalide : très négatif
])
def test_vehicule_vitesse_parametree(vitesse, erreur_attendue):
    if erreur_attendue:
        with pytest.raises(erreur_attendue):
            Vehicule("V01", vitesse=vitesse)
    else:
        v = Vehicule("V01", vitesse=vitesse)
        assert v.vitesse == vitesse
