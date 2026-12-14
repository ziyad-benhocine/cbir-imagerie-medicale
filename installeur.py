"""
Module d'installation du dataset ROCO.

Ce script permet de télécharger automatiquement le dataset ROCO radiology
depuis Hugging Face.

Les fichiers téléchargés sont ensuite stockés dans un dossier local appelé
base_roco. Ils pourront ensuite être utilisés dans le projet CBIR.
"""

# On importe la fonction snapshot_download
# Elle permet de télécharger un dataset complet depuis Hugging Face
from huggingface_hub import snapshot_download


# On télécharge le dataset ROCO radiology depuis Hugging Face
snapshot_download(
    # Identifiant du dataset sur Hugging Face
    repo_id="mdwiratathya/ROCO-radiology",

    # On précise que le dépôt à télécharger est un dataset
    repo_type="dataset",

    # Dossier local dans lequel le dataset sera enregistré
    local_dir="./base_roco"
)


# Message affiché lorsque le téléchargement est terminé
print("Téléchargement terminé")