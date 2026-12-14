"""
Script de nettoyage du fichier interface.py.

Ce script permet de remplacer les espaces insécables par des espaces normaux.
Il est utile quand un fichier Python contient des caractères invisibles
qui peuvent provoquer des erreurs lors de l'exécution.
"""

# Nom du fichier que l'on veut nettoyer
fichier_cible = "interface.py"


# On ouvre le fichier interface.py en mode lecture
# L'encodage utf-8 permet de lire correctement les caractères spéciaux
with open(fichier_cible, "r", encoding="utf-8") as f:

    # On lit tout le contenu du fichier
    contenu = f.read()


# On remplace tous les espaces insécables par des espaces normaux
# "\xa0" correspond à un espace insécable invisible
contenu_propre = contenu.replace("\xa0", " ")


# On ouvre de nouveau le fichier interface.py, cette fois en mode écriture
# Cela permet de remplacer l'ancien contenu par le contenu nettoyé
with open(fichier_cible, "w", encoding="utf-8") as f:

    # On écrit le contenu corrigé dans le fichier
    f.write(contenu_propre)


# Message affiché pour confirmer que le nettoyage est terminé
print("Nettoyage terminé ! Tu peux relancer interface.py.")