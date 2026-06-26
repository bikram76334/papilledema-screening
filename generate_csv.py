import os
import pandas as pd
from pathlib import Path

# CONFIGURATION - UPDATE THIS PATH TO YOUR BASE DIRECTORY
BASE_DIR = r"D:\Papiledema"

# FUNCTION TO COLLECT IMAGES FROM FOLDER-BASED DATASETS
def collect_folder_based_images(dataset_name, base_path, label_mapping=None):
    data = []
    base_path = Path(base_path)
    
    if not base_path.exists():
        print(f"Warning: Path not found - {base_path}")
        return data
    
    for folder in base_path.iterdir():
        if folder.is_dir():
            folder_name = folder.name
            
            if label_mapping:
                label = label_mapping.get(folder_name)
            else:
                label = folder_name
            
            if label is None:
                continue
                
            for img_file in folder.iterdir():
                if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                    relative_path = f"{dataset_name}/{folder_name}/{img_file.name}"
                    data.append({
                        "Original Dataset Name": dataset_name,
                        "ID": img_file.stem,
                        "Filename path": relative_path,
                        "label": label
                    })
    
    return data

# FUNCTION TO COLLECT IMAGES FROM RFMiD 2.0 DATASET (CSV-BASED)
def collect_rfmid_images(dataset_name, base_path, csv_file):
    data = []
    base_path = Path(base_path)
    csv_path = base_path / csv_file
    
    if not csv_path.exists():
        print(f"Warning: CSV not found - {csv_path}")
        return data
    
    # Try multiple encodings to handle special characters
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    df = None
    for enc in encodings:
        try:
            df = pd.read_csv(csv_path, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    
    if df is None:
        print(f"Error: Could not read CSV with any encoding: {csv_path}")
        return data
    
    for _, row in df.iterrows():
        image_id = row['ID']
        
        if row['WNL'] == 1:
            label = "Normal"
        elif row['ODE'] == 1 or row['IIH'] == 1:
            label = "Papilledema"
        else:
            continue
        
        for ext in ['.png', '.jpg', '.jpeg']:
            img_path = base_path / f"{image_id}{ext}"
            if img_path.exists():
                relative_path = f"{dataset_name}/{image_id}{ext}"
                data.append({
                    "Original Dataset Name": dataset_name,
                    "ID": image_id,
                    "Filename path": relative_path,
                    "label": label
                })
                break
    
    return data

# FUNCTION TO COLLECT FROM ODE CLASSIFICATION DATASET
def collect_ode_dataset(dataset_name, base_path):
    data = []
    base_path = Path(base_path)
    
    if not base_path.exists():
        print(f"Warning: Path not found - {base_path}")
        return data
    
    label_mapping = {
        "NormalOpticDisc_Internet": "Normal",
        "OpticDiscEdema_Internet": "Papilledema",
        "NormalOpticDisc_RFMiD": "Normal",
        "OpticDiscEdema_RFMiD": "Papilledema",
        "NormalOpticDisc_RFMiD2.0": "Normal",
        "OpticDiscEdema_RFMiD2.0": "Papilledema"
    }
    
    for folder in base_path.iterdir():
        if folder.is_dir():
            folder_name = folder.name
            label = label_mapping.get(folder_name)
            if label is None:
                continue
            
            for img_file in folder.iterdir():
                if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                    relative_path = f"{dataset_name}/{folder_name}/{img_file.name}"
                    data.append({
                        "Original Dataset Name": dataset_name,
                        "ID": img_file.stem,
                        "Filename path": relative_path,
                        "label": label
                    })
    
    return data

# FUNCTION TO COLLECT FROM EYE DISEASE IMAGE DATASET
def collect_eye_disease_dataset(dataset_name, base_path):
    data = []
    base_path = Path(base_path)
    
    if not base_path.exists():
        print(f"Warning: Path not found - {base_path}")
        return data
    
    label_mapping = {
        "Disc Edema": "Papilledema",
        "Healthy": "Normal"
    }
    
    for folder in base_path.iterdir():
        if folder.is_dir():
            folder_name = folder.name
            label = label_mapping.get(folder_name)
            if label is None:
                continue
            
            for img_file in folder.iterdir():
                if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                    relative_path = f"{dataset_name}/{folder_name}/{img_file.name}"
                    data.append({
                        "Original Dataset Name": dataset_name,
                        "ID": img_file.stem,
                        "Filename path": relative_path,
                        "label": label
                    })
    
    return data

# MAIN FUNCTION - COLLECT ALL DATASETS
def main():
    all_data = []
    
    print("="*70)
    print(" GENERATING UNIFIED CSV FOR ALL 5 DATASETS")
    print("="*70)
    
    # Dataset 1: ODE Classification Datasets and Ground truth
    print("\nProcessing Dataset 1: ODE Classification Datasets...")
    ode_base = Path(BASE_DIR) / "ODE Classification Datasets and Ground truth"
    
    sub_datasets = ["Internet", "RFMiD", "RFMiD2.0"]
    for sub in sub_datasets:
        sub_path = ode_base / sub
        if sub_path.exists():
            dataset_name = f"ODE_Classification_{sub}"
            data = collect_ode_dataset(dataset_name, sub_path)
            all_data.extend(data)
            print(f"{dataset_name}: {len(data)} images collected")
    
    # Dataset 2: Machine learning for Pseudopapilledema
    print("\nProcessing Dataset 2: Machine learning for Pseudopapilledema...")
    ml_base = Path(BASE_DIR) / "2.Machine learning for Pseudopapilledema"
    data = collect_folder_based_images(
        "Machine_Learning_Pseudopapilledema",
        ml_base,
        label_mapping=None
    )
    all_data.extend(data)
    print(f"Machine_Learning_Pseudopapilledema: {len(data)} images collected")
    
    # Dataset 3: RFMiD 2.0
    print("\nProcessing Dataset 3: RFMiD 2.0...")
    rfmid_base = Path(BASE_DIR) / "3.RFMiD2_0"
    
    train_data = collect_rfmid_images(
        "RFMiD2.0_Training",
        rfmid_base / "Training_set",
        "RFMiD_2_Training_labels.csv"
    )
    all_data.extend(train_data)
    print(f"RFMiD2.0_Training: {len(train_data)} images collected")
    
    val_data = collect_rfmid_images(
        "RFMiD2.0_Validation",
        rfmid_base / "Validation_set",
        "RFMiD_2_Validation_labels.csv"
    )
    all_data.extend(val_data)
    print(f"RFMiD2.0_Validation: {len(val_data)} images collected")
    
    test_data = collect_rfmid_images(
        "RFMiD2.0_Test",
        rfmid_base / "Test_set",
        "RFMiD_2_Testing_labels.csv"
    )
    all_data.extend(test_data)
    print(f"RFMiD2.0_Test: {len(test_data)} images collected")
    
    # Dataset 4: Eye Disease Image Dataset
    print("\nProcessing Dataset 4: Eye Disease Image Dataset...")
    eye_base = Path(BASE_DIR) / "Eye Disease Image Dataset"
    
    original_path = eye_base / "Original Dataset"
    if original_path.exists():
        data = collect_eye_disease_dataset("Eye_Disease_Original", original_path)
        all_data.extend(data)
        print(f"Eye_Disease_Original: {len(data)} images collected")
    
    augmented_path = eye_base / "Augmented Dataset"
    if augmented_path.exists():
        data = collect_eye_disease_dataset("Eye_Disease_Augmented", augmented_path)
        all_data.extend(data)
        print(f"Eye_Disease_Augmented: {len(data)} images collected")
    
    # Dataset 5: Akram et al. (2020) - commented out until IDs are known
    # Uncomment and update papilledema_images list when ready
    '''
    print("\nProcessing Dataset 5: Akram et al. (2020)...")
    papilledema_images = [
        "image_001",  # Replace with actual IDs
        "image_002",
        "image_003",
        "image_004",
    ]
    akram_base = Path(BASE_DIR) / "5.Akram_2020"
    if akram_base.exists():
        image_folder = akram_base / "images"
        if not image_folder.exists():
            image_folder = akram_base
        count = 0
        for img_file in image_folder.iterdir():
            if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                label = "Papilledema" if img_file.stem in papilledema_images else "Normal"
                relative_path = f"Akram_2020/images/{img_file.name}"
                all_data.append({
                    "Original Dataset Name": "Akram_2020",
                    "ID": img_file.stem,
                    "Filename path": relative_path,
                    "label": label
                })
                count += 1
        print(f"Akram_2020: {count} images collected")
        print("Please verify the Papilledema image IDs!")
    else:
        print(f"Path not found: {akram_base}")
    '''
    
    # Saving the CSV
    print("\nSAVING UNIFIED CSV...")
    df = pd.DataFrame(all_data)
    df = df.sort_values(['Original Dataset Name', 'ID']).reset_index(drop=True)
    
    output_path = Path(BASE_DIR) / "unified_dataset_labels.csv"
    df.to_csv(output_path, index=False)
    
    print(f"CSV saved to: {output_path}")
    print(f"   Total images: {len(df)}")
    print("\nClass Distribution:")
    print(df['label'].value_counts().to_string())
    
    print("\n Summary by Dataset:")
    summary = df.groupby(['Original Dataset Name', 'label']).size().unstack(fill_value=0)
    print(summary.to_string())
    
    return df

if __name__ == "__main__":
    df = main()
    print("\n Done!")