"""
Tests unitaires de la fonction distance.

Ce fichier permet de vérifier que la fonction distance fonctionne correctement.
Chaque test vérifie un cas précis :
- deux histogrammes identiques ;
- une distance avec une valeur connue ;
- la symétrie de la distance ;
- deux vecteurs nuls ;
- des valeurs normalisées ;
- des types invalides ;
- des tailles différentes.
"""

import numpy as np

# On importe la fonction distance que l'on veut tester
from src.distance import distance


def test_distance_identique():
    """
    Test : deux histogrammes identiques doivent donner une distance égale à 0.
    """

    # On crée deux histogrammes identiques
    h1_test = np.array([1, 2, 3])
    h2_test = np.array([1, 2, 3])

    # On vérifie que les deux histogrammes ont bien la même taille
    assert h1_test.shape == h2_test.shape, "Erreur de préparation : tailles différentes."

    # On calcule la distance entre les deux histogrammes
    resultat_obtenu = distance(h1_test, h2_test)

    # La valeur attendue est 0 car les deux histogrammes sont identiques
    valeur_attendue = 0

    # On vérifie que le résultat obtenu correspond bien à la valeur attendue
    assert resultat_obtenu == valeur_attendue, f"Échec : attendu {valeur_attendue}, obtenu {resultat_obtenu}"


def test_distance_valeur_connue():
    """
    Test : vérifie un calcul simple de distance avec un écart connu d'avance.
    """

    # On crée deux histogrammes simples
    h1_test = np.array([1, 2, 3])
    h2_test = np.array([0, 0, 0])

    # On calcule la distance entre les deux histogrammes
    resultat_obtenu = distance(h1_test, h2_test)

    # La distance attendue est connue à l'avance
    valeur_attendue = 6

    # On vérifie que le résultat obtenu est correct
    assert resultat_obtenu == valeur_attendue, f"Échec calcul : {resultat_obtenu} != {valeur_attendue}"


def test_distance_symetrique():
    """
    Test : la distance doit être symétrique.

    Cela veut dire que :
    distance(h1, h2) doit être égale à distance(h2, h1).
    """

    # On crée deux histogrammes différents
    h1_test = np.array([1, 5, 2])
    h2_test = np.array([3, 1, 7])

    # On calcule la distance dans le premier sens
    distance_aller = distance(h1_test, h2_test)

    # On calcule la distance dans le sens inverse
    distance_retour = distance(h2_test, h1_test)

    # On vérifie que les deux distances sont égales
    assert distance_aller == distance_retour, "La distance n'est pas symétrique !"


def test_distance_vecteurs_nuls():
    """
    Test : deux vecteurs nuls doivent donner une distance égale à 0.
    """

    # On crée deux histogrammes remplis de zéros
    h1_test = np.array([0, 0, 0])
    h2_test = np.array([0, 0, 0])

    # On calcule la distance entre les deux histogrammes
    resultat_obtenu = distance(h1_test, h2_test)

    # La valeur attendue est 0 car les deux histogrammes sont identiques
    valeur_attendue = 0

    # On vérifie que le résultat obtenu correspond à la valeur attendue
    assert resultat_obtenu == valeur_attendue


def test_distance_valeurs_normalisees():
    """
    Test : vérifie le comportement avec des valeurs décimales.
    """

    # On crée deux histogrammes normalisés
    h1_normalise = np.array([0.2, 0.5, 0.3])
    h2_normalise = np.array([0.1, 0.6, 0.3])

    # On vérifie que le premier histogramme est bien normalisé
    assert np.isclose(h1_normalise.sum(), 1.0), "h1 n'est pas normalisé."

    # On vérifie que le deuxième histogramme est bien normalisé
    assert np.isclose(h2_normalise.sum(), 1.0), "h2 n'est pas normalisé."

    # On indique la valeur attendue pour ce test
    valeur_attendue = 0.2

    # On calcule la distance entre les deux histogrammes
    resultat_obtenu = distance(h1_normalise, h2_normalise)

    # On utilise np.isclose car les nombres décimaux peuvent avoir de petites erreurs d'arrondi
    assert np.isclose(resultat_obtenu, valeur_attendue), f"Erreur de précision : {resultat_obtenu} != {valeur_attendue}"


def test_distance_types_invalides():
    """
    Test de robustesse : vérifie que la fonction n'accepte pas des types incorrects.
    """

    try:
        # On donne volontairement une chaîne de caractères au lieu d'un tableau numpy
        distance("pas_un_array", np.array([1, 2]))

    except AssertionError:
        # Si une AssertionError est levée, cela veut dire que la protection fonctionne
        return

    except Exception as e:
        # Si une autre erreur est levée, le test échoue
        raise AssertionError(f"La fonction devrait lever une AssertionError pour les types invalides, pas : {type(e)}")


def test_distance_tailles_differentes():
    """
    Test : vérifie que la fonction détecte deux histogrammes de tailles différentes.
    """

    # On crée deux histogrammes avec des tailles différentes
    h1_test = np.array([1, 2, 3, 4])
    h2_test = np.array([1, 2, 3])

    try:
        # On essaie de calculer la distance entre deux histogrammes de tailles différentes
        distance(h1_test, h2_test)

    except AssertionError as e:
        # On vérifie que le message d'erreur parle bien de la taille ou de la forme des tableaux
        assert "taille" in str(e).lower() or "shape" in str(e).lower(), \
            f"Le message d'erreur devrait mentionner la taille. Message reçu : {e}"
        return

    except Exception as e:
        # Si une autre erreur est levée, le test échoue
        raise AssertionError(f"La fonction aurait dû lever une AssertionError, pas : {type(e).__name__}")

    # Si aucune erreur n'est levée, le test échoue
    raise AssertionError("La fonction aurait dû lever une AssertionError car les tailles sont différentes")


# Ce bloc permet de lancer les tests seulement si ce fichier est exécuté directement
if __name__ == "__main__":

    # Message de début des tests
    print("Démarrage des tests unitaires...")

    # On exécute les tests un par un
    test_distance_identique()
    test_distance_valeur_connue()
    test_distance_symetrique()
    test_distance_vecteurs_nuls()
    test_distance_valeurs_normalisees()
    test_distance_types_invalides()
    test_distance_tailles_differentes()

    # Message final si tous les tests sont passés
    print("=" * 50)
    print("Tous les tests distance sont passés avec succès !")
    print("=" * 50)