# app.py

import os
import cv2
import math
import json
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

import torch
from transformers import SegformerImageProcessor, SegformerForSemanticSegmentation

# =========================================================
# CONFIG
# =========================================================

# REPLACE THIS WITH YOUR ACTUAL BUILDING SEGMENTATION CHECKPOINT
MODEL_NAME = "nvidia/segformer-b0-finetuned-ade-512-512"
BUILDING_CLASS_ID = 2

# INPUT / OUTPUT PATHS
INPUT_IMAGE_PATH = "photo.jpg"
OUTPUT_DIR = "outputs"
OUTPUT_VIS_PATH = os.path.join(OUTPUT_DIR, "final_dashboard.png")
OUTPUT_JSON_PATH = os.path.join(OUTPUT_DIR, "results.json")

# TILE SETTINGS
TILE_SIZE = 512
OVERLAP = 64

# MASK SETTINGS
BUILDING_CLASS_ID = 1       # ASSUMES 0=BACKGROUND, 1=BUILDING
MASK_THRESHOLD = 0.5
MIN_BUILDING_AREA = 20      # PIXELS

# =========================================================
# UTILS
# =========================================================

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def load_rgb_image(image_path: str) -> np.ndarray:
    img = Image.open(image_path).convert("RGB")
    return np.array(img)

def normalize_score(x, min_val, max_val):
    if max_val == min_val:
        return 0.0
    x = max(min(x, max_val), min_val)
    return (x - min_val) / (max_val - min_val)

# =========================================================
# PREPROCESS / TILING
# =========================================================

def make_tiles(image: np.ndarray, tile_size: int = 512, overlap: int = 64):
    h, w, c = image.shape
    stride = tile_size - overlap
    tiles = []

    for y in range(0, h, stride):
        for x in range(0, w, stride):
            y2 = min(y + tile_size, h)
            x2 = min(x + tile_size, w)

            tile = image[y:y2, x:x2]
            pad_bottom = tile_size - tile.shape[0]
            pad_right = tile_size - tile.shape[1]

            if pad_bottom > 0 or pad_right > 0:
                tile = cv2.copyMakeBorder(
                    tile,
                    0, pad_bottom,
                    0, pad_right,
                    borderType=cv2.BORDER_REFLECT
                )

            tiles.append({
                "x": x,
                "y": y,
                "x2": x2,
                "y2": y2,
                "tile": tile
            })
    return tiles

def stitch_mask(tiles, image_shape, tile_size=512):
    h, w = image_shape[:2]
    full_mask = np.zeros((h, w), dtype=np.float32)
    weight = np.zeros((h, w), dtype=np.float32)

    for item in tiles:
        x, y, x2, y2 = item["x"], item["y"], item["x2"], item["y2"]
        pred = item["pred_mask"][:(y2-y), :(x2-x)]

        full_mask[y:y2, x:x2] += pred
        weight[y:y2, x:x2] += 1.0

    weight[weight == 0] = 1.0
    full_mask /= weight
    return full_mask

# =========================================================
# MODEL LOAD / INFERENCE
# =========================================================

def load_model(model_name: str):
    processor = SegformerImageProcessor.from_pretrained(model_name)
    model = SegformerForSemanticSegmentation.from_pretrained(model_name)
    model.eval()
    return processor, model

@torch.no_grad()
def predict_tile(tile_rgb: np.ndarray, processor, model, building_class_id=1):
    inputs = processor(images=tile_rgb, return_tensors="pt")

    outputs = model(**inputs)
    logits = outputs.logits  # [B, C, H, W]

    upsampled_logits = torch.nn.functional.interpolate(
        logits,
        size=tile_rgb.shape[:2],
        mode="bilinear",
        align_corners=False
    )

    probs = torch.softmax(upsampled_logits, dim=1)[0]
    building_prob = probs[building_class_id].cpu().numpy()
    return building_prob

# =========================================================
# POSTPROCESS: MASK -> POLYGONS
# =========================================================

