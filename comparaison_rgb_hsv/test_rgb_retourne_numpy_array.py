"""
Test : extract_rgb_histogram() retourne bien un numpy.ndarray.
"""
import numpy as np
import sys, os

# Ajout du répertoire courant au chemin de recherche pour importer 
# le module 'histogramme_rgb' situé dans le même dossier
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_retourne_numpy_array():
    # Création d'une image de test unie de 50x50 pixels
    image = np.full((50, 50, 3), (80, 160, 240), dtype=np.uint8)
    
    # Appel de la fonction pour extraire l'histogramme
    hist = extract_rgb_histogram(image)
    
    # Vérification du type de l'objet retourné par la fonction.
    # La fonction 'isinstance' vérifie si la variable 'hist' est bien une instance 
    # de la classe 'np.ndarray' (le type de base des tableaux NumPy).
    # C'est une vérification cruciale car en traitement d'image, on s'attend 
    # à manipuler des tableaux NumPy pour des raisons de performance et de compatibilité.
    # Si la fonction retourne autre chose (comme une liste Python classique), 
    # l'assertion échouera et affichera le type réellement obtenu.
    assert isinstance(hist, np.ndarray), f"Type attendu : numpy.ndarray — obtenu : {type(hist)}"
    
    # Si le type est correct, on affiche un message de succès
    print("OK — type de retour correct : numpy.ndarray")

# Point d'entrée pour exécuter le test si le script est lancé directement
if __name__ == "__main__":
    test_rgb_retourne_numpy_array()