"""
Module de recherche d'images par similarité d'histogrammes et caractéristiques.

Ce module permet de rechercher les images les plus similaires à une image donnée.
La comparaison peut se faire avec plusieurs critères :
- couleur ;
- luminosité ;
- texture ;
- forme.
"""

import os
import cv2
import numpy as np

# On importe la fonction qui extrait les caractéristiques complètes d'une image
from src.histogramme import extract_caracteristiques_complet

# On importe la fonction qui calcule le pourcentage de similarité entre deux images
from src.distance import distance


def rechercher(image_requete, index, top_n=5, criteres=None):
    """
    Recherche les top_n images les plus similaires à une image requête.
    """

    # Si aucun critère n'est donné, on utilise le critère Couleur par défaut
    if criteres is None or len(criteres) == 0:
        criteres = ["Couleur"]

    # On vérifie que l'index est bien un dictionnaire
    assert isinstance(index, dict), "L'index doit être un dictionnaire."

    # On vérifie que l'index contient au moins une image
    assert len(index) > 0, "L'index est vide, impossible d'effectuer une recherche."

    # On vérifie que le nombre de résultats demandé est bien un entier positif
    assert isinstance(top_n, int) and top_n > 0, "top_n doit être un entier."

    # Dictionnaire qui permet de faire le lien entre les noms affichés dans l'interface
    # et les noms utilisés dans le programme
    mapping = {
        "Couleur": "histogramme",
        "Luminosité": "luminosite",
        "Texture": "texture",
        "Forme": "forme"
    }

    # On transforme les critères choisis par l'utilisateur en critères utilisables par le code
    criteres_actifs = [mapping[c] for c in criteres if c in mapping]

    # Si aucun critère valide n'est trouvé, on utilise l'histogramme par défaut
    if len(criteres_actifs) == 0:
        criteres_actifs = ["histogramme"]

    # Affichage de contrôle pour vérifier les critères reçus et utilisés
    print("Critères reçus :", criteres)
    print("Critères utilisés :", criteres_actifs)

    # Si l'image requête est donnée sous forme de chemin
    if isinstance(image_requete, str):

        # On vérifie que le fichier existe bien
        assert os.path.exists(image_requete), f"Le fichier requête n'existe pas : {image_requete}"

        # On charge l'image avec OpenCV
        image = cv2.imread(image_requete)

        # Si l'image ne peut pas être lue, on retourne une liste vide
        if image is None:
            print("Erreur : image requête introuvable.")
            return []

    # Sinon, l'image requête doit déjà être une image sous forme de tableau numpy
    else:

        # On vérifie que l'image est bien un tableau numpy
        assert isinstance(image_requete, np.ndarray), "image_requete doit être un chemin ou un numpy.ndarray"

        # On récupère directement l'image
        image = image_requete

    # On redimensionne l'image requête pour avoir la même taille que les images indexées
    image = cv2.resize(image, (256, 256))

    # On extrait les caractéristiques de l'image requête
    feat_requete = extract_caracteristiques_complet(image)

    # Liste qui va contenir les résultats sous la forme : chemin de l'image + score
    resultats = []

    # On parcourt toutes les images présentes dans l'index
    for chemin, feat_index in index.items():

        try:
            # On calcule le pourcentage de similarité entre l'image requête et l'image de l'index
            score = distance(feat_requete, feat_index, criteres_actifs)

            # On ajoute le résultat dans la liste
            resultats.append((chemin, score))

        except KeyError as erreur:
            # Si une caractéristique manque dans l'index, cela veut dire que l'index n'est plus adapté
            print(f"Erreur avec {chemin}. Index obsolète. Clé manquante : {erreur}")
            return []

    # On trie les résultats du plus similaire au moins similaire
    resultats.sort(key=lambda element: element[1], reverse=True)

    # On retourne seulement les top_n meilleurs résultats
    return resultats[:top_n]


def afficher_resultats(resultats):
    """
    Affiche les résultats de la recherche dans la console.
    """

    # On vérifie que les résultats sont bien dans une liste
    assert isinstance(resultats, list), "Les résultats doivent être une liste."

    # On affiche un titre pour rendre les résultats plus lisibles
    print("\n" + "=" * 50)
    print("RÉSULTATS DE LA RECHERCHE")
    print("=" * 50)

    # Si aucun résultat n'a été trouvé, on affiche un message clair
    if len(resultats) == 0:
        print("Aucun résultat trouvé ou index obsolète.")
        return

    # On affiche chaque résultat avec son classement, son nom et son pourcentage de similarité
    for i, (chemin, score) in enumerate(resultats, start=1):

        # On récupère seulement le nom du fichier
        nom = os.path.basename(chemin)

        # On affiche le résultat
        print(f"{i}. {nom} - Similarité : {score:.2f}%")