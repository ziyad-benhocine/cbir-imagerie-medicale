"""
Script de test et de démonstration du système de recherche d'images.

Ce script permet de tester le fonctionnement complet du projet :
- création de l'index à partir d'un dossier d'images ;
- choix d'une image requête ;
- recherche des images les plus similaires ;
- affichage des résultats ;
- vérification simple du résultat obtenu.

Il sert donc à vérifier que le pipeline complet fonctionne correctement.
"""

import os

# On importe la fonction qui permet de créer l'index des images
from src.index import creer_index

# On importe les fonctions qui permettent de rechercher et d'afficher les résultats
from src.recherche import rechercher, afficher_resultats


# Dossier contenant les images utilisées pour le test
dossier_test = "data/images"

# On vérifie que le dossier de test existe bien avant de commencer
assert os.path.exists(dossier_test), f"Le dossier de test est introuvable : {dossier_test}"


# On crée l'index à partir des images du dossier de test
index = creer_index(dossier_test)

# On vérifie que l'index obtenu est bien un dictionnaire
assert isinstance(index, dict), "L'index généré n'est pas un dictionnaire."

# On vérifie que l'index contient au moins une image
assert len(index) > 0, "L'index est vide. Vérifiez que le dossier contient des images valides (.jpg, .png)."


# On choisit l'image qui va servir de requête pour le test
image_requete = os.path.join(dossier_test, "img1.jpg")

# On vérifie que l'image requête existe bien dans le dossier
assert os.path.exists(image_requete), f"L'image requête spécifiée n'existe pas : {image_requete}"

# On vérifie que l'image requête est bien présente dans l'index
# Cela permet de vérifier ensuite qu'elle peut ressortir dans les résultats
assert image_requete in index, "L'image requête n'est pas dans l'index. Le test de succès échouera forcément."


# Nombre de résultats que l'on veut afficher pour ce test
top_n_test = 5

# On lance la recherche des images les plus similaires à l'image requête
resultats = rechercher(image_requete, index, top_n=top_n_test)


# On vérifie que les résultats retournés sont bien une liste
assert isinstance(resultats, list), "Les résultats de recherche doivent être une liste."

# On vérifie que le nombre de résultats ne dépasse pas le nombre demandé
assert len(resultats) <= top_n_test, f"Le nombre de résultats ({len(resultats)}) dépasse le top_n demandé."


# On affiche les résultats dans la console
afficher_resultats(resultats)


# Vérification simple du bon fonctionnement de la recherche
# Normalement, si l'image requête est dans l'index, elle doit apparaître en première position
# car une image comparée avec elle-même doit avoir une similarité maximale
if resultats and resultats[0][0] == image_requete:

    # On récupère le score de similarité de l'image requête avec elle-même
    similarite_self = resultats[0][1]

    # On vérifie que cette similarité est très proche de 100 %
    assert similarite_self > 99.9, f"La similarité avec soi-même est anormalement faible : {similarite_self}"

    # Si tout est correct, on affiche un message de réussite
    print("\nTEST RÉUSSI : l'image requête est en première position.")

else:
    # Si l'image requête n'est pas première, on affiche un avertissement
    print("\nAttention : l'image requête n'est pas en première position.")