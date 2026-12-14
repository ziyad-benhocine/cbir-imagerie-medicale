import os
import time
import threading # Nouveau : pour éviter que l'interface ne gèle
import customtkinter as ctk
from tkinter import filedialog
from PIL import Image
import base64 as _b64
import io as _io

from src.chargement_images import charger_image, obtenir_infos_image
from src.index import creer_index
from src.recherche import rechercher
from src.recherche_incrementale import rechercher_similaires # Nouveau
def _charger_logo_ctk(largeur, hauteur):
    # Assure-toi que "logo.png" est bien dans le même dossier
    return charger_image_ctk("logo.png", (largeur, hauteur))

# =========================
# Variables globales
# =========================
chemin_image = None
index_images = None
infos_image = None
temps_recherche = None

image_ctk_requete = None
images_ctk_resultats = []
logo_ctk_image = None

fenetre_image_grande = None
image_ctk_grande = None
fenetre_metadonnees = None
fenetre_indexation = None

panneau_filtres_ouvert = False

filtre_modalite_selectionne = None
filtre_zone_selectionne = None


# =========================
# Config CTk
# =========================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# =========================
# Fenêtre principale
# =========================
app = ctk.CTk()
app.title("Medical Pictures")
app.geometry("1360x860")
app.configure(fg_color="#c8b0b5")


# =========================
# Fonctions utilitaires
# =========================
def charger_image_ctk(chemin, taille):
    image_pil = Image.open(chemin)
    return ctk.CTkImage(light_image=image_pil, size=taille)


def construire_index_si_necessaire():
    global index_images

    if index_images is None:
        dossier_base = "roco_trie_FINAL"
        if not os.path.exists(dossier_base):
            dossier_base = os.path.join("data", "images")
        index_images = creer_index(dossier_base)


def redimensionner_image_pour_apercu(chemin, taille_max):
    image_pil = Image.open(chemin)
    largeur_max, hauteur_max = taille_max

    largeur, hauteur = image_pil.size

    if largeur <= 0 or hauteur <= 0:
        return image_pil, taille_max

    ratio = min(largeur_max / largeur, hauteur_max / hauteur)
    ratio = min(ratio, 1)

    nouvelle_largeur = max(1, int(largeur * ratio))
    nouvelle_hauteur = max(1, int(hauteur * ratio))

    return image_pil, (nouvelle_largeur, nouvelle_hauteur)


def vider_selection_filtres():
    var_radio.set(False)
    var_scanner.set(False)
    var_echo.set(False)
    var_irm.set(False)

    var_membres.set(False)
    var_tete.set(False)
    var_thorax.set(False)


def choisir_modalite(modalite):
    vider_selection_modalites()

    if modalite == "Radio":
        var_radio.set(True)
    elif modalite == "Scanner":
        var_scanner.set(True)
    elif modalite == "Echo":
        var_echo.set(True)
    elif modalite == "IRM":
        var_irm.set(True)


def choisir_zone(zone):
    vider_selection_zones()

    if zone == "Membres":
        var_membres.set(True)
    elif zone == "Tete":
        var_tete.set(True)
    elif zone == "Thorax":
        var_thorax.set(True)


def vider_selection_modalites():
    var_radio.set(False)
    var_scanner.set(False)
    var_echo.set(False)
    var_irm.set(False)


def vider_selection_zones():
    var_membres.set(False)
    var_tete.set(False)
    var_thorax.set(False)


def recuperer_modalite_selectionnee():
    if var_radio.get():
        return "Radio"
    if var_scanner.get():
        return "Scanner"
    if var_echo.get():
        return "Echo"
    if var_irm.get():
        return "IRM"
    return None


def recuperer_zone_selectionnee():
    if var_tete.get():
        return "Tete"
    if var_thorax.get():
        return "Thorax"
    if var_membres.get():
        return "Membres"
    return None


# =========================
# Affichage image agrandie
# =========================
# =========================
# Affichage image agrandie
# =========================
def afficher_image_grande(chemin):
    global fenetre_image_grande, image_ctk_grande
    if not chemin or not os.path.exists(chemin):
        return

    if fenetre_image_grande is not None and fenetre_image_grande.winfo_exists():
        fenetre_image_grande.destroy()

    fenetre_image_grande = ctk.CTkToplevel(app)
    fenetre_image_grande.title("Visualisation de l'image")
    fenetre_image_grande.geometry("820x840") # J'ai mis un peu plus haut pour les boutons
    fenetre_image_grande.configure(fg_color="#eadcdf")

    titre = ctk.CTkLabel(
        fenetre_image_grande,
        text="Image sélectionnée",
        font=("Segoe UI", 15, "bold"),
        text_color="#1f1f1f"
    )
    titre.pack(pady=(20, 10))

    try:
        image_pil, taille = redimensionner_image_pour_apercu(chemin, (700, 700))
        image_ctk_grande = ctk.CTkImage(light_image=image_pil, size=taille)
        label_image = ctk.CTkLabel(
            fenetre_image_grande,
            image=image_ctk_grande,
            text=""
        )
        label_image.pack(padx=20, pady=10)

        label_nom = ctk.CTkLabel(
            fenetre_image_grande,
            text=os.path.basename(chemin),
            font=("Segoe UI", 12),
            text_color="#4a3a3f"
        )
        label_nom.pack(pady=(0, 15))
    except Exception:
        label_erreur = ctk.CTkLabel(
            fenetre_image_grande,
            text="Impossible d'afficher cette image.",
            font=("Segoe UI", 12),
            text_color="#8b0000"
        )
        label_erreur.pack(pady=30)

    # ---> NOUVEAU : Un cadre pour mettre les deux boutons côte à côte <---
    cadre_boutons = ctk.CTkFrame(fenetre_image_grande, fg_color="transparent")
    cadre_boutons.pack(pady=(0, 20))

    # Fonction locale pour fermer la fenêtre ET lancer la recherche
    def _relancer_et_fermer():
        fenetre_image_grande.destroy()
        _rechercher_depuis_resultat(chemin)

    # Bouton Pinterest
    bouton_similaire = ctk.CTkButton(
        cadre_boutons,
        text="🔍 Images similaires",
        width=160,
        height=32,
        fg_color="#8c6470",
        hover_color="#7a5560",
        text_color="white",
        font=("Segoe UI", 12, "bold"),
        corner_radius=6,
        command=_relancer_et_fermer
    )
    bouton_similaire.pack(side="left", padx=10)

    # Bouton Fermer classique
    bouton_fermer = ctk.CTkButton(
        cadre_boutons,
        text="Fermer",
        width=120,
        height=32,
        fg_color="#b7929a",
        hover_color="#a98089",
        text_color="white",
        border_width=1,
        border_color="#8c6f75",
        corner_radius=6,
        command=fenetre_image_grande.destroy
    )
    bouton_fermer.pack(side="left", padx=10)

    fenetre_image_grande.lift()
    fenetre_image_grande.attributes("-topmost", True)
    fenetre_image_grande.after(200, lambda: fenetre_image_grande.attributes("-topmost", False))
    fenetre_image_grande.focus_force()

