"""
Module d'extraction d'histogramme HSV.

Ce module permet de convertir une image en espace HSV
puis d'en extraire un histogramme normalisé.
"""

import cv2
import numpy as np


def extract_hsv_histogram(image):
    """
    Convertit une image en HSV puis calcule un histogramme concaténé.

    Principe :
        - Conversion BGR → HSV
        - Séparation des canaux (H, S, V)
        - Calcul des histogrammes pour chaque canal
        - Concaténation en un seul vecteur
        - Normalisation

    Paramètre :
        image (numpy.ndarray) : image chargée avec OpenCV

    Retour :
        numpy.ndarray : vecteur normalisé (taille 692)
    """

    # L'image d'entrée est supposée être au format BGR, le standard par défaut d'OpenCV
    # Création d'une copie de l'image pour éviter de modifier la source accidentellement
    # (Étape de sécurité supplémentaire, pas strictement nécessaire mais bonne pratique)
    img_travail = np.copy(image)
    
    # Conversion de l'image en HSV
    # Note : OpenCV utilise la plage [0, 179] pour H afin que les valeurs tiennent sur 8 bits (0-255)
    hsv_image = cv2.cvtColor(img_travail, cv2.COLOR_BGR2HSV)

    # Séparation des canaux
    # Extraction individuelle de la Teinte (H), Saturation (S) et Valeur/Luminosité (V)
    h, s, v = cv2.split(hsv_image)

    # Histogrammes :
    # H → 180 niveaux (spécifique HSV)
    # S et V → 256 niveaux
    # On utilise cv2.calcHist (plus rapide et optimisé en C++ par rapport à np.histogram)
    # Le paramètre "None" signifie qu'aucun masque n'est appliqué (on prend toute l'image)
    hist_h_brut = cv2.calcHist([h], [0], None, [180], [0, 180])
    hist_s_brut = cv2.calcHist([s], [0], None, [256], [0, 256])
    hist_v_brut = cv2.calcHist([v], [0], None, [256], [0, 256])

    # Aplatissement explicite des résultats d'OpenCV (qui renvoie souvent des colonnes 2D)
    # Transforme par exemple un array de forme (180, 1) en (180,)
    h_flat = hist_h_brut.flatten()
    s_flat = hist_s_brut.flatten()
    v_flat = hist_v_brut.flatten