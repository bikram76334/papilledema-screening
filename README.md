# Papilledema screening 
## Slide link 
https://docs.google.com/presentation/d/14uNBnfbRJDWaVzxPnVl-8NWWxVUpai-fA_efrPLSkUs/edit?slide=id.p#slide=id.p

# Papilledema Dataset Unified CSV Generator

A Python utility for generating a **single unified CSV file** from multiple public retinal fundus image datasets for **Papilledema, Pseudopapilledema, and Normal optic disc classification**.

The generated CSV provides standardized image paths and labels, making it easier to train deep learning and machine learning models without manually organizing each dataset.

---

# Features

* Combines multiple public fundus image datasets into one CSV
* Standardized labels across datasets
* Supports:

  * **Normal**
  * **Papilledema**
  * **Pseudopapilledema**
* Configurable dataset locations using a `.env` file
* Automatically searches for common image formats
* Handles multiple CSV encodings
* Produces a clean CSV ready for PyTorch, TensorFlow, or other ML frameworks

---

# Supported Datasets

| Dataset                                                 | Source                  | Labels Used                                |
| ------------------------------------------------------- | ----------------------- | ------------------------------------------ |
| ODE Classification Datasets (Internet, RFMiD, RFMiD2.0) | Naing & Aimmanee (2024) | Normal, Papilledema                        |
| Machine Learning for Pseudopapilledema                  | Kim (2018)              | Normal, Papilledema, Pseudopapilledema     |
| RFMiD 2.0                                               | Panchal et al. (2023)   | WNL → Normal, ODE/IIH → Papilledema        |
| Eye Disease Image Dataset                               | Rashid et al. (2024)    | Healthy → Normal, Disc Edema → Papilledema |
| Akram et al. (2020) *(Optional)*                        | Akram et al.            | Normal, Papilledema                        |

---

# Requirements

* Python 3.7 or newer

Install dependencies:

```bash
pip install -r requirements.txt
```

or

```bash
pip install pandas python-dotenv
```

---

# Project Structure

```
Papilledema/
│
├── generate_csv.py
├── requirements.txt
├── README.md
├── .env
│
├── ODE Classification Datasets and Ground truth/
│   ├── Internet/
│   ├── RFMiD/
│   └── RFMiD2.0/
│
├── 2.Machine learning for Pseudopapilledema/
│   ├── Normal/
│   ├── Papilledema/
│   └── Pseudopapilledema/
│
├── 3.RFMiD2_0/
│   ├── Training_set/
│   ├── Validation_set/
│   └── Test_set/
│
├── Eye Disease Image Dataset/
│   ├── Original Dataset/
│   └── Augmented Dataset/
│
└── 5.Akram_2020/
```

---

# Configuration

Create a `.env` file in the project directory.

```env
BASE_DIR=D:\Papiledema

ODE_SUBDIR=ODE Classification Datasets and Ground truth
PSEUDO_SUBDIR=2.Machine learning for Pseudopapilledema
RFMID_SUBDIR=3.RFMiD2_0
EYE_SUBDIR=Eye Disease Image Dataset
AKRAM_SUBDIR=5.Akram_2020
```

You may also specify absolute paths:

```env
ODE_PATH=C:\Datasets\ODE
PSEUDO_PATH=C:\Datasets\Pseudopapilledema
RFMID_PATH=C:\Datasets\RFMiD2
EYE_PATH=C:\Datasets\EyeDisease
AKRAM_PATH=C:\Datasets\Akram2020
```

Absolute paths take priority over relative paths.

---

# Installation

Clone the repository

```bash
git clone <repository-url>
cd Papilledema-Dataset-Unified-CSV-Generator
```

Create a virtual environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# Usage

Run

```bash
python generate_csv.py
```

After execution, a file named

```
unified_dataset_labels.csv
```

will be created in the project directory.

---

# Output CSV Format

| Column                | Description                               |
| --------------------- | ----------------------------------------- |
| Original Dataset Name | Source dataset                            |
| ID                    | Image identifier                          |
| Filename path         | Relative image path                       |
| label                 | Normal, Papilledema, or Pseudopapilledema |

