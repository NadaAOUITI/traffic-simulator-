# simulateur_trafic

Simulateur de déplacement de véhicules sur un réseau routier en Python.

## Fonctionnalités

- Modélisation de routes avec longueur et limite de vitesse
- Gestion de véhicules avec position, vitesse et temps de parcours
- Simulation pas-à-pas du trafic (avancement, plafonnement de vitesse, détection d'arrivée)
- Calcul de densité et détection de congestion par route
- Analyse statistique : vitesse moyenne par route, zones de congestion
- Intersections reliant des routes entrantes à des routes sortantes
- Changement automatique de route aux intersections
- Temps moyen de parcours par route
- Export des résultats en CSV et affichage graphique (matplotlib)

## Structure du projet

```
simulateur_trafic/                  # Racine du projet (dépôt)
├── simulateur_trafic/              # Package Python importable
│   ├── __init__.py                 # Exports publics
│   ├── core/
│   │   ├── __init__.py
│   │   ├── analyseur.py            # Collecte et analyse des données
│   │   ├── exceptions.py           # Exceptions personnalisées
│   │   ├── optimisation.py         # Fonctions accélérées (Numba / Cython)
│   │   ├── _optim_cython.pyx       # Version Cython compilée en C
│   │   └── simulateur.py           # Orchestration de la simulation
│   ├── models/
│   │   ├── __init__.py
│   │   ├── vehicule.py             # Classe Vehicule
│   │   ├── route.py                # Classe Route
│   │   └── reseau.py               # Classe ReseauRoutier
│   ├── out/
│   │   ├── __init__.py
│   │   ├── affichage.py            # Affichage console et graphique
│   │   └── export.py               # Export CSV / JSON
│   └── data/
│       └── config_reseau.json      # Configuration du réseau
├── tests/                          # Tests unitaires (pytest)
│   ├── conftest.py
│   ├── test_vehicule.py
│   ├── test_route.py
│   ├── test_simulation.py
│   └── test_optimisation.py
├── main.py                         # Point d'entrée
├── benchmark.py                    # Comparaison de performance
├── setup_build.py                  # Compilation du module Cython
├── profil.py                       # Profilage cProfile
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Prérequis

- Python >= 3.10
- matplotlib
- numpy
- numba (optionnel, pour l'optimisation JIT)
- cython + compilateur C (optionnel, pour la version compilée)

## Installation

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd simulateur_trafic

# Installer les dépendances
pip install -r requirements.txt

# (Optionnel) Installer pytest pour les tests
pip install pytest
```

## Utilisation

```python
from simulateur_trafic.core.simulateur import Simulateur

simu = Simulateur(fichier_config="simulateur_trafic/data/config_reseau.json")
simu.lancer_simulation(n_tours=60, delta_t=60)
```

Ou avec les exports publics du package :

```python
from simulateur_trafic import Simulateur, Vehicule, Route, ReseauRoutier
```

Ou directement depuis la racine du projet :

```bash
python main.py
```

### Format du fichier de configuration JSON

```json
{
  "routes": [
    {"nom": "A1", "longueur": 10, "limite_vitesse": 130}
  ],
  "vehicules": [
    {"identifiant": "V01", "vitesse": 120, "route": "A1"}
  ]
}
```

## Exécution des tests

```bash
# Tous les tests
pytest -v

# Un module en particulier
pytest tests/test_vehicule.py -v
pytest tests/test_route.py -v
pytest tests/test_simulation.py -v
pytest tests/test_optimisation.py -v

# Avec rapport de couverture
pytest --cov=simulateur_trafic.models --cov=simulateur_trafic.core --cov=simulateur_trafic.out --cov-report=term-missing
```

## Feux de circulation

La classe `TrafficLight` (`simulateur_trafic/models/traffic_lights.py`) suit le cycle
RED, GREEN, ORANGE, RED. Un feu est associé à une route : un véhicule arrivé au bout
de cette route ne continue que si le feu est vert. Dans le fichier JSON, le champ
optionnel `feu` d'une route définit ses réglages :

```json
{"nom": "A1", "longueur": 10, "limite_vitesse": 130,
 "feu": {"light_id": "F1", "red_duration": 30, "green_duration": 25, "orange_duration": 5}}
```

## Intégration continue

Le workflow `.github/workflows/ci.yml` exécute `pytest -v` à chaque push sur `main`
ou `feature/*` et à chaque Pull Request vers `main`.

## Gestion des erreurs

Toutes les erreurs propres au simulateur héritent de `SimulateurError` (`simulateur_trafic/core/exceptions.py`) :

| Exception | Levée quand |
|---|---|
| `ConfigurationError` | fichier de configuration introuvable ou JSON mal formé |
| `ValeurInvalideError` | `n_tours < 1` ou `delta_t <= 0` dans `lancer_simulation` |
| `RoutePleineError` | un véhicule est ajouté sur une route qui a atteint sa `capacite` |
| `RouteInconnueError` | un véhicule est placé sur une route absente du réseau |
| `DonneesManquantesError` | une statistique est demandée sans donnée (division par zéro interceptée) |

Le champ `capacite` d'une route est optionnel dans le fichier JSON (illimitée par défaut).
Lorsqu'une route de sortie d'intersection est pleine, le véhicule attend en bout de route.

## Anomalies détectées et corrections

| Anomalie | Correction |
|---|---|
| `Vehicule.__init__` acceptait une vitesse négative | Ajout d'un `ValueError` si `vitesse < 0` |
| `Vehicule.__init__` acceptait un identifiant vide | Ajout d'un `ValueError` si `identifiant` est vide |
| `Vehicule.avancer` acceptait `delta_t <= 0` | Ajout d'un `ValueError` si `delta_t <= 0` |
| `Vehicule.changer_de_route` acceptait `None` | Ajout d'un `ValueError` si `nouvelle_route is None` |
| `Route.__init__` n'validait pas ses paramètres | Ajout de `ValueError` pour nom vide, longueur <= 0, limite <= 0 |
| `ReseauRoutier.simulation_trafic` acceptait `delta_t <= 0` | Ajout d'un `ValueError` si `delta_t <= 0` |
| `ReseauRoutier.ajouter_route` acceptait `None` | Ajout d'un `ValueError` si `route is None` |
| `Simulateur.lancer_simulation` acceptait `n_tours < 1` et `delta_t <= 0` | Ajout de `ValueError` dans les deux cas |

## Optimisation des performances

Le module `simulateur_trafic/core/optimisation.py` accélère la boucle de déplacement des véhicules
en utilisant trois implémentations par ordre de priorité :

1. **Cython** (`simulateur_trafic/core/_optim_cython.pyx`) — compilé en C, nécessite un compilateur C
2. **Numba** (`@njit`) — JIT sur les boucles numériques, aucune compilation requise
3. **Python pur** — dernier recours si ni Cython ni Numba ne sont disponibles

### Compilation Cython (optionnel)

```bash
pip install cython setuptools numpy
python setup_build.py build_ext --inplace
```

Avec MinGW-w64 (sans Visual Studio), ajouter son dossier `bin` au `PATH` puis :

```bash
python setup_build.py build_ext --inplace --compiler=mingw32
```

### Benchmark

```bash
python benchmark.py
```

Résultat obtenu (20 000 véhicules, 2 000 tours) :

| Implémentation | Temps | Speedup |
|---|---|---|
| Objets Python | 24.17 s | — |
| Boucle Python pure | 16.57 s | — |
| **Numba JIT** | **0.02 s** | **~1500x** |

## Rapport des tests

Résultat obtenu avec `pytest -v` :

- Tests exécutés : **125**
- Tests réussis : **125**
- Tests échoués : **0**
- Taux de réussite : **100 %**

Les validations couvrent les cas nominaux, les cas limites, les paramètres invalides,
les valeurs négatives ou nulles, les changements de route, la cohérence des positions,
vitesses, densités et historique de simulation, ainsi que les fonctions optimisées
(Numba / Cython).
