"""
Module analyseur
================
Fournit la classe Analyseur pour collecter et analyser les données
de simulation tour par tour.
"""


class Analyseur:
    """
    Collecte les snapshots de l'état du réseau et produit des statistiques.

    Attributes:
        donnees (list[tuple[int, dict]]): Liste de (tour, etat_reseau).
    """

    def __init__(self):
        """Initialise l'analyseur avec une liste de données vide."""
        self.donnees = []

    def enregistrer(self, tour: int, etat: dict) -> None:
        """
        Enregistre l'état du réseau pour un tour donné.

        Args:
            tour (int): Numéro du tour de simulation.
            etat (dict): Snapshot retourné par ReseauRoutier.etat_reseau().
        """
        self.donnees.append((tour, etat))

    def vitesse_moyenne_par_route(self) -> dict:
        """
        Calcule la vitesse moyenne par route sur l'ensemble des tours enregistrés.

        Returns:
            dict[str, float]: Dictionnaire nom_route -> vitesse moyenne (km/h).
        """
        totaux = {}
        compteurs = {}
        for _, etat in self.donnees:
            for route, stats in etat.items():
                totaux[route] = totaux.get(route, 0) + stats["vitesse_moy"]
                compteurs[route] = compteurs.get(route, 0) + 1
        return {r: round(totaux[r] / compteurs[r], 2) for r in totaux}

    def zones_congestion(self) -> dict:
        """
        Compte le nombre de tours pendant lesquels chaque route a été congestionnée.

        Returns:
            dict[str, int]: Dictionnaire nom_route -> nombre de tours congestionnés.
        """
        congestion = {}
        for _, etat in self.donnees:
            for route, stats in etat.items():
                if stats["congestionnee"]:
                    congestion[route] = congestion.get(route, 0) + 1
        return congestion

    def rapport(self) -> None:
        """Affiche un rapport textuel des vitesses moyennes et des zones de congestion."""
        print("Vitesses moyennes par route :")
        for route, vit in self.vitesse_moyenne_par_route().items():
            print(f"  {route}: {vit} km/h")

        print("\nTemps moyens de parcours par route :")
        temps = self.temps_parcours_moyen_par_route()
        if temps:
            for route, secondes in temps.items():
                print(f"  {route}: {secondes} s")
        else:
            print("  Aucun véhicule actif enregistré.")

        print("\nZones de congestion (nb de tours congestionnés) :")
        zones = self.zones_congestion()
        if zones:
            for route, nb in zones.items():
                print(f"  {route}: {nb} tours")
        else:
            print("  Aucune congestion détectée.")

    def temps_parcours_moyen_par_route(self) -> dict:
        """Calcule le temps moyen passé sur chaque route, en secondes."""
        totaux = {}
        compteurs = {}
        for _, etat in self.donnees:
            for route, stats in etat.items():
                temps = stats.get("temps_parcours_moy", 0)
                if temps:
                    totaux[route] = totaux.get(route, 0) + temps
                    compteurs[route] = compteurs.get(route, 0) + 1
        return {route: round(total / compteurs[route], 2) for route, total in totaux.items()}
