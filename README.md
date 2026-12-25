# GlucoTwin · Metabolic Lab

Plateforme éducative de simulation métabolique sous Streamlit. Les valeurs sont issues du modèle mathématique fourni dans le projet. Elles ne constituent pas des mesures cliniques.

## Démarrage

Python 3.12 est recommandé. Extraire entièrement le ZIP puis ouvrir un terminal dans le dossier `glucotwin`.

Sous Windows, lancer `Lancer_GlucoTwin.bat` ou exécuter les commandes suivantes.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Sous macOS ou Linux.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Le navigateur ouvre l’application locale. Une connexion Internet est nécessaire à la première installation des bibliothèques et pour l’option IA distante.

## Fonctionnalités

- Tableau de bord avec historique de la session et statistiques calculées.
- Simulation de repas multiples, d’activités et du sommeil avec courbes Plotly interactives.
- Analyse des extrema, moyennes, pentes, intervalles et pics à partir des sorties du modèle.
- Rapport pédagogique local, questions guidées et comparaison de deux scénarios enregistrés.
- Recherche sur grille de l’optimiseur original avec comparaison des candidats.
- Calibration de paramètres sélectionnés sur des observations synthétiques bruitées.
- Informations scientifiques et limites du modèle.

L’historique et les paramètres calibrés sont conservés pendant la session Streamlit. Ils ne sont pas enregistrés durablement sur disque.

## IA facultative

Sans configuration, les rapports sont produits par des règles locales explicites. Pour activer la sélection de thèmes par un modèle OpenAI, définir la variable d’environnement `OPENAI_API_KEY` dans le terminal qui lance Streamlit. La variable facultative `GLUCOTWIN_AI_MODEL` permet de choisir un modèle compatible avec Chat Completions et le mode JSON. Le modèle par défaut est `gpt-4o-mini`.

Dans AI Interpretation, cocher l’option distante puis générer un rapport ou poser une question. Une demande distante transmet les observations vérifiées et la question à OpenAI. Ne pas saisir de données personnelles. L’IA sélectionne et ordonne des phrases vérifiées. Les valeurs sont produites localement par l’analyse numérique. En cas d’échec, le rapport local reste disponible.

## Organisation

- `model.py`, `optimizer.py`, `calibration.py` préservent les modules scientifiques du projet fourni.
- `analysis_engine.py` calcule les indicateurs et événements.
- `interpretation.py` sélectionne les explications locales ou assistées par IA.
- `calibration_selected.py` ajoute la sélection des paramètres à calibrer.
- `charts.py`, `ui.py`, `app.py` composent l’interface.
- `assets/images/` contient les illustrations locales. Elles sont conceptuelles et ne servent pas de référence anatomique.
- `render_illustrations.py` régénère les illustrations originales ombrées avec NumPy et Pillow. Exécuter ensuite `prepare_reference_art.py` pour réappliquer les illustrations scientifiques créditées.

## Crédits visuels

- Pancréas : aperçu du Human Reference Atlas, HuBMAP / HRA, [NIH 3D 3DPX-021013](https://3d.nih.gov/entries/21013?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aperçu recoloré et intégré à un fond graphique.
- Glucose : [Ben Mills, modèle cristallin β-D-glucose](https://commons.wikimedia.org/wiki/File:Beta-D-glucose-from-xtal-3D-balls.png), domaine public. Recoloré pour le contraste.
- Les autres illustrations ombrées sont générées localement. La bannière métabolique provient du projet fourni.

## Tests

```bash
python -m pytest -q
```

Le logiciel est réservé à l’éducation et à l’exploration mathématique. Il n’est pas validé cliniquement et ne doit pas guider un diagnostic ou un traitement.
