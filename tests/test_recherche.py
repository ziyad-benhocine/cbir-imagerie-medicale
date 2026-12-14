"""
Tests unitaires de la fonction rechercher.

Ce fichier permet de vérifier que la fonction rechercher fonctionne correctement.
Les tests vérifient notamment :
- que la fonction retourne bien une liste ;
- que le nombre de résultats respecte top_n ;
- que les résultats sont bien triés ;
- que les critères influencent la recherche ;
- que les scores sont bien entre 0 et 100 ;
- que la fonction refuse un index vide.
"""

import os
import cv2
import numpy as np
import shutil

# On importe la fonction qui permet de créer l'index des images
from src.index import creer_index

# On importe la fonction de recherche que l'on veut tester
from src.recherche import rechercher


def creer_images_test(dossier):
    """
    Crée plusieurs images simples pour simuler une base de données.

    On crée :
    - une image noire ;
    - une image blanche ;
    - une image grise.
    """

    # On vérifie que le dossier de test existe bien
    assert os.path.exists(dossier), "Le dossier de test doit exister"

    # On crée une image noire
    noir = np.zeros((100, 100, 3), dtype=np.uint8)

    # On crée une image blanche
    blanc = np.ones((100, 100, 3), dtype=np.uint8) * 255

    # On crée une image grise
    gris = np.ones((100, 100, 3), dtype=np.uint8) * 127

    # On enregistre l'image noire dans le dossier
    cv2.imwrite(os.path.join(dossier, "img1.jpg"), noir)

    # On enregistre l'image blanche dans le dossier
    cv2.imwrite(os.path.join(dossier, "img2.jpg"), blanc)

    # On enregistre l'image grise dans le dossier
    cv2.imwrite(os.path.join(dossier, "img3.jpg"), gris)


def test_rechercher_retourne_liste():
    """
    Vérifie que la fonction retourne bien une liste de résultats.
    """

    # Nom du dossier temporaire utilisé pour le test
    temp_dir = "temp_test_recherche"

    # On crée le dossier temporaire s'il n'existe pas déjà
    os.makedirs(temp_dir, exist_ok=True)

    # On crée les images de test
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

    # On vérifie que les résultats sont bien retournés sous forme de liste
    assert isinstance(resultats, list), "Le résultat doit être une liste"

    # Si la liste n'est pas vide, on vérifie que chaque résultat est un tuple
    if len(resultats) > 0:
        assert isinstance(resultats[0], tuple), "Les éléments doivent être des tuples"


def test_rechercher_top_n():
    """
    Vérifie que la fonction respecte le nombre maximum de résultats demandé.
    """

    # Nom du dossier temporaire utilisé pour le test
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # Nombre maximum de résultats demandés
    n = 2

    # On lance une recherche avec top_n = 2
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=n
    )

    # On vérifie que le nombre de résultats ne dépasse pas top_n
    assert len(resultats) <= n, "Le nombre de résultats dépasse top_n"


def test_rechercher_tri():
    """
    Vérifie que les résultats sont triés par score décroissant.
    """

    # Nom du dossier temporaire utilisé pour le test
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On lance une recherche
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3
    )

    # On récupère uniquement les scores des résultats
    scores = [score for _, score in resultats]

    # On vérifie que les scores sont triés du plus grand au plus petit
    assert scores == sorted(scores, reverse=True), "Les résultats ne sont pas triés correctement"


def test_rechercher_criteres():
    """
    Vérifie que changer les critères modifie les résultats.
    """

    # Nom du dossier temporaire utilisé pour le test
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On lance une première recherche avec le critère couleur
    r1 = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3,
        criteres=["Couleur"]
    )

    # On lance une deuxième recherche avec le critère texture
    r2 = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3,
        criteres=["Texture"]
    )

    # On vérifie que les résultats changent lorsque le critère change
    assert r1 != r2, "Les critères n'ont pas d'effet sur les résultats"


def test_rechercher_score_bornes():
    """
    Vérifie que les scores sont compris entre 0 et 100.
    """

    # Nom du dossier temporaire utilisé pour le test
    temp_dir = "temp_test_recherche"

    # On crée l'index à partir du dossier temporaire
    index = creer_index(temp_dir)

    # On lance une recherche
    resultats = rechercher(
        os.path.join(temp_dir, "img1.jpg"),
        index,
        top_n=3
    )

    # On vérifie chaque score retourné
    for _, score in resultats:
        assert 0 <= score <= 100, f"Score invalide : {score}"


def test_rechercher_index_vide():
    """
    Vérifie que la fonction échoue correctement si l'index est vide.
    """

    try:
        # On essaye de lancer une recherche avec un index vide
        rechercher("image.jpg", {}, top_n=3)

    except AssertionError:
        # Si une AssertionError est levée, le test est réussi
        return

    # Si aucune erreur n'est levée, le test échoue
    raise AssertionError("La fonction aurait dû refuser un index vide")


# Ce bloc permet de lancer les tests seulement si ce fichier est exécuté directement
if __name__ == "__main__":

    # Message de début des tests
    print("Démarrage des tests recherche...")

    try:
        # On exécute tous les tests un par un
        test_rechercher_retourne_liste()
        test_rechercher_top_n()
        test_rechercher_tri()
        test_rechercher_criteres()
        test_rechercher_score_bornes()
        test_rechercher_index_vide()

        # Message final si tous les tests sont réussis
        print("Tous les tests recherche sont passés")

    finally:
        # On nettoie le dossier temporaire à la fin des tests
        if os.path.exists("temp_test_recherche"):
            shutil.rmtree("temp_test_recherche")
            print("Dossier temporaire supprimé")