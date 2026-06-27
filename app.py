"""
Papilledema Dataset Viewer & Label Corrector – Flask Backend
Now with thumbnail generation and improved memory handling.
"""

import os
import io
import pandas as pd
from flask import Flask, render_template, jsonify, request, send_file
from PIL import Image
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Limit request size to avoid memory issues
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

CSV_PATH = Path(os.getenv("CSV_PATH", r"D:\Papiledema\unified_dataset_labels.csv"))

df = None
undo_history = []

def load_data():
    global df
    if CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH)
        df['label'] = df['label'].astype(str)
        required = ['ID', 'Filename path', 'label']
        for col in required:
            if col not in df.columns:
                print(f" Missing column: {col}")
                df = pd.DataFrame(columns=['Original Dataset Name', 'ID', 'Filename path', 'label'])
                break
    else:
        df = pd.DataFrame(columns=['Original Dataset Name', 'ID', 'Filename path', 'label'])
    return df

def save_data():
    if df is not None:
        df.to_csv(CSV_PATH, index=False)

load_data()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/images')
def get_images():
    label_filter = request.args.get('label', '')
    if df is None or df.empty:
        return jsonify([])
    data = df.to_dict('records')
    if label_filter:
        data = [r for r in data if r['label'].lower() == label_filter.lower()]
    return jsonify(data)

@app.route('/api/image/<path:image_id>')
def get_image_detail(image_id):
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404
    row = df[df['ID'].astype(str) == str(image_id)]
    if row.empty:
        return jsonify({'error': 'Image not found'}), 404
    row = row.iloc[0]
    file_path = Path(row['Filename path'])
    if not file_path.exists():
        return jsonify({'error': f'File not found: {file_path}'}), 404

    try:
        with Image.open(file_path) as img:
            width, height = img.size
            format = img.format
            mode = img.mode
    except Exception:
        width, height, format, mode = None, None, None, None

    size_bytes = file_path.stat().st_size
    size_kb = round(size_bytes / 1024, 2)
    size_mb = round(size_bytes / (1024 * 1024), 2)
    size_str = f"{size_kb} KB" if size_kb < 1024 else f"{size_mb} MB"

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
        'size_bytes': size_bytes
    })

@app.route('/api/image/<path:image_id>/file')
def serve_image(image_id):
    """Serve the image, optionally resized for thumbnails via ?w=100&h=100."""
    if df is None or df.empty:
        return jsonify({'error': 'No data loaded'}), 404
    row = df[df['ID'].astype(str) == str(image_id)]
    if row.empty:
        return jsonify({'error': 'Image not found'}), 404
    file_path = Path(row.iloc[0]['Filename path'])
    if not file_path.exists():
        return jsonify({'error': 'File not found'}), 404

    # Check for thumbnail size parameters
    width = request.args.get('w', type=int)
    height = request.args.get('h', type=int)

    # Open and optionally resize
    try:
        img = Image.open(file_path)
        if width and height:
            img.thumbnail((width, height), Image.Resampling.LANCZOS)
        # Save to bytes buffer
        buf = io.BytesIO()
        img.save(buf, format='JPEG' if img.format == 'JPEG' else 'PNG')
        buf.seek(0)
        return send_file(buf, mimetype='image/jpeg' if img.format == 'JPEG' else 'image/png')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_label', methods=['POST'])
def update_label():
    global undo_history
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
        undo_history.append({'id': image_id, 'old_label': old_label, 'new_label': new_label})
        if len(undo_history) > 100:
            undo_history.pop(0)
    df.loc[mask, 'label'] = new_label
    save_data()
    return jsonify({'success': True, 'new_label': new_label})

@app.route('/api/undo', methods=['POST'])
def undo():
    global undo_history
    if not undo_history:
        return jsonify({'error': 'Nothing to undo'}), 400
    last = undo_history.pop()
    image_id = last['id']
    old_label = last['old_label']
    mask = df['ID'].astype(str) == str(image_id)
    if not mask.any():
        return jsonify({'error': 'Image not found'}), 404
    df.loc[mask, 'label'] = old_label
    save_data()
    return jsonify({'success': True, 'id': image_id, 'old_label': old_label})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
