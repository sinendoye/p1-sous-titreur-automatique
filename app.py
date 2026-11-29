"""Interface de démonstration Gradio : une vidéo entre, une vidéo sous-titrée sort.

Lancement depuis la racine du dépôt :  python app.py
"""
import gradio as gr

from src.pipeline import executer_pipeline

MENTION_IA = (
    "Sous-titres générés automatiquement par IA, pouvant contenir des erreurs. "
    "Ils doivent être relus avant publication."
)


def sous_titrer(chemin_video, taille_modele):
    """Fonction appelée par l'interface quand on clique sur « Submit »."""
    if chemin_video is None:
        raise gr.Error("Veuillez envoyer une vidéo.")

    try:
        resultat = executer_pipeline(chemin_video, taille_modele)
    except ValueError as erreur:
        # Vidéo sans parole ou sans piste audio : message lisible dans l'interface
        raise gr.Error(str(erreur))

    resume = (
        f"{resultat['nb_segments']} segments transcrits en "
        f"{resultat['duree_transcription']} s avec le modèle {taille_modele}. "
        f"Règle 42 caractères / 2 lignes : "
        f"{'respectée' if resultat['srt_valide'] else 'NON respectée'}."
    )
    return resultat["video"], resultat["srt"], resume


demo = gr.Interface(
    fn=sous_titrer,
    inputs=[
        gr.Video(label="Vidéo en français"),
        gr.Dropdown(["small", "medium"], value="small", label="Taille du modèle Whisper"),
    ],
    outputs=[
        gr.Video(label="Vidéo sous-titrée"),
        gr.File(label="Fichier SRT"),
        gr.Textbox(label="Résumé du traitement"),
    ],
    title="Sous-titreur automatique",
    description=MENTION_IA,
    flagging_mode="never",
)


if __name__ == "__main__":
    # share=True crée un lien public, valable tant que le programme tourne
    demo.launch(share=True)
