# Sous-titreur automatique (Projet P1 · IA Voix et Vidéo · ODC)

Transformer une vidéo en français en vidéo sous-titrée, automatiquement :
extraction du son, transcription avec faster-whisper et VAD, fichier SRT, incrustation avec ffmpeg.

> **Sous-titres générés automatiquement par IA, pouvant contenir des erreurs.**
> Ils doivent être relus avant toute publication.

## Objectif

Beaucoup de vidéos de formation sont publiées sans sous-titres. Elles sont inaccessibles aux
personnes sourdes ou malentendantes, et à celles qui regardent sans le son.

**Utilisateur visé :** une personne ou un organisme qui publie des vidéos de formation et veut
les rendre accessibles sans retaper les sous-titres à la main.

## Schéma du pipeline

```mermaid
flowchart LR
    A[Vidéo source<br/>mp4] --> B[Extraction du son<br/>ffmpeg · WAV mono 16 kHz]
    B --> C[Transcription<br/>faster-whisper + VAD]
    C --> D[Fichier SRT<br/>42 caractères · 2 lignes]
    D --> E[Incrustation<br/>ffmpeg]
    E --> F[Vidéo sous-titrée<br/>mp4]
    D --> G[Vérification du SRT]
```

| Étape | Fonction | Fichier |
|-------|----------|---------|
| Extraction du son | `extraire_audio(chemin_video, chemin_audio)` | `src/transcription.py` |
| Transcription | `transcrire(chemin_audio, taille_modele)` | `src/transcription.py` |
| Fichier SRT | `segments_vers_srt(segments, chemin_srt)` | `src/sous_titres.py` |
| Vérification 42/2 | `verifier_srt(chemin_srt)` | `src/sous_titres.py` |
| Incrustation | `incruster_sous_titres(chemin_video, chemin_srt, chemin_sortie)` | `src/sous_titres.py` |
| Tout enchaîner | `executer_pipeline(chemin_video, taille_modele)` | `src/pipeline.py` |
| Mesure du WER | `calculer_wer(reference, hypothese)`, `comparer_modeles(...)` | `src/mesure.py` |
| Interface de démonstration | `demo` (Gradio) | `app.py` |

Les modules s'échangent des **segments**, une liste de dictionnaires (temps en secondes) :

```python
[{"start": 1.33, "end": 4.33, "text": "Bonjour à tous, ..."}, ...]
```

## État d'avancement

| Élément | État |
|---------|------|
| Extraction du son (ffmpeg, WAV mono 16 kHz) | Fait |
| Transcription faster-whisper en français, VAD activé, repli automatique sur CPU | Fait |
| Comparaison du temps de calcul `small` / `medium` | Fait, sur une vidéo de 40 s |
| Fichier SRT conforme (42 caractères, 2 lignes) et vérificateur | Fait |
| Incrustation des sous-titres dans la vidéo | Fait |
| Pipeline complet en une fonction, message clair si la vidéo ne contient pas de parole | Fait |
| Calcul du WER et comparaison de deux modèles (`src/mesure.py`) | Code fait, mesure à lancer |
| Comparaison avec / sans VAD (`transcrire(..., vad=False)`) | Code fait, démonstration à lancer |
| Interface Gradio (`app.py`) | Fait |
| Vidéo de 5 minutes sous-titrée | À faire |
| Référence de 2 minutes corrigée à la main | À faire |
| Vidéo de démonstration de 2 minutes | À faire |
| Fiche technique (`docs/fiche_technique.md`) | Rédigée, mesures à compléter |

## Installation

### Google Colab (recommandé)

1. Activer le GPU : **Exécution → Modifier le type d'exécution → GPU T4**.
2. Cloner le dépôt et installer les bibliothèques :

```python
!git clone https://github.com/sinendoye/p1-sous-titreur-automatique.git
%cd p1-sous-titreur-automatique
!pip install -q -r requirements.txt
```

ffmpeg est déjà installé sur Colab.

### En local (Windows, Linux, macOS)