Example:

```csv
Original Dataset Name,ID,Filename path,label
ODE_Classification_Internet,img001,ODE_Classification_Internet/NormalOpticDisc_Internet/img001.jpg,Normal
Machine_Learning_Pseudopapilledema,1,Machine_Learning_Pseudopapilledema/Normal/1.jpg,Normal
Machine_Learning_Pseudopapilledema,100,Machine_Learning_Pseudopapilledema/Pseudopapilledema/100.jpg,Pseudopapilledema
RFMiD2.0_Training,1,RFMiD2.0_Training/1.png,Normal
RFMiD2.0_Validation,30,RFMiD2.0_Validation/30.png,Papilledema
Eye_Disease_Original,img001,Eye_Disease_Original/Healthy/img001.jpg,Normal
```

---

# Label Mapping

## ODE Classification Dataset

| Original Label    | Unified Label |
| ----------------- | ------------- |
| Normal Optic Disc | Normal        |
| Optic Disc Edema  | Papilledema   |

---

## Machine Learning for Pseudopapilledema

| Original Label    | Unified Label     |
| ----------------- | ----------------- |
| Normal            | Normal            |
| Papilledema       | Papilledema       |
| Pseudopapilledema | Pseudopapilledema |

---

## RFMiD 2.0

| Original Label | Unified Label |
| -------------- | ------------- |
| WNL            | Normal        |
| ODE            | Papilledema   |
| IIH            | Papilledema   |

All other disease categories are ignored.

---

## Eye Disease Dataset

| Original Label | Unified Label |
| -------------- | ------------- |
| Healthy        | Normal        |
| Disc Edema     | Papilledema   |

---

# Supported Image Formats

The script automatically detects:

* `.jpg`
* `.jpeg`
* `.png`
* `.bmp`
* `.tif`
* `.tiff`

---

# Notes

* RFMiD 2.0 does not explicitly contain a **Papilledema** label. The script uses **Optic Disc Edema (ODE)** and **Idiopathic Intracranial Hypertension (IIH)** as Papilledema proxies.

* The Eye Disease Image Dataset uses **Disc Edema** as the Papilledema class.

* The Akram et al. (2020) dataset is optional because Papilledema image IDs must be manually specified before enabling it.

* Only images belonging to the required classes are included in the generated CSV.

---

# Troubleshooting

## UnicodeDecodeError

The script automatically attempts:

* UTF-8
* Latin-1
* CP1252
* ISO-8859-1

If loading still fails, specify the correct encoding manually.

---

## Dataset Not Found

Verify that:

* Dataset paths are correct
* Folder names match the expected structure
* The `.env` file points to the correct locations

---

## No Images Collected

Check that:

* Folder names match exactly
* Image extensions are supported
* Label mapping dictionaries match your dataset structure

---

# Contributing

Contributions are welcome.

You may:

* Add support for additional public datasets
* Improve label mapping
* Improve path handling
* Report bugs
* Submit pull requests

---

# References

Naing, S. L., & Aimmanee, P. (2024). *Automated optic disk segmentation for optic disk edema classification using factorized gradient vector flow*. Scientific Reports, 14, 371.

Kim, U. (2018). *Machine Learning for Pseudopapilledema*. Open Science Framework.

Panchal, S., et al. (2023). *Retinal Fundus Multi-Disease Image Dataset (RFMiD 2.0)*. Data, 8(2), 29.

Rashid, M. R., et al. (2024). *Eye Disease Image Dataset*. Mendeley Data.

Akram, M. U., et al. (2020). *Data on fundus images for vessels segmentation, detection of hypertensive retinopathy, diabetic retinopathy and papilledema*. Data in Brief, 29, 105282.

---

# License

This repository contains only the dataset indexing script and the generated CSV file.

The original image datasets remain the property of their respective authors and are distributed under their original licenses.

Please review each dataset's license before downloading, redistributing, or using the images for research or commercial purposes.
