import fitz  # PyMuPDF
from docx import Document
import ollama

# Structure de recherche préconisée
STRUCTURE_CODEX = {
    "1. Ontologie et Phénotypage": ["Définitions", "Épidémiologie", "Évaluation"],
    "2. Neurobiologie": ["Anatomie", "Connectivité", "Neurochimie"],
    "3. Cognition": ["Interoception", "Théorie de l'Esprit", "Régulation"],
    "4. Interventions": ["Pharmacologie", "TCC", "Neurostimulation"],
    "5. Limites et Discussions": ["Biais", "Débats", "Zones d'ombre"]
}

def extraire_texte_pdf(chemin_pdf):
    doc = fitz.open(chemin_pdf)
    textes = [page.get_text("paragraph") for page in doc]
    return textes, doc.metadata.get('title') or chemin_pdf

def trier_par_ia(paragraphe, source):
    # Prompt optimisé pour l'extraction verbatim (Neurosciences)
    prompt = f"""
    Tu es un chercheur expert en neurosciences spécialisé dans l'alexithymie. 
    ANALYSE ce texte : "{paragraphe}"
    
    MISSION :
    1. Si le texte parle d'alexithymie, classe-le dans l'un de ces chapitres : {list(STRUCTURE_CODEX.keys())}.
    2. RECOPIE LA PHRASE EXACTE (VERBATIM). Ne résume pas.
    3. Format de réponse : CATEGORIE | PHRASE | SOURCE
    
    Si le texte est inutile (bibliographie, remerciements), réponds "IGNORE".
    Source : {source}
    """
    reponse = ollama.generate(model='llama3', prompt=prompt)
    return reponse['response']

def mettre_a_jour_codex(resultat_ia, nom_fichier_word="Codex_Universel.docx"):
    if "IGNORE" in resultat_ia or "|" not in resultat_ia:
        return
    try:
        doc = Document(nom_fichier_word)
    except:
        doc = Document()
        doc.add_heading('CODEX UNIVERSEL : ALEXITHYMIE', 0)

    try:
        categorie, texte, source = resultat_ia.split('|')
        doc.add_heading(categorie.strip(), level=1)
        doc.add_paragraph(f"{texte.strip()} ({source.strip()})")
        doc.save(nom_fichier_word)
    except:
        pass