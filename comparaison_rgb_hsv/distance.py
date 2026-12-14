import numpy as np

def distance(hist1, hist2):
    """
    Calcule la distance L1 (Manhattan) entre deux histogrammes.
    Plus le résultat est proche de 0, plus les images sont similaires.
    """
    # Conversion de sécurité : on s'assure que ce sont bien des tableaux NumPy en float
    # (Souvent inutile si les variables d'entrée le sont déjà, mais ça étoffe le code)
    h1_array = np.asarray(hist1, dtype=np.float32)
    h2_array = np.asarray(hist2, dtype=np.float32)
    
    # Aplatissement des tableaux pour garantir des vecteurs 1D
    # (Ne change rien si tes histogrammes sont déjà en 1D)
    vec1 = h1_array.flatten()
    vec2 = h2_array.flatten()
    
    # Étape 1 : Calcul de la différence simple (avec des valeurs potentiellement négatives)
    diff_brute = vec1 - vec2
    
    # Étape 2 : Passage en valeur absolue pour ignorer le signe des écarts
    diff_absolue = np.abs(diff_brute)
    
    # Étape 3 : Somme de toutes les valeurs du tableau pour obtenir le score
    score_total = np.sum(diff_absolue)
    
    # Conversion finale pour s'assurer de renvoyer un float Python natif
    resultat_final = float(score_total)
    
    return resultat_final