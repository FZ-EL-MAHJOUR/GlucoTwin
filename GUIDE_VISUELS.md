# GlucoTwin Visual Guide

Images are already integrated in the app and stored in `assets/images/`.

| File | Content | Page |
| --- | --- | --- |
| `repas.jpg` | Rice and vegetable bowl | Simulation / Nutrition |
| `activite.jpg` | People running | Simulation / Physical activity |
| `sommeil.jpg` | Sleeping person | Simulation / Sleep |
| Built-in diagram | Simulation, analysis, explanation | AI Interpretation |

## Replace an image

1. Place the new image in `assets/images/`.
2. In `app.py`, find the filename with Ctrl + F.
3. Update the filename, alternative text and caption. For example:

```python
picture("repas.jpg", "Rice and vegetable bowl", "Meal example")
```

4. Save the file. If the page does not update, stop Streamlit with Ctrl + C and restart it from the project folder.

Photos are illustrative. Simulation parameters come from the input fields.

## Credits

See the Visual credits section in `README.md` for image sources and licenses.