Il faut Python 3 et [ffmpeg](https://ffmpeg.org/download.html) accessible dans le `PATH`.

```bash
git clone https://github.com/sinendoye/p1-sous-titreur-automatique.git
cd p1-sous-titreur-automatique
python -m venv .venv
.venv\Scripts\activate          # Linux / macOS : source .venv/bin/activate
pip install -r requirements.txt
```

Sans GPU compatible, la transcription bascule automatiquement sur le processeur (plus lent :
préférer le modèle `small`).

## Utilisation

Les commandes se lancent depuis la racine du dépôt.

### Pipeline complet : une vidéo entre, une vidéo sous-titrée sort

```python
from src.pipeline import executer_pipeline

resultat = executer_pipeline("/content/ma_video.mp4", "small")   # ou "medium"
print(resultat)
```

Les fichiers sont créés dans `outputs/` :

| Fichier | Contenu |
|---------|---------|
| `ma_video.wav` | Son extrait |
| `ma_video.srt` | Sous-titres |
| `ma_video_sous_titree.mp4` | Vidéo avec sous-titres incrustés |

La fonction renvoie un dictionnaire : `video`, `srt`, `duree_transcription` (secondes),
`nb_segments`. Elle affiche aussi le résultat du vérificateur de SRT.

### Étape par étape

```python
from src.transcription import precharger_libs_cuda12, transcrire_video
from src.sous_titres import segments_vers_srt, verifier_srt, incruster_sous_titres

precharger_libs_cuda12()        # sur Colab : évite l'erreur « libcublas.so.12 is not found »

segments, duree = transcrire_video("/content/ma_video.mp4", "small")
segments_vers_srt(segments, "outputs/ma_video.srt")
verifier_srt("outputs/ma_video.srt")
incruster_sous_titres("/content/ma_video.mp4", "outputs/ma_video.srt",
                      "outputs/ma_video_sous_titree.mp4")
```

### Tester les sous-titres sans relancer Whisper

Des segments déjà transcrits sont fournis dans `outputs/` :

```python
import json
from src.sous_titres import segments_vers_srt, verifier_srt

with open("outputs/segments_small.json", encoding="utf-8") as f:
    segments = json.load(f)

segments_vers_srt(segments, "outputs/essai.srt")
verifier_srt("outputs/essai.srt")
```

### Interface de démonstration (Gradio)

Dans Colab, après l'installation :

```python
from app import demo
demo.launch(share=True, debug=True)
```

En local : `python app.py`. Un lien public `https://....gradio.live` s'affiche ; il fonctionne
tant que le programme tourne. On envoie une vidéo, on choisit la taille du modèle, on récupère
la vidéo sous-titrée et le fichier SRT. Une vidéo sans parole donne le message
« Aucune parole détectée dans cette vidéo. »

### Mesurer le WER

Le notebook `notebooks/03_mesure_et_demo.ipynb` guide toute la mesure. En résumé :

```python
from src.mesure import extraire_extrait, comparer_modeles

audio = extraire_extrait("/content/video_mesure.mp4", "/content/audio_2min.wav", debut=0, duree=120)
reference = open("data/reference/reference_2min.txt", encoding="utf-8").read()

for r in comparer_modeles(audio, reference, tailles=("small", "medium")):
    print(r["modele"], r["wer"], "%", r["temps_calcul_s"], "s")
```

La référence est le texte correct de l'extrait, écrit à la main en écoutant l'audio. Avant le
calcul, les deux textes sont mis en minuscules et leur ponctuation est retirée.

### Montrer le piège du VAD

```python
from src.transcription import transcrire

sans_vad, _ = transcrire("/content/audio_piege.wav", "small", vad=False)
avec_vad, _ = transcrire("/content/audio_piege.wav", "small", vad=True)
```

Sans VAD, Whisper peut inventer du texte pendant les silences et la musique. Le pipeline et
l'interface utilisent toujours le VAD.

## Comment sont fabriqués les sous-titres

- Chaque segment est coupé en lignes de 42 caractères au plus, sans couper les mots.
- Les lignes sont regroupées deux par deux : un sous-titre a donc 2 lignes au plus.
- Un segment trop long donne plusieurs sous-titres ; sa durée est partagée entre eux au
  prorata du nombre de caractères.
- `verifier_srt` relit le fichier et signale toute ligne de plus de 42 caractères ou tout
  bloc de plus de 2 lignes.

Exemple produit (`outputs/sous_titres_small.srt`) :

```
1
00:00:01,330 --> 00:00:04,670
Bonjour à tous, j'espère que vous allez
bien, donc mon nom, c'est Sine Ndoye Seck,
```

## Résultats

Temps de calcul mesuré sur une vidéo de test de 40 secondes, GPU T4 de Colab :

| Modèle | Temps de calcul (s) | Facteur temps réel | Segments |
|--------|---------------------|--------------------|----------|
| small  | 1,62 | 0,040 | 9 |
| medium | 3,32 | 0,081 | 5 |

Facteur temps réel = temps de calcul / durée de l'audio.

Les deux fichiers d'exemple `outputs/sous_titres_small.srt` et `outputs/sous_titres_medium.srt`
passent le vérificateur sans erreur.

Le WER (taux d'erreur sur les mots) n'est pas encore mesuré : il le sera sur 2 minutes
corrigées à la main, pour `small` et `medium`.

## Limites constatées

- **Noms propres et institutions locales mal reconnus**, même avec `medium` : « Sine Ndoye
  Seck » devient « Synda Esek » (`small`) ou « Cyndole Sek » (`medium`) ; « École du Code
  Sonatel Académie » devient « École du Côte de Sonatelle Académie ».
- Le paramètre `vocabulaire` de `transcrire` permet de fournir ces noms au modèle pour les
  corriger. Il ne doit pas être utilisé sur l'extrait qui sert à mesurer le WER.
- Les mesures actuelles portent sur une seule vidéo de 40 secondes.
- L'incrustation ré-encode la vidéo : le temps de traitement augmente avec sa durée.

## Sources des données

| Vidéo | Durée | Origine | Licence / accord |
|-------|-------|---------|------------------|
| Vidéo de test | 40 s | Tournée par le groupe | Accord de la personne filmée : à ajouter |
| Vidéo principale | 5 min | À ajouter | À ajouter |

Les vidéos et les fichiers audio ne sont pas déposés sur GitHub (exclus par le `.gitignore`).

## Structure du dépôt

```
p1-sous-titreur-automatique/
  README.md
  requirements.txt
  src/
    transcription.py      extraction du son, transcription faster-whisper + VAD
    sous_titres.py        fichier SRT, vérificateur, incrustation ffmpeg
    pipeline.py           enchaînement complet
    mesure.py             WER et comparaison de modèles
  app.py                  interface de démonstration Gradio
  notebooks/
    01_transcriptions.ipynb   mise au point de la transcription et comparaison small / medium
    02_pipeline_complet.ipynb pipeline complet étape par étape (Colab)
    03_mesure_et_demo.ipynb   WER, piège du VAD, interface Gradio (Colab)
  data/
    videos/               vidéos (non versionnées)
    reference/            transcription de référence corrigée à la main
  outputs/                segments JSON et SRT d'exemple
  docs/                   fiche technique, résultats
```

## Outils

| Outil | Rôle |
|-------|------|
| ffmpeg | Extraction du son et incrustation des sous-titres |
| faster-whisper | Transcription, avec filtre VAD intégré |
| scipy | Lecture du WAV (contourne un conflit de versions entre faster-whisper et PyAV) |
| nvidia-cublas-cu12, nvidia-cudnn-cu12 | Bibliothèques CUDA 12 attendues par faster-whisper sur Colab |
| jiwer | Calcul du WER |
| gradio | Interface de démonstration |

## Équipe

| Rôle | Membre |
|------|--------|
| Dépôt et transcription | Sine Ndoye Seck (`sinendoye`) |
| Sous-titres et incrustation | Aminata (`binetouwahab`) |
| Mesure, démo et livrables | Adama (`Damstat`) |
