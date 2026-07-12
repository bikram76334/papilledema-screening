"""
Papilledema Dataset Viewer & Label Corrector – with flexible image base directory.
"""

import os
import io
import numpy as np
import pandas as pd
from flask import Flask, render_template, jsonify, request, send_file
from PIL import Image
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# ========== CSV PATH ==========
DEFAULT_CSV = Path(__file__).parent / "data" / "unified_dataset_labels.csv"
CSV_PATH = Path(os.getenv("CSV_PATH", str(DEFAULT_CSV)))
print(f"Looking for CSV at: {CSV_PATH}")

# ========== IMAGE BASE DIRECTORY ==========
BASE_DIR = Path(__file__).parent
IMAGE_BASE_DIR = Path(os.getenv("IMAGE_BASE_DIR", str(BASE_DIR)))
print(f"Image base directory: {IMAGE_BASE_DIR}")
# ==========================================

# ========== CENTRE TYPE MAPPING ==========
CENTRE_TYPE_MAP = {
    'optic': 'Optic Disc Centre',
    'macular': 'Macula Centre',
    'other': 'Other',
}
REVERSE_CENTRE_MAP = {v: k for k, v in CENTRE_TYPE_MAP.items()}
# ==========================================

# ========== LATERALITY DISPLAY MAP ==========
LATERALITY_MAP = {
    'left': 'Left',
    'right': 'Right',
    'unidentified': 'Unidentified',
}
# ==========================================

df = None
undo_label_history = []
undo_centre_history = {}
undo_laterality_history = {}
undo_patient_history = {}


def load_data():
    global df
    columns = ['Original Dataset Name', 'ID', 'Filename path', 'label', 'centre_type', 'PatientID', 'laterality', 'status']

    if CSV_PATH.exists() and CSV_PATH.stat().st_size > 0:
        try:
            df = pd.read_csv(CSV_PATH)
            # Drop correlation_group if it exists
            if 'correlation_group' in df.columns:
                df = df.drop(columns=['correlation_group'])
                print("Removed 'correlation_group' column.")
            df['label'] = df['label'].astype(str)
            for col in columns:
                if col not in df.columns:
                    df[col] = ''
                else:
                    df[col] = df[col].fillna('').astype(str)

            # ====== FIX: Clean PatientID – remove .0 ======
            if 'PatientID' in df.columns:
                df['PatientID'] = df['PatientID'].astype(str)
                df['PatientID'] = df['PatientID'].str.replace(r'\.0$', '', regex=True)

            print(f"Loaded {len(df)} rows from {CSV_PATH}")
            return df
        except Exception as e:
            print(f"Error reading CSV: {e}")
    else:
        print(f"CSV not found or empty at {CSV_PATH}. Creating new DataFrame.")

    df = pd.DataFrame(columns=columns)
    df['label'] = df['label'].astype(str)
    for col in columns:
        if col not in df.columns:
            df[col] = ''
        else:
            df[col] = df[col].fillna('').astype(str)
    print(f"Created new DataFrame with {len(df)} rows.")
    return df


def save_data():
    if df is not None:
        df.to_csv(CSV_PATH, index=False)
        print(f"Saved CSV with {len(df)} rows.")


load_data()


def get_centre_display(centre_code):
    return CENTRE_TYPE_MAP.get(centre_code, centre_code)


def get_centre_code(centre_input):
    if centre_input in REVERSE_CENTRE_MAP:
        return REVERSE_CENTRE_MAP[centre_input]
    if centre_input in CENTRE_TYPE_MAP:
        return centre_input
    return ''


def get_laterality_display(laterality_code):
    return LATERALITY_MAP.get(laterality_code, laterality_code)


def compute_status(row):
    """Return 'Complete' if all required fields are filled, else 'Incomplete'."""
    required = ['label', 'centre_type', 'laterality', 'PatientID']
    for field in required:
        val = str(row.get(field, '')).strip()
        if not val:
            return 'Incomplete'
    return 'Complete'


def update_status_for_image(image_id):
    """Update status for a single image in the DataFrame."""
    mask = df['ID'].astype(str) == str(image_id)
    if mask.any():
        row = df.loc[mask].iloc[0]
        status = compute_status(row)
        df.loc[mask, 'status'] = status
        return status
    return None


