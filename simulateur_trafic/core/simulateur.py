"""
Module simulateur
=================
Fournit la classe Simulateur qui charge la configuration du réseau,
orchestre la simulation et produit les rapports de résultats.
"""

import json
from simulateur_trafic.models.vehicule import Vehicule
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.traffic_lights import TrafficLight
from simulateur_trafic.models.reseau import ReseauRoutier, Intersection
from simulateur_trafic.core.analyseur import Analyseur
from simulateur_trafic.core.exceptions import ConfigurationError, ValeurInvalideError
from simulateur_trafic.out.affichage import afficher_etat, afficher_graphique
from simulateur_trafic.out.export import exporter_csv, exporter_json


class Simulateur:
    """
    Orchestre la simulation du trafic routier.

    Charge la configuration depuis un fichier JSON, construit le réseau,
    exécute les tours de simulation et produit un rapport final.

    Attributes:
        reseau (ReseauRoutier): Le réseau routier simulé.
        historique (list[dict]): Liste des états enregistrés par tour.
    """

    def __init__(self, fichier_config: str):
        """
        Initialise le simulateur en chargeant la configuration réseau.

        Args:
            fichier_config (str): Chemin vers le fichier JSON de configuration.

        Raises:
            ConfigurationError: Si le fichier de configuration est introuvable
                ou si le fichier JSON est mal formé.
        """
        self.reseau = ReseauRoutier()
        self.historique = []
        self._charger_config(fichier_config)

    def _charger_config(self, fichier_config: str) -> None:
        """
        Lit le fichier JSON et construit routes et véhicules dans le réseau.

        Args:
            fichier_config (str): Chemin vers le fichier JSON de configuration.

        Raises:
            ConfigurationError: Si le fichier est introuvable ou mal formé.
            RouteInconnueError: Si un véhicule est placé sur une route inexistante.
            RoutePleineError: Si une route dépasse sa capacité à la création.
        """
        try:
            with open(fichier_config, encoding="utf-8") as f:
                config = json.load(f)
        except FileNotFoundError:
            raise ConfigurationError(f"Fichier de configuration introuvable : {fichier_config}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Fichier de configuration invalide (JSON mal formé) : {e}")

        for r in config.get("routes", []):
            feu = TrafficLight(**r["feu"]) if "feu" in r else None
            self.reseau.ajouter_route(
                Route(r["nom"], r["longueur"], r["limite_vitesse"], r.get("capacite"), feu)
            )

        for v in config.get("vehicules", []):
            vehicule = Vehicule(v["identifiant"], vitesse=v["vitesse"])
            self.reseau.ajouter_vehicule(vehicule, v["route"])

        for inter in config.get("intersections", []):
            routes_entree = [
                self.reseau.routes[nom] for nom in inter.get("routes_entree", [])
                if nom in self.reseau.routes
            ]
            routes_sortie = [
                self.reseau.routes[nom] for nom in inter.get("routes_sortie", [])
                if nom in self.reseau.routes
            ]
            self.reseau.ajouter_intersection(
                Intersection(inter["nom"], routes_entree, routes_sortie)
            )

    def lancer_simulation(self, n_tours: int = 60, delta_t: float = 60) -> None:
        """
        Lance la simulation pour un nombre donné de tours.

        Chaque tour correspond à un pas de temps delta_t secondes.
        L'état du réseau est enregistré après chaque tour.

        Args:
            n_tours (int): Nombre de tours à simuler. Doit être >= 1.
            delta_t (float): Durée d'un tour en secondes. Doit être > 0.

        Raises:
            ValeurInvalideError: Si n_tours < 1 ou delta_t <= 0.
        """
        if n_tours < 1:
            raise ValeurInvalideError(f"n_tours doit être >= 1, reçu : {n_tours}")
        if delta_t <= 0:
            raise ValeurInvalideError(f"delta_t doit être > 0, reçu : {delta_t}")

        print(f"Démarrage simulation : {n_tours} tours, delta_t={delta_t}s\n")
        analyseur = Analyseur()

        for tour in range(1, n_tours + 1):
            self.reseau.simulation_trafic(delta_t)
            etat = self.reseau.etat_reseau()
            self.historique.append({"tour": tour, "etat": etat})
            analyseur.enregistrer(tour, etat)
            afficher_etat(tour, etat)

        print("\n--- Rapport final ---")
        analyseur.rapport()
        exporter_csv(self.historique)
        exporter_json(self.historique)
        afficher_graphique(self.historique)
