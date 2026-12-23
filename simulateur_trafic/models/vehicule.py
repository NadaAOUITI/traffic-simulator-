"""
Module vehicule
===============
Définit la classe Vehicule représentant un véhicule circulant sur le réseau routier.
"""


class Vehicule:
    """
    Représente un véhicule se déplaçant sur une route.

    Attributes:
        identifiant (str): Identifiant unique du véhicule.
        position (float): Position actuelle sur la route en km.
        vitesse (float): Vitesse actuelle en km/h.
        route_actuelle (Route | None): Route sur laquelle le véhicule circule.
        temps_parcours (float): Temps total de parcours en secondes.
    """

    def __init__(self, identifiant: str, vitesse: float = 0, route_actuelle=None):
        """
        Initialise un véhicule.

        Args:
            identifiant (str): Identifiant unique du véhicule.
            vitesse (float): Vitesse initiale en km/h. Doit être >= 0.
            route_actuelle (Route | None): Route initiale, ou None.

        Raises:
            ValueError: Si la vitesse est négative.
            ValueError: Si l'identifiant est vide.
        """
        if not identifiant:
            raise ValueError("L'identifiant du véhicule ne peut pas être vide.")
        if vitesse < 0:
            raise ValueError(f"La vitesse doit être >= 0, reçu : {vitesse}")

        self.identifiant = identifiant
        self.position = 0.0
        self.vitesse = vitesse
        self.route_actuelle = route_actuelle
        self.temps_parcours = 0.0

    def avancer(self, delta_t: float) -> None:
        """
        Fait avancer le véhicule d'un pas de temps sur sa route actuelle.

        Le déplacement est plafonné à la longueur de la route.

        Args:
            delta_t (float): Pas de temps en secondes. Doit être > 0.

        Raises:
            ValueError: Si delta_t est négatif ou nul.
        """
        if delta_t <= 0:
            raise ValueError(f"delta_t doit être > 0, reçu : {delta_t}")
        if self.route_actuelle:
            deplacement = self.vitesse * (delta_t / 3600)  # conversion s -> h
            self.position = min(self.position + deplacement, self.route_actuelle.longueur)
            self.temps_parcours += delta_t

    def changer_de_route(self, nouvelle_route) -> None:
        """
        Transfère le véhicule sur une nouvelle route et remet sa position à 0.

        Args:
            nouvelle_route (Route): La nouvelle route à emprunter.

        Raises:
            ValueError: Si nouvelle_route est None.
        """
        if nouvelle_route is None:
            raise ValueError("La nouvelle route ne peut pas être None.")
        ancienne_route = self.route_actuelle
        if ancienne_route is not nouvelle_route:
            # Ajout d'abord : si la nouvelle route est pleine, le véhicule reste où il est.
            nouvelle_route.ajouter_vehicule(self)
            if ancienne_route:
                ancienne_route.retirer_vehicule(self)
        self.route_actuelle = nouvelle_route
        self.position = 0.0

    def est_arrive(self) -> bool:
        """
        Indique si le véhicule a atteint la fin de sa route.

        Returns:
            bool: True si la position >= longueur de la route, False sinon.
        """
        return self.route_actuelle is not None and self.position >= self.route_actuelle.longueur

    def __repr__(self) -> str:
        """
        Retourne une représentation lisible du véhicule.

        Returns:
            str: Chaîne de la forme ``Vehicule(V01, v=120km/h, pos=0.50km)``.
        """
        return f"Vehicule({self.identifiant}, v={self.vitesse}km/h, pos={self.position:.2f}km)"