# ========== CROP & ASPECT RATIO ==========
def analyze_cropping_pil(file_path, black_threshold=15, margin_threshold=0.05):
    try:
        img = Image.open(file_path).convert('L')
        arr = np.array(img)
        h, w = arr.shape
        mask = arr > black_threshold
        if not np.any(mask):
            return {"is_cropped": False, "margins": {"top": 1.0, "bottom": 1.0, "left": 1.0, "right": 1.0}}
        rows = np.any(mask, axis=1)
        cols = np.any(mask, axis=0)
        top = np.argmax(rows)
        bottom = h - np.argmax(rows[::-1])
        left = np.argmax(cols)
        right = w - np.argmax(cols[::-1])
        margins = {
            "top": round(top / h, 4),
            "bottom": round((h - bottom) / h, 4),
            "left": round(left / w, 4),
            "right": round((w - right) / w, 4),
        }
        is_cropped = all(v < margin_threshold for v in margins.values())
        return {"is_cropped": is_cropped, "margins": margins}
    except Exception as e:
        return {"is_cropped": None, "margins": {}, "error": str(e)}


def analyze_aspect_ratio(width, height):
    if not width or not height or height == 0:
        return {"ratio": None, "status": "Unknown"}
    ratio = round(width / height, 3)
    if ratio < 0.65:
        status = "Distorted / Unusual"
    elif ratio < 0.9:
        status = "Portrait"
    elif ratio <= 1.1:
        status = "Square"
    elif ratio <= 1.6:
        status = "Landscape"
    else:
        status = "Distorted / Unusual"
    return {"ratio": ratio, "status": status}


# ========== ROUTES ==========
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/images')
def get_images():
    label_filter = request.args.get('label', '')
    dataset_filter = request.args.get('dataset', '')
    if df is None or df.empty:
        return jsonify([])
    data = df.to_dict('records')
    if label_filter:
        data = [r for r in data if r['label'].lower() == label_filter.lower()]
    if dataset_filter:
        data = [r for r in data if r.get('Original Dataset Name', '') == dataset_filter]
    return jsonify(data)


@app.route('/api/datasets')
def get_datasets():
    if df is None or df.empty:
        return jsonify([])
    datasets = df['Original Dataset Name'].dropna().unique().tolist()
    return jsonify(datasets)


@app.route('/api/patients')
def get_patients():
    if df is None or df.empty:
        return jsonify([])
    patients = df['PatientID'].dropna().unique().tolist()
    patients = sorted([p for p in patients if p != ''])
    return jsonify(patients)


@app.route('/api/image/<path:image_id>')
def get_image_detail(image_id):
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404
    row = df[df['ID'].astype(str) == str(image_id)]
    if row.empty:
        return jsonify({'error': 'Image not found'}), 404
    row = row.iloc[0]

    file_path = Path(row['Filename path'])
    if not file_path.is_absolute():
        file_path = IMAGE_BASE_DIR / file_path

    print(f"DEBUG: Resolved path: {file_path}")
    if not file_path.exists():
        return jsonify({'error': f'File not found: {file_path}'}), 404

    try:
        with Image.open(file_path) as img:
            width, height = img.size
            format = img.format
            mode = img.mode
    except Exception:
        width, height, format, mode = None, None, None, None

    crop_result = analyze_cropping_pil(file_path)
    aspect = analyze_aspect_ratio(width, height)

    size_bytes = file_path.stat().st_size
    size_kb = round(size_bytes / 1024, 2)
    size_mb = round(size_bytes / (1024 * 1024), 2)
    size_str = f"{size_kb} KB" if size_kb < 1024 else f"{size_mb} MB"

    centre_type = str(row.get('centre_type', '')).strip()
    centre_display = get_centre_display(centre_type)

    patient_id = str(row.get('PatientID', '')).strip()
    laterality = str(row.get('laterality', '')).strip()
    laterality_display = get_laterality_display(laterality)

    # Compute status
    status = compute_status(row)
    # Update in DataFrame if changed
    if row.get('status', '') != status:
        df.loc[df['ID'].astype(str) == str(image_id), 'status'] = status
        save_data()

    return jsonify({
        'id': row['ID'],
        'label': row['label'],
        'dataset': row.get('Original Dataset Name', 'Unknown'),
        'path': str(file_path),
        'filename': file_path.name,
        'width': width,
        'height': height,
        'format': format,
        'mode': mode,
        'size': size_str,
        'size_bytes': size_bytes,
        'is_cropped': crop_result.get('is_cropped'),
        'margins': crop_result.get('margins', {}),
        'aspect_ratio': aspect.get('ratio'),
        'aspect_ratio_status': aspect.get('status'),
        'centre_type': centre_type,
        'centre_type_display': centre_display,
        'patient_id': patient_id,
        'laterality': laterality,
        'laterality_display': laterality_display,
        'status': status,
    })


