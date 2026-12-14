"""
Test : extract_rgb_histogram() ne modifie pas l'image source passée en paramètre.
"""
import numpy as np
import sys, os

# Ajout du répertoire courant au chemin de recherche pour importer 
# le module 'histogramme_rgb' situé dans le même dossier
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_ne_modifie_pas_image_source():
    # Création d'une image de test de 50x50 pixels avec une couleur unie
    image = np.full((50, 50, 3), (80, 160, 240), dtype=np.uint8)
    
    # On crée une copie stricte de l'image avant de la passer à la fonction.
    # Cette copie servira de référence (l'état "original") pour vérifier 
    # plus tard si l'image de base a subi des altérations.
    image_originale = image.copy()
    
    # On exécute la fonction sur l'image.
    # Remarque : on ne récupère même pas le résultat (l'histogramme) ici, 
    # car ce qui nous intéresse dans ce test, c'est uniquement de voir 
    # si l'opération a eu un "effet de bord" sur la variable 'image'.
    extract_rgb_histogram(image)
    
    # On compare l'image (qui est passée dans la fonction) avec sa copie de référence.
    # 'assert_array_equal' vérifie l'égalité stricte (exactement les mêmes valeurs).
    # Si la fonction extract_rgb_histogram a modifié l'image par erreur (par exemple 
    # en redimensionnant ou en modifiant les pixels directement), le test échouera 
    # et affichera le message d'erreur 'err_msg'.
    np.testing.assert_array_equal(image, image_originale,
        err_msg="L'image source a été modifiée par extract_rgb_histogram().")
    
    # Si l'assertion passe, cela confirme que la fonction est "pure" vis-à-vis 
    # de son paramètre d'entrée (elle lit l'image mais ne l'altère pas).
    print("OK — l'image source n'a pas été modifiée")

# Point d'entrée pour exécuter le test si le script est lancé directement
if __name__ == "__main__":
    test_rgb_ne_modifie_pas_image_source()