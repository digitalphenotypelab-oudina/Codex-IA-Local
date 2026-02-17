import fitz  # PyMuPDF
from docx import Document
from docx.shared import Pt
import ollama
import os

# Structure de recherche préconisée (Neurosciences)
STRUCTURE_CODEX = {
    "1. Ontologie et Phénotypage": ["Définitions", "Épidémiologie", "Évaluation"],
    "2. Neurobiologie": ["Anatomie", "Connectivité", "Neurochimie"],
    "3. Cognition": ["Interoception", "Théorie de l'Esprit", "Régulation"],
    "4. Interventions": ["Pharmacologie", "TCC", "Neurostimulation"],
    "5. Limites et Discussions": ["Biais", "Débats", "Zones d'ombre"]
}

def extraire_texte_pdf(chemin_pdf):
    """Extrait le texte par paragraphes et récupère le nom du fichier comme source."""
    doc = fitz.open(chemin_pdf)
    textes = []
    for page in doc:
        textes.extend(page.get_text("blocks"))
    # On ne garde que le texte des blocs (index 4) et on nettoie
    paragraphes = [b[4].replace('\n', ' ') for b in textes if len(b[4].strip()) > 40]
    source = os.path.basename(chemin_pdf)
    return paragraphes, source

def trier_par_ia(paragraphe, source):
    """Demande à l'IA locale de classer le texte sans le modifier."""
    prompt = f"""
    Tu es un chercheur expert en neurosciences. 
    ANALYSE cet extrait : "{paragraphe}"
    
    MISSION :
    1. Si l'extrait apporte une donnée concrète sur l'alexithymie, classe-le dans : {list(STRUCTURE_CODEX.keys())}.
    2. RECOPIE LA PHRASE EXACTE (VERBATIM). Interdiction de résumer ou de traduire si c'est en anglais.
    3. Format de réponse impératif : CATEGORIE | TEXTE | SOURCE
    
    Si l'extrait n'est pas une donnée scientifique utile, réponds : IGNORE
    Source : {source}
    """
    try:
        reponse = ollama.generate(model='llama3', prompt=prompt)
        return reponse['response']
    except Exception:
        return "IGNORE"

def mettre_a_jour_codex(resultat_ia, nom_fichier_word="Codex_Universel.docx"):
    """Insère proprement les données dans le fichier Word."""
    if "IGNORE" in resultat_ia or "|" not in resultat_ia:
        return

    try:
        doc = Document(nom_fichier_word)
    except:
        doc = Document()
        doc.add_heading('CODEX UNIVERSEL : ALEXITHYMIE', 0)

    try:
        parts = resultat_ia.split('|')
        cat = parts[0].strip()
        texte = parts[1].strip()
        src = parts[2].strip()

        # Ajout du titre de catégorie s'il n'existe pas
        doc.add_heading(cat, level=1)
        p = doc.add_paragraph()
        p.add_run(f"« {texte} »").italic = True
        p.add_run(f"\n(Source : {src})").bold = True
        
        doc.save(nom_fichier_word)
    except:
        pass