# =========================
# Métadonnées
# =========================
def afficher_fenetre_metadonnees():
    global fenetre_metadonnees, infos_image, chemin_image

    if not chemin_image or infos_image is None:
        return

    if fenetre_metadonnees is not None and fenetre_metadonnees.winfo_exists():
        fenetre_metadonnees.destroy()

    fenetre_metadonnees = ctk.CTkToplevel(app)
    fenetre_metadonnees.title("Métadonnées de l'image")
    fenetre_metadonnees.geometry("450x400")
    fenetre_metadonnees.configure(fg_color="#eadcdf")

    fenetre_metadonnees.lift()
    fenetre_metadonnees.attributes("-topmost", True)
    fenetre_metadonnees.after(200, lambda: fenetre_metadonnees.attributes("-topmost", False))

    titre = ctk.CTkLabel(
        fenetre_metadonnees,
        text="Informations détaillées",
        font=("Segoe UI", 15, "bold"),
        text_color="#1f1f1f"
    )
    titre.pack(pady=(20, 20))

    cadre_infos = ctk.CTkFrame(fenetre_metadonnees, fg_color="#efe4e6", corner_radius=10)
    cadre_infos.pack(padx=30, fill="both", expand=True)

    taille_ko = infos_image["taille_octets"] / 1024
    taille_affichage = f"{taille_ko / 1024:.2f} Mo" if taille_ko > 1024 else f"{taille_ko:.2f} Ko"

    donnees = [
        ("Nom du fichier :", infos_image["nom"]),
        ("Dimensions :", f'{infos_image["largeur"]} x {infos_image["hauteur"]} px'),
        ("Canaux :", str(infos_image["canaux"]) + (" (Couleur)" if infos_image["canaux"] == 3 else " (Gris)")),
        ("Poids :", taille_affichage),
        ("Chemin :", infos_image["chemin"])
    ]

    for libelle, valeur in donnees:
        ligne = ctk.CTkFrame(cadre_infos, fg_color="transparent")
        ligne.pack(fill="x", padx=15, pady=10)

        lbl_cle = ctk.CTkLabel(
            ligne,
            text=libelle,
            font=("Segoe UI", 13, "bold"),
            text_color="#4a3a3f",
            width=100,
            anchor="w"
        )
        lbl_cle.pack(side="left")

        lbl_valeur = ctk.CTkLabel(
            ligne,
            text=valeur,
            font=("Segoe UI", 12),
            text_color="#1f1f1f",
            wraplength=220,
            justify="left"
        )
        lbl_valeur.pack(side="left", padx=(10, 0))

    bouton_fermer = ctk.CTkButton(
        fenetre_metadonnees,
        text="Fermer",
        width=120,
        height=32,
        fg_color="#b7929a",
        hover_color="#a98089",
        text_color="white",
        command=fenetre_metadonnees.destroy
    )
    bouton_fermer.pack(pady=20)



# =========================
# Indexation incrémentale
# =========================
def afficher_fenetre_indexation():
    global fenetre_indexation

    if fenetre_indexation is not None and fenetre_indexation.winfo_exists():
        fenetre_indexation.lift()
        fenetre_indexation.focus_force()
        return

    fenetre_indexation = ctk.CTkToplevel(app)
    fenetre_indexation.title("Indexation incrémentale")
    fenetre_indexation.geometry("560x560")
    fenetre_indexation.configure(fg_color="#eadcdf")
    fenetre_indexation.resizable(False, False)

    fenetre_indexation.lift()
    fenetre_indexation.attributes("-topmost", True)
    fenetre_indexation.after(200, lambda: fenetre_indexation.attributes("-topmost", False))
    fenetre_indexation.focus_force()

    # ----- Titre -----
    ctk.CTkLabel(
        fenetre_indexation,
        text="Indexation incrémentale",
        font=("Segoe UI", 16, "bold"),
        text_color="#1f1f1f"
    ).pack(pady=(22, 4))

    ctk.CTkLabel(
        fenetre_indexation,
        text="Ajoutez de nouvelles images à l'index sans tout réindexer.",
        font=("Segoe UI", 11),
        text_color="#7a6367"
    ).pack(pady=(0, 16))

    # ----- Ligne de séparation -----
    ctk.CTkFrame(fenetre_indexation, height=1, fg_color="#c8a8ae").pack(fill="x", padx=30, pady=(0, 18))

    # ----- Sélection du dossier -----
    cadre_dossier = ctk.CTkFrame(fenetre_indexation, fg_color="transparent")
    cadre_dossier.pack(fill="x", padx=30, pady=(0, 10))

    ctk.CTkLabel(
        cadre_dossier,
        text="Dossier d'images :",
        font=("Segoe UI", 13, "bold"),
        text_color="#3d2428"
    ).pack(anchor="w", pady=(0, 6))

    cadre_champ_dossier = ctk.CTkFrame(
        cadre_dossier,
        fg_color="#ffffff",
        corner_radius=10,
        border_width=1,
        border_color="#d0b8be"
    )
    cadre_champ_dossier.pack(fill="x")

    champ_dossier = ctk.CTkEntry(
        cadre_champ_dossier,
        placeholder_text="Chemin vers le dossier d'images...",
        fg_color="transparent",
        border_width=0,
        text_color="#2b1f22",
        placeholder_text_color="#b09498",
        font=("Segoe UI", 12),
        height=36
    )
    champ_dossier.pack(side="left", fill="x", expand=True, padx=(10, 4))

    bouton_parcourir = ctk.CTkButton(
        cadre_champ_dossier,
        text="📂",
        width=36,
        height=36,
        fg_color="#e8d8dc",
        hover_color="#d9c6cb",
        text_color="#4a3a3f",
        border_width=0,
        corner_radius=8,
        font=("Segoe UI", 14),
        command=lambda: _choisir_dossier(champ_dossier)
    )
    bouton_parcourir.pack(side="right", padx=(0, 4), pady=2)

    # ----- Sélection du fichier d'index -----
    cadre_index = ctk.CTkFrame(fenetre_indexation, fg_color="transparent")
    cadre_index.pack(fill="x", padx=30, pady=(0, 10))

    ctk.CTkLabel(
        cadre_index,
        text="Fichier d'index (.pkl) :",
        font=("Segoe UI", 13, "bold"),
        text_color="#3d2428"
    ).pack(anchor="w", pady=(0, 6))

    cadre_champ_index = ctk.CTkFrame(
        cadre_index,
        fg_color="#ffffff",
        corner_radius=10,
        border_width=1,
        border_color="#d0b8be"
    )
    cadre_champ_index.pack(fill="x")

    champ_index = ctk.CTkEntry(
        cadre_champ_index,
        placeholder_text="index_medical.pkl  (laissez vide pour valeur par défaut)",
        fg_color="transparent",
        border_width=0,
        text_color="#2b1f22",
        placeholder_text_color="#b09498",
        font=("Segoe UI", 12),
        height=36
    )
    champ_index.pack(side="left", fill="x", expand=True, padx=(10, 4))

    bouton_parcourir_index = ctk.CTkButton(
        cadre_champ_index,
        text="📂",
        width=36,
        height=36,
        fg_color="#e8d8dc",
        hover_color="#d9c6cb",
        text_color="#4a3a3f",
        border_width=0,
        corner_radius=8,
        font=("Segoe UI", 14),
        command=lambda: _choisir_fichier_index(champ_index)
    )
    bouton_parcourir_index.pack(side="right", padx=(0, 4), pady=2)

    # ----- Zone de log -----
    ctk.CTkLabel(
        fenetre_indexation,
        text="Journal d'indexation :",
        font=("Segoe UI", 13, "bold"),
        text_color="#3d2428",
        anchor="w"
    ).pack(anchor="w", padx=30, pady=(8, 4))

    zone_log = ctk.CTkTextbox(
        fenetre_indexation,
        height=140,
        fg_color="#f8f2f3",
        text_color="#2b1f22",
        font=("Consolas", 11),
        corner_radius=10,
        border_width=1,
        border_color="#d0b8be",
        state="disabled"
    )
    zone_log.pack(fill="x", padx=30, pady=(0, 16))

    # ----- Label de statut -----
    label_statut_idx = ctk.CTkLabel(
        fenetre_indexation,
        text="",
        font=("Segoe UI", 11),
        text_color="#8a6b70"
    )
    label_statut_idx.pack(pady=(0, 6))

    # ----- Boutons -----
    cadre_boutons = ctk.CTkFrame(fenetre_indexation, fg_color="transparent")
    cadre_boutons.pack(pady=(0, 22))

    bouton_lancer = ctk.CTkButton(
        cadre_boutons,
        text="▶  Lancer l'indexation",
        width=210,
        height=42,
        fg_color="#8c6470",
        hover_color="#7a5560",
        text_color="white",
        border_width=0,
        corner_radius=14,
        font=("Segoe UI", 13, "bold"),
        command=lambda: _lancer_indexation(
            champ_dossier, champ_index, zone_log, label_statut_idx, bouton_lancer
        )
    )
    bouton_lancer.pack(side="left", padx=(0, 12))

    ctk.CTkButton(
        cadre_boutons,
        text="Fermer",
        width=120,
        height=42,
        fg_color="#c9b0b5",
        hover_color="#b7929a",
        text_color="#2b1f22",
        border_width=0,
        corner_radius=14,
        font=("Segoe UI", 13),
        command=fenetre_indexation.destroy
    ).pack(side="left")


def _choisir_dossier(champ):
    dossier = filedialog.askdirectory(title="Choisir le dossier d'images")
    if dossier:
        champ.delete(0, "end")
        champ.insert(0, dossier)


