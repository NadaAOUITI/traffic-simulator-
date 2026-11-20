"""Point d'entrée de la simulation du réseau routier configuré."""


from simulateur_trafic.core.simulateur import Simulateur

simu = Simulateur(fichier_config="simulateur_trafic/data/config_reseau.json")
simu.lancer_simulation(n_tours=60, delta_t=60)