def mask_to_polygons(binary_mask: np.ndarray, min_area: int = 20):
    contours, _ = cv2.findContours(
        binary_mask.astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    polygons = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue

        perimeter = cv2.arcLength(cnt, True)
        x, y, w, h = cv2.boundingRect(cnt)
        polygon = cnt.squeeze(axis=1).tolist()

        if len(polygon) < 3:
            continue

        polygons.append({
            "polygon": polygon,
            "area": float(area),
            "perimeter": float(perimeter),
            "bbox": [int(x), int(y), int(w), int(h)],
            "cx": float(x + w / 2.0),
            "cy": float(y + h / 2.0),
            "width": int(w),
            "height": int(h),
            "aspect_ratio": float(w / h) if h > 0 else 1.0
        })

    return polygons

# =========================================================
# FEATURES / RULE-BASED LAND USE
# =========================================================

def compute_global_features(polygons, image_shape):
    h, w = image_shape[:2]
    total_area = h * w

    building_count = len(polygons)
    built_up_area = sum(p["area"] for p in polygons)
    built_up_ratio = built_up_area / total_area if total_area > 0 else 0.0
    avg_building_area = built_up_area / building_count if building_count > 0 else 0.0

    return {
        "building_count": building_count,
        "built_up_area_pixels": built_up_area,
        "built_up_ratio": built_up_ratio,
        "avg_building_area": avg_building_area
    }

def classify_polygon_landuse(poly, global_density):
    area = poly["area"]
    ar = poly["aspect_ratio"]

    # SIMPLE HEURISTICS
    # SMALL / MANY / DENSE -> RESIDENTIAL
    # LARGE BLOCKS -> COMMERCIAL
    # MIDDLE -> MIXED

    if area < 180 and global_density > 0.18:
        return "Residential", 0.72
    elif area > 500 or ar > 2.2:
        return "Commercial", 0.70
    else:
        return "Mixed", 0.61

def classify_all_polygons(polygons, global_features):
    out = []
    density = global_features["built_up_ratio"]

    counts = {"Residential": 0, "Commercial": 0, "Mixed": 0}

    for poly in polygons:
        label, conf = classify_polygon_landuse(poly, density)
        item = poly.copy()
        item["land_use"] = label
        item["confidence"] = float(conf)
        out.append(item)
        counts[label] += 1

    total = max(len(polygons), 1)
    distribution = {
        "residential_percent": round(100.0 * counts["Residential"] / total, 2),
        "commercial_percent": round(100.0 * counts["Commercial"] / total, 2),
        "mixed_percent": round(100.0 * counts["Mixed"] / total, 2),
    }

    dominant = max(
        [("Residential", counts["Residential"]),
         ("Commercial", counts["Commercial"]),
         ("Mixed", counts["Mixed"])],
        key=lambda x: x[1]
    )[0]

    return out, distribution, dominant

# =========================================================
# DEVELOPMENT SCORING
# =========================================================

def compute_density_heatmap(binary_mask: np.ndarray, window_size: int = 51):
    mask_float = binary_mask.astype(np.float32)
    heat = cv2.GaussianBlur(mask_float, (window_size, window_size), 0)
    heat = heat / (heat.max() + 1e-8)
    return heat

def compute_development_score(global_features):
    built_up_ratio = global_features["built_up_ratio"]
    building_count = global_features["building_count"]
    avg_area = global_features["avg_building_area"]

    built_score = normalize_score(built_up_ratio, 0.02, 0.60)
    count_score = normalize_score(building_count, 10, 1500)
    area_score = normalize_score(avg_area, 30, 400)

    score = (0.50 * built_score + 0.30 * count_score + 0.20 * area_score) * 100.0

    if score < 25:
        level = "Low"
    elif score < 50:
        level = "Moderate"
    elif score < 75:
        level = "High"
    else:
        level = "Very High"

    return round(score, 2), level

# =========================================================
# VISUALIZATION
# =========================================================

def draw_building_overlay(image, polygons):
    canvas = image.copy()
    for p in polygons:
        pts = np.array(p["polygon"], dtype=np.int32)
        cv2.polylines(canvas, [pts], True, (255, 255, 255), 1)
    return canvas

def draw_landuse_overlay(image, polygons):
    canvas = image.copy()

    color_map = {
        "Residential": (0, 0, 255),   # RED IN BGR
        "Commercial": (255, 0, 0),    # BLUE IN BGR
        "Mixed": (0, 255, 255)        # YELLOW IN BGR
    }

    overlay = canvas.copy()
    for p in polygons:
        pts = np.array(p["polygon"], dtype=np.int32)
        color = color_map[p["land_use"]]
        cv2.fillPoly(overlay, [pts], color)

    alpha = 0.35
    canvas = cv2.addWeighted(overlay, alpha, canvas, 1 - alpha, 0)

    for p in polygons:
        pts = np.array(p["polygon"], dtype=np.int32)
        cv2.polylines(canvas, [pts], True, (255, 255, 255), 1)

    return canvas

def make_dashboard(original, building_overlay, landuse_overlay, heatmap, stats, save_path):
    ensure_dir(os.path.dirname(save_path))

    fig = plt.figure(figsize=(14, 9))

    ax1 = plt.subplot(2, 2, 1)
    ax1.imshow(building_overlay)
    ax1.set_title("Building Footprints")
    ax1.axis("off")

    ax2 = plt.subplot(2, 2, 2)
    ax2.imshow(landuse_overlay)
    ax2.set_title("Land Use Classification")
    ax2.axis("off")

    ax3 = plt.subplot(2, 2, 3)
    ax3.imshow(original)
    ax3.imshow(heatmap, alpha=0.45, cmap="jet")
    ax3.set_title("Development Density")
    ax3.axis("off")

    ax4 = plt.subplot(2, 2, 4)
    ax4.axis("off")

    text = (
        f"Buildings Detected: {stats['buildings_detected']}\n"
        f"Built-Up Area: {stats['built_up_area_percent']}%\n"
        f"Development Level: {stats['development_level']}\n"
        f"Density Score: {stats['density_score']}\n"
        f"Dominant Land Use: {stats['dominant_land_use']}\n"
        f"Residential: {stats['land_use_distribution']['residential_percent']}%\n"
        f"Commercial: {stats['land_use_distribution']['commercial_percent']}%\n"
        f"Mixed: {stats['land_use_distribution']['mixed_percent']}%"
    )

    ax4.text(0.02, 0.95, text, va="top", fontsize=13)

    plt.tight_layout()
    plt.savefig(save_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

# =========================================================
# MAIN PIPELINE
# =========================================================

def run_pipeline(input_image_path: str):
    ensure_dir(OUTPUT_DIR)

    image = load_rgb_image(input_image_path)
    processor, model = load_model(MODEL_NAME)

    # TILE + PREDICT
    tiles = make_tiles(image, TILE_SIZE, OVERLAP)
    for item in tiles:
        pred_prob = predict_tile(item["tile"], processor, model, BUILDING_CLASS_ID)
        item["pred_mask"] = pred_prob

    # STITCH
    prob_mask = stitch_mask(tiles, image.shape, TILE_SIZE)

    # THRESHOLD
    binary_mask = (prob_mask >= MASK_THRESHOLD).astype(np.uint8)

    # CLEANUP
    kernel = np.ones((3, 3), np.uint8)
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)

    # POLYGONS
    polygons = mask_to_polygons(binary_mask, MIN_BUILDING_AREA)

    # FEATURES
    global_features = compute_global_features(polygons, image.shape)

    # LAND USE
    polygons_with_labels, distribution, dominant = classify_all_polygons(polygons, global_features)

    # DEVELOPMENT
    density_score, development_level = compute_development_score(global_features)
    heatmap = compute_density_heatmap(binary_mask)

    # VISUALS
    building_overlay = draw_building_overlay(image, polygons_with_labels)
    landuse_overlay_bgr = draw_landuse_overlay(cv2.cvtColor(image, cv2.COLOR_RGB2BGR), polygons_with_labels)
    landuse_overlay = cv2.cvtColor(landuse_overlay_bgr, cv2.COLOR_BGR2RGB)

    stats = {
        "buildings_detected": int(global_features["building_count"]),
        "built_up_area_percent": round(global_features["built_up_ratio"] * 100.0, 2),
        "development_level": development_level,
        "density_score": density_score,
        "dominant_land_use": dominant,
        "land_use_distribution": distribution
    }

    make_dashboard(
        original=image,
        building_overlay=building_overlay,
        landuse_overlay=landuse_overlay,
        heatmap=heatmap,
        stats=stats,
        save_path=OUTPUT_VIS_PATH
    )

    results = {
        "stats": stats,
        "polygons": polygons_with_labels
    }

    with open(OUTPUT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("DONE")
    print(f"DASHBOARD SAVED TO: {OUTPUT_VIS_PATH}")
    print(f"JSON SAVED TO: {OUTPUT_JSON_PATH}")

if __name__ == "__main__":
    run_pipeline(INPUT_IMAGE_PATH)