def _choisir_fichier_index(champ):
    fichier = filedialog.asksaveasfilename(
        title="Choisir le fichier d'index",
        defaultextension=".pkl",
        filetypes=[("Fichier pickle", "*.pkl"), ("Tous les fichiers", "*.*")]
    )
    if fichier:
        champ.delete(0, "end")
        champ.insert(0, fichier)


def _log(zone_log, message):
    zone_log.configure(state="normal")
    zone_log.insert("end", message + "\n")
    zone_log.see("end")
    zone_log.configure(state="disabled")
    zone_log.update()


def _lancer_indexation(champ_dossier, champ_index, zone_log, label_statut, bouton_lancer):
    import threading

    dossier = champ_dossier.get().strip()
    fichier_index = champ_index.get().strip() or "index_medical.pkl"

    if not dossier:
        label_statut.configure(text="⚠  Veuillez sélectionner un dossier d'images.", text_color="#8b0000")
        return

    if not os.path.isdir(dossier):
        label_statut.configure(text="⚠  Le dossier spécifié est introuvable.", text_color="#8b0000")
        return

    # Vide le log et désactive le bouton
    zone_log.configure(state="normal")
    zone_log.delete("1.0", "end")
    zone_log.configure(state="disabled")
    label_statut.configure(text="Indexation en cours...", text_color="#7a6367")
    bouton_lancer.configure(state="disabled", text="⏳  En cours...")

    def run():
        import io as _io_mod
        import sys

        # Capture stdout pour afficher dans le log
        ancien_stdout = sys.stdout
        sys.stdout = _CaptureStdout(lambda msg: _log(zone_log, msg))

        try:
            index_result = creer_index(dossier)
            nb = len(index_result)
            app.after(0, lambda: label_statut.configure(
                text=f"✓  Indexation terminée — {nb} image(s) dans l'index.",
                text_color="#2e7d32"
            ))
        except Exception as e:
            app.after(0, lambda err=str(e): label_statut.configure(
                text=f"✗  Erreur : {err}",
                text_color="#8b0000"
            ))
        finally:
            sys.stdout = ancien_stdout
            app.after(0, lambda: bouton_lancer.configure(
                state="normal", text="▶  Lancer l'indexation"
            ))

    threading.Thread(target=run, daemon=True).start()


class _CaptureStdout:
    """Redirige print() vers le widget log de la fenêtre."""
    def __init__(self, callback):
        self._callback = callback
        self._buf = ""

    def write(self, text):
        self._buf += text
        while "\n" in self._buf:
            ligne, self._buf = self._buf.split("\n", 1)
            self._callback(ligne)

    def flush(self):
        if self._buf:
            self._callback(self._buf)
            self._buf = ""


# =========================
# Import image
# =========================
def importer_image():
    global chemin_image, infos_image

    chemin_fichier = filedialog.askopenfilename(
        title="Choisir une image",
        filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.tiff")]
    )

    if not chemin_fichier:
        label_statut_import.configure(text="Aucune image sélectionnée")
        return

    try:
        charger_image(chemin_fichier)
        infos_image = obtenir_infos_image(chemin_fichier)
        chemin_image = chemin_fichier
        champ_url.delete(0, "end") # Effacer l'URL si on importe un fichier

        label_statut_import.configure(
            text=f'Image importée : {infos_image["nom"]} ({infos_image["largeur"]}x{infos_image["hauteur"]})'
        )

        bouton_metadonnees.configure(state="normal")

    except Exception as erreur:
        chemin_image = None
        infos_image = None
        label_statut_import.configure(text=f"Erreur : {erreur}")
        bouton_metadonnees.configure(state="disabled")


# =========================
# Affichages
# =========================
def afficher_image_requete():
    global image_ctk_requete

    if chemin_image is None or not os.path.exists(chemin_image):
        zone_image_requete.configure(image=None, text="Aperçu")
        return

    try:
        nouvelle_image = charger_image_ctk(chemin_image, (200, 200))
        zone_image_requete.configure(image=nouvelle_image, text="")
        image_ctk_requete = nouvelle_image
    except Exception:
        zone_image_requete.configure(image=None, text="Aperçu")

def _rechercher_depuis_resultat(chemin):
    global chemin_image
    chemin_image = chemin
    champ_url.delete(0, "end") # On nettoie la barre d'URL au cas où
    lancer_recherche() # On lance la recherche !
# === A AJOUTER JUSTE AVANT TA FONCTION ===
def _rechercher_depuis_resultat(chemin):
    global chemin_image
    chemin_image = chemin
    champ_url.delete(0, "end") 
    lancer_recherche() 
