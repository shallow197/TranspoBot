# Guide — rapport Word (numérotation et PDF)

## Fichier généré

- **`RAPPORT_TranspoBot_GLSi_L3_Word.html`** : ouvrir dans **Microsoft Word** (Fichier → Ouvrir → choisir ce fichier).

## Obtenir un document `.docx`

1. Ouvrir le fichier `.html` dans Word.
2. **Fichier** → **Enregistrer sous** → type **Document Word (*.docx)**.
3. Vérifier l’encodage : le texte doit afficher correctement les accents (é, è, à, etc.). Si besoin, ré-enregistrer depuis Word en UTF-8 via les options d’import.

## Table des matières automatique

1. Placer le curseur après la zone « Table des matières » (ou supprimer l’encadré jaune d’aide si vous n’en avez plus besoin).
2. Onglet **Références** → **Table des matières** → choisir un modèle (par ex. automatique).
3. Word utilise les styles de titre : les chapitres du rapport sont en **Titre 1** (`<h1>` dans le HTML exporté), les sous-sections en **Titre 2** (`<h2>`), etc.

Pour **actualiser** après modification des titres : clic droit sur la table → **Mettre à jour les champs**.

## Numérotation des pages et des titres (optionnel)

- **Numéros de page** : **Insertion** → **Numéro de page** (bas de page, etc.).
- **Numérotation des titres** (1.1, 1.2) : **Accueil** → liste multilevel liée aux styles Titre 1 / Titre 2 (selon version de Word).

## Export PDF

**Fichier** → **Enregistrer sous** → **PDF** (ou **Imprimer** → **Microsoft Print to PDF**).

## Régénérer le HTML après modification du Markdown

Depuis le dossier du projet (PowerShell) :

```powershell
.\scripts\Export-RapportVersWordHtml.ps1
```

Le script relit `RAPPORT_TranspoBot_GLSi_L3.md` et écrase `RAPPORT_TranspoBot_GLSi_L3_Word.html`.

## Alternative : Pandoc (si installé)

```bash
pandoc RAPPORT_TranspoBot_GLSi_L3.md -o RAPPORT_TranspoBot_GLSi_L3.docx
```

---

*Projet TranspoBot — GLSi L3 ESP/UCAD.*
