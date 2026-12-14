"""
Tests unitaires de la fonction creer_index.

Ce fichier permet de vérifier que la fonction creer_index fonctionne correctement.
Elle doit être capable de :
- parcourir un dossier d'images ;
- charger uniquement les images valides ;
- redimensionner les images ;
- extraire leurs caractéristiques ;
- construire un dictionnaire d'index.
"""

import os
import cv2
import shutil
import numpy as np

# On importe la fonction que l'on veut tester
from src.index import creer_index


def creer_images_test(dossier):
    """
    Crée des images simples pour les tests.

    On utilise des images artificielles afin de ne pas dépendre
    de la vraie base d'images du projet.
    """

    # On vérifie que le dossier existe bien avant d'écrire dedans
    assert os.path.exists(dossier), f"Le dossier {dossier} n'existe pas."

    # On crée une image noire de taille 100 x 100 avec 3 canaux
    img_noire = np.zeros((100, 100, 3), dtype=np.uint8)

    # On crée une image blanche de taille 100 x 100 avec 3 canaux
    img_blanche = np.ones((100, 100, 3), dtype=np.uint8) * 255

    # On définit le chemin de l'image noire
    chemin_noir = os.path.join(dossier, "img_noire.jpg")

    # On définit le chemin de l'image blanche
    chemin_blanc = os.path.join(dossier, "img_blanche.png")

    # On écrit l'image noire dans le dossier temporaire
    cv2.imwrite(chemin_noir, img_noire)

    # On écrit l'image blanche dans le dossier temporaire
    cv2.imwrite(chemin_blanc, img_blanche)

    # On vérifie que l'image noire a bien été créée
    assert os.path.exists(chemin_noir), "L'image noire n'a pas été créée."

    # On vérifie que l'image blanche a bien été créée
    assert os.path.exists(chemin_blanc), "L'image blanche n'a pas été créée."


def test_index_retourne_dictionnaire():
    """
    Vérifie que creer_index retourne bien un dictionnaire.
    """

    # Nom du dossier temporaire utilisé pour le test
    temp_dir = "temp_test_index"

    # On crée le dossier temporaire s'il n'existe pas déjà
    os.makedirs(temp_dir, exist_ok=True)

    # On crée des images de test dans ce dossier
    creer_images_test(temp_dir)

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On vérifie que le résultat obtenu est bien un dictionnaire
    assert isinstance(index, dict), f"L'index devrait être un dictionnaire, reçu : {type(index)}"


def test_index_non_vide():
    """
    Vérifie que l'index contient bien les images valides du dossier.
    """

    # Nom du dossier temporaire contenant les images de test
    temp_dir = "temp_test_index"

    # On crée l'index à partir des images de test
    index = creer_index(temp_dir)

    # Deux images valides ont été créées, donc l'index doit contenir 2 éléments
    assert len(index) == 2, f"L'index devrait contenir 2 images, reçu : {len(index)}"


def test_index_structure_caracteristiques():
    """
    Vérifie que chaque image indexée possède bien toutes les caractéristiques attendues.
    """

    # Nom du dossier temporaire contenant les images de test
    temp_dir = "temp_test_index"

    # On crée l'index à partir de ce dossier
    index = creer_index(temp_dir)

    # On parcourt chaque image présente dans l'index
    for chemin, caracteristiques in index.items():

        # Chaque clé de l'index doit être un chemin existant
        assert os.path.exists(chemin), f"Le chemin indexé n'existe pas : {chemin}"

        # Chaque valeur de l'index doit être un dictionnaire de caractéristiques
        assert isinstance(caracteristiques, dict), "Les caractéristiques doivent être un dictionnaire."

        # On vérifie que l'histogramme est bien présent
        assert "histogramme" in caracteristiques

        # On vérifie que la luminosité est bien présente
        assert "luminosite" in caracteristiques

        # On vérifie que la texture est bien présente
        assert "texture" in caracteristiques

        # On vérifie que la forme est bien présente
        assert "forme" in caracteristiques


