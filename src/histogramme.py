import cv2
import numpy as np


def extract_caracteristiques_complet(image):
    """
    Extrait plusieurs caractéristiques importantes d'une image.

    Cette fonction récupère :
    - l'histogramme de l'image ;
    - la luminosité moyenne ;
    - la texture ;
    - la forme générale de l'image.

    Ces caractéristiques seront ensuite utilisées pour comparer les images entre elles.
    """

    # Si l'image est en couleur, on la convertit en niveaux de gris
    # Cela permet de simplifier les calculs sur l'image
    if len(image.shape) == 3:
        gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Si l'image est déjà en niveaux de gris, on la garde telle quelle
    else:
        gris = image

    # 1. Histogramme
    # L'histogramme permet de représenter la répartition des niveaux de gris dans l'image
    hist = cv2.calcHist([gris], [0], None, [256], [0, 256]).flatten()

    # On normalise l'histogramme pour que les valeurs soient comparables entre les images
    # Le 1e-10 permet d'éviter une division par zéro
    hist = hist / (hist.sum() + 1e-10)

    # 2. Luminosité
    # On calcule la luminosité moyenne de l'image
    # On divise par 255 pour obtenir une valeur entre 0 et 1
    lum = np.mean(gris) / 255.0

    # 3. Texture
    # On utilise l'écart-type pour estimer la texture ou le contraste de l'image
    # Plus l'écart-type est élevé, plus l'image contient des variations de niveaux de gris
    tex = np.std(gris) / 128.0

    # 4. Forme
    # Les moments permettent de décrire la forme générale présente dans l'image
    moments = cv2.moments(gris)

    # Les moments de Hu donnent des valeurs utiles pour comparer les formes
    hu = cv2.HuMoments(moments).flatten()

    # On applique une transformation logarithmique pour stabiliser les valeurs
    # Cela évite d'avoir des nombres trop grands ou trop petits
    hu = -np.sign(hu) * np.log10(np.abs(hu) + 1e-10)

    # On retourne toutes les caractéristiques dans un dictionnaire
    return {
        "histogramme": hist,
        "luminosite": lum,
        "texture": tex,
        "forme": hu
    }