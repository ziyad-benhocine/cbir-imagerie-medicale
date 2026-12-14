"""
Module d'extraction des images du dataset ROCO.

Ce script permet de lire les fichiers .parquet téléchargés
dans le dossier "base_roco/data" puis d'extraire les images
stockées dans ces fichiers pour les enregistrer au format PNG
dans un dossier local.
"""

import os
import glob
import pandas as pd
from tqdm import tqdm

# Dossier contenant les fichiers .parquet
source_dir = "./base_roco/data"

# Dossier dans lequel on va enregistrer les images PNG
output_dir = "./images_base_png"
os.makedirs(output_dir, exist_ok=True)

# Liste de tous les fichiers .parquet présents dans le dossier source
files = glob.glob(os.path.join(source_dir, "*.parquet"))

# Vérification de la présence des fichiers
if not files:
    print("Erreur : aucun fichier .parquet trouvé dans base_roco/data")
else:
    print(f"Extraction de {len(files)} fichier(s) en cours...")

    compteur_global = 0

    # On parcourt chaque fichier .parquet
    for file_path in files:
        df = pd.read_parquet(file_path)

        # On parcourt chaque ligne du fichier
        for i, row in tqdm(df.iterrows(), total=len(df), desc=f"Fichier {os.path.basename(file_path)}"):
            img_name = f"img_{compteur_global}.png"
            img_path = os.path.join(output_dir, img_name)

            # On enregistre les données binaires de l'image en fichier PNG
            try:
                with open(img_path, "wb") as f:
                    f.write(row["image"]["bytes"])
                compteur_global += 1
            except Exception:
                continue

    print(f"Terminé ! Les images sont dans le dossier : {output_dir}")