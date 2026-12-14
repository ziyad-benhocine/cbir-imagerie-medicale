"""
Test : extract_rgb_histogram() retourne un histogramme normalisé (somme ≈ 1.0).
"""
import numpy as np
import sys, os

# Ajout du répertoire courant au chemin de recherche de Python (sys.path)
# Cela permet d'importer correctement le module 'histogramme_rgb' même si le script est exécuté depuis un autre dossier
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_histogramme_normalise():
    # Création d'une image "fictive" (dummy) de 50x50 pixels avec 3 canaux (RGB)
    # Tous les pixels auront la même couleur unie : R=80, G=160, B=240
    # Le type 'uint8' est le standard pour les images (valeurs de 0 à 255)
    image = np.full((50, 50, 3), (80, 160, 240), dtype=np.uint8)
    
    # Appel de la fonction à tester pour extraire l'histogramme de l'image
    hist = extract_rgb_histogram(image)
    
    # Calcul de la somme de toutes les valeurs (bins) de l'histogramme
    somme = np.sum(hist)
    
    # Vérification (assertion) que la somme est bien égale à 1.0
    # On utilise une tolérance (1e-4) au lieu d'une égalité stricte (==) 
    # pour éviter les erreurs liées aux approximations des nombres flottants
    assert abs(somme - 1.0) < 1e-4, f"Somme attendue ≈ 1.0 — obtenue : {somme:.6f}"
    
    # Si l'assertion passe sans lever d'erreur, on affiche un message de succès
    print(f"OK — histogramme normalisé, somme = {somme:.6f}")

# Point d'entrée du script : exécute le test uniquement si ce fichier est lancé directement
if __name__ == "__main__":
    test_rgb_histogramme_normalise()