@app.route('/api/image/<path:image_id>/file')
def serve_image(image_id):
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404
    row = df[df['ID'].astype(str) == str(image_id)]
    if row.empty:
        return jsonify({'error': 'Image not found'}), 404

    file_path = Path(row.iloc[0]['Filename path'])
    if not file_path.is_absolute():
        file_path = IMAGE_BASE_DIR / file_path

    print(f"DEBUG: Resolved file path: {file_path}")
    if not file_path.exists():
        return jsonify({'error': 'File not found'}), 404

    width = request.args.get('w', type=int)
    height = request.args.get('h', type=int)

    try:
        img = Image.open(file_path)
        if width and height:
            img.thumbnail((width, height), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format='JPEG' if img.format == 'JPEG' else 'PNG')
        buf.seek(0)
        return send_file(buf, mimetype='image/jpeg' if img.format == 'JPEG' else 'image/png')
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ========== LABEL CORRECTION ==========
@app.route('/api/update_label', methods=['POST'])
def update_label():
    global undo_label_history
    data = request.json
    image_id = data.get('id')
    new_label = data.get('label')
    if image_id is None or new_label is None:
        return jsonify({'error': 'Missing id or label'}), 400
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404
    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image ID not found'}), 404

    old_label = df.loc[mask, 'label'].iloc[0]
    if old_label != new_label:
        undo_label_history.append({'id': image_id, 'old_label': old_label, 'new_label': new_label})
        if len(undo_label_history) > 100:
            undo_label_history.pop(0)
    df.loc[mask, 'label'] = new_label
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'new_label': new_label})


@app.route('/api/undo_label', methods=['POST'])
def undo_label():
    global undo_label_history
    if not undo_label_history:
        return jsonify({'error': 'Nothing to undo for label'}), 400
    last = undo_label_history.pop()
    image_id = last['id']
    old_label = last['old_label']
    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image not found'}), 404
    df.loc[mask, 'label'] = old_label
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_label': old_label})


# ========== CENTRE MARKING ==========
@app.route('/api/update_centre', methods=['POST'])
def update_centre():
    global undo_centre_history
    data = request.json
    image_id = data.get('id')
    centre_input = data.get('centre_type', '')
    if image_id is None:
        return jsonify({'error': 'Missing id'}), 400
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image ID not found'}), 404

    old_centre = df.loc[mask, 'centre_type'].iloc[0]
    if pd.isna(old_centre):
        old_centre = ''
    old_centre = str(old_centre)

    centre_type = get_centre_code(centre_input)

    if old_centre != centre_type:
        if image_id not in undo_centre_history:
            undo_centre_history[image_id] = []
        undo_centre_history[image_id].append(old_centre)
        if len(undo_centre_history[image_id]) > 100:
            undo_centre_history[image_id].pop(0)

    df.loc[mask, 'centre_type'] = centre_type
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'new_centre': centre_type})


@app.route('/api/undo_centre', methods=['POST'])
def undo_centre():
    global undo_centre_history
    data = request.json
    image_id = data.get('id')
    if not image_id:
        return jsonify({'error': 'Missing image id'}), 400

    if image_id not in undo_centre_history or not undo_centre_history[image_id]:
        return jsonify({'error': 'Nothing to undo for this image'}), 400

    old_centre = undo_centre_history[image_id].pop()
    if not undo_centre_history[image_id]:
        del undo_centre_history[image_id]

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image not found'}), 404

    df.loc[mask, 'centre_type'] = old_centre
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_centre': old_centre})


