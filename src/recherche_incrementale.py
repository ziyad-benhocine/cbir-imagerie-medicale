"""
Module de recherche incrémentale pour système CBIR médical.

Ce module permet de faire une recherche d'images similaires,
puis d'affiner progressivement la recherche à partir d'un résultat choisi.

Le fonctionnement ressemble à une recherche en cascade :
on lance une première recherche, puis on peut cliquer sur un résultat
pour relancer une nouvelle recherche à partir de cette image.
"""

import os
import cv2
import numpy as np

# On importe la fonction qui extrait les caractéristiques d'une image
from src.histogramme import extract_caracteristiques_complet

# On importe la fonction qui calcule la similarité entre deux images
from src.distance import distance

# On importe la fonction qui crée l'index des images
from src.index import creer_index


# Dictionnaire qui va contenir toutes les images indexées avec leurs caractéristiques
index = {}

# Variable qui garde le chemin du dossier d'images utilisé
dossier_images = ""

# Liste qui contient les résultats de la recherche actuelle
resultats_actuels = []

# Liste qui garde l'historique des recherches effectuées
historique_recherches = []


def initialiser_recherche(dossier):
    """
    Initialise le moteur de recherche avec un dossier d'images.
    """

    # On indique que l'on va modifier les variables globales
    global index, dossier_images

    # On mémorise le dossier contenant les images
    dossier_images = dossier

    # On affiche un message pour indiquer que l'index est en cours de création
    print("📁 Construction de l'index...")

    # On crée l'index à partir du dossier d'images
    index = creer_index(dossier)

    # On affiche le nombre d'images prêtes à être utilisées
    print(f"✅ {len(index)} images prêtes\n")


def rechercher_similaires(requete, nb_resultats=10):
    """
    Recherche les images les plus similaires à la requête.
    """

    # On indique que l'on va modifier les résultats actuels et l'historique
    global resultats_actuels, historique_recherches

    # Si la requête est un chemin d'image, on charge l'image
    if isinstance(requete, str):

        # On lit l'image avec OpenCV
        img = cv2.imread(requete)

        # On redimensionne l'image pour avoir une taille standard
        img = cv2.resize(img, (256, 256))

        # On extrait les caractéristiques complètes de l'image
        caracteristiques = extract_caracteristiques_complet(img)

        # On récupère l'histogramme de l'image requête
        hist_requete = caracteristiques["histogramme"]

    # Sinon, cela signifie que la requête est déjà un histogramme
    else:
        hist_requete = requete

    # Liste qui va contenir les résultats avec leur score de distance
    liste_resultats = []

    # On parcourt toutes les images présentes dans l'index
    for chemin, hist in index.items():

        # Si l'image de l'index est la même que l'image requête, on l'ignore
        # Cela évite que l'image recherchée apparaisse dans ses propres résultats
        if isinstance(requete, str) and chemin == requete:
            continue

        # On calcule la distance entre l'image requête et l'image de l'index
        distance_calculee = distance(hist_requete, hist)

        # On ajoute le chemin de l'image et son score dans la liste des résultats
        liste_resultats.append((chemin, distance_calculee))

    # On trie les résultats du plus proche au plus éloigné
    liste_resultats.sort(key=lambda x: x[1])

    # On garde seulement le nombre de résultats demandé
    resultats_actuels = liste_resultats[:nb_resultats]

    # On sauvegarde la recherche actuelle dans l'historique
    historique_recherches.append({
        'requete': requete,
        'resultats': resultats_actuels.copy()
    })

    # On retourne les résultats trouvés
    return resultats_actuels


def afficher_resultats(resultats=None):
    """
    Affiche les résultats de façon lisible dans la console.
    """

    # Si aucun résultat n'est donné, on affiche les résultats actuels
    if resultats is None:
        resultats = resultats_actuels

    # On affiche un titre pour rendre les résultats plus lisibles
    print("\n" + "=" * 60)
    print("📸 RÉSULTATS DE LA RECHERCHE")
    print("=" * 60)

    # On parcourt les résultats un par un
    for i, (chemin, score) in enumerate(resultats):

        # On récupère seulement le nom du fichier, sans tout le chemin
        nom_fichier = os.path.basename(chemin)

        # On affiche le numéro du résultat, le nom de l'image et son score
        print(f"  {i + 1:2d}. {nom_fichier:35} | score: {score:.6f}")

    # On affiche une ligne de séparation
    print("=" * 60)


