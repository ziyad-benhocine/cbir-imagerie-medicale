"""
Script de test pour l'histogramme HSV.

Ce programme permet de :
- charger deux images ;
- extraire leurs histogrammes HSV ;
- afficher les histogrammes ;
- calculer la distance entre les images.
"""

import cv2
import matplotlib.pyplot as plt
import os
import sys

# Gestion des chemins pour imports
# Ajout du répertoire courant au PYTHONPATH pour garantir le bon fonctionnement 
# des imports locaux (utile si le script est lancé depuis un autre dossier)
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(script_dir)

from histogramme_hsv import extract_hsv_histogram
from distance import distance

# Chemins vers les images
# Décomposition de la création des chemins pour plus de modularité
dossier_images = os.path.join(script_dir, "../data/images")
nom_fichier_1 = "img1.jpg"
nom_fichier_2 = "img2.jpg"

chemin1 = os.path.join(dossier_images, nom_fichier_1)
chemin2 = os.path.join(dossier_images, nom_fichier_2)

# Chargement
# cv2.imread charge l'image en mémoire sous forme de matrice NumPy. 
# Attention : si l'image n'est pas trouvée, OpenCV ne lève pas d'exception mais retourne None.
image_brute_1 = cv2.imread(chemin1)
image_brute_2 = cv2.imread(chemin2)

# Vérification
# Contrôle de sécurité avec des variables intermédiaires booléennes
img1_est_valide = image_brute_1 is not None
img2_est_valide = image_brute_2 is not None

if not img1_est_valide or not img2_est_valide:
    print(f"Erreur HSV : au moins une image est introuvable. Vérifiez : {chemin1}")

else:
    print("Images chargées (HSV)")

    # Extraction
    # Appel de notre fonction métier qui gère la conversion BGR->HSV et la normalisation
    hist1_complet = extract_hsv_histogram(image_brute_1)
    hist2_complet = extract_hsv_histogram(image_brute_2)

    # Définition explicite des bornes pour le découpage des canaux
    # Cela évite les "magic numbers" directement dans les crochets
    borne_h_fin = 180
    borne_s_fin = 436  # 180 + 256
    borne_v_fin = 692  # 436 + 256

    # Découpage des canaux pour l'image 1
    # On fragmente le descripteur global (taille 692) pour retrouver nos 3 histogrammes
    h1 = hist1_complet[0:borne_h_fin]
    s1 = hist1_complet[borne_h_fin:borne_s_fin]
    v1 = hist1_complet[borne_s_fin:borne_v_fin]

    # Découpage des canaux pour l'image 2
    h2 = hist2_complet[0:borne_h_fin]
    s2 = hist2_complet[borne_h_fin:borne_s_fin]
    v2 = hist2_complet[borne_s_fin:borne_v_fin]

    # Configuration de l'affichage
    # Stockage des paramètres visuels dans des variables dédiées
    taille_fenetre = (10, 4)
    couleur_h = "orange"
    couleur_s = "green"
    couleur_v = "black"

    # Affichage
    # Création de la figure principale
    plt.figure(figsize=taille_fenetre)

    # Construction du premier sous-graphique
    plt.subplot(1, 2, 1)
    plt.plot(h1, color=couleur_h)
    plt.plot(s1, color=couleur_s)
    plt.plot(v1, color=couleur_v)
    plt.title("Histogramme HSV Image 1")

    # Construction du second sous-graphique
    plt.subplot(1, 2, 2)
    plt.plot(h2, color=couleur_h)
    plt.plot(s2, color=couleur_s)
    plt.plot(v2, color=couleur_v)
    plt.title("Histogramme HSV Image 2")

    # Rendu visuel à l'écran
    plt.show()

    # Distance
    # Calcul de la métrique de similarité globale
    valeur_distance = distance(hist1_complet, hist2_complet)
    
    # Formatage du résultat pour l'affichage (4 décimales)
    texte_resultat = f"Distance HSV : {valeur_distance:.4f}"
    print(texte_resultat)