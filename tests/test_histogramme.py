"""
Tests unitaires de la fonction extract_rgb_histogram.

Ce fichier permet de vérifier que la fonction d'extraction d'histogramme
fonctionne correctement avec plusieurs cas simples :
- une image noire ;
- une image blanche ;
- une image vide visuellement mais valide ;
- une vérification de taille ;
- une vérification de normalisation.
"""

import numpy as np

# On importe la fonction que l'on veut tester
from src.histogramme import extract_rgb_histogram


def test_histogramme_taille():
    """
    Test : la taille du vecteur doit être 768.

    Cela correspond à :
    256 valeurs pour le canal rouge,
    256 valeurs pour le canal vert,
    256 valeurs pour le canal bleu.
    """

    # On crée une image noire de taille 256 x 256 avec 3 canaux de couleur
    image = np.zeros((256, 256, 3), dtype=np.uint8)

    # On vérifie que l'image de test a bien les bonnes dimensions
    assert image.shape == (256, 256, 3), "L'image de test n'a pas les bonnes dimensions."

    # On extrait l'histogramme RGB de l'image
    hist = extract_rgb_histogram(image)

    # On vérifie que l'histogramme retourné est bien un vecteur en une dimension
    assert hist.ndim == 1, "L'histogramme retourné n'est pas un vecteur 1D."

    # On vérifie que l'histogramme contient bien 768 valeurs
    assert len(hist) == 768, f"La taille devrait être 768, reçu : {len(hist)}"


def test_histogramme_normalisation():
    """
    Test : la somme du vecteur doit être égale à 1.
    """

    # On crée une image noire de test
    image = np.zeros((256, 256, 3), dtype=np.uint8)

    # On extrait l'histogramme RGB de l'image
    hist = extract_rgb_histogram(image)

    # On vérifie que la somme de l'histogramme est proche de 1
    # np.isclose permet d'éviter les problèmes liés aux petits arrondis
    assert np.isclose(hist.sum(), 1.0), f"La somme de l'histogramme est {hist.sum()}, attendu 1.0"


def test_histogramme_non_vide():
    """
    Test : l'histogramme ne doit pas être vide.
    """

    # On crée une image noire de test
    image = np.zeros((256, 256, 3), dtype=np.uint8)

    # On extrait l'histogramme RGB de l'image
    hist = extract_rgb_histogram(image)

    # On vérifie que la fonction n'a pas retourné None
    assert hist is not None, "La fonction a retourné None au lieu d'un tableau."

    # On vérifie que l'histogramme contient bien des valeurs
    assert hist.size > 0, "L'histogramme est vide (taille 0)."


def test_histogramme_image_uniforme():
    """
    Test : une image noire doit remplir les premiers bins de chaque canal.
    """

    # On crée une image entièrement noire
    image = np.zeros((256, 256, 3), dtype=np.uint8)

    # On extrait l'histogramme RGB de l'image
    hist = extract_rgb_histogram(image)

    # Dans une image noire, tous les pixels ont une intensité égale à 0
    # Donc les premiers bins des trois canaux doivent être majoritaires
    assert hist[0] > 0.9, "Le bin 0 du canal Rouge devrait être majoritaire pour une image noire."
    assert hist[256] > 0.9, "Le bin 0 du canal Vert devrait être majoritaire pour une image noire."
    assert hist[512] > 0.9, "Le bin 0 du canal Bleu devrait être majoritaire pour une image noire."

    # On vérifie qu'un bin correspondant à une autre intensité est vide
    assert hist[128] == 0, "Le bin 128 devrait être vide pour une image purement noire."


def test_histogramme_image_blanche():
    """
    Test : une image blanche doit remplir les derniers bins de chaque canal.
    """

    # On crée une image entièrement blanche avec une intensité maximale de 255
    image = np.ones((256, 256, 3), dtype=np.uint8) * 255

    # On extrait l'histogramme RGB de l'image
    hist = extract_rgb_histogram(image)

    # On vérifie que l'histogramme est bien normalisé
    assert np.isclose(hist.sum(), 1.0), f"La somme de l'histogramme est {hist.sum()}, attendu 1.0"

    # Dans une image blanche, tous les pixels ont une intensité égale à 255
    # Donc les derniers bins des trois canaux doivent être majoritaires
    assert hist[255] > 0.9, f"Le bin 255 du canal Rouge devrait être majoritaire pour une image blanche. Valeur : {hist[255]}"
    assert hist[511] > 0.9, f"Le bin 511 du canal Vert devrait être majoritaire pour une image blanche. Valeur : {hist[511]}"
    assert hist[767] > 0.9, f"Le bin 767 du canal Bleu devrait être majoritaire pour une image blanche. Valeur : {hist[767]}"

    # On vérifie que des bins correspondant à une autre intensité sont vides
    assert hist[128] == 0, f"Le bin 128 devrait être vide pour une image purement blanche. Valeur : {hist[128]}"
    assert hist[384] == 0, f"Le bin 384 devrait être vide pour une image purement blanche. Valeur : {hist[384]}"
    assert hist[640] == 0, f"Le bin 640 devrait être vide pour une image purement blanche. Valeur : {hist[640]}"


# Ce bloc permet de lancer les tests seulement si ce fichier est exécuté directement
if __name__ == "__main__":

    # Message indiquant le début des tests
    print("🧪 Démarrage des tests unitaires sur l'histogramme...")

    # On exécute tous les tests un par un
    test_histogramme_taille()
    test_histogramme_normalisation()
    test_histogramme_non_vide()
    test_histogramme_image_uniforme()
    test_histogramme_image_blanche()

    # Message final si tous les tests sont passés
    print("=" * 40)
    print(" Tous les tests histogramme sont passés avec succès !")
    print(" " + "=" * 40)