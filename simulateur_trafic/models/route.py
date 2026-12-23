"""
Module route
============
Définit la classe Route représentant un tronçon du réseau routier.
"""

from simulateur_trafic.core.exceptions import RoutePleineError


class Route:
    """
    Représente un tronçon routier sur lequel circulent des véhicules.

    Attributes:
        nom (str): Nom identifiant la route.
        longueur (float): Longueur de la route en km.
        limite_vitesse (float): Vitesse maximale autorisée en km/h.
        capacite (int | None): Nombre maximal de véhicules simultanés, None si illimité.
        vehicules (list[Vehicule]): Liste des véhicules présents sur la route.
        feu (TrafficLight | None): Feu placé au bout de la route, None s'il n'y en a pas.
    """

    def __init__(self, nom: str, longueur: float, limite_vitesse: float, capacite=None, feu=None):
        """
        Initialise une route.

        Args:
            nom (str): Nom de la route. Ne peut pas être vide.
            longueur (float): Longueur en km. Doit être > 0.
            limite_vitesse (float): Limite de vitesse en km/h. Doit être > 0.
            capacite (int | None): Nombre maximal de véhicules sur la route.
                Doit être >= 1 si renseigné, None pour une capacité illimitée.
            feu (TrafficLight | None): Feu contrôlant la sortie de la route.

        Raises:
            ValueError: Si le nom est vide, la longueur ou la limite_vitesse <= 0,
                ou si la capacité est renseignée mais < 1.
        """
        if not nom:
            raise ValueError("Le nom de la route ne peut pas être vide.")
        if longueur <= 0:
            raise ValueError(f"La longueur doit être > 0, reçu : {longueur}")
        if limite_vitesse <= 0:
            raise ValueError(f"La limite de vitesse doit être > 0, reçu : {limite_vitesse}")

        if capacite is not None and capacite < 1:
            raise ValueError(f"La capacité doit être >= 1, reçu : {capacite}")

        self.nom = nom
        self.capacite = capacite
        self.longueur = longueur
        self.limite_vitesse = limite_vitesse
        self.vehicules = []
        self.feu = feu

    def ajouter_vehicule(self, vehicule) -> None:
        """
        Ajoute un véhicule sur la route (sans doublon).

        Args:
            vehicule (Vehicule): Le véhicule à ajouter.

        Raises:
            ValueError: Si vehicule est None ou déjà présent sur la route.
            RoutePleineError: Si la route a atteint sa capacité maximale.
        """
        if vehicule is None:
            raise ValueError("Le véhicule ne peut pas être None.")
        if vehicule in self.vehicules:
            raise ValueError(f"Véhicule déjà présent sur la route : {vehicule}")
        if self.capacite is not None and len(self.vehicules) >= self.capacite:
            raise RoutePleineError(
                f"Route {self.nom} pleine ({self.capacite} véhicules maximum)."
            )
        self.vehicules.append(vehicule)

    def retirer_vehicule(self, vehicule) -> None:
        """
        Retire un véhicule de la route s'il y est présent.

        Args:
            vehicule (Vehicule): Le véhicule à retirer.
        """
        if vehicule in self.vehicules:
            self.vehicules.remove(vehicule)

    def passage_autorise(self) -> bool:
        """
        Indique si un véhicule arrivé au bout de la route peut continuer.

        Returns:
            bool: True s'il n'y a pas de feu ou si le feu est vert.
        """
        return self.feu is None or self.feu.can_pass()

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

    def vitesse_moyenne(self) -> float:
        """
        Calcule la vitesse moyenne des véhicules présents sur la route.

        Une route vide provoque une division par zéro, interceptée ici : la
        vitesse moyenne d'une route vide est alors considérée comme nulle.

        Returns:
            float: Vitesse moyenne en km/h, ou 0.0 si la route est vide.
        """
        try:
            return sum(v.vitesse for v in self.vehicules) / len(self.vehicules)
        except ZeroDivisionError:
            return 0.0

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
        """
        Retourne une représentation lisible de la route.

        Returns:
            str: Chaîne résumant le nom, la longueur, la limite et le nombre de véhicules.
        """
        return f"Route({self.nom}, {self.longueur}km, lim={self.limite_vitesse}km/h, {len(self.vehicules)} véh.)"
