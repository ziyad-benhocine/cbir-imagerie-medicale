"""
Test : deux images identiques produisent le même histogramme RGB.
"""
import numpy as np
import sys, os

# Ajout du répertoire courant au chemin de recherche pour permettre 
# l'importation du module local 'histogramme_rgb'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_images_identiques():
    # Création d'une image de base de 50x50 pixels avec une couleur unie (B=80, G=160, R=240)
    image = np.full((50, 50, 3), (80, 160, 240), dtype=np.uint8)
    
    # Extraction de l'histogramme pour cette première image
    hist1 = extract_rgb_histogram(image)
    
    # Extraction de l'histogramme pour une COPIE de l'image.
    # Utiliser .copy() permet de s'assurer qu'on utilise un objet différent en mémoire,
    # tout en ayant exactement les mêmes valeurs de pixels. Cela prouve que le résultat 
    # dépend uniquement du contenu de l'image et non de l'objet en mémoire.
    hist2 = extract_rgb_histogram(image.copy())
    
    # Vérification que les deux histogrammes sont identiques.
    # 'assert_array_almost_equal' est une fonction de test de NumPy spécialement conçue 
    # pour comparer des tableaux de nombres flottants. 
    # Elle compare les deux tableaux élément par élément et vérifie qu'ils sont égaux
    # avec une précision donnée (ici, jusqu'à 5 décimales, via 'decimal=5').
    np.testing.assert_array_almost_equal(hist1, hist2, decimal=5)
    
    # Message de confirmation affiché si l'assertion ci-dessus ne lève pas d'erreur
    print("OK — deux images identiques produisent le même histogramme")

# Point d'entrée pour exécuter le test si le script est lancé directement
if __name__ == "__main__":
    test_rgb_images_identiques()