def afficher_resultats_reels(resultats):
    global images_ctk_resultats
    
    for widget in grille_resultats.winfo_children():
        widget.destroy()
        
    nb_resultats = len(resultats)
    
    if nb_resultats == 0:
        label_aucun_resultat = ctk.CTkLabel(
            grille_resultats,
            text="Aucun résultat trouvé",
            font=("Segoe UI", 12),
            text_color="#1f1f1f"
        )
        label_aucun_resultat.pack(pady=30)
        if temps_recherche is not None:
            label_resume.configure(text=f"0 image similaire trouvée en {temps_recherche:.3f} secondes")
        else:
            label_resume.configure(text="0 image similaire trouvée")
        return

    nb_colonnes = 5
    nouvelles_images = []

    def _couleur_badge(score):
        """Dégradé de couleur selon le score : fort=rose foncé, faible=beige."""
        if score >= 90:
            return "#8c5060"
        elif score >= 75:
            return "#a06070"
        elif score >= 60:
            return "#b07880"
        else:
            return "#c09098"

    for i, (chemin_resultat, score_similarite) in enumerate(resultats):
        ligne = i // nb_colonnes
        colonne = i % nb_colonnes
        
        # Ombre simulée via un cadre légèrement décalé
        ombre = ctk.CTkFrame(
            grille_resultats,
            width=160,
            height=178,
            corner_radius=14,
            fg_color="#cdb8bc"
        )
        ombre.grid(row=ligne, column=colonne, padx=10, pady=10)
        ombre.grid_propagate(False)
        
        # Carte principale
        carte_resultat = ctk.CTkFrame(
            ombre,
            width=156,
            height=174,
            corner_radius=12,
            fg_color="#faf4f5",
            border_width=0
        )
        carte_resultat.place(x=0, y=0)
        carte_resultat.pack_propagate(False)
        
        try:
            image_ctk = charger_image_ctk(chemin_resultat, (138, 134))
            nouvelles_images.append(image_ctk)
            # Zone image avec fond noir pour les radios
            cadre_image = ctk.CTkFrame(
                carte_resultat,
                width=138,
                height=134,
                corner_radius=8,
                fg_color="#1a1a1a"
            )
            cadre_image.place(x=9, y=9)
            cadre_image.pack_propagate(False)
            label_image = ctk.CTkLabel(
                cadre_image,
                image=image_ctk,
                text="",
                width=138,
                height=134,
                cursor="hand2"
            )
            label_image.place(x=0, y=0)
            label_image.bind("<Button-1>", lambda event, chemin=chemin_resultat: afficher_image_grande(chemin))
        except Exception:
            cadre_image = ctk.CTkFrame(
                carte_resultat,
                width=126,
                height=120,
                corner_radius=8,
                fg_color="#2a2020"
            )
            cadre_image.place(x=9, y=9)
            label_image = ctk.CTkLabel(
                cadre_image,
                text="Image\nnon disponible",
                width=126,
                height=120,
                text_color="#9a8080",
                font=("Segoe UI", 10)
            )
            label_image.place(x=0, y=0)
            
        # Badge score à rectangle net, coin supérieur droit
        couleur_badge = _couleur_badge(score_similarite)
        cadre_badge = ctk.CTkFrame(
            carte_resultat,
            width=52,
            height=22,
            corner_radius=5,
            fg_color=couleur_badge
        )
        cadre_badge.place(x=96, y=6)
        cadre_badge.pack_propagate(False)
        
        label_pourcentage = ctk.CTkLabel(
            cadre_badge,
            text=f"{score_similarite:.0f}%",
            font=("Segoe UI", 10, "bold"),
            text_color="white"
        )
        label_pourcentage.place(relx=0.5, rely=0.5, anchor="center")
        
        # ---> NOUVEAU : Bouton "Pinterest" (Similaires) <---
        bouton_similaire = ctk.CTkButton(
            carte_resultat,
            text="🔍 Chercher",
            width=100,
            height=20,
            corner_radius=4,
            fg_color="#8c6470",
            hover_color="#7a5560",
            text_color="white",
            font=("Segoe UI", 10, "bold"),
            command=lambda c=chemin_resultat: _rechercher_depuis_resultat(c)
        )
        bouton_similaire.place(x=28, y=144) 
        
        # Barre de similarité sous l'image (légèrement décalée vers le bas pour faire de la place)
        barre_fond = ctk.CTkFrame(
            carte_resultat,
            width=138,
            height=5,
            corner_radius=3,
            fg_color="#e0d0d3"
        )
        barre_fond.place(x=9, y=166)
        
        largeur_barre = max(4, int(138 * score_similarite / 100))
        barre_remplie = ctk.CTkFrame(
            carte_resultat,
            width=largeur_barre,
            height=5,
            corner_radius=3,
            fg_color=couleur_badge
        )
        barre_remplie.place(x=9, y=166)
        
    images_ctk_resultats = nouvelles_images
    
    if nb_resultats == 1:
        texte_resume = "1 image similaire trouvée"
    else:
        texte_resume = f"{nb_resultats} images similaires trouvées"
        
    if temps_recherche is not None:
        texte_resume += f" en {temps_recherche:.1f} secondes"
        
    label_resume.configure(text=texte_resume)

    def _couleur_badge(score):
        """Dégradé de couleur selon le score : fort=rose foncé, faible=beige."""
        if score >= 90:
            return "#8c5060"
        elif score >= 75:
            return "#a06070"
        elif score >= 60:
            return "#b07880"
        else:
            return "#c09098"

    for i, (chemin_resultat, score_similarite) in enumerate(resultats):
        ligne = i // nb_colonnes
        colonne = i % nb_colonnes

        # Ombre simulée via un cadre légèrement décalé
        ombre = ctk.CTkFrame(
            grille_resultats,
            width=160,
            height=178,
            corner_radius=14,
            fg_color="#cdb8bc"
        )
        ombre.grid(row=ligne, column=colonne, padx=10, pady=10)
        ombre.grid_propagate(False)

        # Carte principale
        carte_resultat = ctk.CTkFrame(
            ombre,
            width=156,
            height=174,
            corner_radius=12,
            fg_color="#faf4f5",
            border_width=0
        )
        carte_resultat.place(x=0, y=0)
        carte_resultat.pack_propagate(False)

        try:
            image_ctk = charger_image_ctk(chemin_resultat, (138, 134))
            nouvelles_images.append(image_ctk)

            # Zone image avec fond noir pour les radios
            cadre_image = ctk.CTkFrame(
                carte_resultat,
                width=138,
                height=134,
                corner_radius=8,
                fg_color="#1a1a1a"
            )
            cadre_image.place(x=9, y=9)
            cadre_image.pack_propagate(False)

            label_image = ctk.CTkLabel(
                cadre_image,
                image=image_ctk,
                text="",
                width=138,
                height=134,
                cursor="hand2"
            )
            label_image.place(x=0, y=0)
            label_image.bind("<Button-1>", lambda event, chemin=chemin_resultat: afficher_image_grande(chemin))

        except Exception:
            cadre_image = ctk.CTkFrame(
                carte_resultat,
                width=126,
                height=120,
                corner_radius=8,
                fg_color="#2a2020"
            )
            cadre_image.place(x=9, y=9)
            label_image = ctk.CTkLabel(
                cadre_image,
                text="Image\nnon disponible",
                width=126,
                height=120,
                text_color="#9a8080",
                font=("Segoe UI", 10)
            )
            label_image.place(x=0, y=0)

        # Badge score — rectangle net, coin supérieur droit
        couleur_badge = _couleur_badge(score_similarite)
        cadre_badge = ctk.CTkFrame(
            carte_resultat,
            width=52,
            height=22,
            corner_radius=5,
            fg_color=couleur_badge
        )
        cadre_badge.place(x=96, y=6)
        cadre_badge.pack_propagate(False)

        label_pourcentage = ctk.CTkLabel(
            cadre_badge,
            text=f"{score_similarite:.0f}%",
            font=("Segoe UI", 10, "bold"),
            text_color="white"
        )
        label_pourcentage.place(relx=0.5, rely=0.5, anchor="center")

        # Barre de similarité sous l'image
        barre_fond = ctk.CTkFrame(
            carte_resultat,
            width=138,
            height=5,
            corner_radius=3,
            fg_color="#e0d0d3"
        )
        barre_fond.place(x=9, y=156)

        largeur_barre = max(4, int(138 * score_similarite / 100))
        barre_remplie = ctk.CTkFrame(
            carte_resultat,
            width=largeur_barre,
            height=5,
            corner_radius=3,
            fg_color=couleur_badge
        )
        barre_remplie.place(x=9, y=156)
    images_ctk_resultats = nouvelles_images

    if nb_resultats == 1:
        texte_resume = "1 image similaire trouvée"
    else:
        texte_resume = f"{nb_resultats} images similaires trouvées"

    if temps_recherche is not None:
        texte_resume += f" en {temps_recherche:.1f} secondes"

    label_resume.configure(text=texte_resume)


# =========================
# Navigation
# =========================
def afficher_page_recherche():
    page_resultats.pack_forget()
    page_recherche.pack(fill="both", expand=True)
    app.update_idletasks()


def afficher_page_resultats():
    page_recherche.pack_forget()
    page_resultats.pack(fill="both", expand=True)
    app.update_idletasks()


def revenir_recherche():
    afficher_page_recherche()


# =========================
# Gestion panneau filtres
# =========================
def ouvrir_fermer_panneau_filtres():
    global panneau_filtres_ouvert

    if panneau_filtres_ouvert:
        cadre_filtres.grid_remove()
        panneau_filtres_ouvert = False
    else:
        cadre_filtres.grid(row=0, column=0, rowspan=2, sticky="ns")
        panneau_filtres_ouvert = True

def appliquer_filtres():
    global filtre_modalite_selectionne, filtre_zone_selectionne

    filtre_modalite_selectionne = recuperer_modalite_selectionnee()
    filtre_zone_selectionne = recuperer_zone_selectionnee()

    texte_filtres = []

    if filtre_modalite_selectionne is not None:
        texte_filtres.append(filtre_modalite_selectionne)

    if filtre_zone_selectionne is not None:
        texte_filtres.append(filtre_zone_selectionne)

    if len(texte_filtres) == 0:
        label_statut_import.configure(text="Aucun filtre appliqué")
    else:
        label_statut_import.configure(text="Filtres appliqués : " + " - ".join(texte_filtres))

    ouvrir_fermer_panneau_filtres()



# =========================
# Recherche
# =========================
# =========================
# Recherche
# =========================

# Variable globale pour gérer le délai de frappe (debounce)
timer_recherche = None

def actualiser_recherche_auto(event):
    """
    Déclenche une recherche automatique avec un délai pour ne pas faire ramer le PC.
    """
    global timer_recherche
    
    # Si l'utilisateur tape une nouvelle lettre, on annule le calcul précédent
    if timer_recherche is not None:
        app.after_cancel(timer_recherche)
        
    # On attend 500ms (0.5s) sans frappe avant de lancer la recherche
    timer_recherche = app.after(500, executer_recherche_inc)

def executer_recherche_inc():
    """
    Fonction qui exécute réellement la recherche incrémentale.
    """
    requete_texte = champ_url.get().strip()
    
    # On lance la recherche à partir de 3 caractères pour éviter de chercher "a" ou "b"
    if len(requete_texte) < 3:
        return

    construire_index_si_necessaire()
    
    if index_images:
        try:
            # CORRECTION : On utilise la fonction 'rechercher' classique qui accepte les critères
            resultats = rechercher(requete_texte, index_images, top_n=5, criteres=["Couleur", "Texture"])
            if resultats:
                afficher_resultats_reels(resultats)
        except Exception:
            pass # En mode incrémental, on ignore les erreurs pour ne pas bloquer la saisie de l'utilisateur


