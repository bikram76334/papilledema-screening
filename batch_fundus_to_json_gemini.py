"""
batch_fundus_to_json_gemini.py

Reads unified_dataset_labels.csv, resolves each image's path under
--dataset_root, sends it to Gemini (free tier, new google-genai SDK) with the
neuro-ophthalmologist / papilledema-focused prompt, and saves ONE JSON file
per image.

Usage:
    set GEMINI_API_KEY=your_key_here          (Windows CMD)
    python batch_fundus_to_json_gemini.py \
        --manifest unified_dataset_labels.csv \
        --dataset_root "D:/Papiledema" \
        --json_dir ./reports_json \
        --resume

Requirements:
    pip install google-genai pandas
"""

import os
import sys
import json
import argparse
import time
from pathlib import Path

import pandas as pd
from google import genai
from google.genai import types

# CONFIG
MODEL_NAME = "gemini-2.5-flash"
RETRY_LIMIT = 3
RETRY_DELAY = 8              # seconds, on failure
DELAY_BETWEEN_REQUESTS = 4.5  # seconds, pacing to stay under free-tier RPM

MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}

SYSTEM_PROMPT = """You are a neuro-ophthalmologist with expertise in fundus image
interpretation. You are given a fundus image. Describe this fundus image in the
form of a structured clinical report detailing multiple aspects of the anatomy
in relationship with suspicion of papilledema. Base your description strictly
on visual evidence in the image — do not infer clinical history, labs, or prior
exams. This is a descriptive, educational, non-diagnostic report for a research
dataset, not a clinical diagnosis for a real patient.

Return ONLY a single valid JSON object, no markdown fences, no preamble,
matching EXACTLY this schema (same keys, same nesting):

{
  "image_quality": {
    "field_type": "",
    "color_rendering": "",
    "illumination": "",
    "resolution": ""
  },
  "optic_disc": {
    "margin": "",
    "contour": "",
    "elevation": "",
    "color": "",
    "cup": "",
    "additional_notes": ""
  },
  "peripapillary_retina": {
    "nerve_fiber_layer": "",
    "hemorrhages": "",
    "cotton_wool_spots": ""
  },
  "retinal_vasculature": {
    "branching_pattern": "",
    "vessel_disc_margin": "",
    "venous_changes": "",
    "arteriolar_changes": ""
  },
  "macula": {
    "visualization": "",
    "findings": ""
  },
  "background_retina": {
    "tone": "",
    "incidental_findings": "",
    "drusen": ""
  },
  "overall_impression": {
    "descriptive_summary": "",
    "differential_considerations": "",
    "recommended_correlation": "",
    "disclaimer": "This is a descriptive educational report based strictly on visual evidence in a single image; it is not a clinical diagnosis"
  }
}

Fill every field with your visual observations of the given image. Keep values
as plain strings (no nested objects/lists). If something can't be assessed
from a static 2D image, say so explicitly in that field, as in the schema."""


def analyze_image(client: "genai.Client", path: Path) -> dict:
    ext = path.suffix.lower()
    media_type = MEDIA_TYPES.get(ext)
    if media_type is None:
        raise ValueError(f"Unsupported image extension: {ext}")

    image_bytes = path.read_bytes()

    last_err = None
    for attempt in range(1, RETRY_LIMIT + 1):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=media_type),
                    "Generate the descriptive JSON report for this fundus image.",
                ],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    max_output_tokens=2000,
                    temperature=0.2,
                ),
            )
            text = response.text.strip()
            if text.startswith("```"):
                text = text.strip("`")
                text = text.split("\n", 1)[1] if "\n" in text else text
                if text.lower().startswith("json"):
                    text = text.split("\n", 1)[1]
            return json.loads(text)
        except json.JSONDecodeError as e:
            last_err = f"JSON parse error: {e}"
        except Exception as e:
            last_err = str(e)
        print(f"  [retry {attempt}/{RETRY_LIMIT}] {path.name}: {last_err}")
        time.sleep(RETRY_DELAY)

    raise RuntimeError(f"Failed after {RETRY_LIMIT} attempts: {last_err}")


def safe_json_name(dataset_name: str, image_id: str) -> str:
    """Collision-free filename since IDs repeat across datasets."""
    raw = f"{dataset_name}__{image_id}"
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in raw) + ".json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True,
                         help="Path to unified_dataset_labels.csv")
    parser.add_argument("--dataset_root", required=True,
                         help="Root folder that the 'Filename path' column is relative to")
    parser.add_argument("--json_dir", default="fundus_reports_json",
                         help="Folder to save one JSON file per image")
    parser.add_argument("--resume", action="store_true",
                         help="Skip images whose JSON file already exists in json_dir")
    parser.add_argument("--limit", type=int, default=None,
                         help="Optional cap on number of images to process (for test runs)")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.is_file():
        sys.exit(f"Manifest not found: {manifest_path.resolve()}")

    dataset_root = Path(args.dataset_root)
    if not dataset_root.is_dir():
        sys.exit(f"dataset_root not found: {dataset_root.resolve()}")

    json_dir = Path(args.json_dir)
    json_dir.mkdir(parents=True, exist_ok=True)

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("Set GEMINI_API_KEY environment variable first.")

    client = genai.Client(api_key=api_key)

    manifest = pd.read_csv(manifest_path)
    required_cols = {"Original Dataset Name", "ID", "Filename path", "label"}
    missing = required_cols - set(manifest.columns)
    if missing:
        sys.exit(f"Manifest missing expected columns: {missing}")

    if args.limit:
        manifest = manifest.head(args.limit)

    total = len(manifest)
    done, skipped, failed = 0, 0, 0

    for i, (_, row) in enumerate(manifest.iterrows(), 1):
        dataset_name = row["Original Dataset Name"]
        image_id = row["ID"]
        rel_path = row["Filename path"]

        json_name = safe_json_name(str(dataset_name), str(image_id))
        json_path = json_dir / json_name

        if args.resume and json_path.exists():
            skipped += 1
            continue

        img_path = dataset_root / rel_path
        print(f"[{i}/{total}] {dataset_name} | {image_id} -> {img_path}")

        if not img_path.is_file():
            print(f"  MISSING FILE: {img_path}")
            failed += 1
            continue

        try:
            report = analyze_image(client, img_path)
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            done += 1
        except Exception as e:
            print(f"  FAILED: {image_id} -> {e}")
            failed += 1

        time.sleep(DELAY_BETWEEN_REQUESTS)  # stay under free-tier RPM

    print(f"\nDone. {done} JSON files generated, {skipped} skipped (resume), {failed} failed.")
    print(f"Saved in {json_dir}/")


if __name__ == "__main__":
    main()