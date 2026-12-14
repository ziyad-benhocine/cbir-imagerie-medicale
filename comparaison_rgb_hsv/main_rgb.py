"""
Script de test pour l'histogramme RGB.

Permet de comparer deux images avec des histogrammes RGB.
"""

import cv2
import matplotlib.pyplot as plt
import os
import sys

# Gestion des chemins
# Récupération du chemin absolu du dossier contenant ce script
# Cela permet d'exécuter le code depuis n'importe quel répertoire sans casser les imports
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(script_dir)

from histogramme_rgb import extract_rgb_histogram
from distance import distance

# Chemins images
# Construction de chemins relatifs de manière décomposée pour plus de clarté
dossier_donnees = os.path.join(script_dir, "../data/images")
nom_fichier_1 = "img1.jpg"
nom_fichier_2 = "img2.jpg"

chemin1 = os.path.join(dossier_donnees, nom_fichier_1)
chemin2 = os.path.join(dossier_donnees, nom_fichier_2)

# Chargement
# Lecture des images en mémoire. 
# Rappel important : cv2.imread charge les pixels dans l'ordre BGR (Bleu, Vert, Rouge)
image_brute_1 = cv2.imread(chemin1)
image_brute_2 = cv2.imread(chemin2)

# Vérification
# Évaluation préalable de la présence des images en mémoire
img1_est_valide = image_brute_1 is not None
img2_est_valide = image_brute_2 is not None

# Cette étape de validation est cruciale pour éviter un crash plus loin
if not img1_est_valide or not img2_est_valide:
    print(f"Erreur RGB : au moins une image est introuvable. Vérifiez : {chemin1}")

else:
    print("Images chargées (RGB)")

    # Extraction
    # Appel de notre fonction métier qui calcule et concatène les 3 histogrammes
    # Retourne un vecteur 1D normalisé de taille 768.
    hist1_complet = extract_rgb_histogram(image_brute_1)
    hist2_complet = extract_rgb_histogram(image_brute_2)

    # Découpage
    # Définition des index de découpage dans des variables pour éviter les valeurs codées en dur
    borne_r = 256
    borne_g = 512  # 256 + 256
    borne_b = 7