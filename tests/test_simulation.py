"""Tests unitaires pour ReseauRoutier (models.reseau) et Simulateur (core.simulateur)."""
import json
import os
import tempfile
import pytest
from simulateur_trafic.models.vehicule import Vehicule
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.reseau import ReseauRoutier
from simulateur_trafic.core.exceptions import ConfigurationError, ValeurInvalideError, RouteInconnueError, RoutePleineError
from simulateur_trafic.core.simulateur import Simulateur


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def reseau_simple():
    """Réseau avec une route A1 et un véhicule V01."""
    r = ReseauRoutier()
    r.ajouter_route(Route("A1", longueur=10, limite_vitesse=130))
    r.ajouter_vehicule(Vehicule("V01", vitesse=120), "A1")
    return r


@pytest.fixture
def config_tmp(tmp_path):
    """Fichier JSON de configuration temporaire."""
    cfg = {
        "routes": [
            {"nom": "A1", "longueur": 10, "limite_vitesse": 130},
            {"nom": "N7", "longueur": 5,  "limite_vitesse": 90},
        ],
        "vehicules": [
            {"identifiant": "V01", "vitesse": 120, "route": "A1"},
            {"identifiant": "V02", "vitesse": 85,  "route": "N7"},
        ],
    }
    p = tmp_path / "config.json"
    p.write_text(json.dumps(cfg), encoding="utf-8")
    return str(p)


# ---------------------------------------------------------------------------
# Tests ReseauRoutier — cas nominaux
# ---------------------------------------------------------------------------

def test_ajouter_route():
    r = ReseauRoutier()
    route = Route("A1", 10, 130)
    r.ajouter_route(route)
    assert "A1" in r.routes


def test_ajouter_vehicule_sur_route_existante(reseau_simple):
    assert len(reseau_simple.vehicules) == 1
    assert reseau_simple.vehicules[0].route_actuelle.nom == "A1"


def test_etat_reseau_contient_routes(reseau_simple):
    etat = reseau_simple.etat_reseau()
    assert "A1" in etat
    assert etat["A1"]["nb_vehicules"] == 1


def test_etat_reseau_vitesse_moy(reseau_simple):
    etat = reseau_simple.etat_reseau()
    assert etat["A1"]["vitesse_moy"] == 120.0


def test_simulation_trafic_avance_vehicule(reseau_simple):
    reseau_simple.simulation_trafic(delta_t=60)  # 60s à 120 km/h = 2 km
    v = reseau_simple.vehicules[0]
    assert pytest.approx(v.position, abs=1e-6) == 2.0


def test_simulation_trafic_retire_vehicule_arrive():
    r = ReseauRoutier()
    r.ajouter_route(Route("A1", longueur=1, limite_vitesse=130))
    r.ajouter_vehicule(Vehicule("V01", vitesse=120), "A1")
    r.simulation_trafic(delta_t=3600)  # parcourt 120 km >> 1 km
    assert len(r.routes["A1"].vehicules) == 0


# --- Cas limites ---

def test_ajouter_vehicule_route_inexistante():
    r = ReseauRoutier()
    v = Vehicule("V01", vitesse=90)
    with pytest.raises(RouteInconnueError):
        r.ajouter_vehicule(v, "INCONNUE")
    assert len(r.vehicules) == 0


def test_etat_reseau_vide():
    r = ReseauRoutier()
    r.ajouter_route(Route("A1", 10, 130))
    etat = r.etat_reseau()
    assert etat["A1"]["nb_vehicules"] == 0
    assert etat["A1"]["vitesse_moy"] == 0


def test_etat_reseau_densite(reseau_simple):
    etat = reseau_simple.etat_reseau()
    assert etat["A1"]["densite"] == round(1 / 10, 2)


# --- Cas invalides ---

def test_simulation_trafic_delta_t_nul_leve_erreur(reseau_simple):
    with pytest.raises(ValueError):
        reseau_simple.simulation_trafic(delta_t=0)


def test_simulation_trafic_delta_t_negatif_leve_erreur(reseau_simple):
    with pytest.raises(ValueError):
        reseau_simple.simulation_trafic(delta_t=-1)


def test_ajouter_route_none_leve_erreur():
    r = ReseauRoutier()
    with pytest.raises(ValueError):
        r.ajouter_route(None)


# --- Cohérence ---

def test_vitesse_plafonnee_par_limite(reseau_simple):
    reseau_simple.routes["A1"].limite_vitesse = 50
    reseau_simple.simulation_trafic(delta_t=60)
    assert reseau_simple.vehicules[0].vitesse <= 50


def test_repr_reseau(reseau_simple):
    assert "ReseauRoutier" in repr(reseau_simple)


# ---------------------------------------------------------------------------
# Tests Simulateur
# ---------------------------------------------------------------------------

def test_simulateur_charge_config(config_tmp):
    s = Simulateur(config_tmp)
    assert "A1" in s.reseau.routes
    assert "N7" in s.reseau.routes
    assert len(s.reseau.vehicules) == 2


