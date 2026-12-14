"""
Module d'extraction d'histogramme RGB.

Permet de calculer un histogramme RGB normalisé
à partir d'une image.
"""

import cv2
import numpy as np


def extract_rgb_histogram(image):
    """
    Calcule l'histogramme RGB d'une image.

    Principe :
        - Séparer les canaux B, G, R
        - Calculer un histogramme pour chacun
        - Les concaténer
        - Normaliser le résultat

    Paramètre :
        image (numpy.ndarray)

    Retour :
        numpy.ndarray : vecteur normalisé (taille 768)
    """

    # Création d'une copie de l'image de base en mémoire
    # Permet d'isoler l'espace de travail et de ne pas affecter la source
    img_travail = np.copy(image)

    # Attention : OpenCV lit et charge les images couleur par défaut au format BGR et non RGB
    # Séparation de l'image en ses 3 composantes fondamentales
    b, g, r = cv2.split(img_travail)

    # Histogrammes (256 niveaux par canal pour des images 8 bits classiques)
    # L'argument "None" précise qu'aucun masque n'est appliqué (analyse de l'image entière)
    # L'utilisation de cv2.calcHist est privilégiée pour ses performances optimisées
    hist_r_brut = cv2.calcHist([r], [0], None, [256], [0, 256])
    hist_g_brut = cv2.calcHist([g], [0], None, [256], [0, 256])
    hist_b_brut = cv2.calcHist([b], [0], None, [256], [0, 256])

    # Aplatissement explicite des résultats
    # Transforme les tableaux colonnes retournés par OpenCV (256, 1) en vecteurs simples (256,)
    r_flat = hist_r_brut.flatten()
    g_flat = hist_g_brut.flatten()
    b_flat = hist_b_brut.flatten()

    # Concaténation
    # On met les 3 vecteurs plats bout à bout pour créer une représentation unique de taille 768
    histogramme_concat = np.concatenate([r_flat, g_flat, b_flat])

    # Normalisation
    # Division par la somme totale pour que les valeurs soient comprises entre 0 et 1
    # Cela permet des comparaisons indépendantes de la taille des images
    somme_totale = np.sum(histogramme_concat)
    if somme_totale > 0:
        histogramme_normalise = histogramme_concat / somme_totale
    else:
        histogramme_normalise = histogramme_concat

    return histogramme_normalise