def lancer_recherche():
    global temps_recherche
    
    # Vérification de la source (URL ou Image importée)
    requete = champ_url.get().strip()
    target = requete if requete else chemin_image
    if not target:
        label_statut_import.configure(text="Veuillez importer une image ou saisir une recherche.", text_color="#8b0000")
        return
        
    construire_index_si_necessaire()
    
    try:
        # Récupération dynamique des critères cochés dans l'UI
        criteres_choisis = []
        if var_couleur.get(): criteres_choisis.append("Couleur")
        if var_texture.get(): criteres_choisis.append("Texture")
        if var_forme.get(): criteres_choisis.append("Forme")
        if var_luminosite.get(): criteres_choisis.append("Luminosité")
        
        if not criteres_choisis:
            label_statut_import.configure(text="Cochez au moins un critère (Couleur, etc.)", text_color="#8b0000")
            return
            
        n_results = int(combo_resultats.get())
        
        debut = time.time()
        resultats = rechercher(target, index_images, top_n=n_results, criteres=criteres_choisis)
        temps_recherche = time.time() - debut
        
        afficher_image_requete()
        afficher_resultats_reels(resultats)
        
        # ---> Synchronisation des cases à cocher <---
        var_resultat_couleur.set(var_couleur.get())
        var_resultat_texture.set(var_texture.get())
        var_resultat_forme.set(var_forme.get())
        var_resultat_luminosite.set(var_luminosite.get())
        
        afficher_page_resultats()
        
    except Exception as e:
        label_statut_import.configure(text=f"Erreur : {str(e)}", text_color="#8b0000")
def reinitialiser_resultats():
    global chemin_image, infos_image, temps_recherche, images_ctk_resultats
    global filtre_modalite_selectionne, filtre_zone_selectionne, panneau_filtres_ouvert

    chemin_image = None
    infos_image = None
    temps_recherche = None
    images_ctk_resultats = []

    filtre_modalite_selectionne = None
    filtre_zone_selectionne = None

    vider_selection_filtres()

    zone_image_requete.configure(image=None, text="Aperçu")

    for widget in grille_resultats.winfo_children():
        widget.destroy()

    label_resume.configure(text="")
    label_statut_import.configure(text="")
    champ_url.delete(0, "end")

    combo_resultats.set("10")

    var_couleur.set(True)
    var_texture.set(False)
    var_forme.set(False)
    var_luminosite.set(False)

    var_resultat_couleur.set(True)
    var_resultat_texture.set(False)
    var_resultat_forme.set(False)
    var_resultat_luminosite.set(False)

    if panneau_filtres_ouvert:
        cadre_filtres.grid_remove()
        panneau_filtres_ouvert = False

    cadre_contenu_recherche.grid_configure(padx=(40, 90))

    afficher_page_recherche()


# =========================
# Variables filtres
# =========================
var_radio = ctk.BooleanVar(value=False)
var_scanner = ctk.BooleanVar(value=False)
var_echo = ctk.BooleanVar(value=False)
var_irm = ctk.BooleanVar(value=False)

var_abdomen = ctk.BooleanVar(value=False)
var_autre_zone = ctk.BooleanVar(value=False)
var_dos_colone = ctk.BooleanVar(value=False)
var_membres = ctk.BooleanVar(value=False)
var_tete = ctk.BooleanVar(value=False)
var_thorax = ctk.BooleanVar(value=False)


# =========================
# Page recherche
# =========================
page_recherche = ctk.CTkFrame(app, fg_color="transparent")
page_recherche.grid_rowconfigure(1, weight=1)
page_recherche.grid_columnconfigure(0, weight=0, minsize=0)  # panneau filtres (largeur fixe)
page_recherche.grid_columnconfigure(1, weight=1)              # contenu principal

logo_ctk_image = None  # logo remplacé par icône

# =========================
# Header page recherche
# =========================
# Création du conteneur global pour l'en-tête de la page de recherche
cadre_entete_global = ctk.CTkFrame(page_recherche, fg_color="transparent")
# Positionnement de l'en-tête en haut de la grille avec des marges
cadre_entete_global.grid(row=0, column=1, sticky="ew", pady=(20, 10))

# Chargement et affichage du logo principal
_logo_img_recherche = _charger_logo_ctk(220, 80)
label_logo_recherche = ctk.CTkLabel(cadre_entete_global, image=_logo_img_recherche, text="")
label_logo_recherche.pack()

# Affichage du sous-titre descriptif sous le logo
label_sous_titre = ctk.CTkLabel(
    cadre_entete_global,
    text="Votre solution de recherche d’images médicales par le contenu.",
    font=("Segoe UI", 13),
    text_color="#7a6367",
    justify="center"
)
label_sous_titre.pack(pady=(4, 10))

# =========================
# Zone principale de la page recherche
# =========================
# Conteneur principal qui va accueillir les filtres et le bloc de recherche
zone_recherche = ctk.CTkFrame(page_recherche, fg_color="transparent")
zone_recherche.grid(row=1, column=1, sticky="nsew")
# Configuration de la grille pour permettre le redimensionnement dynamique
zone_recherche.grid_rowconfigure(0, weight=1)
zone_recherche.grid_columnconfigure(0, weight=1)

# =========================
# Panneau filtres gauche (colonne 0 de page_recherche)
# =========================
# Création du panneau latéral rétractable pour les filtres
cadre_filtres = ctk.CTkFrame(
    page_recherche,
    width=272,
    fg_color="#f0e8ea",
    corner_radius=0
)
# Empêche le cadre de se redimensionner automatiquement en fonction de son contenu
cadre_filtres.pack_propagate(False)

# Barre supérieure du panneau des filtres (contenant le bouton de fermeture)
barre_haut_filtres = ctk.CTkFrame(
    cadre_filtres,
    height=64,
    fg_color="#e8d8dc",
    corner_radius=0
)
barre_haut_filtres.pack(fill="x")
barre_haut_filtres.pack_propagate(False)

# Bouton stylisé pour fermer le panneau des filtres
bouton_fermer_filtres = ctk.CTkButton(
    barre_haut_filtres,
    text="←  Fermer",
    width=112,
    height=36,
    fg_color="#c09aa2",
    hover_color="#a98089",
    text_color="white",
    border_width=0,
    corner_radius=10,
    font=("Segoe UI", 13, "bold"),
    command=ouvrir_fermer_panneau_filtres
)
bouton_fermer_filtres.place(x=14, y=13)

# Icône "croix" alternative pour fermer les filtres
label_x_filtres = ctk.CTkLabel(
    barre_haut_filtres,
    text="×",
    font=("Segoe UI", 18, "bold"),
    text_color="#7a6367",
    cursor="hand2"
)
label_x_filtres.place(x=222, y=13)
# Liaison du clic sur la croix à la fonction de fermeture
label_x_filtres.bind("<Button-1>", lambda e: ouvrir_fermer_panneau_filtres())

# Conteneur pour le contenu défilant/statique des filtres
contenu_filtres = ctk.CTkFrame(cadre_filtres, fg_color="transparent")
contenu_filtres.pack(fill="both", expand=True, padx=14, pady=(8, 10))

# Titre de la section des filtres
label_titre_filtres = ctk.CTkLabel(
    contenu_filtres,
    text="Filtres",
    font=("Segoe UI", 15, "bold"),
    text_color="#3d2428"
)
label_titre_filtres.pack(anchor="w", pady=(0, 4))

# Séparateur visuel (ligne horizontale)
ligne_filtres_1 = ctk.CTkFrame(contenu_filtres, height=1, fg_color="#8c6f75")
ligne_filtres_1.pack(fill="x", pady=(0, 8))

# Sous-titre pour les modalités d'examen (Radio, Scanner, etc.)
label_type_examen = ctk.CTkLabel(
    contenu_filtres,
    text="Type d’examen",
    font=("Segoe UI", 13, "bold"),
    text_color="#1f1f1f"
)
label_type_examen.pack(anchor="w", pady=(0, 6))

# Définition des cases à cocher pour chaque type d'examen
case_radio = ctk.CTkCheckBox(
    contenu_filtres,
    text="Radio",
    variable=var_radio,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_modalite("Radio") if var_radio.get() else vider_selection_modalites()
)
case_radio.pack(anchor="w", pady=5)

case_scanner = ctk.CTkCheckBox(
    contenu_filtres,
    text="Scanner",
    variable=var_scanner,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_modalite("Scanner") if var_scanner.get() else vider_selection_modalites()
)
case_scanner.pack(anchor="w", pady=5)

case_echo = ctk.CTkCheckBox(
    contenu_filtres,
    text="Echo",
    variable=var_echo,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_modalite("Echo") if var_echo.get() else vider_selection_modalites()
)
case_echo.pack(anchor="w", pady=5)

