# Papilledema screening 
## Slide link 
https://docs.google.com/presentation/d/14uNBnfbRJDWaVzxPnVl-8NWWxVUpai-fA_efrPLSkUs/edit?slide=id.p#slide=id.p

#  Papilledema Screening – Dataset Viewer & Label Corrector

A lightweight Flask-based toolkit for **unifying multiple public fundus image datasets**, browsing retinal images, and correcting labels through an interactive web interface.

---

##  Features

- Combine **5 public fundus image datasets** into one unified CSV
- Standardize labels to:
  - **Normal**
  - **Papilledema**
  - **Pseudopapilledema**
- Interactive web-based dataset viewer
- Search, filter, and navigate images
- Correct labels with **Undo** support
- Automatic CSV updates
- Configurable using `.env` (no hard-coded paths)

---

##  Supported Datasets

| Dataset | Unified Labels |
|----------|----------------|
| ODE Classification | Normal, Papilledema |
| 2.Machine Learning for Pseudopapilledema | Normal, Papilledema, Pseudopapilledema |
| 3.RFMiD 2.0 | Normal, Papilledema |
| Eye Disease Image Dataset | Normal, Papilledema |
| Akram et al. (Optional) | Normal, Papilledema |

---

## Installation

### Clone the repository

```bash
git clone https://github.com/msrepo/papilledema-screening.git
cd papilledema-screening
```

### Create a virtual environment

```bash
python -m venv venv
```

**Windows**

```bash
venv\Scripts\activate
```

**Linux/macOS**

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

##  Configuration

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure:

```text
IMAGE_BASE_DIR=...
CSV_PATH=...
BASE_DIR=...
```

---

##  Usage

### Generate the unified dataset (optional) not requred already generated

```bash
python generate_csv.py
```

### Launch the viewer

```bash
python app.py
```

Open:

```
http://127.0.0.1:5000
```

---

##  Viewer Features

- Browse images
- Previous / Next navigation
- Keyboard shortcuts (← →)
- Search by Image ID
- Jump to any index
- Filter by label
- Edit image labels
- Undo last correction
- Full-screen image viewer

---

##  Project Structure

```text
Papilledema/
│
├── app.py
├── generate_csv.py
├── requirements.txt
├── .env.example
├── README.md
│
├── templates/
│   └── index.html
│
├── data/
│   └── unified_dataset_labels.csv
│
└── Datasets/
    ├── Eye Disease Image Dataset/
    ├── 2.Machine Learning for Pseudopapilledema/
    ├── 3.RFMiD2.0/
    └── ODE Classification/
```

---

##  Output CSV

The generated CSV contains:

```text
Original Dataset Name
ID
Filename path
Label
Centre Type
Patient ID
Correlation Group
```

Supported labels:

- Normal
- Papilledema
- Pseudopapilledema

---

## References

- Naing & Aimmanee (2024) – ODE Classification
- Kim (2018) – Machine Learning for Pseudopapilledema
- Panchal et al. (2023) – RFMiD 2.0
- Rashid et al. (2024) – Eye Disease Image Dataset
- Akram et al. (2020) – Papilledema Dataset

---

##  License

This repository contains **dataset indexing and annotation tools only**. The original fundus image datasets belong to their respective authors and are distributed under their individual licenses.

