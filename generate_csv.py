import os
import pandas as pd
from pathlib import Path

BASE_DIR = r"D:\Papiledema"

FOLDERS = {
    "ODE": "ODE Classification Datasets and Ground truth",
    "PSEUDO": "2.Machine learning for Pseudopapilledema",
    "RFMID": "3.RFMiD2_0",
    "EYE": "Eye Disease Image Dataset",
    "AKRAM": "5.Akram_2020",
}

def get_image_files(folder):
    folder = Path(folder)
    if not folder.exists():
        return []
    return [f for f in folder.iterdir() if f.suffix.lower() in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']]

def collect_ode():
    data = []
    base = Path(BASE_DIR) / FOLDERS["ODE"]
    label_map = {
        "NormalOpticDisc_Internet": "Normal",
        "OpticDiscEdema_Internet": "Papilledema",
        "NormalOpticDisc_RFMiD": "Normal",
        "OpticDiscEdema_RFMiD": "Papilledema",
        "NormalOpticDisc_RFMiD2.0": "Normal",
        "OpticDiscEdema_RFMiD2.0": "Papilledema"
    }
    for sub in ["Internet", "RFMiD", "RFMiD2.0"]:
        sub_path = base / sub
        if not sub_path.exists():
            continue
        for class_folder in sub_path.iterdir():
            if not class_folder.is_dir():
                continue
            label = label_map.get(class_folder.name)
            if label is None:
                continue
            for img in get_image_files(class_folder):
                data.append({
                    "Original Dataset Name": f"ODE_Classification_{sub}",
                    "ID": img.stem,
                    "Filename path": str(img.absolute()).replace('\\', '/'),
                    "label": label
                })
    return data

def collect_pseudo():
    data = []
    base = Path(BASE_DIR) / FOLDERS["PSEUDO"]
    if not base.exists():
        return data
    for class_folder in base.iterdir():
        if not class_folder.is_dir():
            continue
        label = class_folder.name
        for img in get_image_files(class_folder):
            data.append({
                "Original Dataset Name": "Machine_Learning_Pseudopapilledema",
                "ID": img.stem,
                "Filename path": str(img.absolute()).replace('\\', '/'),
                "label": label
            })
    return data

def collect_rfmid():
    data = []
    base = Path(BASE_DIR) / FOLDERS["RFMID"]
    splits = [
        ("Training", "Training_set", "RFMiD_2_Training_labels.csv"),
        ("Validation", "Validation_set", "RFMiD_2_Validation_labels.csv"),
        ("Test", "Test_set", "RFMiD_2_Testing_labels.csv"),
    ]
    for split_name, folder_name, csv_file in splits:
        folder_path = base / folder_name
        csv_path = folder_path / csv_file
        if not csv_path.exists():
            print(f"   ❌ CSV not found: {csv_path}")
            continue

        # Try encoding with BOM support first
        df = None
        for enc in ['utf-8-sig', 'utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
            try:
                df = pd.read_csv(csv_path, encoding=enc)
                print(f"   ✅ Read {csv_file} with encoding: {enc}")
                break
            except UnicodeDecodeError:
                continue
        if df is None:
            print(f"   ❌ Could not read CSV: {csv_path}")
            continue

        # Debug: print column names and first few rows
        print(f"   📋 Columns: {df.columns.tolist()}")
        print(f"   📋 First 3 rows:\n{df.head(3).to_string()}")

        # Clean column names (strip spaces and BOM)
        df.columns = df.columns.str.strip()
        print(f"   📋 After stripping: {df.columns.tolist()}")

        # Ensure required columns exist
        if 'WNL' not in df.columns or 'ODE' not in df.columns or 'IIH' not in df.columns:
            print(f"   ⚠️ Missing required columns. Available: {df.columns.tolist()}")
            continue

        # Convert to numeric
        for col in ['WNL', 'ODE', 'IIH']:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        wnl_count = (df['WNL'] == 1).sum()
        ode_count = (df['ODE'] == 1).sum()
        iih_count = (df['IIH'] == 1).sum()
        print(f"   📊 {csv_file}: WNL={wnl_count}, ODE={ode_count}, IIH={iih_count}")

        for _, row in df.iterrows():
            id_val = row['ID']
            if pd.isna(id_val):
                continue
            try:
                image_id = str(int(float(id_val)))
            except (ValueError, TypeError):
                image_id = str(id_val).strip()

            if row['WNL'] == 1:
                label = "Normal"
            elif row['ODE'] == 1 or row['IIH'] == 1:
                label = "Papilledema"
            else:
                continue

            found = False
            for ext in ['.jpg', '.jpeg', '.png']:
                img_path = folder_path / f"{image_id}{ext}"
                if img_path.exists():
                    data.append({
                        "Original Dataset Name": f"RFMiD2.0_{split_name}",
                        "ID": image_id,
                        "Filename path": str(img_path.absolute()).replace('\\', '/'),
                        "label": label
                    })
                    found = True
                    break
            if not found:
                # Optionally log missing images (uncomment to see)
                # print(f"   ⚠️ Image not found: {image_id}")
                pass

    return data

# ============================================================
# 4. Eye Disease Image Dataset (was missing!)
# ============================================================
def collect_eye():
    data = []
    base = Path(BASE_DIR) / FOLDERS["EYE"]
    label_map = {
        "Disc Edema": "Papilledema",
        "Healthy": "Normal"
    }
    for sub in ["Original Dataset", "Augmented Dataset"]:
        sub_path = base / sub
        if not sub_path.exists():
            continue
        for class_folder in sub_path.iterdir():
            if not class_folder.is_dir():
                continue
            label = label_map.get(class_folder.name)
            if label is None:
                continue
            for img in get_image_files(class_folder):
                data.append({
                    "Original Dataset Name": f"Eye_Disease_{sub.replace(' ', '_')}",
                    "ID": img.stem,
                    "Filename path": str(img.absolute()).replace('\\', '/'),
                    "label": label
                })
    return data

# ============================================================
# 5. Akram dataset (optional)
# ============================================================
# def collect_akram():
#     data = []
#     papilledema_ids = ["image_001", "image_002", "image_003", "image_004"]
#     base = Path(BASE_DIR) / FOLDERS["AKRAM"] / "images"
#     if not base.exists():
#         base = Path(BASE_DIR) / FOLDERS["AKRAM"]
#     if not base.exists():
#         return data
#     for img in get_image_files(base):
#         label = "Papilledema" if img.stem in papilledema_ids else "Normal"
#         data.append({
#             "Original Dataset Name": "Akram_2020",
#             "ID": img.stem,
#             "Filename path": str(img.absolute()).replace('\\', '/'),
#             "label": label
#         })
#     return data

# ============================================================
# MAIN
# ============================================================
def main():
    all_data = []
    print("="*70)
    print(" GENERATING UNIFIED CSV FOR ALL 5 DATASETS")
    print("="*70)

    print("\n📁 ODE Classification...")
    all_data.extend(collect_ode())
    print(f"   Collected: {len(collect_ode())} images")

    print("\n📁 Machine Learning Pseudopapilledema...")
    all_data.extend(collect_pseudo())
    print(f"   Collected: {len(collect_pseudo())} images")

    print("\n📁 RFMiD 2.0...")
    rfmid_data = collect_rfmid()
    all_data.extend(rfmid_data)
    print(f"   Collected: {len(rfmid_data)} images")

    print("\n📁 Eye Disease Image Dataset...")
    all_data.extend(collect_eye())
    print(f"   Collected: {len(collect_eye())} images")

    # Uncomment to include Akram
    # print("\n📁 Akram 2020...")
    # all_data.extend(collect_akram())
    # print(f"   Collected: {len(collect_akram())} images")

    print("\n💾 SAVING UNIFIED CSV...")
    if all_data:
        df = pd.DataFrame(all_data)
        df = df.sort_values(['Original Dataset Name', 'ID']).reset_index(drop=True)
        output_path = Path(BASE_DIR) / "unified_dataset_labels.csv"
        df.to_csv(output_path, index=False)
        print(f"✅ CSV saved to: {output_path}")
        print(f"   Total images: {len(df)}")
        print("\n📊 Label Distribution:")
        print(df['label'].value_counts().to_string())
        print("\n📊 Summary by Dataset:")
        summary = df.groupby(['Original Dataset Name', 'label']).size().unstack(fill_value=0)
        print(summary.to_string())
    else:
        print("❌ No data collected. Check folder names and paths.")
        df = pd.DataFrame(columns=['Original Dataset Name', 'ID', 'Filename path', 'label'])
        output_path = Path(BASE_DIR) / "unified_dataset_labels.csv"
        df.to_csv(output_path, index=False)
        print(f"⚠️ Empty CSV saved to: {output_path}")

if __name__ == "__main__":
    main()
    print("\n✅ Done!")