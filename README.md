# Papilledema screening 
## Slide link 
https://docs.google.com/presentation/d/14uNBnfbRJDWaVzxPnVl-8NWWxVUpai-fA_efrPLSkUs/edit?slide=id.p#slide=id.p

# Papilledema Screening – Dataset Viewer & Label Corrector

A lightweight toolkit for **unifying multiple public fundus image datasets**, browsing retinal images, and correcting image labels through an interactive web interface. This project is designed to simplify dataset preparation for deep learning models focused on **Papilledema**, **Pseudopapilledema**, and **Normal Optic Disc** classification.

---

##  Overview

Medical image datasets are often distributed across multiple sources with different folder structures, annotation formats, and label conventions. This project provides two utilities:

* **Dataset Unification** – Merge multiple public fundus datasets into one standardized CSV file.
* **Interactive Dataset Viewer** – Browse images and correct incorrect labels directly from your browser.

The generated dataset can be used for machine learning, deep learning, and computer vision research involving optic disc diseases.

---

#  Features

##  Unified Dataset Generator (`generate_csv.py`)

* Combines **five public fundus image datasets**

* Standardizes labels into:

  * **Normal**
  * **Papilledema**
  * **Pseudopapilledema**

* Uses `.env` configuration (no hardcoded paths)

* Automatically detects multiple CSV encodings

* Generates absolute image paths

* Produces a single CSV compatible with PyTorch, TensorFlow, Keras, and other ML frameworks

---

##  Interactive Dataset Viewer (`app.py`)

* Browse fundus images
* Thumbnail navigation
* Full-screen image viewer
* Previous / Next navigation
* Keyboard shortcut support (← →)
* Search images by Image ID
* Jump to any image index
* Filter images by label
* Correct image labels
* Undo the previous label correction
* Automatically saves corrections to the CSV

---
<img width="1885" height="902" alt="image" src="https://github.com/user-attachments/assets/0c411f72-7d38-4a55-9347-f11bcc22fe03" />


#  Supported Public Datasets

| Dataset                                | Original Labels                        | Unified Labels      |
| -------------------------------------- | -------------------------------------- | ------------------- |
| ODE Classification Dataset             | NormalOpticDisc, OpticDiscEdema        | Normal, Papilledema |
| Machine Learning for Pseudopapilledema | Normal, Papilledema, Pseudopapilledema | Same                |
| RFMiD 2.0                              | WNL, ODE, IIH                          | Normal, Papilledema |
| Eye Disease Image Dataset              | Healthy, Disc Edema                    | Normal, Papilledema |
| Akram et al. (2020) *(Optional)*       | Normal, Papilledema                    | Same                |

---

#  Project Structure

```text
Papilledema/
│
├── app.py
├── generate_csv.py
├── requirements.txt
├── README.md
├── .env
├── unified_dataset_labels.csv
│
├── templates/
│   └── index.html
│
├── ODE Classification Datasets and Ground truth/
├── 2.Machine learning for Pseudopapilledema/
├── 3.RFMiD2_0/
├── Eye Disease Image Dataset/
└── 5.Akram_2020/        # Optional
```

---

#  Installation

## 1. Clone the Repository

```bash
git clone https://github.com/msrepo/papilledema-screening.git

cd papilledema-screening
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

#  Configuration

Create a `.env` file inside the project root.

```env
BASE_DIR=D:\Papilledema

ODE_SUBDIR=ODE Classification Datasets and Ground truth
PSEUDO_SUBDIR=2.Machine learning for Pseudopapilledema
RFMID_SUBDIR=3.RFMiD2_0
EYE_SUBDIR=Eye Disease Image Dataset
AKRAM_SUBDIR=5.Akram_2020

