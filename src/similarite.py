"""
Module de calcul de similarité.

Ce module transforme une différence entre deux histogrammes
en un pourcentage de similarité compris entre 0 et 100.
"""

import os
import cv2
import numpy as np

from src.histogramme import extract_caracteristiques_complet


def similarite(hist1, hist2):
    """
    Calcule le pourcentage de similarité entre deux histogrammes.
    """

    # Conversion en tableaux numpy pour éviter les problèmes de type.
    h1 = np.asarray(hist1, dtype=np.float32).flatten()
    h2 = np.asarray(hist2, dtype=np.float32).flatten()

    # Les deux histogrammes doivent avoir la même taille.
    assert h1.shape == h2.shape, (
        f"Les histogrammes doivent avoir la même taille : {h1.shape} vs {h2.shape}"
    )

    # Calcul de la distance L1 entre les deux histogrammes.
    distance_l1 = float(np.sum(np.abs(h1 - h2)))

    # Pour deux histogrammes normalisés, la distance maximale théorique est 2.
    distance_max = 2.0

    # Conversion de la distance en pourcentage de similarité.
    pourcentage = (1.0 - distance_l1 / distance_max) * 100.0

    # Sécurité pour rester entre 0 et 100.
    pourcentage = max(0.0, min(100.0, pourcentage))

    return round(pourcentage, 2)


def rechercher_avec_similarite(image_requete, index, top_n=5):
    """
    Recherche les images les plus similaires à partir d'une image requête.
    """

    # Vérification de l'index.
    assert isinstance(index, dict) and len(index) > 0, "Index vide ou invalide"

    # Vérification du nombre de résultats demandé.
    assert isinstance(top_n, int) and top_n > 0, "top_n doit être un entier positif"

    # Si la requête est un chemin, on charge l'image.
    if isinstance(image_requete, str):
        assert os.path.exists(image_requete), f"Fichier introuvable : {image_requete}"

        image = cv2.imread(image_requete, cv2.IMREAD_GRAYSCALE)
        assert image is not None, f"Impossible de lire l'image : {image_requete}"

    else:
        # Sinon, on vérifie que c'est bien une image numpy.
        assert isinstance(image_requete, np.ndarray), "image_requete doit être un chemin ou une image numpy"
        image = image_requete

    # Redimensionnement pour garder le même format que le reste du projet.
    image = cv2.resize(image, (256, 256))

    # Extraction des caractéristiques de l'image requête.
    caracteristiques_requete = extract_caracteristiques_complet(image)

    # On récupère seulement l'histogramme.
    hist_requete = caracteristiques_requete["histogramme"]

    assert isinstance(hist_requete, np.ndarray), "Histogramme requête invalide"

    resultats = []

    # Parcours de toutes les images déjà indexées.
    for chemin, caracteristiques_index in index.items():

        # L'index actuel du projet contient un dictionnaire de caractéristiques.
        assert isinstance(caracteristiques_index, dict), f"Caractéristiques invalides pour : {chemin}"

        # On récupère l'histogramme de l'image indexée.
        hist_indexe = caracteristiques_index["histogramme"]

        assert isinstance(hist_indexe, np.ndarray), f"Histogramme corrompu : {chemin}"

        # Calcul du pourcentage de similarité.
        pct = similarite(hist_requete, hist_indexe)

        resultats.append((chemin, pct))

    # Les meilleurs résultats sont ceux qui ont le plus grand pourcentage.
    resultats.sort(key=lambda x: x[1], reverse=True)

    return resultats[:top_n]


def afficher_resultats_similarite(resultats):
    """
    Affiche les résultats avec un pourcentage et une barre visuelle.
    """

    assert isinstance(resultats, list), "Les résultats doivent être une liste"

    print("\n" + "=" * 50)
    print("RÉSULTATS - SIMILARITÉ")
    print("=" * 50)

    if not resultats:
        print("Aucun résultat trouvé.")
        return

    for i, (chemin, pct) in enumerate(resultats, start=1):
        nom = os.path.basename(chemin)

        # La barre contient 20 caractères.
        barre = int(pct / 5)
        visuel = "█" * barre + "░" * (20 - barre)

        print(f"{i}. {nom}")
        print(f"   [{visuel}] {pct:.2f}%")
        print()