def test_index_caracteristiques_valides():
    """
    Vérifie que les caractéristiques extraites ont un format correct.
    """

    # Nom du dossier temporaire contenant les images de test
    temp_dir = "temp_test_index"

    # On crée l'index à partir de ce dossier
    index = creer_index(temp_dir)

    # On parcourt toutes les caractéristiques de l'index
    for chemin, caracteristiques in index.items():

        # On récupère l'histogramme de l'image
        hist = caracteristiques["histogramme"]

        # On récupère la luminosité de l'image
        lum = caracteristiques["luminosite"]

        # On récupère la texture de l'image
        texture = caracteristiques["texture"]

        # On récupère les caractéristiques de forme de l'image
        forme = caracteristiques["forme"]

        # L'histogramme est en niveaux de gris, donc il doit contenir 256 valeurs
        assert len(hist) == 256, f"Histogramme invalide pour {chemin}"

        # La luminosité est normalisée entre 0 et 1
        assert 0 <= lum <= 1, f"Luminosité invalide pour {chemin} : {lum}"

        # La texture correspond à un écart-type, donc elle ne doit pas être négative
        assert texture >= 0, f"Texture invalide pour {chemin} : {texture}"

        # Les moments de Hu doivent contenir 7 valeurs
        assert len(forme) == 7, f"Forme invalide pour {chemin}"


def test_index_dossier_inexistant():
    """
    Vérifie qu'un dossier inexistant retourne un index vide.
    """

    # Nom d'un dossier qui ne doit normalement pas exister
    dossier_inexistant = "dossier_fantome_999"

    # Si le dossier existe quand même, on le supprime pour garantir le test
    if os.path.exists(dossier_inexistant):
        shutil.rmtree(dossier_inexistant)

    # On essaye de créer un index avec un dossier inexistant
    index = creer_index(dossier_inexistant)

    # Dans ce cas, la fonction doit retourner un dictionnaire vide
    assert index == {}, "L'index devrait être vide pour un dossier inexistant."


def test_index_extensions_supportees():
    """
    Vérifie que seules les extensions d'images supportées sont indexées.
    """

    # Nom du dossier temporaire utilisé pour tester les extensions
    temp_dir = "temp_test_extensions"

    # On crée le dossier temporaire
    os.makedirs(temp_dir, exist_ok=True)

    # On crée une image valide qui servira à générer plusieurs fichiers images
    image = np.zeros((100, 100, 3), dtype=np.uint8)

    # On crée une vraie image au format jpg
    cv2.imwrite(os.path.join(temp_dir, "image1.jpg"), image)

    # On crée une vraie image au format jpeg
    cv2.imwrite(os.path.join(temp_dir, "image2.jpeg"), image)

    # On crée une vraie image au format png
    cv2.imwrite(os.path.join(temp_dir, "image3.png"), image)

    # On crée un fichier texte qui ne doit pas être indexé
    with open(os.path.join(temp_dir, "fichier.txt"), "w") as f:
        f.write("Ceci n'est pas une image")

    # On crée un faux fichier PDF qui ne doit pas être indexé
    with open(os.path.join(temp_dir, "document.pdf"), "w") as f:
        f.write("PDF factice")

    # On crée une fausse image avec une extension .jpg
    # Elle doit être ignorée car OpenCV ne pourra pas la lire correctement
    with open(os.path.join(temp_dir, "faux.jpg"), "w") as f:
        f.write("Ce n'est pas une vraie image")

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # Les trois vraies images doivent être indexées
    assert len(index) == 3, f"L'index devrait contenir 3 images, reçu : {len(index)}"

    # On vérifie que les fichiers non-images ne sont pas présents dans l'index
    for chemin in index.keys():

        # Le fichier texte ne doit pas être indexé
        assert not chemin.endswith(".txt"), f"Fichier texte indexé par erreur : {chemin}"

        # Le fichier PDF ne doit pas être indexé
        assert not chemin.endswith(".pdf"), f"Fichier PDF indexé par erreur : {chemin}"

    # On supprime le dossier temporaire utilisé pour ce test
    shutil.rmtree(temp_dir)


# Ce bloc permet de lancer les tests seulement si ce fichier est exécuté directement
if __name__ == "__main__":

    # Message de début des tests
    print("Démarrage des tests index...")

    try:
        # On exécute tous les tests un par un
        test_index_retourne_dictionnaire()
        test_index_non_vide()
        test_index_structure_caracteristiques()
        test_index_caracteristiques_valides()
        test_index_dossier_inexistant()
        test_index_extensions_supportees()

        # Message final si tous les tests sont réussis
        print("Tous les tests index sont passés")

    finally:
        # On nettoie le dossier temporaire principal à la fin des tests
        if os.path.exists("temp_test_index"):
            shutil.rmtree("temp_test_index")
            print("Dossier temporaire supprimé")