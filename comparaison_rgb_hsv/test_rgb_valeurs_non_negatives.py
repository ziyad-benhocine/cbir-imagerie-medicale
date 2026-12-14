"""
Test : extract_rgb_histogram() ne produit pas de valeurs négatives.
"""
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from histogramme_rgb import extract_rgb_histogram

def test_rgb_valeurs_non_negatives():
    image = np.full((50, 50, 3), (80, 160, 240), dtype=np.uint8)
    hist = extract_rgb_histogram(image)
    assert np.all(hist >= 0), "L'histogramme contient des valeurs négatives."
    print("OK — toutes les valeurs sont >= 0")

if __name__ == "__main__":
    test_rgb_valeurs_non_negatives()
