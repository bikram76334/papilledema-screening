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

df = None
undo_label_history = []
undo_centre_history = {}
undo_group_history = {}


def load_data():
    global df
    if CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH)
        df['label'] = df['label'].astype(str)

        # Ensure columns – using correlation_group (matches CSV)
        for col in ['centre_type', 'PatientID', 'correlation_group']:
            if col not in df.columns:
                df[col] = ''
            else:
                df[col] = df[col].fillna('').astype(str)

        required = ['ID', 'Filename path', 'label']
        for col in required:
            if col not in df.columns:
<<<<<<< HEAD
                print(f" Missing column: {col}")
                df = pd.DataFrame(columns=['Original Dataset Name', 'ID', 'Filename path', 'label'])
=======
                print(f"Missing column: {col}")
                df = pd.DataFrame(columns=['Original Dataset Name', 'ID', 'Filename path', 'label', 'centre_type', 'PatientID', 'correlation_group'])
>>>>>>> d213f58 (Add dataset viewer improvements and environment configuration)
                break
    else:
        print(f"CSV not found at {CSV_PATH}. Please set CSV_PATH environment variable or place your CSV in data/")
        df = pd.DataFrame(columns=['Original Dataset Name', 'ID', 'Filename path', 'label', 'centre_type', 'PatientID', 'correlation_group'])

    print(f"Loaded {len(df)} rows.")
    return df


def save_data():
    if df is not None:
        df.to_csv(CSV_PATH, index=False)
        print(f"Saved CSV with {len(df)} rows.")


load_data()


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
    patient_id = str(row.get('PatientID', '')).strip()
    correlation_group = str(row.get('correlation_group', '')).strip()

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
        'patient_id': patient_id,
        'correlation_group': correlation_group,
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
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_label': old_label})


# ========== CENTRE MARKING ==========
@app.route('/api/update_centre', methods=['POST'])
def update_centre():
    global undo_centre_history
    data = request.json
    image_id = data.get('id')
    centre_type = data.get('centre_type', '')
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

    if old_centre != centre_type:
        if image_id not in undo_centre_history:
            undo_centre_history[image_id] = []
        undo_centre_history[image_id].append(old_centre)
        if len(undo_centre_history[image_id]) > 100:
            undo_centre_history[image_id].pop(0)

    df.loc[mask, 'centre_type'] = centre_type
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
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_centre': old_centre})


# ========== CORRELATED IMAGE (using correlation_group column) ==========
@app.route('/api/update_group', methods=['POST'])
def update_group():
    global undo_group_history
    data = request.json
    image_id = data.get('id')
    group_id = data.get('group_id', '')
    if image_id is None:
        return jsonify({'error': 'Missing id'}), 400
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image ID not found'}), 404

    old_group = df.loc[mask, 'correlation_group'].iloc[0]
    if pd.isna(old_group):
        old_group = ''
    old_group = str(old_group)

    if old_group != group_id:
        if image_id not in undo_group_history:
            undo_group_history[image_id] = []
        undo_group_history[image_id].append(old_group)
        if len(undo_group_history[image_id]) > 100:
            undo_group_history[image_id].pop(0)

    df.loc[mask, 'correlation_group'] = group_id
    save_data()
    return jsonify({'success': True, 'new_group': group_id})


@app.route('/api/undo_group', methods=['POST'])
def undo_group():
    global undo_group_history
    data = request.json
    image_id = data.get('id')
    if not image_id:
        return jsonify({'error': 'Missing image id'}), 400

    if image_id not in undo_group_history or not undo_group_history[image_id]:
        return jsonify({'error': 'Nothing to undo for this image'}), 400

    old_group = undo_group_history[image_id].pop()
    if not undo_group_history[image_id]:
        del undo_group_history[image_id]

    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image not found'}), 404

    df.loc[mask, 'correlation_group'] = old_group
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_group': old_group})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