def test_simulateur_lancer_simulation_nominal(config_tmp):
    s = Simulateur(config_tmp)
    s.lancer_simulation(n_tours=3, delta_t=60)
    assert len(s.historique) == 3


def test_simulateur_historique_structure(config_tmp):
    s = Simulateur(config_tmp)
    s.lancer_simulation(n_tours=1, delta_t=60)
    assert "tour" in s.historique[0]
    assert "etat" in s.historique[0]
    assert s.historique[0]["tour"] == 1


def test_simulateur_n_tours_invalide(config_tmp):
    s = Simulateur(config_tmp)
    with pytest.raises(ValeurInvalideError):
        s.lancer_simulation(n_tours=0)


def test_simulateur_delta_t_invalide(config_tmp):
    s = Simulateur(config_tmp)
    with pytest.raises(ValeurInvalideError):
        s.lancer_simulation(n_tours=1, delta_t=-10)


def test_simulateur_fichier_inexistant():
    with pytest.raises(ConfigurationError):
        Simulateur("inexistant.json")


def test_simulateur_vehicules_evoluent(config_tmp):
    s = Simulateur(config_tmp)
    pos_initiale = {v.identifiant: v.position for v in s.reseau.vehicules}
    s.lancer_simulation(n_tours=1, delta_t=60)
    # Au moins un véhicule doit avoir avancé
    avances = [
        v for v in s.reseau.vehicules
        if v.position > pos_initiale[v.identifiant]
    ]
    assert len(avances) > 0


def test_intersection_et_changement_automatique_de_route():
    r = ReseauRoutier()
    entre = Route("ENTREE", longueur=1, limite_vitesse=100)
    sortie = Route("SORTIE", longueur=5, limite_vitesse=80)
    r.ajouter_route(entre)
    r.ajouter_route(sortie)

    from simulateur_trafic.models.reseau import Intersection
    r.ajouter_intersection(
        Intersection("I1", routes_entree=[entre], routes_sortie=[sortie])
    )
    vehicule = Vehicule("V01", vitesse=100)
    r.ajouter_vehicule(vehicule, "ENTREE")
    r.simulation_trafic(delta_t=3600)

    assert vehicule.route_actuelle is sortie
    assert vehicule.position == 0
    assert vehicule in sortie.vehicules


# --- Route pleine, analyseur et données manquantes ---

def test_vehicule_attend_si_route_sortante_pleine():
    from simulateur_trafic.models.reseau import Intersection
    r = ReseauRoutier()
    a = Route("A", longueur=1, limite_vitesse=100)
    b = Route("B", longueur=1, limite_vitesse=100, capacite=1)
    r.ajouter_route(a)
    r.ajouter_route(b)
    r.ajouter_intersection(Intersection("I", [a], [b]))
    bloqueur = Vehicule("V01", vitesse=0)
    r.ajouter_vehicule(bloqueur, "B")
    v = Vehicule("V02", vitesse=100)
    r.ajouter_vehicule(v, "A")
    r.simulation_trafic(36)  # 1 km parcouru : le véhicule atteint le bout de A
    assert v.route_actuelle is a
    assert v in a.vehicules
    assert len(b.vehicules) == 1


def test_analyseur_vitesse_globale_sans_donnees():
    from simulateur_trafic.core.analyseur import Analyseur
    from simulateur_trafic.core.exceptions import DonneesManquantesError
    with pytest.raises(DonneesManquantesError):
        Analyseur().vitesse_moyenne_globale()


def test_analyseur_vitesse_globale_nominal():
    from simulateur_trafic.core.analyseur import Analyseur
    a = Analyseur()
    a.enregistrer(1, {"A1": {"vitesse_moy": 100.0}, "N7": {"vitesse_moy": 60.0}})
    assert a.vitesse_moyenne_globale() == 80.0


def test_analyseur_donnee_vitesse_manquante():
    from simulateur_trafic.core.analyseur import Analyseur
    from simulateur_trafic.core.exceptions import DonneesManquantesError
    a = Analyseur()
    a.enregistrer(1, {"A1": {"nb_vehicules": 2}})
    with pytest.raises(DonneesManquantesError):
        a.vitesse_moyenne_par_route()


def test_config_vehicule_sur_route_inexistante(tmp_path):
    fichier = tmp_path / "cfg.json"
    fichier.write_text(json.dumps({
        "routes": [{"nom": "A1", "longueur": 10, "limite_vitesse": 130}],
        "vehicules": [{"identifiant": "V01", "vitesse": 90, "route": "XX"}],
    }), encoding="utf-8")
    with pytest.raises(RouteInconnueError):
        Simulateur(str(fichier))


def test_changer_de_route_pleine_conserve_ancienne_route():
    a = Route("A", longueur=1, limite_vitesse=100)
    b = Route("B", longueur=1, limite_vitesse=100, capacite=1)
    b.ajouter_vehicule(Vehicule("V01", vitesse=0))
    v = Vehicule("V02", vitesse=50)
    v.changer_de_route(a)
    with pytest.raises(RoutePleineError):
        v.changer_de_route(b)
    assert v.route_actuelle is a
    assert v in a.vehicules
