"""Fonctions d'export des résultats de simulation en CSV ou JSON."""


import csv
import json
import os

OUT_DIR = "out"


def exporter_csv(historique, fichier="out/resultats.csv"):
    """
    Exporte l'historique de simulation dans un fichier CSV.

    Args:
        historique (list[dict]): États enregistrés tour par tour.
        fichier (str): Chemin du fichier CSV de destination.

    Returns:
        None
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    if not historique:
        return
    routes = list(historique[0]["etat"].keys())
    with open(fichier, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        header = ["tour"]
        for r in routes:
            header += [
                f"{r}_nb_vehicules",
                f"{r}_vitesse_moy",
                f"{r}_densite",
                f"{r}_congestionnee",
                f"{r}_temps_parcours_moy",
            ]
        writer.writerow(header)
        for h in historique:
            row = [h["tour"]]
            for r in routes:
                s = h["etat"][r]
                row += [
                    s["nb_vehicules"],
                    s["vitesse_moy"],
                    s["densite"],
                    s["congestionnee"],
                    s.get("temps_parcours_moy", 0),
                ]
            writer.writerow(row)
    print(f"Résultats exportés : {fichier}")


def exporter_json(historique, fichier="out/resultats.json"):
    """
    Exporte l'historique de simulation dans un fichier JSON.

    Args:
        historique (list[dict]): États enregistrés tour par tour.
        fichier (str): Chemin du fichier JSON de destination.

    Returns:
        None
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(historique, f, ensure_ascii=False, indent=2)
    print(f"Résultats exportés : {fichier}")
