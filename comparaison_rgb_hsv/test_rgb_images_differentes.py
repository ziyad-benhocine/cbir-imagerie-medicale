"""
Test : deux images de couleurs différentes produisent des histogrammes RGB distincts.
"""
import numpy as np
import sys, os

# Ajout du répertoire courant au chemin de recherche pour permettre 
# l'importation du module local 'histogramme_rgb'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_images_differentes():
    # Création d'une image unie de 50x50 pixels.
    # Remarque : Les valeurs sont définies en format BGR (Bleu, Vert, Rouge), 
    # qui est le format par défaut utilisé par la bibliothèque OpenCV.
    # Ici (0, 0, 255) signifie : 0 Bleu, 0 Vert, 255 Rouge. C'est donc une image rouge.
    img_rouge = np.full((50, 50, 3), (0, 0, 255), dtype=np.uint8)   
    
    # Création d'une deuxième image de 50x50 pixels.
    # Avec (255, 0, 0), on met le canal Bleu au maximum, et les autres à 0. 
    # C'est donc une image bleue.
    img_bleue = np.full((50, 50, 3), (255, 0, 0), dtype=np.uint8)   
    
    # Extraction des histogrammes pour chacune des deux images
    hist_r = extract_rgb_histogram(img_rouge)
    hist_b = extract_rgb_histogram(img_bleue)
    
    # Vérification que les deux histogrammes sont bien différents.
    # 'np.allclose' vérifie si deux tableaux sont presque identiques.
    # On utilise 'not' car on veut s'assurer qu'ils NE SONT PAS identiques.
    assert not np.allclose(hist_r, hist_b), \
        "Des images de couleurs différentes ne doivent pas produire le même histogramme."
    
    # Si l'assertion réuss