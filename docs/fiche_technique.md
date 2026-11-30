# Fiche technique · P1 Sous-titreur automatique

**Groupe :** Sine Ndoye Seck, Aminata, Adama · **Date :** 29 novembre 2026
**Dépôt :** https://github.com/sinendoye/p1-sous-titreur-automatique

Une vidéo en français entre, la même vidéo sort avec des sous-titres incrustés :
vidéo → ffmpeg (son 16 kHz) → faster-whisper + VAD → fichier SRT → ffmpeg → vidéo sous-titrée.
*Sous-titres générés automatiquement par IA, à relire avant publication.*

## 1. Choix d'outils justifiés

| Outil | Pourquoi | Alternative écartée |
|-------|----------|---------------------|
| faster-whisper | Plus rapide et moins gourmand en mémoire que Whisper d'origine, VAD intégré | Whisper d'OpenAI : plus lent, pas de VAD intégré |
| VAD | Écarte silences et musique, où Whisper invente du texte | Transcrire tout l'audio |
| ffmpeg | Outil standard pour extraire le son et graver les sous-titres | Bibliothèques Python de montage, plus lentes |
| SRT | Format texte lu par tous les lecteurs vidéo | VTT, ASS : moins universels |
| scipy | Lecture du WAV, contourne un conflit de versions entre faster-whisper et PyAV | Lecture par PyAV |
| jiwer | Calcul standard du WER, avec le détail des erreurs | Calcul écrit à la main |
| Gradio | Interface web partageable en quelques lignes | Application web complète |
| Colab (GPU T4) | Imposé, gratuit, GPU disponible | Processeur seul : environ 10 fois plus lent |

**Modèles comparés : `small` et `medium`.** `small` est rapide et déjà correct en français ;
`medium` est trois fois plus gros. La question posée : le gain de qualité vaut-il le temps
de calcul en plus ?

## 2. Mesures obtenues

**WER et temps de calcul**, extrait de 2 minutes corrigé à la main, jamais utilisé pour régler le système :

| Modèle | WER (%) | Temps de calcul (s) | Durée audio (s) | Facteur temps réel |
|--------|---------|---------------------|-----------------|--------------------|
| small  | à compléter | à compléter | 120 | à compléter |
| medium | à compléter | à compléter | 120 | à compléter |

Règles de la référence : nombres en lettres, hésitations non transcrites, sigles en majuscules ;
minuscules et ponctuation retirées avant le calcul, pour les deux textes.

**Mesure préliminaire** (vidéo de 40 s, GPU T4) : `small` 1,62 s (facteur 0,040), `medium` 3,32 s (facteur 0,081).
Sur processeur seul, `small` met 17,4 s pour la même vidéo (facteur 0,43).

- **Règle 42 caractères / 2 lignes :** 0 erreur au vérificateur sur les fichiers SRT produits.
- **Vidéo de 5 minutes :** temps total du pipeline : à compléter.
- **Piège du VAD :** sans VAD, à compléter segments (dont à compléter inventés) ; avec VAD, à compléter.

## 3. Limites constatées

- **Noms propres et institutions locales mal reconnus**, même avec `medium` : « Sine Ndoye Seck »
  devient « Synda Esek » ; « École du Code Sonatel Académie » devient « École du Côte de
  Sonatelle Académie ».
- **Découpage des lignes au nombre de caractères**, pas aux pauses de la parole : une phrase
  peut être coupée à un endroit peu naturel.
- **Français uniquement** : la langue est fixée, un passage en wolof ou en anglais sera mal transcrit.
- **Dépendance au GPU de Colab** : sans GPU, le traitement est environ 10 fois plus lent ; la
  session Colab s'efface après une pause.
- **Incrustation définitive** : les sous-titres gravés ne peuvent plus être désactivés ni corrigés
  sans repartir du fichier SRT.

**Éthique et sources.** Vidéos tournées par le groupe, avec l'accord écrit des personnes filmées
(à compléter : nom, date). Aucune vidéo protégée par des droits n'est utilisée ni déposée sur GitHub.
