"""
Test : extract_rgb_histogram() retourne un vecteur de taille 768.
"""
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_taille_sortie():
    image = np.full((50, 50, 3), (80, 160, 240), dtype=np.uint8)
    hist = extract_rgb_histogram(image)
    assert hist.shape == (768,), f"Taille attendue (768,) — obtenue : {hist.shape}"
    print("OK — taille de sortie correcte : (768,)")

if __name__ == "__main__":
    test_rgb_taille_sortie()