case_irm = ctk.CTkCheckBox(
    contenu_filtres,
    text="IRM",
    variable=var_irm,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_modalite("IRM") if var_irm.get() else vider_selection_modalites()
)
case_irm.pack(anchor="w", pady=5)

# Deuxième séparateur visuel
ligne_filtres_2 = ctk.CTkFrame(contenu_filtres, height=1, fg_color="#8c6f75")
ligne_filtres_2.pack(fill="x", pady=(10, 10))

# Sous-titre pour les régions anatomiques
label_region = ctk.CTkLabel(
    contenu_filtres,
    text="Région anatomique",
    font=("Segoe UI", 13, "bold"),
    text_color="#5a3f44"
)
label_region.pack(anchor="w", pady=(0, 6))

# Définition des cases à cocher pour chaque région anatomique
case_tete = ctk.CTkCheckBox(
    contenu_filtres,
    text="Crâne / Tête",
    variable=var_tete,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_zone("Tete") if var_tete.get() else vider_selection_zones()
)
case_tete.pack(anchor="w", pady=5)

case_thorax = ctk.CTkCheckBox(
    contenu_filtres,
    text="Thorax",
    variable=var_thorax,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_zone("Thorax") if var_thorax.get() else vider_selection_zones()
)
case_thorax.pack(anchor="w", pady=5)

case_abdomen = ctk.CTkCheckBox(
    contenu_filtres,
    text="Abdomen",
    variable=var_abdomen,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_zone("Abdomen") if var_abdomen.get() else vider_selection_zones()
)
case_abdomen.pack(anchor="w", pady=5)

case_membres = ctk.CTkCheckBox(
    contenu_filtres,
    text="Membres",
    variable=var_membres,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_zone("Membres") if var_membres.get() else vider_selection_zones()
)
case_membres.pack(anchor="w", pady=5)

case_dos_colone = ctk.CTkCheckBox(
    contenu_filtres,
    text="Dos / Colonne",
    variable=var_dos_colone,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_zone("Dos_Colone") if var_dos_colone.get() else vider_selection_zones()
)
case_dos_colone.pack(anchor="w", pady=5)

case_autre_zone = ctk.CTkCheckBox(
    contenu_filtres,
    text="Autres",
    variable=var_autre_zone,
    checkbox_width=16,
    checkbox_height=16,
    command=lambda: choisir_zone("Autre_Zone") if var_autre_zone.get() else vider_selection_zones()
)
case_autre_zone.pack(anchor="w", pady=5)

# Troisième séparateur visuel
ligne_filtres_3 = ctk.CTkFrame(contenu_filtres, height=1, fg_color="#8c6f75")
ligne_filtres_3.pack(fill="x", pady=(10, 10))

# Bouton de validation pour appliquer la sélection des filtres
bouton_appliquer_filtres = ctk.CTkButton(
    contenu_filtres,
    text="Appliquer",
    width=200,
    height=38,
    fg_color="#b7929a",
    hover_color="#a07880",
    text_color="white",
    border_width=0,
    corner_radius=10,
    font=("Segoe UI", 13, "bold"),
    command=appliquer_filtres
)
bouton_appliquer_filtres.pack(anchor="center", pady=(0, 6))

# Le panneau des filtres est masqué au lancement de l'application
cadre_filtres.grid_remove()  # caché par défaut


# =========================
# Bloc central recherche
# =========================
# Cadre principal contenant l'interface de saisie et de configuration de recherche
cadre_contenu_recherche = ctk.CTkFrame(
    zone_recherche,
    width=1040,
    height=580,
    corner_radius=20,
    fg_color="#f8f2f3",
    border_width=1,
    border_color="#e0d0d3"
)
cadre_contenu_recherche.grid(row=0, column=0, pady=(10, 30))
cadre_contenu_recherche.grid_propagate(False)

# ---- Barre de recherche ----
# Conteneur pour les éléments du haut (Bouton filtre, champ URL, Bouton chercher)
barre_haut = ctk.CTkFrame(cadre_contenu_recherche, fg_color="transparent")
barre_haut.pack(pady=(44, 0), padx=50)

# Bouton permettant d'afficher ou masquer le panneau latéral des filtres
bouton_filtrer = ctk.CTkButton(
    barre_haut,
    text="⚙  Filtres",
    width=118,
    height=44,
    fg_color="#ede4e6",
    hover_color="#ddd0d3",
    text_color="#3d2428",
    border_width=1,
    border_color="#c0a8ae",
    corner_radius=10,
    font=("Segoe UI", 13),
    command=ouvrir_fermer_panneau_filtres
)
bouton_filtrer.pack(side="left", padx=(0, 8))

# Faux champ de texte arrondi encapsulant la vraie zone de saisie URL
cadre_barre_url = ctk.CTkFrame(
    barre_haut,
    width=600,
    height=44,
    fg_color="#ffffff",
    corner_radius=10,
    border_width=1,
    border_color="#d0b8be"
)
cadre_barre_url.pack(side="left", padx=(0, 8))
cadre_barre_url.pack_propagate(False)

# Icône loupe décorative dans la barre d'URL
label_icone_recherche = ctk.CTkLabel(
    cadre_barre_url,
    text="⌕",
    font=("Segoe UI", 15, "bold"),
    text_color="#b09498"
)
label_icone_recherche.pack(side="left", padx=(12, 0))

# Champ de saisie texte réel pour l'URL de l'image
champ_url = ctk.CTkEntry(
    cadre_barre_url,
    width=540,
    height=42,
    placeholder_text="Veuillez insérer l'URL de l'image ...",
    fg_color="transparent",
    border_width=0,
    text_color="#2b1f22",
    placeholder_text_color="#b09498",
    corner_radius=0,
    font=("Segoe UI", 12)
)
champ_url.pack(side="left")
champ_url.bind("<KeyRelease>", actualiser_recherche_auto)

# Bouton en forme de croix pour effacer rapidement le contenu du champ URL
label_fermer = ctk.CTkLabel(
    cadre_barre_url,
    text="×",
    font=("Segoe UI", 15, "bold"),
    text_color="#c0a8ac",
    cursor="hand2"
)
label_fermer.pack(side="left", padx=(0, 10))
# Liaison pour vider le champ à l'événement clic
label_fermer.bind("<Button-1>", lambda e: champ_url.delete(0, "end"))

# Bouton déclenchant le processus de recherche à partir de l'URL
bouton_ok = ctk.CTkButton(
    barre_haut,
    text="Rechercher",
    width=72,
    height=42,
    fg_color="#8c6470",
    hover_color="#7a5560",
    text_color="white",
    border_width=0,
    corner_radius=12,
    font=("Segoe UI", 13, "bold"),
    command=lancer_recherche
)
bouton_ok.pack(side="left")

# ---- Ligne ou + boutons import ----
# Conteneur pour les actions alternatives (Import local, Indexation, Métadonnées)
cadre_import = ctk.CTkFrame(cadre_contenu_recherche, fg_color="transparent")
cadre_import.pack(pady=(18, 0))

# Élément décoratif : ligne horizontale gauche
ligne_gauche = ctk.CTkFrame(cadre_import, width=100, height=1, fg_color="#c8a8ae")
ligne_gauche.pack(side="left", padx=(0, 14))

# Élément de séparation textuelle
label_ou = ctk.CTkLabel(
    cadre_import,
    text="ou",
    font=("Segoe UI", 13),
    text_color="#9e8589"
)
label_ou.pack(side="left", padx=(0, 14))

# Bouton pour sélectionner une image depuis l'explorateur de fichiers local
bouton_importer = ctk.CTkButton(
    cadre_import,
    text="📁  Importer une image",
    width=210,
    height=38,
    fg_color="#c9a8b0",
    hover_color="#b7929a",
    text_color="#fff8f9",
    border_width=0,
    corner_radius=14,
    font=("Segoe UI", 12),
    command=importer_image
)
bouton_importer.pack(side="left", padx=(0, 10))

# Bouton permettant d'ouvrir le gestionnaire d'indexation
bouton_indexer = ctk.CTkButton(
    cadre_import,
    text="🗂  Indexer des images",
    width=185,
    height=38,
    fg_color="#d4b8be",
    hover_color="#c0a0a8",
    text_color="#3d2428",
    border_width=1,
    border_color="#c8a8ae",
    corner_radius=14,
    font=("Segoe UI", 12),
    command=afficher_fenetre_indexation
)
bouton_indexer.pack(side="left", padx=(0, 10))

