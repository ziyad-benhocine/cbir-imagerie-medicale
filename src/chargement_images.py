"""
Module de traitement d'images avec OpenCV.

Ce module contient plusieurs fonctions qui permettent de :
- charger une image depuis un chemin donné ;
- redimensionner une image ;
- récupérer les informations principales d'une image ;
- charger toutes les images d'un dossier ;
- afficher les informations d'une image dans la console.
"""

import cv2
import os
import numpy as np


def charger_image(chemin):
    """
    Charge une image à partir de son chemin.
    """

    # On vérifie que le chemin donné est bien une chaîne de caractères
    assert isinstance(chemin, str), f"Le chemin doit être une chaîne, reçu : {type(chemin)}"

    # On vérifie que le fichier existe bien dans l'ordinateur
    if not os.path.exists(chemin):
        raise FileNotFoundError(f"Image non trouvée : {chemin}")

    # On charge l'image avec OpenCV
    image = cv2.imread(chemin)

    # Si OpenCV n'arrive pas à lire l'image, on affiche une erreur
    if image is None:
        raise ValueError(f"Impossible de charger l'image : {chemin}")

    # On vérifie que l'image chargée est bien un tableau numpy
    assert isinstance(image, np.ndarray), "Le chargement n'a pas retourné un array numpy."

    # On retourne l'image chargée
    return image


def redimensionner_image(image, taille=(256, 256)):
    """
    Redimensionne une image selon une taille donnée.
    """

    # On vérifie que l'image existe bien
    assert image is not None, "L'image fournie est None"

    # On vérifie que l'image est bien un tableau numpy
    assert isinstance(image, np.ndarray), "L'image doit être un numpy.ndarray"

    # On vérifie que la taille est bien donnée sous la forme (largeur, hauteur)
    assert isinstance(taille, (list, tuple)) and len(taille) == 2, "La taille doit être un tuple (largeur, hauteur)"

    # On vérifie que les dimensions sont positives
    assert taille[0] > 0 and taille[1] > 0, "Les dimensions doivent être strictement positives"

    # On redimensionne l'image avec OpenCV puis on la retourne
    return cv2.resize(image, taille)


def obtenir_infos_image(chemin):
    """
    Récupère plusieurs informations sur une image.
    """

    # On vérifie que le chemin est bien une chaîne de caractères
    assert isinstance(chemin, str), "Le chemin doit être une chaîne de caractères"

    # On charge l'image à partir du chemin donné
    image = charger_image(chemin)

    # On vérifie que l'image possède au moins une hauteur et une largeur
    assert image.ndim >= 2, "L'image chargée a une structure invalide"

    # Si l'image est en couleur, elle possède 3 dimensions : hauteur, largeur et canaux
    # Sinon, elle est en niveaux de gris et possède seulement une hauteur et une largeur
    hauteur, largeur, canaux = image.shape if len(image.shape) == 3 else (image.shape[0], image.shape[1], 1)

    # On retourne les informations principales de l'image dans un dictionnaire
    return {
        'chemin': chemin,
        'nom': os.path.basename(chemin),
        'largeur': largeur,
        'hauteur': hauteur,
        'canaux': canaux,
        'taille_octets': os.path.getsize(chemin)
    }


def charger_toutes_images(dossier, redimensionner=False, taille=(256, 256)):
    """
    Charge toutes les images valides présentes dans un dossier.
    """

    # On vérifie que le chemin donné correspond bien à un dossier
    assert os.path.isdir(dossier), f"Le chemin spécifié n'est pas un dossier : {dossier}"

    # Dictionnaire qui va contenir toutes les images chargées
    images = {}

    # Liste des extensions d'images acceptées
    extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')

    # On parcourt tous les fichiers présents dans le dossier
    for fichier in os.listdir(dossier):

        # On vérifie que le fichier possède une extension d'image valide
        if fichier.lower().endswith(extensions):

            # On construit le chemin complet du fichier
            chemin = os.path.join(dossier, fichier)

            try:
                # On charge l'image
                image = charger_image(chemin)

                # Si l'option redimensionner est activée, on redimensionne l'image
                if redimensionner:
                    image = redimensionner_image(image, taille)

                    # On vérifie que le redimensionnement a bien été effectué
                    assert image.shape[1] == taille[0] and image.shape[0] == taille[1], "Erreur lors du redimensionnement"

                # On ajoute l'image dans le dictionnaire avec son chemin comme clé
                images[chemin] = image

                # On affiche un message pour indiquer que l'image a été chargée
                print(f"✓ Chargée : {fichier}")

            except Exception as e:
                # Si une image pose problème, on affiche l'erreur mais on continue avec les autres images
                print(f"✗ Erreur avec {fichier}: {e}")

    # On affiche le nombre total d'images chargées
    print(f"\n✅ Total : {len(images)} images chargées")

    # On retourne le dictionnaire contenant toutes les images chargées
    return images


def afficher_infos_image(image, titre="Image"):
    """
    Affiche dans la console les informations principales d'une image.
    """

    # On vérifie que l'image est bien un tableau numpy
    assert isinstance(image, np.ndarray), f"Attendu : numpy.ndarray, Reçu : {type(image)}"

    # On récupère la hauteur et la largeur de l'image
    hauteur, largeur = image.shape[:2]

    # Si l'image possède 3 dimensions, c'est une image en couleur
    if len(image.shape) == 3:
        canaux = image.shape[2]
        type_image = "Couleur"

    # Sinon, c'est une image en niveaux de gris
    else:
        canaux = 1
        type_image = "Niveaux de gris"

    # On affiche les informations principales de l'image
    print(f"\n📷 {titre}")
    print(f"   - Dimensions : {largeur} x {hauteur}")
    print(f"   - Type : {type_image}")
    print(f"   - Canaux : {canaux}")
    print(f"   - Type de données : {image.dtype}")