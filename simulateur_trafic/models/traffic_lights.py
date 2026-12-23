"""
Module traffic_lights
=====================
Définit la classe TrafficLight représentant un feu de circulation.
"""

RED = "RED"
GREEN = "GREEN"
ORANGE = "ORANGE"

# Cycle imposé : RED -> GREEN -> ORANGE -> RED
ETAT_SUIVANT = {RED: GREEN, GREEN: ORANGE, ORANGE: RED}


class TrafficLight:
    """
    Feu de circulation à trois états.

    Attributes:
        light_id (str): Identifiant du feu.
        state (str): État actuel (RED, GREEN ou ORANGE).
        red_duration (float): Durée de l'état rouge en secondes.
        green_duration (float): Durée de l'état vert en secondes.
        orange_duration (float): Durée de l'état orange en secondes.
        timer (float): Temps écoulé dans l'état actuel en secondes.
    """

    def __init__(self, light_id: str, red_duration: float = 30,
                 green_duration: float = 25, orange_duration: float = 5):
        """
        Initialise un feu à l'état rouge.

        Args:
            light_id (str): Identifiant du feu. Ne peut pas être vide.
            red_duration (float): Durée du rouge en secondes. Doit être > 0.
            green_duration (float): Durée du vert en secondes. Doit être > 0.
            orange_duration (float): Durée de l'orange en secondes. Doit être > 0.

        Raises:
            ValueError: Si l'identifiant est vide ou si une durée n'est pas
                un nombre strictement positif.
        """
        if not light_id:
            raise ValueError("L'identifiant du feu ne peut pas être vide.")
        durees = (("red_duration", red_duration),
                  ("green_duration", green_duration),
                  ("orange_duration", orange_duration))
        for nom, duree in durees:
            if not isinstance(duree, (int, float)) or not duree > 0:
                raise ValueError(f"{nom} doit être > 0, reçu : {duree}")

        self.light_id = light_id
        self.red_duration = red_duration
        self.green_duration = green_duration
        self.orange_duration = orange_duration
        self.reset()

    @property
    def state(self) -> str:
        """str: État actuel du feu."""
        return self._state

    @state.setter
    def state(self, nouvel_etat: str) -> None:
        """
        Change l'état du feu et remet le compteur à zéro.

        Raises:
            ValueError: Si l'état n'est pas RED, GREEN ou ORANGE.
        """
        if nouvel_etat not in ETAT_SUIVANT:
            raise ValueError(f"État invalide : {nouvel_etat}")
        self._state = nouvel_etat
        self.timer = 0.0

    def change_state(self) -> None:
        """Passe à l'état suivant : RED, GREEN, ORANGE puis de nouveau RED."""
        self.state = ETAT_SUIVANT[self.state]

    def update(self, elapsed_time: float) -> None:
        """
        Ajoute le temps écoulé et change d'état si la durée courante est atteinte.

        Un appel provoque au plus un changement d'état, et le compteur repart
        de zéro dans le nouvel état.

        Args:
            elapsed_time (float): Temps écoulé en secondes. Doit être >= 0.

        Raises:
            ValueError: Si elapsed_time est négatif.
        """
        if not elapsed_time >= 0:
            raise ValueError(f"elapsed_time doit être >= 0, reçu : {elapsed_time}")
        self.timer += elapsed_time
        durees = {RED: self.red_duration, GREEN: self.green_duration,
                  ORANGE: self.orange_duration}
        if self.timer >= durees[self.state]:
            self.change_state()

    def can_pass(self) -> bool:
        """
        Indique si les véhicules peuvent passer.

        Returns:
            bool: True uniquement si le feu est vert.
        """
        return self.state == GREEN

    def reset(self) -> None:
        """Remet le feu au rouge avec un compteur à zéro."""
        self.state = RED

    def get_state(self) -> str:
        """
        Retourne l'état actuel du feu.

        Returns:
            str: RED, GREEN ou ORANGE.
        """
        return self.state

    def __repr__(self) -> str:
        """
        Retourne une représentation lisible du feu.

        Returns:
            str: Identifiant, état et temps écoulé.
        """
        return f"TrafficLight({self.light_id}, {self.state}, t={self.timer}s)"
