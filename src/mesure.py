"""Module 3 — Mesure de la qualité : WER et temps de calcul.

WER (Word Error Rate) = (substitutions + suppressions + insertions) / mots de la référence.
La référence est le texte correct, écrit à la main en écoutant l'audio.
"""
import re
import shutil
import subprocess

import jiwer

from src.transcription import charger_audio, transcrire


def extraire_extrait(chemin_video, chemin_audio, debut=0, duree=120):
    """Extrait un passage de la vidéo en WAV mono 16 kHz (par défaut les 2 premières minutes).

    La référence et la transcription portent ainsi exactement sur le même passage.
    """
    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError("FFmpeg n'est pas installé ou accessible.")

    commande = [
        "ffmpeg", "-y",
        "-ss", str(debut), "-t", str(duree),
        "-i", str(chemin_video),
        "-vn", "-ac", "1", "-ar", "16000",
        str(chemin_audio),
    ]
    subprocess.run(commande, check=True, capture_output=True)
    return chemin_audio


def texte_des_segments(segments):
    """Colle les textes des segments en un seul texte."""
    return " ".join(s["text"] for s in segments)


def normaliser(texte):
    """Met le texte en minuscules et retire la ponctuation et les apostrophes.

    La référence et la transcription passent par la même fonction :
    sinon une virgule ou une majuscule compterait comme une erreur.
    """
    texte = texte.lower()
    texte = texte.replace("œ", "oe")
    texte = re.sub(r"[^\w\s]", " ", texte)
    return " ".join(texte.split())


def detail_wer(reference, hypothese):
    """Renvoie le WER en % et le détail des erreurs."""
    mesure = jiwer.process_words(normaliser(reference), normaliser(hypothese))
    return {
        "wer": round(100 * mesure.wer, 1),
        "substitutions": mesure.substitutions,
        "suppressions": mesure.deletions,
        "insertions": mesure.insertions,
        "mots_reference": mesure.hits + mesure.substitutions + mesure.deletions,
    }


def calculer_wer(reference, hypothese):
    """Renvoie le WER en % entre le texte de référence et la transcription."""
    return detail_wer(reference, hypothese)["wer"]


def comparer_modeles(chemin_audio, reference, tailles=("small", "medium")):
    """Mesure le WER et le temps de calcul de plusieurs tailles de modèle sur le même audio.

    Renvoie une liste de dictionnaires, un par modèle.
    """
    duree_audio = len(charger_audio(chemin_audio)) / 16000
    resultats = []

    for taille in tailles:
        transcrire(chemin_audio, taille)                    # 1er passage : charge le modèle
        segments, temps = transcrire(chemin_audio, taille)  # 2e passage : temps mesuré

        hypothese = texte_des_segments(segments)
        ligne = {"modele": taille}
        ligne.update(detail_wer(reference, hypothese))
        ligne["temps_calcul_s"] = temps
        ligne["duree_audio_s"] = round(duree_audio, 1)
        ligne["facteur_temps_reel"] = round(temps / duree_audio, 3)
        ligne["transcription"] = hypothese
        resultats.append(ligne)

    return resultats
