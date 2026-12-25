# GlucoTwin · Metabolic Lab

An educational metabolic simulation platform built with Streamlit. Values come from the mathematical model and do not represent clinical measurements.

## Getting started

Python 3.12 is recommended. Extract the ZIP and open a terminal in the `glucotwin` folder.

On Windows, run `Lancer_GlucoTwin.bat` or use PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

The browser opens the local app. Internet access is needed for the initial dependency installation and optional remote AI.

## Features

- Dashboard with session history and calculated statistics.
- Simulation of multiple meals, activity and sleep with interactive Plotly charts.
- Analysis of extrema, averages, slopes, intervals and peaks from model outputs.
- Local educational reports, guided questions and comparison of two saved scenarios.
- Grid search using the original optimizer with candidate comparisons.
- Selected parameter calibration using noisy synthetic observations.

History and calibrated parameters last for the Streamlit session and are not saved permanently to disk.

## Optional AI

Without a remote service, reports use explicit local rules. To enable OpenAI topic selection, set `OPENAI_API_KEY` in the environment that runs Streamlit. The optional `GLUCOTWIN_AI_MODEL` variable selects a model compatible with Chat Completions and JSON mode. The default is `gpt-4o-mini`.

In AI Interpretation, select the remote option and generate a report or ask a question. A remote request sends verified observations and the question to OpenAI. Do not enter personal information. The AI selects and orders verified statements. Numerical values are calculated locally. Local reports remain available if the service fails.

## Project structure

- `model.py`, `optimizer.py`, `calibration.py` contain the scientific modules.
- `analysis_engine.py` calculates indicators and events.
- `interpretation.py` selects local or AI-assisted explanations.
- `calibration_selected.py` supports selecting parameters to fit.
- `charts.py`, `ui.py`, `app.py` compose the interface.
- `assets/images/` contains local visual assets.
- `render_illustrations.py` generates the original shaded illustrations with NumPy and Pillow. `prepare_reference_art.py` reapplies credited reference art.

## Visual credits

- Meal photo: [Cup of Couple](https://www.pexels.com/photo/rice-bowl-on-top-of-a-table-7660431/), [Pexels license](https://www.pexels.com/license/).
- Activity photo: [Gustavo Fring](https://www.pexels.com/photo/photo-of-people-jogging-4148937/), Pexels license.
- Sleep photo: [Kampus Production](https://www.pexels.com/photo/a-woman-sleeping-in-bed-7556640/), Pexels license.
- Pancreas illustration: [Ryan Kissinger, NIAID](https://bioart.niaid.nih.gov/bioart/239), public domain.
- Reference pancreas: [Human Reference Atlas, HuBMAP / HRA](https://3d.nih.gov/entries/21013?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recolored and placed on a graphic background.
- Glucose: [Ben Mills, beta-D-glucose crystal model](https://commons.wikimedia.org/wiki/File:Beta-D-glucose-from-xtal-3D-balls.png), public domain. Recolored for contrast.
- The metabolic banner was supplied with the project. Photos have been cropped and resized.

## Tests

```bash
python -m pytest -q
```

This software is for education and mathematical exploration. It has no clinical validation and must not guide diagnosis or treatment.
