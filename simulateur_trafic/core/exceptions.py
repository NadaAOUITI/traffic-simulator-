"""
Module exceptions
=================
Définit les exceptions personnalisées du package simulateur_trafic.
"""


class SimulateurError(Exception):
    """Erreur de base du simulateur. Toutes les exceptions personnalisées en héritent."""
    pass


class ConfigurationError(SimulateurError):
    """Levée quand le fichier de configuration est introuvable ou mal formé."""
    pass


class ValeurInvalideError(SimulateurError):
    """Levée quand une valeur métier est invalide (vitesse négative, longueur nulle, etc.)."""
    pass


class RoutePleineError(SimulateurError):
    """Levée quand on ajoute un véhicule sur une route qui a atteint sa capacité."""
    pass


class RouteInconnueError(SimulateurError):
    """Levée quand une opération vise une route qui n'existe pas dans le réseau."""
    pass


class DonneesManquantesError(SimulateurError):
    """Levée quand un calcul statistique n'a pas assez de données pour aboutir."""
    pass
