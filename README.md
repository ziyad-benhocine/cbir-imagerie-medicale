# Recherche d'images médicales par le contenu (CBIR)

Moteur de recherche d'images radiologiques : on donne une image (fichier local ou lien web) et le programme retrouve les images les plus proches dans une base médicale, avec un score de similarité.

## Ce que fait le moteur

La similarité entre deux images combine plusieurs critères, chacun réglable depuis l'interface :

- **Couleur** : histogrammes RGB normalisés
- **Texture** : contraste local
- **Forme** : moments de Hu
- **Luminosité** moyenne

Fonctionnalités :

- index des caractéristiques de toute la base, sauvegardé en `.pkl` pour ne pas tout recalculer
- filtres par type d'examen (radio, scanner, IRM, échographie) et par région anatomique (tête, thorax, membres…)
- **recherche incrémentale** façon Pinterest : un clic sur un résultat relance la recherche à partir de cette image
- interface graphique complète en CustomTkinter, et version en ligne de commande
- tests unitaires sur les calculs (histogrammes, distances, index, recherche)
- étude comparative RGB contre HSV (dossier `comparaison_rgb_hsv/`)

## Données

Base : [ROCO-radiology](https://huggingface.co/datasets/mdwiratathya/ROCO-radiology) (Hugging Face). Quelques images d'exemple sont fournies dans `data/images/` pour tester sans rien télécharger.

## Lancer le projet

```bash
pip install -r requirements.txt

# (facultatif) télécharger et extraire la base ROCO complète
python installeur.py
python extraire.py

# interface graphique
python interface.py
# ou version console
python main.py

# tests
pytest tests
```

## Structure

| Dossier / fichier | Rôle |
|---|---|
| `src/` | extraction des caractéristiques, index, distance, recherche, recherche incrémentale |
| `tests/` | tests unitaires |
| `comparaison_rgb_hsv/` | expérimentation RGB contre HSV |
| `interface.py` | interface graphique |
| `main.py` | version console |
| `installeur.py`, `extraire.py` | téléchargement et extraction de la base |

## Stack

Python, OpenCV, NumPy, pandas, Matplotlib, CustomTkinter, Hugging Face Hub, pytest.
