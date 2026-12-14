"""
Module de calcul de distance entre histogrammes et caractéristiques.

Ce module contient une fonction qui permet de comparer deux images
à partir de leurs caractéristiques : histogramme, luminosité, texture et forme.
La fonction retourne un pourcentage de similarité entre les deux images.
"""

import numpy as np


def distance(feat1, feat2, criteres_actifs):
    """
    Calcule la similarité uniquement sur les critères sélectionnés par l'utilisateur.
    """

    # Liste qui va contenir les différences calculées pour chaque critère actif
    scores = []

    # Critère 1 : histogramme
    # Ce critère compare les couleurs globales des deux images
    if 'histogramme' in criteres_actifs:

        # On calcule la différence entre les deux histogrammes
        # Plus la valeur est grande, plus les images sont différentes
        dist_hist = float(np.sum(np.abs(feat1["histogramme"] - feat2["histogramme"]))) / 2.0

        # On rend la comparaison un peu plus stricte
        # La valeur est limitée à 1 pour éviter un score trop grand
        scores.append(min(1.0, dist_hist * 1.5))

    # Critère 2 : luminosité
    # Ce critère compare la luminosité moyenne des deux images
    if 'luminosite' in criteres_actifs:

        # On calcule la différence de luminosité entre les deux images
        dist_lum = abs(feat1["luminosite"] - feat2["luminosite"])

        # On multiplie par 2 pour donner plus d'importance à la différence de luminosité
        # La valeur est limitée à 1
        scores.append(min(1.0, dist_lum * 2.0))

    # Critère 3 : texture
    # Ce critère compare le contraste local des deux images
    if 'texture' in criteres_actifs:

        # On calcule la différence de texture entre les deux images
        dist_tex = abs(feat1["texture"] - feat2["texture"])

        # On multiplie par 4 car les textures médicales peuvent être très proches
        # Cela permet de mieux voir les différences entre les images
        scores.append(min(1.0, dist_tex * 4.0))

    # Critère 4 : forme
    # Ce critère compare la forme générale des deux images avec les moments de Hu
    if 'forme' in criteres_actifs:

        # On calcule la distance entre les caractéristiques de forme des deux images
        dist_forme = np.linalg.norm(feat1["forme"] - feat2["forme"])

        # On divise par 5 pour donner plus d'impact à la forme dans le calcul final
        # La valeur est limitée à 1
        scores.append(min(1.0, dist_forme / 5.0))

    # Si aucun critère n'a été sélectionné, on retourne 0 %
    if not scores:
        return 0.0

    # On calcule la moyenne des différences obtenues
    distance_moyenne = sum(scores) / len(scores)

    # On transforme la distance en pourcentage de similarité
    # Plus la distance est faible, plus la similarité est élevée
    pourcentage = max(0.0, min(100.0, (1.0 - distance_moyenne) * 100.0))

    # On retourne le pourcentage arrondi à deux chiffres après la virgule
    return round(pourcentage, 2)