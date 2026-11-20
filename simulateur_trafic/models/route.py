"""
Module route
============
Définit la classe Route représentant un tronçon du réseau routier.
"""


class Route:
    """
    Représente un tronçon routier sur lequel circulent des véhicules.

    Attributes:
        nom (str): Nom identifiant la route.
        longueur (float): Longueur de la route en km.
        limite_vitesse (float): Vitesse maximale autorisée en km/h.
        vehicules (list[Vehicule]): Liste des véhicules présents sur la route.
    """

    def __init__(self, nom: str, longueur: float, limite_vitesse: float):
        """
        Initialise une route.

        Args:
            nom (str): Nom de la route. Ne peut pas être vide.
            longueur (float): Longueur en km. Doit être > 0.
            limite_vitesse (float): Limite de vitesse en km/h. Doit être > 0.

        Raises:
            ValueError: Si le nom est vide, la longueur ou la limite_vitesse <= 0.
        """
        if not nom:
            raise ValueError("Le nom de la route ne peut pas être vide.")
        if longueur <= 0:
            raise ValueError(f"La longueur doit être > 0, reçu : {longueur}")
        if limite_vitesse <= 0:
            raise ValueError(f"La limite de vitesse doit être > 0, reçu : {limite_vitesse}")

        self.nom = nom
        self.longueur = longueur
        self.limite_vitesse = limite_vitesse
        self.vehicules = []

    def ajouter_vehicule(self, vehicule) -> None:
        """
        Ajoute un véhicule sur la route (sans doublon).

        Args:
            vehicule (Vehicule): Le véhicule à ajouter.

        Raises:
            ValueError: Si vehicule est None ou déjà présent sur la route.
        """
        if vehicule is None:
            raise ValueError("Le véhicule ne peut pas être None.")
        if vehicule in self.vehicules:
            raise ValueError(f"Véhicule déjà présent sur la route : {vehicule}")
        self.vehicules.append(vehicule)

    def retirer_vehicule(self, vehicule) -> None:
        """
        Retire un véhicule de la route s'il y est présent.

        Args:
            vehicule (Vehicule): Le véhicule à retirer.
        """
        if vehicule in self.vehicules:
            self.vehicules.remove(vehicule)

    def mettre_a_jour_vehicules(self, delta_t: float) -> None:
        """
        Met à jour la vitesse et la position de tous les véhicules de la route.

        La vitesse de chaque véhicule est plafonnée à la limite de la route,
        puis le véhicule avance d'un pas de temps delta_t.

        Args:
            delta_t (float): Pas de temps en secondes.
        """
        for v in self.vehicules:
            v.vitesse = min(v.vitesse, self.limite_vitesse)
            v.avancer(delta_t)

    def densite(self) -> float:
        """
        Calcule la densité de trafic (véhicules par km).

        Returns:
            float: Nombre de véhicules par km, ou 0 si la longueur est nulle.
        """
        return len(self.vehicules) / self.longueur if self.longueur > 0 else 0

    def est_congestionnee(self, seuil: float = 10) -> bool:
        """
        Détermine si la route est congestionnée.

        Args:
            seuil (float): Densité seuil en véhicules/km au-delà de laquelle
                           la route est considérée congestionnée. Défaut : 10.

        Returns:
            bool: True si la densité dépasse le seuil, False sinon.
        """
        return self.densite() > seuil

    def __repr__(self) -> str:
        """Retourne une représentation lisible de la route."""
        return f"Route({self.nom}, {self.longueur}km, lim={self.limite_vitesse}km/h, {len(self.vehicules)} véh.)"
