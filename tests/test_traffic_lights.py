"""Tests des feux de circulation et de leur intégration au simulateur."""
import json

import pytest

from simulateur_trafic.core.simulateur import Simulateur
from simulateur_trafic.models.reseau import Intersection, ReseauRoutier
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.traffic_lights import TrafficLight
from simulateur_trafic.models.vehicule import Vehicule


@pytest.fixture
def feu():
    return TrafficLight("F1", red_duration=30, green_duration=20, orange_duration=5)


def mettre_a_l_etat(feu, etat):
    """Fait tourner le feu jusqu'à l'état voulu."""
    while feu.get_state() != etat:
        feu.change_state()


# --- Création ---

def test_creation_valide(feu):
    assert feu.light_id == "F1"
    assert (feu.red_duration, feu.green_duration, feu.orange_duration) == (30, 20, 5)
    assert feu.get_state() == "RED"
    assert feu.timer == 0


@pytest.mark.parametrize("parametre", ["red_duration", "green_duration", "orange_duration"])
@pytest.mark.parametrize("duree", [0, -1, -30, None, "10"])
def test_duree_invalide(parametre, duree):
    with pytest.raises(ValueError):
        TrafficLight("F1", **{parametre: duree})


def test_identifiant_vide():
    with pytest.raises(ValueError):
        TrafficLight("")


def test_etat_invalide(feu):
    with pytest.raises(ValueError):
        feu.state = "BLUE"
    assert feu.get_state() == "RED"


# --- Changement d'état ---

@pytest.mark.parametrize("depart, suivant", [("RED", "GREEN"), ("GREEN", "ORANGE"), ("ORANGE", "RED")])
def test_change_state(feu, depart, suivant):
    mettre_a_l_etat(feu, depart)
    feu.update(1)
    feu.change_state()
    assert feu.get_state() == suivant
    assert feu.timer == 0


@pytest.mark.parametrize("etat, duree, suivant", [
    ("RED", 30, "GREEN"),
    ("GREEN", 20, "ORANGE"),
    ("ORANGE", 5, "RED"),
])
def test_passage_automatique(feu, etat, duree, suivant):
    mettre_a_l_etat(feu, etat)
    feu.update(duree - 1)
    assert feu.get_state() == etat
    feu.update(1)
    assert feu.get_state() == suivant
    assert feu.timer == 0


@pytest.mark.parametrize("temps", [0, 1, 29.9])
def test_update_sans_changement(feu, temps):
    feu.update(temps)
    assert feu.get_state() == "RED"
    assert feu.timer == pytest.approx(temps)


@pytest.mark.parametrize("temps", [-1, -0.1])
def test_update_temps_negatif(feu, temps):
    with pytest.raises(ValueError):
        feu.update(temps)


# --- can_pass et reset ---

@pytest.mark.parametrize("etat, attendu", [("RED", False), ("GREEN", True), ("ORANGE", False)])
def test_can_pass(feu, etat, attendu):
    mettre_a_l_etat(feu, etat)
    assert feu.can_pass() is attendu


@pytest.mark.parametrize("etat", ["RED", "GREEN", "ORANGE"])
def test_reset(feu, etat):
    mettre_a_l_etat(feu, etat)
    feu.update(2)
    feu.reset()
    assert feu.get_state() == "RED"
    assert feu.timer == 0


# --- Comportement d'un véhicule à une intersection ---

def creer_reseau(feu):
    """Route A (1 km, avec feu) suivie de la route B à une intersection."""
    reseau = ReseauRoutier()
    entree = Route("A", 1, 90, feu=feu)
    sortie = Route("B", 5, 90)
    reseau.ajouter_route(entree)
    reseau.ajouter_route(sortie)
    reseau.ajouter_intersection(Intersection("I", [entree], [sortie]))
    vehicule = Vehicule("V01", vitesse=60)
    reseau.ajouter_vehicule(vehicule, "A")
    return reseau, vehicule


@pytest.mark.parametrize("etat, route_attendue, position_attendue", [
    ("RED", "A", 1),
    ("ORANGE", "A", 1),
    ("GREEN", "B", 0),
])
def test_vehicule_face_au_feu(feu, etat, route_attendue, position_attendue):
    mettre_a_l_etat(feu, etat)
    reseau, vehicule = creer_reseau(feu)
    reseau.simulation_trafic(60)  # 60 km/h pendant 60 s : 1 km, fin de la route A
    assert vehicule.route_actuelle.nom == route_attendue
    assert vehicule.position == pytest.approx(position_attendue)


def test_vehicule_repart_au_vert(feu):
    reseau, vehicule = creer_reseau(feu)
    # Pas de 10 s : le véhicule atteint le bout de A après 60 s, le feu a alors
    # enchaîné rouge (30 s), vert (20 s), orange (5 s) puis de nouveau rouge.
    for _ in range(6):
        reseau.simulation_trafic(10)
    assert vehicule.route_actuelle.nom == "A"
    assert feu.get_state() == "RED"
    for _ in range(3):
        reseau.simulation_trafic(10)
    assert vehicule.route_actuelle.nom == "A"
    assert feu.get_state() == "GREEN"
    reseau.simulation_trafic(10)
    assert vehicule.route_actuelle.nom == "B"


def test_feu_rouge_en_bout_de_reseau(feu):
    reseau = ReseauRoutier()
    reseau.ajouter_route(Route("A", 1, 90, feu=feu))
    reseau.ajouter_vehicule(Vehicule("V01", vitesse=60), "A")
    reseau.simulation_trafic(60)
    assert len(reseau.vehicules) == 1


# --- Chargement depuis le fichier de configuration ---

def test_feu_charge_depuis_la_configuration(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text(json.dumps({"routes": [
        {"nom": "A", "longueur": 1, "limite_vitesse": 90,
         "feu": {"light_id": "F1", "red_duration": 40}},
        {"nom": "B", "longueur": 1, "limite_vitesse": 90},
    ]}), encoding="utf-8")
    routes = Simulateur(str(fichier)).reseau.routes
    assert routes["A"].feu.red_duration == 40
    assert routes["B"].feu is None