# Optional Absolute Paths
# ODE_PATH=C:\Datasets\ODE
# PSEUDO_PATH=C:\Datasets\Pseudopapilledema
# RFMID_PATH=C:\Datasets\RFMiD2
# EYE_PATH=C:\Datasets\EyeDisease
# AKRAM_PATH=C:\Datasets\Akram2020
```

> **Note:** Absolute paths take precedence over relative paths.

---

#  Usage

## Step 1 — Generate the Unified CSV

```bash
python generate_csv.py
```

Output:

```
unified_dataset_labels.csv
```

---

## Step 2 — Launch the Dataset Viewer

```bash
python app.py
```

Open your browser:

```
http://127.0.0.1:5000
```

---

#  Viewer Features

* Browse images using thumbnails
* Previous / Next buttons
* Keyboard navigation
* Search by Image ID
* Jump to image index
* Filter by labels
* Full-screen image mode
* Edit image labels
* Undo last label change
* Automatic CSV saving

---

#  Label Mapping

## ODE Classification Dataset

| Original Label    | Unified Label |
| ----------------- | ------------- |
| NormalOpticDisc_* | Normal        |
| OpticDiscEdema_*  | Papilledema   |

---

## Machine Learning for Pseudopapilledema

| Original          | Unified           |
| ----------------- | ----------------- |
| Normal            | Normal            |
| Papilledema       | Papilledema       |
| Pseudopapilledema | Pseudopapilledema |

---

## RFMiD 2.0

| Original | Unified     |
| -------- | ----------- |
| WNL      | Normal      |
| ODE      | Papilledema |
| IIH      | Papilledema |

---

## Eye Disease Image Dataset

| Original   | Unified     |
| ---------- | ----------- |
| Healthy    | Normal      |
| Disc Edema | Papilledema |

---

#  Output CSV Format

The generated CSV contains information similar to:

| Image ID | Image Path                | Label       | Dataset |
| -------- | ------------------------- | ----------- | ------- |
| img001   | D:\Papilledema...\001.jpg | Normal      | RFMiD   |
| img002   | D:\Papilledema...\002.jpg | Papilledema | ODE     |

This format is compatible with:

* TensorFlow
* PyTorch
* Keras
* Scikit-learn
* Custom data loaders

---

#  Notes

* RFMiD 2.0 does **not** explicitly contain a Papilledema label.
* The **ODE** and **IIH** classes are used as Papilledema proxies.
* Only images relevant to the three target classes are included.
* The Akram dataset is optional and requires manually specifying Papilledema image IDs in `generate_csv.py`.

---

#  Troubleshooting

## UnicodeDecodeError

The CSV loader automatically attempts:

* UTF-8
* Latin-1
* CP1252
* ISO-8859-1

If loading still fails, verify the file encoding and update the CSV reading logic inside `collect_rfmid()`.

---

## No Images Found

Verify that:

* Dataset folders exist
* Folder names match exactly
* Image extensions are supported

Supported formats:

* `.jpg`
* `.jpeg`
* `.png`
* `.bmp`
* `.tiff`

---

## Memory Issues

Thumbnail images are generated dynamically (50×50 pixels).

If memory usage remains high:

* Reduce thumbnail size
* Close unnecessary browser tabs
* Increase available system memory

---

#  Contributing

Contributions are welcome.

Possible improvements include:

* Support for additional public datasets
* Improved UI/UX
* Faster thumbnail loading
* Better filtering and searching
* Bug fixes
* Performance optimization

Please feel free to fork the repository and submit a Pull Request.

---

#  References

1. Naing, S. L., & Aimmanee, P. (2024). *Automated optic disk segmentation for optic disk edema classification using factorized gradient vector flow*. Scientific Reports.

2. Kim, U. (2018). *Machine Learning for Pseudopapilledema*. Open Science Framework.

3. Panchal, S., et al. (2023). *Retinal Fundus Multi-Disease Image Dataset (RFMiD 2.0)*.

4. Rashid, M. R., et al. (2024). *Eye Disease Image Dataset*. Mendeley Data.

5. Akram, M. U., et al. (2020). *Data on fundus images for vessels segmentation, detection of hypertensive retinopathy, diabetic retinopathy and papilledema*. Data in Brief.

---

#  License

This repository contains only:

* Dataset indexing scripts
* Dataset viewer
* Label correction utilities

The original fundus image datasets remain the property of their respective authors and are distributed under their own licenses.

Please review each dataset's license before downloading or using the images.

---

