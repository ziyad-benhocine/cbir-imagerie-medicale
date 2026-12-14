"""
Tests unitaires de la recherche incrémentale.

Ce fichier permet de vérifier que la recherche fonctionne correctement
sur une petite base d'images créée pour les tests.

Les tests vérifient notamment :
- que la recherche retourne bien une liste de résultats ;
- que le nombre de résultats respecte la limite demandée ;
- que les résultats sont triés correctement ;
- que les critères choisis influencent les résultats ;
- que les scores restent compris entre 0 et 100 ;
- que la recherche refuse un index vide.
"""

import os
import cv2
import numpy as np
import shutil

# On importe la fonction qui permet de créer l'index des images
from src.index import creer_index

# On importe la fonction de recherche utilisée pour tester le comportement de recherche
from src.recherche import rechercher


def creer_images_test(dossier):
    """
    Crée plusieurs images simples pour simuler une petite base d'images.

    Cette fonction crée trois images artificielles :
    - une image noire ;
    - une image blanche ;
    - une image grise.

    Ces images servent ensuite à tester la recherche sans utiliser la vraie base du projet.
    """

    # On vérifie que le dossier de test existe bien avant d'y ajouter les images
    assert os.path.exists(dossier), "Le dossier de test doit exister"

    # On crée une image entièrement noire
    noir = np.zeros((100, 100, 3), dtype=np.uint8)

    # On crée une image entièrement blanche
    blanc = np.ones((100, 100, 3), dtype=np.uint8) * 255

    # On crée une image grise
    gris = np.ones((100, 100, 3), dtype=np.uint8) * 127

    # On enregistre l'image noire dans le dossier de test
    cv2.imwrite(os.path.join(dossier, "img1.jpg"), noir)

    # On enregistre l'image blanche dans le dossier de test
    cv2.imwrite(os.path.join(dossier, "img2.jpg"), blanc)

    # On enregistre l'image grise dans le dossier de test
    cv2.imwrite(os.path.join(dossier, "img3.jpg"), gris)


def test_rechercher_retourne_liste():
    """
    Vérifie que la recherche retourne bien une liste de résultats.
    """

    # Nom du dossier temporaire utilisé pour les tests
    temp_dir = "temp_test_recherche"

    # On crée le dossier temporaire s'il n'existe pas déjà
    os.makedirs(temp_dir, exist_ok=True)

    # On crée les images artificielles utilisées pour le test
    creer_images_test(temp_dir)

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On lance une recherche à partir de l'image noire
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=2,
        criteres=["Couleur"]
    )

    # On vérifie que la fonction retourne bien une liste
    assert isinstance(resultats, list), "Le résultat doit être une liste"

    # Si la liste contient des résultats, on vérifie que chaque résultat est un tuple
    # Chaque tuple doit contenir le chemin de l'image et son score de similarité
    if len(resultats) > 0:
        assert isinstance(resultats[0], tuple), "Les éléments doivent être des tuples"


def test_rechercher_top_n():
    """
    Vérifie que la recherche respecte le nombre maximum de résultats demandé.
    """

    # Nom du dossier temporaire utilisé pour les tests
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir des images du dossier temporaire
    index = creer_index(temp_dir)

    # Nombre maximum de résultats demandés
    n = 2

    # On lance une recherche avec une limite de 2 résultats
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=n
    )

    # On vérifie que la recherche ne retourne pas plus de résultats que demandé
    assert len(resultats) <= n, "Le nombre de résultats dépasse top_n"


def test_rechercher_tri():
    """
    Vérifie que les résultats de la recherche sont triés par score décroissant.
    """

    # Nom du dossier temporaire utilisé pour les tests
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On lance une recherche à partir de l'image noire
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3
    )

    # On récupère uniquement les scores des résultats
    scores = [score for _, score in resultats]

    # On vérifie que les scores sont classés du plus grand au plus petit
    assert scores == sorted(scores, reverse=True), "Les résultats ne sont pas triés correctement"


def test_rechercher_criteres():
    """
    Vérifie que les critères choisis ont un effet sur les résultats.
    """

    # Nom du dossier temporaire utilisé pour les tests
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir des images du dossier temporaire
    index = creer_index(temp_dir)

    # Première recherche avec le critère couleur
    r1 = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3,
        criteres=["Couleur"]
    )

    # Deuxième recherche avec le critère texture
    r2 = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3,
        criteres=["Texture"]
    )

    # On vérifie que les résultats changent lorsque le critère de recherche change
    assert r1 != r2, "Les critères n'ont pas d'effet sur les résultats"


def test_rechercher_score_bornes():
    """
    Vérifie que les scores de similarité sont bien compris entre 0 et 100.
    """

    # Nom du dossier temporaire utilisé pour les tests
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On lance une recherche à partir de l'image noire
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3
    )

    # On vérifie que chaque score est bien un pourcentage valide
    for _, score in resultats:
        assert 0 <= score <= 100, f"Score invalide : {score}"


def test_rechercher_index_vide():
    """
    Vérifie que la recherche échoue correctement si l'index est vide.
    """

    try:
        # On essaye volontairement de lancer une recherche avec un index vide
        rechercher("image.jpg", {}, top_n=3)

    except AssertionError:
        # Si une erreur AssertionError est levée, le test est réussi
        return

    # Si aucune erreur n'est levée, cela signifie que le test échoue
    raise AssertionError("La fonction aurait dû refuser un index vide")


# Ce bloc permet de lancer les tests seulement si ce fichier est exécuté directement
if __name__ == "__main__":

    # Message affiché au début des tests
    print("Démarrage des tests de recherche incrémentale...")

    try:
        # On exécute tous les tests un par un
        test_rechercher_retourne_liste()
        test_rechercher_top_n()
        test_rechercher_tri()
        test_rechercher_criteres()
        test_rechercher_score_bornes()
        test_rechercher_index_vide()

        # Message affiché si tous les tests sont réussis
        print("Tous les tests de recherche incrémentale sont passés")

    finally:
        # On supprime le dossier temporaire à la fin des tests
        if os.path.exists("temp_test_recherche"):
            shutil.rmtree("temp_test_recherche")
            print("Dossier temporaire supprimé")