# Bouton pour visualiser les métadonnées (désactivé par défaut si aucune image)
bouton_metadonnees = ctk.CTkButton(
    cadre_import,
    text="i  Métadonnées",
    width=145,
    height=38,
    fg_color="#f0e8ea",
    hover_color="#e0d0d3",
    text_color="#7a6060",
    border_width=1,
    border_color="#c8b0b5",
    corner_radius=14,
    font=("Segoe UI", 12),
    command=afficher_fenetre_metadonnees,
    state="disabled"
)
bouton_metadonnees.pack(side="left", padx=(0, 18))

# Élément décoratif : ligne horizontale droite
ligne_droite = ctk.CTkFrame(cadre_import, width=100, height=1, fg_color="#c8a8ae")
ligne_droite.pack(side="left")

# ---- Statut import ----
# Label utilisé pour afficher des messages de statut (succès ou erreur d'import)
label_statut_import = ctk.CTkLabel(
    cadre_contenu_recherche,
    text="",
    font=("Segoe UI", 12),
    text_color="#8a6b70"
)
label_statut_import.pack(pady=(8, 0))

# ---- Criteres de comparaison ----
# Encadré pour la sélection des caractéristiques d'image à comparer
cadre_criteres = ctk.CTkFrame(
    cadre_contenu_recherche,
    width=760,
    height=108,
    corner_radius=12,
    fg_color="#ede4e6",
    border_width=1,
    border_color="#d8bfc3"
)
cadre_criteres.pack(pady=(14, 0))
cadre_criteres.pack_propagate(False)

# Titre de la section des critères
label_criteres = ctk.CTkLabel(
    cadre_criteres,
    text="Critères de comparaison",
    font=("Segoe UI", 11, "bold"),
    text_color="#7a5a5f"
)
label_criteres.pack(anchor="w", padx=22, pady=(14, 6))

# Conteneur aligné pour disposer les différentes checkboxes
cadre_cases = ctk.CTkFrame(cadre_criteres, fg_color="transparent")
cadre_cases.pack(anchor="w", padx=22)

<<<<<<< .mine
# Variables booléennes stockant l'état des critères de l'algorithme
var_couleur    = ctk.BooleanVar(value=True)
var_texture    = ctk.BooleanVar(value=True)
var_forme      = ctk.BooleanVar(value=False)
||||||| .r92
var_couleur    = ctk.BooleanVar(value=True)
var_texture    = ctk.BooleanVar(value=True)
var_forme      = ctk.BooleanVar(value=False)
=======
var_couleur    = ctk.BooleanVar(value=True)
var_texture    = ctk.BooleanVar(value=False)
var_forme      = ctk.BooleanVar(value=False)
>>>>>>> .r104
var_luminosite = ctk.BooleanVar(value=False)

# Dictionnaire de paramètres de style commun pour éviter la duplication de code
CB = dict(
    checkbox_width=18, checkbox_height=18,
    corner_radius=5, border_width=2,
    fg_color="#b7929a", hover_color="#a07880",
    border_color="#c8a8ae",
    text_color="#2b1f22",
    font=("Segoe UI", 13)
)

# Création des checkboxes en appliquant le style via kwargs (**CB)
case_couleur    = ctk.CTkCheckBox(cadre_cases, text="Couleur",    variable=var_couleur,    **CB)
case_texture    = ctk.CTkCheckBox(cadre_cases, text="Texture",    variable=var_texture,    **CB)
case_forme      = ctk.CTkCheckBox(cadre_cases, text="Forme",      variable=var_forme,      **CB)
case_luminosite = ctk.CTkCheckBox(cadre_cases, text="Luminosité", variable=var_luminosite, **CB)

# Disposition en grille horizontale des critères de comparaison
case_couleur.grid   (row=0, column=0, padx=(0, 36), pady=4)
case_texture.grid   (row=0, column=1, padx=(0, 36), pady=4)
case_forme.grid     (row=0, column=2, padx=(0, 36), pady=4)
case_luminosite.grid(row=0, column=3, padx=(0,  0), pady=4)

# ---- Pied de page ----
# Conteneur pour le bas de l'interface de recherche
cadre_bas = ctk.CTkFrame(cadre_contenu_recherche, fg_color="transparent")
cadre_bas.pack(fill="x", padx=60, pady=(22, 28))

# Conteneur aligné à gauche pour le choix du nombre de résultats
cadre_bas_gauche = ctk.CTkFrame(cadre_bas, fg_color="transparent")
cadre_bas_gauche.pack(side="left")

label_nb_resultats = ctk.CTkLabel(
    cadre_bas_gauche,
    text="Nombre de résultats :",
    font=("Segoe UI", 13),
    text_color="#5a4548"
)
label_nb_resultats.pack(side="left", padx=(0, 10))

# Menu déroulant pour limiter le nombre d'images retournées
combo_resultats = ctk.CTkComboBox(
    cadre_bas_gauche,
    values=["5", "10", "20"],
    width=120,
    height=40,
    corner_radius=12,
    fg_color="#f0e8ea",
    button_color="#c8a8ae",
    button_hover_color="#b89098",
    text_color="#2b1f22",
    dropdown_fg_color="#f5eeef",
    dropdown_text_color="#2b1f22",
    border_color="#d4b8be",
    font=("Segoe UI", 13)
)
combo_resultats.set("10")
combo_resultats.pack(side="left")

# Bouton de validation final (Call to Action) pour démarrer l'algorithme
bouton_recherche = ctk.CTkButton(
    cadre_bas,
    text="Lancer la recherche  →",
    width=250,
    height=46,
    fg_color="#8c6470",
    hover_color="#7a5560",
    text_color="white",
    border_width=0,
    corner_radius=12,
    font=("Segoe UI", 14, "bold"),
    command=lancer_recherche
)
bouton_recherche.pack(side="right")


# =========================
# Page résultats
# =========================
# Création du conteneur parent pour l'affichage des résultats
page_resultats = ctk.CTkFrame(app, fg_color="transparent")

# Bandeau supérieur de la page de résultats
bandeau_resultats = ctk.CTkFrame(
    page_resultats,
    height=80,
    corner_radius=0,
    fg_color="#d4bfc4"
)
bandeau_resultats.pack(fill="x", padx=0, pady=(0, 0))
bandeau_resultats.pack_propagate(False)

# Affichage d'une version réduite du logo dans le bandeau
_logo_img_resultats = _charger_logo_ctk(200, 72)
label_logo_resultats = ctk.CTkLabel(bandeau_resultats, image=_logo_img_resultats, text="")
label_logo_resultats.pack(expand=True)

# Conteneur qui englobe la sidebar gauche et la vue grille droite
cadre_resultats = ctk.CTkFrame(
    page_resultats,
    corner_radius=0,
    fg_color="transparent"
)
cadre_resultats.pack(fill="both", expand=True)

# Panneau latéral récapitulatif (image requête, filtres, critères)
panneau_gauche = ctk.CTkFrame(
    cadre_resultats,
    width=310,
    corner_radius=0,
    fg_color="#f2e8ea"
)
panneau_gauche.pack(side="left", fill="y")
panneau_gauche.pack_propagate(False)

# Section d'aperçu de l'image qui a servi à la recherche
label_titre_requete = ctk.CTkLabel(
    panneau_gauche,
    text="Image requête",
    font=("Segoe UI", 15, "bold"),
    text_color="#2b1f22"
)
label_titre_requete.pack(anchor="w", padx=24, pady=(24, 10))

zone_image_requete = ctk.CTkLabel(
    panneau_gauche,
    text="Aperçu",
    width=200,
    height=180,
    corner_radius=0,
    fg_color="transparent",
    text_color="#4a3a3f",
    font=("Segoe UI", 11)
)
zone_image_requete.pack(pady=(0, 10))

# Section récapitulative des filtres d'anatomie/modalité actifs
label_filtres_resultats = ctk.CTkLabel(
    panneau_gauche,
    text="Filtres appliqués :",
    font=("Segoe UI", 13, "bold"),
    text_color="#2b1f22"
)
label_filtres_resultats.pack(anchor="w", padx=24, pady=(0, 4))

label_resume_filtres = ctk.CTkLabel(
    panneau_gauche,
    text="Aucun filtre",
    font=("Segoe UI", 12),
    text_color="#7a6367",
    justify="left"
)
label_resume_filtres.pack(anchor="w", padx=24, pady=(0, 10))