# ========== LATERALITY ==========
@app.route('/api/update_laterality', methods=['POST'])
def update_laterality():
    global undo_laterality_history
    data = request.json
    image_id = data.get('id')
    laterality = data.get('laterality', '')
    if image_id is None:
        return jsonify({'error': 'Missing id'}), 400
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image ID not found'}), 404

    old_laterality = df.loc[mask, 'laterality'].iloc[0]
    if pd.isna(old_laterality):
        old_laterality = ''
    old_laterality = str(old_laterality)

    if old_laterality != laterality:
        if image_id not in undo_laterality_history:
            undo_laterality_history[image_id] = []
        undo_laterality_history[image_id].append(old_laterality)
        if len(undo_laterality_history[image_id]) > 100:
            undo_laterality_history[image_id].pop(0)

    df.loc[mask, 'laterality'] = laterality
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'new_laterality': laterality})


@app.route('/api/undo_laterality', methods=['POST'])
def undo_laterality():
    global undo_laterality_history
    data = request.json
    image_id = data.get('id')
    if not image_id:
        return jsonify({'error': 'Missing image id'}), 400

    if image_id not in undo_laterality_history or not undo_laterality_history[image_id]:
        return jsonify({'error': 'Nothing to undo for this image'}), 400

    old_laterality = undo_laterality_history[image_id].pop()
    if not undo_laterality_history[image_id]:
        del undo_laterality_history[image_id]

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image not found'}), 404

    df.loc[mask, 'laterality'] = old_laterality
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_laterality': old_laterality})


# ========== PATIENT ID ==========
@app.route('/api/update_patient', methods=['POST'])
def update_patient():
    global undo_patient_history
    data = request.json
    image_id = data.get('id')
    patient_id = data.get('patient_id', '')
    if image_id is None:
        return jsonify({'error': 'Missing id'}), 400
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image ID not found'}), 404

    old_patient = df.loc[mask, 'PatientID'].iloc[0]
    if pd.isna(old_patient):
        old_patient = ''
    old_patient = str(old_patient)

    if old_patient != patient_id:
        if image_id not in undo_patient_history:
            undo_patient_history[image_id] = []
        undo_patient_history[image_id].append(old_patient)
        if len(undo_patient_history[image_id]) > 100:
            undo_patient_history[image_id].pop(0)

    df.loc[mask, 'PatientID'] = patient_id
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'new_patient': patient_id})


@app.route('/api/undo_patient', methods=['POST'])
def undo_patient():
    global undo_patient_history
    data = request.json
    image_id = data.get('id')
    if not image_id:
        return jsonify({'error': 'Missing image id'}), 400

    if image_id not in undo_patient_history or not undo_patient_history[image_id]:
        return jsonify({'error': 'Nothing to undo for this image'}), 400

    old_patient = undo_patient_history[image_id].pop()
    if not undo_patient_history[image_id]:
        del undo_patient_history[image_id]

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image not found'}), 404

    df.loc[mask, 'PatientID'] = old_patient
    update_status_for_image(image_id)
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_patient': old_patient})


# ========== STATUS (manual check) ==========
@app.route('/api/update_status', methods=['POST'])
def update_status():
    data = request.json
    image_id = data.get('id')
    if image_id is None:
        return jsonify({'error': 'Missing id'}), 400
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404

    status = update_status_for_image(image_id)
    if status is None:
        return jsonify({'error': 'Image not found'}), 404
    save_data()
    return jsonify({'success': True, 'status': status})


# ========== CLEAR ALL PATIENT IDs ==========
@app.route('/api/clear_patients', methods=['POST'])
def clear_patients():
    global undo_patient_history
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404
    # Store all old values for undo
    for idx, row in df.iterrows():
        old = row.get('PatientID', '')
        if old and old != '':
            image_id = row['ID']
            if image_id not in undo_patient_history:
                undo_patient_history[image_id] = []
            undo_patient_history[image_id].append(old)
    df['PatientID'] = ''
    for idx, row in df.iterrows():
        update_status_for_image(row['ID'])
    save_data()
    return jsonify({'success': True, 'message': 'All Patient IDs cleared'})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)