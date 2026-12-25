# Guide des visuels GlucoTwin

Les images sont déjà intégrées à l’application. Les fichiers sont dans `assets/images/`.

| Fichier | Contenu | Page |
| --- | --- | --- |
| `repas.jpg` | Bol de riz et légumes | Simulation / Nutrition |
| `activite.jpg` | Personnes qui courent | Simulation / Physical activity |
| `sommeil.jpg` | Personne endormie | Simulation / Sleep |
| Schéma intégré | Simulation, analyse, explication | AI Interpretation |

## Remplacer une image

1. Placer la nouvelle image dans `assets/images/`.
2. Dans `app.py`, rechercher le nom du fichier avec Ctrl + F.
3. Modifier le nom, le texte alternatif et la légende. Par exemple

```python
picture("repas.jpg", "Bol de riz et légumes", "Exemple de repas")
```

4. Enregistrer le fichier. Si la page ne se met pas à jour, arrêter Streamlit avec Ctrl + C et le relancer depuis le dossier du projet.

Les photos sont des exemples visuels. Les paramètres de simulation proviennent des champs saisis.

## Crédits

- Repas : [Cup of Couple](https://www.pexels.com/photo/rice-bowl-on-top-of-a-table-7660431/), [licence Pexels](https://www.pexels.com/license/).
- Activité : [Gustavo Fring](https://www.pexels.com/photo/photo-of-people-jogging-4148937/), licence Pexels.
- Sommeil : [Kampus Production](https://www.pexels.com/photo/a-woman-sleeping-in-bed-7556640/), licence Pexels.
- Pancréas : [NIAID Visual & Medical Arts, Ryan Kissinger](https://bioart.niaid.nih.gov/bioart/239), domaine public.
- Les trois photos ont été recadrées et redimensionnées. Le schéma de l’assistant est généré par `workflow()` dans `ui.py`.
