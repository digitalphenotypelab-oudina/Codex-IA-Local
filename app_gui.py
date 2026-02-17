import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
import moteur_ia  # Importe votre logique de tri
import threading
import os

class AppCodex(TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        self.title("Codex Universel - Extracteur Scientifique")
        self.geometry("600x400")
        ctk.set_appearance_mode("dark")

        # Titre
        self.label = ctk.CTkLabel(self, text="DÉPOSEZ VOTRE ARTICLE (PDF) ICI", font=("Helvetica", 18, "bold"))
        self.label.pack(pady=20)

        # Zone de Drop
        self.drop_frame = ctk.CTkFrame(self, width=500, height=200, border_width=2, dash_pattern=(10, 10))
        self.drop_frame.pack(pady=10, padx=20)
        self.drop_frame.pack_propagate(False)

        self.drop_label = ctk.CTkLabel(self.drop_frame, text="Glissez-déposez le fichier ici\n(ou cliquez pour sélectionner)")
        self.drop_label.place(relx=0.5, rely=0.5, anchor="center")

        # Console de suivi
        self.status_log = ctk.CTkTextbox(self, height=100, width=500)
        self.status_log.pack(pady=10)
        self.status_log.insert("0.0", "En attente de fichier...\n")

        # Configuration du Drag & Drop
        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.handle_drop)

    def log(self, message):
        self.status_log.insert("end", f"> {message}\n")
        self.status_log.see("end")

    def handle_drop(self, event):
        file_path = event.data.strip('{}') # Nettoyage du chemin sur Windows
        if file_path.lower().endswith('.pdf'):
            self.log(f"Fichier reçu : {os.path.basename(file_path)}")
            # Lancer le traitement dans un thread séparé pour ne pas geler l'interface
            threading.Thread(target=self.process_file, args=(file_path,), daemon=True).start()
        else:
            self.log("Erreur : Veuillez déposer un fichier PDF uniquement.")

    def process_file(self, path):
        self.log("Extraction du texte...")
        try:
            paragraphes, source = moteur_ia.extraire_texte_pdf(path)
            self.log(f"Analyse par l'IA de {len(paragraphes)} blocs...")
            
            for p in paragraphes:
                analyse = moteur_ia.trier_par_ia(p, source)
                moteur_ia.mettre_a_jour_codex(analyse)
                if "|" in analyse:
                    cat = analyse.split('|')[0]
                    self.log(f"Ajouté dans : {cat}")
            
            self.log("✅ Terminé ! Le Codex a été mis à jour.")
        except Exception as e:
            self.log(f"ERREUR : {str(e)}")

if __name__ == "__main__":
    app = AppCodex()
    app.mainloop()