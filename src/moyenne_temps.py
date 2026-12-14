"""
Module de moyenne temps pour mesurer les performances de comparaison d'images.

Ce module permet de calculer le temps moyen nécessaire pour :
- charger deux images ;
- extraire leurs histogrammes ;
- calculer leur distance ;
- répéter cette opération plusieurs fois pour obtenir une moyenne fiable.

Ce fichier sert donc à évaluer les performances du système de recherche d'images.
"""

import cv2
import matplotlib.pyplot as plt
import os
import sys
import time
import numpy as np


# On récupère le chemin du dossier où se trouve ce fichier Python
script_dir = os.path.dirname(os.path.abspath(__file__))

# On ajoute ce dossier au chemin Python si ce n'est pas déjà fait
# Cela permet d'importer les autres fichiers du projet plus facilement
if script_dir not in sys.path:
    sys.path.append(script_dir)


try:
    # On importe la fonction qui permet d'extraire l'histogramme RGB d'une image
    from histogramme import extract_rgb_histogram

    # On importe la fonction qui permet de calculer la distance entre deux histogrammes
    from distance import distance

except ImportError as e:
    # Si les fichiers nécessaires ne sont pas trouvés, on affiche une erreur claire
    raise ImportError("Assurez-vous que les fichiers 'histogramme.py' et 'distance.py' sont dans le même dossier.") from e


# Nombre de répétitions utilisées pour calculer le temps moyen
NB_REPETITIONS = 1000

# Chemin de la première image utilisée pour le test
chemin1 = os.path.join(script_dir, "data/images/img1.jpg")

# Chemin de la deuxième image utilisée pour le test
chemin2 = os.path.join(script_dir, "data/images/img2.jpg")


# On vérifie que la première image existe bien avant de lancer le test
assert os.path.exists(chemin1), f"Fichier manquant : {chemin1}"

# On vérifie que la deuxième image existe bien avant de lancer le test
assert os.path.exists(chemin2), f"Fichier manquant : {chemin2}"


# Variable qui va contenir le temps total de toutes les répétitions
somme = 0

# Message pour indiquer le début du test
print(f"Lancement des {NB_REPETITIONS} itérations...")


# On répète le même traitement plusieurs fois pour calculer une moyenne
for i in range(NB_REPETITIONS):

    # On enregistre le temps au début de l'itération
    debut = time.time()

    # On charge la première image avec OpenCV
    image1 = cv2.imread(chemin1)

    # On charge la deuxième image avec OpenCV
    image2 = cv2.imread(chemin2)

    # On vérifie que les deux images ont bien été chargées
    assert image1 is not None and image2 is not None, f"Erreur de lecture à l'itération {i}"

    # On extrait l'histogramme de la première image
    hist1 = extract_rgb_histogram(image1)

    # On extrait l'histogramme de la deuxième image
    hist2 = extract_rgb_histogram(image2)

    # On vérifie que les histogrammes obtenus sont bien des tableaux numpy
    assert isinstance(hist1, np.ndarray) and isinstance(hist2, np.ndarray), "Les histogrammes doivent être des numpy arrays"

    # On vérifie que l'histogramme contient suffisamment de valeurs
    assert len(hist1) >= 256, "L'histogramme est trop court"

    # On calcule la distance entre les deux histogrammes
    d = distance(hist1, hist2)

    # On vérifie que la distance obtenue est bien positive ou égale à zéro
    assert d >= 0, f"Calcul de distance incohérent (négatif) : {d}"

    # On enregistre le temps à la fin de l'itération
    fin = time.time()

    # On calcule le temps pris pour cette itération
    temps_ecoule = fin - debut

    # On vérifie que le temps écoulé n'est pas négatif
    assert temps_ecoule >= 0, "Le temps écoulé ne peut pas être négatif (erreur horloge)"

    # On ajoute le temps de cette itération au temps total
    somme += temps_ecoule


# On vérifie que le temps total est bien supérieur à zéro
assert somme > 0, "Le temps total est nul, la précision de time.time() est peut-être insuffisante ou la boucle a échoué."

# On calcule le temps moyen d'une itération
moyenne = somme / NB_REPETITIONS


# On affiche une séparation pour rendre le résultat plus lisible
print("-" * 30)

# On affiche un message indiquant que l'analyse est terminée
print(f"✅ Analyse terminée sur {NB_REPETITIONS} répétitions.")

# On affiche le temps moyen obtenu
print(f"⏱️ Temps moyen : {moyenne:.6f} secondes")

# On affiche une deuxième séparation
print("-" * 30)