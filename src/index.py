"""
Module de création d'index d'images pour recherche par similarité.

Ce module permet de parcourir un dossier d'images, de lire chaque image,
d'extraire ses caractéristiques, puis de les stocker dans un dictionnaire.
Cet index sera ensuite utilisé pour faire la recherche d'images similaires.
"""

import os
import cv2
import numpy as np

# On importe la fonction qui permet d'extraire les caractéristiques complètes d'une image
from src.histogramme import extract_caracteristiques_complet


def creer_index(dossier_images):
    """
    Crée un index à partir des images présentes dans un dossier.

    L'index est un dictionnaire où :
    - la clé correspond au chemin de l'image ;
    - la valeur correspond aux caractéristiques extraites de cette image.
    """

    # On vérifie que le chemin du dossier est bien une chaîne de caractères
    assert isinstance(dossier_images, str), "Le chemin du dossier doit être une chaîne de caractères."

    # Dictionnaire qui va contenir les caractéristiques de toutes les images
    index = {}

    # On vérifie que le dossier existe bien
    if not os.path.exists(dossier_images):
        print("Erreur : le dossier d'images n'existe pas.")
        return index

    # On vérifie que le chemin correspond bien à un dossier
    assert os.path.isdir(dossier_images), f"{dossier_images} n'est pas un dossier valide."

    # Extensions d'images acceptées par le programme
    extensions_valides = (".jpg", ".jpeg", ".png")

    # On parcourt tout le dossier d'images, y compris les sous-dossiers
    for racine, dossiers, fichiers in os.walk(dossier_images):

        # On trie les fichiers pour avoir un parcours plus stable et plus propre
        fichiers_tries = sorted(fichiers)

        # On parcourt chaque fichier du dossier courant
        for fichier in fichiers_tries:

            # On vérifie que le fichier est bien une image avec une extension valide
            if fichier.lower().endswith(extensions_valides):

                # On construit le chemin complet de l'image
                chemin = os.path.join(racine, fichier)

                # On lit l'image directement en niveaux de gris
                image = cv2.imread(chemin, cv2.IMREAD_GRAYSCALE)

                # Si l'image ne peut pas être lue, on l'ignore et on passe à la suivante
                if image is None:
                    print(f"Image ignorée : {chemin}")
                    continue

                # On redimensionne l'image pour que toutes les images aient la même taille
                image_redim = cv2.resize(image, (256, 256))

                # On vérifie que le redimensionnement a bien donné une image de taille 256 x 256
                assert image_redim.shape[:2] == (256, 256), f"Erreur de dimension pour {chemin}"

                # On extrait les caractéristiques complètes de l'image
                caracteristiques = extract_caracteristiques_complet(image_redim)

                # On vérifie que les caractéristiques sont bien stockées dans un dictionnaire
                assert isinstance(caracteristiques, dict), f"Les caractéristiques de {chemin} doivent être un dict."

                # On ajoute l'image et ses caractéristiques dans l'index
                index[chemin] = caracteristiques

    # Si aucune image n'a été ajoutée dans l'index, on affiche un message d'avertissement
    if len(index) == 0:
        print("Attention : aucune image n'a été indexée.")

    # Sinon, on affiche le nombre d'images indexées
    else:
        print(f"Index créé avec {len(index)} image(s).")

    # On retourne l'index final
    return index