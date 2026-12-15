# Content-Based Medical Image Retrieval (CBIR)

Search engine for radiology images: give it an image (local file or web link) and it finds the most similar images in a medical database, with a similarity score.

## How it works

Similarity between two images combines several criteria, each adjustable from the interface:

- **Color**: normalized RGB histograms
- **Texture**: local contrast
- **Shape**: Hu moments
- **Average brightness**

Features:

- feature index for the whole database, saved as `.pkl` to avoid recomputing everything
- filters by exam type (X-ray, CT, MRI, ultrasound) and body region (head, chest, limbs…)
- **Pinterest-style incremental search**: clicking a result runs a new search from that image
- full graphical interface built with CustomTkinter, plus a command-line version
- unit tests for the computations (histograms, distances, index, search)
- RGB vs HSV comparative study (`comparaison_rgb_hsv/` folder)

## Data

Dataset: [ROCO-radiology](https://huggingface.co/datasets/mdwiratathya/ROCO-radiology) (Hugging Face). A few sample images are included in `data/images/` to try it without downloading anything.

## Getting started

```bash
pip install -r requirements.txt

# (optional) download and extract the full ROCO dataset
python installeur.py
python extraire.py

# graphical interface
python interface.py
# or command-line version
python main.py

# tests
pytest tests
```

## Structure

| Folder / file | Purpose |
|---|---|
| `src/` | feature extraction, index, distance, search, incremental search |
| `tests/` | unit tests |
| `comparaison_rgb_hsv/` | RGB vs HSV experiment |
| `interface.py` | graphical interface |
| `main.py` | command-line version |
| `installeur.py`, `extraire.py` | dataset download and extraction |

## Stack

Python, OpenCV, NumPy, pandas, Matplotlib, CustomTkinter, Hugging Face Hub, pytest.
