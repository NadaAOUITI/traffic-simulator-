"""
Package simulateur_trafic
=========================
Simulateur de déplacement de véhicules sur un réseau routier.

Modules publics :
    - models   : Vehicule, Route, ReseauRoutier, Intersection, TrafficLight
    - core     : Simulateur, Analyseur, exceptions, optimisation
    - out      : affichage console/graphique, export CSV/JSON
"""

from simulateur_trafic.models.vehicule import Vehicule
from simulateur_trafic.models.route import Route
from simulateur_trafic.models.traffic_lights import TrafficLight
from simulateur_trafic.models.reseau import ReseauRoutier, Intersection
from simulateur_trafic.core.simulateur import Simulateur
from simulateur_trafic.core.analyseur import Analyseur
from simulateur_trafic.core.exceptions import (
    SimulateurError,
    ConfigurationError,
    ValeurInvalideError,
    RoutePleineError,
    RouteInconnueError,
    DonneesManquantesError,
)

__all__ = [
    "Vehicule",
    "Route",
    "TrafficLight",
    "ReseauRoutier",
    "Intersection",
    "Simulateur",
    "Analyseur",
    "SimulateurError",
    "ConfigurationError",
    "ValeurInvalideError",
    "RoutePleineError",
    "RouteInconnueError",
    "DonneesManquantesError",
]

__version__ = "1.0.0"