def affiner_recherche(choix_utilisateur, nb_resultats=10):
    """
    Affine la recherche à partir d'un résultat précédent.
    """

    # On indique que l'on va utiliser les résultats actuels
    global resultats_actuels

    # On vérifie que le choix de l'utilisateur correspond bien à un résultat existant
    if choix_utilisateur < 1 or choix_utilisateur > len(resultats_actuels):
        print(f"❌ Choix invalide (1 à {len(resultats_actuels)})")
        return

    # On récupère le chemin de l'image sélectionnée par l'utilisateur
    chemin_selectionne = resultats_actuels[choix_utilisateur - 1][0]

    # On récupère seulement le nom de l'image sélectionnée
    nom_image = os.path.basename(chemin_selectionne)

    # On affiche un message pour indiquer qu'une nouvelle recherche commence
    print(f"\n🔄 Nouvelle recherche à partir de : {nom_image}")

    # On relance une recherche à partir de l'image sélectionnée
    rechercher_similaires(chemin_selectionne, top_n=nb_resultats)

    # On affiche les nouveaux résultats
    afficher_resultats()


def revenir_arriere():
    """
    Permet de revenir à la recherche précédente.
    """

    # On indique que l'on va modifier les résultats actuels et l'historique
    global resultats_actuels, historique_recherches

    # Si l'historique ne contient qu'une seule recherche, on ne peut pas revenir en arrière
    if len(historique_recherches) <= 1:
        print("❌ Déjà à la première recherche")
        return

    # On supprime la recherche actuelle de l'historique
    historique_recherches.pop()

    # On récupère la recherche précédente
    dernier_etat = historique_recherches[-1]

    # On remet les résultats précédents comme résultats actuels
    resultats_actuels = dernier_etat['resultats']

    # On affiche un message pour indiquer le retour en arrière
    print("\n↩️ Retour à la recherche précédente")

    # On affiche les résultats précédents
    afficher_resultats()


def afficher_images_disponibles():
    """
    Liste toutes les images disponibles dans l'index.
    """

    # On affiche un titre
    print("\n📷 Images disponibles dans la base :")

    # On récupère tous les chemins des images présentes dans l'index
    chemins = list(index.keys())

    # On affiche chaque image avec un numéro
    for i, chemin in enumerate(chemins):
        print(f"  {i + 1:2d}. {os.path.basename(chemin)}")

    # On retourne la liste des chemins pour pouvoir choisir une image ensuite
    return chemins


def lancer_interface():
    """
    Lance une interface interactive dans la console pour utiliser la recherche incrémentale.
    """

    # On affiche le titre de l'interface
    print("\n" + "=" * 60)
    print("🔍 RECHERCHE D'IMAGES INCRÉMENTALE")
    print("   (style Pinterest - cliquez sur un résultat pour affiner)")
    print("=" * 60)

    # On demande à l'utilisateur le dossier contenant les images
    dossier = input("\n📁 Dossier contenant les images (ex: data/images) : ")

    # On vérifie que le dossier existe bien
    if not os.path.exists(dossier):
        print(f"❌ Dossier '{dossier}' introuvable")
        return

    # On initialise la recherche avec le dossier choisi
    initialiser_recherche(dossier)

    # On affiche les images disponibles et on récupère leurs chemins
    chemins = afficher_images_disponibles()

    # Boucle pour demander à l'utilisateur de choisir une image de départ
    while True:
        try:
            # On demande le numéro de l'image à utiliser comme requête
            choix = input("\n👉 Choisissez une image (numéro) : ")

            # On récupère le chemin correspondant au numéro choisi
            requete = chemins[int(choix) - 1]

            # Si le choix est correct, on sort de la boucle
            break

        except:
            # Si le choix est incorrect, on affiche un message d'erreur
            print("❌ Numéro invalide, réessayez")

    # On affiche l'image utilisée comme point de départ
    print(f"\n🔍 Recherche d'images similaires à : {os.path.basename(requete)}")

    # On lance la première recherche
    rechercher_similaires(requete, nb_resultats=8)

    # On affiche les premiers résultats
    afficher_resultats()

    # Boucle principale du menu interactif
    while True:

        # On affiche les commandes disponibles
        print("\n" + "-" * 40)
        print("🎮 MENU :")
        print("  → Entrez un NUMÉRO pour chercher les similaires")
        print("  → 'back' pour revenir en arrière")
        print("  → 'quit' pour quitter")

        # On récupère la commande de l'utilisateur
        commande = input("\nVotre choix : ").strip().lower()

        # Si l'utilisateur écrit quit, on quitte le programme
        if commande == 'quit':
            print("\n👋 Au revoir !")
            break

        # Si l'utilisateur écrit back, on revient à la recherche précédente
        elif commande == 'back':
            revenir_arriere()

        # Si l'utilisateur entre un numéro, on affine la recherche avec ce résultat
        elif commande.isdigit():
            affiner_recherche(int(commande))

        # Sinon, la commande n'est pas reconnue
        else:
            print("❌ Commande invalide")


# Cette condition permet de lancer l'interface seulement si ce fichier est exécuté directement
if __name__ == "__main__":
    lancer_interface()