# Section récapitulative (et modifiable) des critères de l'algorithme
label_criteres_resultats = ctk.CTkLabel(
    panneau_gauche,
    text="Critères de comparaison :",
    font=("Segoe UI", 13, "bold"),
    text_color="#2b1f22"
)
label_criteres_resultats.pack(anchor="w", padx=24, pady=(0, 4))

# Variables indépendantes pour la page résultat
var_resultat_couleur = ctk.BooleanVar(value=True)
var_resultat_texture = ctk.BooleanVar(value=False)
var_resultat_forme = ctk.BooleanVar(value=False)
var_resultat_luminosite = ctk.BooleanVar(value=False)

# Style pour les checkboxes du panneau de résultats
CB_RES = dict(
    checkbox_width=18, checkbox_height=18,
    corner_radius=5, border_width=2,
    fg_color="#b7929a", hover_color="#a07880",
    border_color="#c8a8ae",
    text_color="#2b1f22",
    font=("Segoe UI", 13)
)

case_resultat_couleur    = ctk.CTkCheckBox(panneau_gauche, text="Couleur",    variable=var_resultat_couleur,    **CB_RES)
case_resultat_texture    = ctk.CTkCheckBox(panneau_gauche, text="Texture",    variable=var_resultat_texture,    **CB_RES)
case_resultat_forme      = ctk.CTkCheckBox(panneau_gauche, text="Forme",      variable=var_resultat_forme,      **CB_RES)
case_resultat_luminosite = ctk.CTkCheckBox(panneau_gauche, text="Luminosité", variable=var_resultat_luminosite, **CB_RES)

# Positionnement vertical des critères
case_resultat_couleur.pack(anchor="w", padx=24, pady=3)
case_resultat_texture.pack(anchor="w", padx=24, pady=3)
case_resultat_forme.pack(anchor="w", padx=24, pady=3)
case_resultat_luminosite.pack(anchor="w", padx=24, pady=3)

# Espaceur flexible pour pousser le bouton vers le bas
# (Permet au bouton de retour de rester ancré en bas de l'écran)
cadre_spacer_retour = ctk.CTkFrame(panneau_gauche, fg_color="transparent")
cadre_spacer_retour.pack(fill="both", expand=True)

# Bouton de navigation pour revenir à la vue précédente
bouton_retour = ctk.CTkButton(
    panneau_gauche,
    text="← Modifier la recherche",
    width=220,
    height=40,
    fg_color="#8c6470",
    hover_color="#7a5560",
    text_color="white",
    border_width=0,
    corner_radius=10,
    font=("Segoe UI", 12, "bold"),
    command=revenir_recherche
)
bouton_retour.pack(anchor="center", pady=(0, 24))

# Espace principal d'affichage des images correspondantes
panneau_droite = ctk.CTkFrame(
    cadre_resultats,
    corner_radius=0,
    fg_color="#ede0e3"
)
panneau_droite.pack(side="left", fill="both", expand=True)
panneau_droite.pack_propagate(False)

# En-tête de la zone de résultats
cadre_haut_droite = ctk.CTkFrame(panneau_droite, fg_color="transparent")
cadre_haut_droite.pack(fill="x", padx=24, pady=(14, 4))

# Bloc pour les textes de titre
bloc_titres = ctk.CTkFrame(cadre_haut_droite, fg_color="transparent")
bloc_titres.pack(side="left", fill="x", expand=True)

label_titre_resultats = ctk.CTkLabel(
    bloc_titres,
    text="Résultats de recherche",
    font=("Segoe UI", 15, "bold"),
    text_color="#2b1f22"
)
label_titre_resultats.pack(anchor="w", pady=(2, 0))

label_sous_titre_resultats = ctk.CTkLabel(
    bloc_titres,
    text="Images similaires à votre requête",
    font=("Segoe UI", 11),
    text_color="#9a8085"
)
label_sous_titre_resultats.pack(anchor="w")

# Encadré pour les boutons d'actions contextuelles (en haut à droite)
cadre_boutons_haut = ctk.CTkFrame(cadre_haut_droite, fg_color="transparent")
cadre_boutons_haut.pack(side="right")

# Raccourci pour retourner modifier les filtres depuis la page résultat
bouton_modifier_filtres = ctk.CTkButton(
    cadre_boutons_haut,
    text="Modifier les filtres",
    width=155,
    height=34,
    fg_color="#c9b0b5",
    hover_color="#b7929a",
    text_color="#2b1f22",
    border_width=0,
    corner_radius=6,
    font=("Segoe UI", 12),
    command=revenir_recherche
)
bouton_modifier_filtres.pack(side="left", padx=(0, 8))

# Bouton permettant de vider le résultat actuel
bouton_reinitialiser = ctk.CTkButton(
    cadre_boutons_haut,
    text="Réinitialiser",
    width=130,
    height=34,
    fg_color="transparent",
    hover_color="#d4c0c4",
    text_color="#5a4548",
    border_width=1,
    border_color="#c0a8ac",
    corner_radius=6,
    font=("Segoe UI", 12),
    command=reinitialiser_resultats
)
bouton_reinitialiser.pack(side="left")

# La zone où les vignettes des images trouvées seront injectées
grille_resultats = ctk.CTkFrame(
    panneau_droite,
    fg_color="transparent"
)
grille_resultats.pack(anchor="w", padx=20, pady=(4, 0))

# Barre d'état en bas de la page résultats
cadre_bas_droite = ctk.CTkFrame(
    panneau_droite,
    fg_color="#d8c8cc",
    height=54,
    corner_radius=0
)
cadre_bas_droite.pack(fill="x", side="bottom", padx=0, pady=0)
cadre_bas_droite.pack_propagate(False)

# Icône cercle vert + texte résumé
# Indique le bon déroulement de la recherche ou des infos d'exécution
cadre_resume = ctk.CTkFrame(cadre_bas_droite, fg_color="transparent")
cadre_resume.pack(side="left", padx=24, pady=0, fill="y")

label_icone_ok = ctk.CTkLabel(
    cadre_resume,
    text="✔",
    width=26,
    height=26,
    corner_radius=13,
    fg_color="#4caf50",
    text_color="white",
    font=("Segoe UI", 11, "bold")
)
label_icone_ok.pack(side="left", padx=(0, 10))

label_resume = ctk.CTkLabel(
    cadre_resume,
    text="",
    font=("Segoe UI", 12),
    text_color="#4a3a3f"
)
label_resume.pack(side="left")

# Permet de charger la page suivante si les résultats dépassent la limite


bouton_plus_resultats.pack(side="right", padx=20)

bouton_plus_resultats = ctk.CTkButton(
    cadre_bas_droite,
    text="Voir plus  →",
    width=140,
    height=32,
    fg_color="#8c6470",
    hover_color="#7a5560",
    text_color="white",
    border_width=0,
    corner_radius=6,
    font=("Segoe UI", 12, "bold")
)
bouton_plus_resultats.pack(side="right", padx=20)
=======
>>>>>>> .r104

# =========================
# Mise à jour affichage filtres résultats
# =========================
def mettre_a_jour_resume_filtres_resultats():
    # Fonction lisant l'état des filtres sélectionnés 
    # pour mettre à jour le label texte dans la barre latérale des résultats
    texte = []

    if filtre_modalite_selectionne is not None:
        texte.append(filtre_modalite_selectionne)

    if filtre_zone_selectionne is not None:
        texte.append(filtre_zone_selectionne)

    if len(texte) == 0:
        label_resume_filtres.configure(text="Aucun filtre")
    else:
        label_resume_filtres.configure(text=" - ".join(texte))


# =========================
# Surcharge légère de recherche
# =========================
# Sauvegarde de la référence d'origine de la fonction si besoin de rollback
ancienne_afficher_page_resultats = afficher_page_resultats

def afficher_page_resultats():
    # Fonction déclenchée lors de la transition Vue Recherche -> Vue Résultat
    # Met à jour les résumés, masque le conteneur parent 1 et affiche le conteneur parent 2
    mettre_a_jour_resume_filtres_resultats()
    page_recherche.pack_forget()
    page_resultats.pack(fill="both", expand=True)
    app.update_idletasks()


# =========================
# Affichage initial
# =========================
# Lancement de la première vue et exécution de la boucle principale de Tkinter
afficher_page_recherche()
app.mainloop()