"""
Module reseau
=============
Définit la classe ReseauRoutier qui orchestre routes et véhicules.
"""

from simulateur_trafic.core.exceptions import RouteInconnueError, RoutePleineError


class Intersection:
    """Intersection reliant des routes entrantes à des routes sortantes."""

    def __init__(self, nom: str, routes_entree=None, routes_sortie=None):
        """
        Initialise une intersection et ses routes reliées.

        Args:
            nom (str): Nom identifiant l'intersection.
            routes_entree (list[Route] | None): Routes menant à l'intersection.
            routes_sortie (list[Route] | None): Routes accessibles depuis l'intersection.

        Raises:
            ValueError: Si le nom de l'intersection est vide.
        """
        if not nom:
            raise ValueError("Le nom de l'intersection ne peut pas être vide.")
        self.nom = nom
        self.routes_entree = routes_entree or []
        self.routes_sortie = routes_sortie or []
        self._index_sortie = {}

    def route_sortante_pour(self, route_entree) -> object:
        """
        Retourne la prochaine route sortante, en répartissant les véhicules à tour de rôle.

        Args:
            route_entree (Route): Route d'où arrive le véhicule.

        Returns:
            Route | None: La route sortante choisie, ou None si l'intersection
            n'a aucune route sortante.
        """
        sorties = self.routes_sortie
        if not sorties:
            return None
        index = self._index_sortie.get(route_entree.nom, 0)
        route_sortante = sorties[index % len(sorties)]
        self._index_sortie[route_entree.nom] = (index + 1) % len(sorties)
        return route_sortante

    def __repr__(self) -> str:
        """
        Retourne une représentation lisible de l'intersection.

        Returns:
            str: Chaîne listant le nom, les routes d'entrée et les routes de sortie.
        """
        entrees = ", ".join(r.nom for r in self.routes_entree)
        sorties = ", ".join(r.nom for r in self.routes_sortie)
        return f"Intersection({self.nom}, entree=[{entrees}], sortie=[{sorties}])"


class ReseauRoutier:
    """
    Représente le réseau routier complet : ensemble de routes et de véhicules.

    Attributes:
        routes (dict[str, Route]): Dictionnaire nom -> Route.
        vehicules (list[Vehicule]): Liste de tous les véhicules du réseau.
        historique (list[dict]): Snapshots de l'état du réseau par tour.
    """

    def __init__(self):
        """Initialise un réseau routier vide."""
        self.routes = {}
        self.vehicules = []
        self.historique = []
        self.intersections = {}

    def ajouter_route(self, route) -> None:
        """
        Ajoute une route au réseau.

        Args:
            route (Route): La route à ajouter.

        Raises:
            ValueError: Si route est None.
        """
        if route is None:
            raise ValueError("La route ne peut pas être None.")
        self.routes[route.nom] = route

    def ajouter_intersection(self, intersection) -> None:
        """
        Ajoute une intersection au réseau.

        Args:
            intersection (Intersection): L'intersection à ajouter.

        Raises:
            ValueError: Si intersection est None, ou si l'une de ses routes
                n'appartient pas au réseau.
            TypeError: Si intersection n'est pas une instance de Intersection.
        """
        if intersection is None:
            raise ValueError("L'intersection ne peut pas être None.")
        if not isinstance(intersection, Intersection):
            raise TypeError("intersection doit être une instance de Intersection.")
        for route in intersection.routes_entree + intersection.routes_sortie:
            if route.nom not in self.routes:
                raise ValueError(f"Route inconnue dans l'intersection : {route.nom}")
        self.intersections[intersection.nom] = intersection

    def _route_sortante(self, route_entree):
        """
        Cherche la route sortante à emprunter à la fin d'une route.

        Args:
            route_entree (Route): Route que le véhicule vient de terminer.

        Returns:
            Route | None: La route sortante de l'intersection correspondante,
            ou None si la route ne débouche sur aucune intersection.
        """
        for intersection in self.intersections.values():
            if route_entree in intersection.routes_entree:
                return intersection.route_sortante_pour(route_entree)
        return None

    def ajouter_vehicule(self, vehicule, nom_route: str) -> None:
        """
        Ajoute un véhicule au réseau et le place sur la route indiquée.

        Args:
            vehicule (Vehicule): Le véhicule à ajouter.
            nom_route (str): Nom de la route de départ.

        Raises:
            RouteInconnueError: Si la route n'existe pas dans le réseau.
            RoutePleineError: Si la route a atteint sa capacité maximale.
        """
        route = self.routes.get(nom_route)
        if route is None:
            raise RouteInconnueError(f"Route inconnue : {nom_route}")
        vehicule.changer_de_route(route)
        self.vehicules.append(vehicule)

    def simulation_trafic(self, delta_t: float) -> None:
        """
        Exécute un pas de simulation : avance tous les véhicules et retire
        ceux qui ont atteint leur destination.

        Un véhicule arrivé au bout d'une route dont le feu n'est pas vert
        attend sur place. Les feux sont mis à jour à la fin du pas.

        Args:
            delta_t (float): Pas de temps en secondes. Doit être > 0.

        Raises:
            ValueError: Si delta_t est <= 0.
        """
        if delta_t <= 0:
            raise ValueError(f"delta_t doit être > 0, reçu : {delta_t}")
        for route in self.routes.values():
            route.mettre_a_jour_vehicules(delta_t)
        # A destination, poursuivre vers une route sortante ou retirer du réseau.
        vehicules_a_retirer = []
        for v in list(self.vehicules):
            if v.est_arrive():
                ancienne_route = v.route_actuelle
                if not ancienne_route.passage_autorise():
                    # Feu rouge ou orange : le véhicule reste arrêté en bout de route.
                    continue
                sortie = self._route_sortante(ancienne_route)
                if sortie is not None:
                    try:
                        v.changer_de_route(sortie)
                    except RoutePleineError:
                        # Route de sortie pleine : le véhicule attend en bout de route.
                        pass
                else:
                    ancienne_route.retirer_vehicule(v)
                    vehicules_a_retirer.append(v)
        for v in vehicules_a_retirer:
            self.vehicules.remove(v)
        for route in self.routes.values():
            if route.feu is not None:
                route.feu.update(delta_t)

    def etat_reseau(self) -> dict:
        """
        Retourne un snapshot de l'état actuel du réseau.

        Returns:
            dict: Dictionnaire nom_route -> {nb_vehicules, densite,
                  congestionnee, vitesse_moy}.
        """
        etat = {}
        for nom, route in self.routes.items():
            etat[nom] = {
                "nb_vehicules": len(route.vehicules),
                "densite": round(route.densite(), 2),
                "congestionnee": route.est_congestionnee(),
                "vitesse_moy": round(route.vitesse_moyenne(), 2),
                "temps_parcours_moy": round(
                    sum(v.temps_parcours for v in route.vehicules) / len(route.vehicules), 2
                ) if route.vehicules else 0,
            }
        return etat

    def __repr__(self) -> str:
        """
        Retourne une représentation lisible du réseau.

        Returns:
            str: Chaîne indiquant le nombre de routes et de véhicules.
        """
        return f"ReseauRoutier({len(self.routes)} routes, {len(self.vehicules)} véhicules)"
