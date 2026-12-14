"""
Script principal CBIR.

Ce programme permet de lancer le système de recherche d'images.
Il réalise toutes les étapes principales :
- création de l'index à partir du dossier d'images ;
- chargement d'une image requête ;
- recherche des images les plus similaires ;
- affichage des résultats ;
- calcul du temps d'exécution.
"""

import os
import sys
import time
import cv2


# On démarre le chronomètre pour mesurer le temps total d'exécution du programme
debut = time.time()


# On récupère le chemin du dossier où se trouve ce fichier main.py
script_dir = os.path.dirname(os.path.abspath(__file__))

# On ajoute ce chemin au système Python
# Cela permet d'importer correctement les fichiers du projet
sys.path.append(script_dir)


# On importe la fonction qui permet de créer l'index des images
from src.index import creer_index

# On importe la fonction qui permet de rechercher les images similaires
from src.recherche import rechercher


# =========================
# 1. CHEMIN DU DATASET
# =========================

# On définit le chemin du dossier qui contient toutes les images du projet
dossier_images = os.path.join(script_dir, "roco_trie_FINAL")


# =========================
# 2. CRÉATION DE L'INDEX
# =========================

# On affiche un message pour indiquer que la création de l'index commence
print("Création de l'index...")

# On crée l'index à partir du dossier d'images
# L'index contient les caractéristiques extraites pour chaque image
index = creer_index(dossier_images)


# =========================
# 3. IMAGE REQUÊTE
# =========================

# On définit le chemin de l'image qui va servir de requête
# C'est cette image qui sera comparée aux images de la base
image_requete_path = os.path.join(
    dossier_images,
    "Echo",
    "Tete",
    "ROCO_00001.png"
)

# On charge l'image requête en niveaux de gris
image_requete = cv2.imread(image_requete_path, cv2.IMREAD_GRAYSCALE)

# Si l'image n'a pas été chargée, on affiche une erreur et on arrête le programme
if image_requete is None:
    print("Erreur : image requête introuvable")
    exit()

# Si l'image est bien chargée, on affiche un message de confirmation
print("Image requête chargée")


# =========================
# 4. RECHERCHE
# =========================

# On affiche un message pour indiquer que la recherche commence
print("Recherche en cours...")

# On lance la recherche des 5 images les plus similaires à l'image requête
resultats = rechercher(image_requete, index, top_n=5)


# =========================
# 5. AFFICHAGE RÉSULTATS
# =========================

# On parcourt les résultats trouvés
for chemin, score in resultats:

    # On affiche le chemin de chaque image trouvée avec son pourcentage de similarité
    print(f"{chemin} --> similarité : {score:.2f}%")


# =========================
# 6. TEMPS D'EXÉCUTION
# =========================

# On arrête le chronomètre
fin = time.time()

# On affiche le temps total pris par le programme
print("\nTemps d'exécution :", fin - debut, "secondes")