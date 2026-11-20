"""Fonctions d'affichage console et graphique des états de simulation."""


def afficher_etat(tour, etat):
    """
    Affiche l'état du réseau pour un tour donné.

    Args:
        tour (int): Numéro du tour de simulation.
        etat (dict): État des routes produit par ReseauRoutier.

    Returns:
        None
    """
    print(f"Tour {tour:>3} | ", end="")
    for route, stats in etat.items():
        congestion = "[CONGESTION]" if stats["congestionnee"] else "[OK]"
        print(f"{route}: {stats['nb_vehicules']}veh {stats['vitesse_moy']}km/h {congestion}  ", end="")
    print()


def afficher_graphique(historique):
    """
    Trace les vitesses moyennes et densités enregistrées, puis sauvegarde le graphique.

    Args:
        historique (list[dict]): États du réseau enregistrés après chaque tour.

    Returns:
        None

    Raises:
        None: Les erreurs liées à matplotlib sont traitées par affichage console.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib non installé, graphique ignoré.")
        return

    if not historique:
        return

    routes = list(historique[0]["etat"].keys())
    tours = [h["tour"] for h in historique]

    fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

    for route in routes:
        vitesses = [h["etat"][route]["vitesse_moy"] for h in historique]
        densites = [h["etat"][route]["densite"] for h in historique]
        axes[0].plot(tours, vitesses, label=route)
        axes[1].plot(tours, densites, label=route)

    axes[0].set_ylabel("Vitesse moy. (km/h)")
    axes[1].set_ylabel("Densité (véh/km)")
    axes[1].set_xlabel("Tour")
    axes[0].legend()
    axes[1].legend()
    axes[0].set_title("Simulation du trafic routier")
    plt.tight_layout()
    plt.savefig("out/simulation.png")
    plt.close(fig)
    print("Graphique sauvegardé : out/simulation.png")
