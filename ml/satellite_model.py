"""
Satellite Image House Price Prediction
Pipeline (from VikrantVDeo/House-Price-Prediction-Using-Satellite-Imagery):
  1. YOLOv8n (pretrained COCO) detects boats & parking from uploaded image
  2. OpenCV color heuristics detect pools, waterbodies, gardens, tennis courts
  3. Gradient Boosting Regressor (trained on synthetic formula-based data) predicts price

Price formula (from original notebook):
  Base: $20,000,000
  + Swimming Pools  × $1,000,000
  + Tennis Court    × $5,000,000
  + Parking Space   × $1,000,000
  + Waterbodies     × $30,000,000
  + Gardens         × $500,000
  + Boats           × $2,000,000
  + Solar Panels    × $500,000
"""

import base64
import math
import urllib.request
import joblib
import numpy as np
import cv2
import warnings
from pathlib import Path
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from ultralytics import YOLO

warnings.filterwarnings("ignore")

ARTIFACTS_DIR = Path(__file__).parent.parent / "artifacts"

FEATURES = [
    "Swimming Pools", "Waterbodies", "Gardens",
    "Boats", "Parking Space", "Solar Panels", "Tennis Court",
]

PRICE_WEIGHTS = {
    "Swimming Pools":  1_000_000,
    "Waterbodies":    30_000_000,
    "Gardens":           500_000,
    "Boats":           2_000_000,
    "Parking Space":   1_000_000,
    "Solar Panels":      500_000,
    "Tennis Court":    5_000_000,
}
BASE_PRICE = 20_000_000

# COCO class IDs that map to our features
COCO_TO_FEATURE = {
    8: "Boats",          # boat
    2: "Parking Space",  # car
    3: "Parking Space",  # motorcycle
    5: "Parking Space",  # bus
    7: "Parking Space",  # truck
}


class SatelliteModelManager:
    """Singleton: loads YOLOv8 + GBR, runs satellite image inference."""

    _instance: "SatelliteModelManager | None" = None

    def __init__(self) -> None:
        self.yolo: YOLO | None = None
        self.gbr: GradientBoostingRegressor | None = None
        self.metrics: dict = {}
        self.is_ready = False

    @classmethod
    def get_instance(cls) -> "SatelliteModelManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ------------------------------------------------------------------
    # Startup
    # ------------------------------------------------------------------
    def load(self) -> None:
        print("[SatelliteModel] Loading YOLOv8n...")
        self.yolo = YOLO("yolov8n.pt")  # auto-downloads on first run

        gbr_path = ARTIFACTS_DIR / "satellite_gbr.pkl"
        metrics_path = ARTIFACTS_DIR / "satellite_metrics.pkl"

        if gbr_path.exists() and metrics_path.exists():
            print("[SatelliteModel] Loading saved GBR...")
            self.gbr     = joblib.load(gbr_path)
            self.metrics = joblib.load(metrics_path)
        else:
            print("[SatelliteModel] No GBR found — training on synthetic data...")
            self.train_and_save()

        self.is_ready = True
        print(f"[SatelliteModel] Ready. R2={self.metrics.get('r2', 0):.4f}")

    # ------------------------------------------------------------------
    # Train GBR on synthetic data (replicates original notebook approach)
    # ------------------------------------------------------------------
    def train_and_save(self) -> None:
        np.random.seed(42)
        n = 5000

        # Feature distributions: confidence-like scores (0–1) or counts
        presence = lambda p, n: np.random.choice([0, 1], n, p=[1 - p, p])

        pools   = presence(0.25, n) * np.random.uniform(0.3, 1.0, n)
        water   = presence(0.15, n).astype(float)
        gardens = presence(0.40, n) * np.random.uniform(0.3, 1.0, n)
        boats   = presence(0.20, n) * np.random.uniform(0.3, 1.0, n)
        parking = presence(0.55, n) * np.random.uniform(0.3, 1.0, n)
        solar   = presence(0.30, n) * np.random.uniform(0.3, 1.0, n)
        tennis  = presence(0.10, n) * np.random.uniform(0.3, 1.0, n)

        X = np.column_stack([pools, water, gardens, boats, parking, solar, tennis])

        price = (
            BASE_PRICE
            + pools   * PRICE_WEIGHTS["Swimming Pools"]
            + tennis  * PRICE_WEIGHTS["Tennis Court"]
            + parking * PRICE_WEIGHTS["Parking Space"]
            + water   * PRICE_WEIGHTS["Waterbodies"]
            + gardens * PRICE_WEIGHTS["Gardens"]
            + boats   * PRICE_WEIGHTS["Boats"]
            + solar   * PRICE_WEIGHTS["Solar Panels"]
            + np.random.normal(0, 3_000_000, n)   # realistic noise
        )

        X_train, X_test, y_train, y_test = train_test_split(
            X, price, test_size=0.2, random_state=42
        )

        self.gbr = GradientBoostingRegressor(
            n_estimators=200, max_depth=4, learning_rate=0.1, random_state=42
        )
        self.gbr.fit(X_train, y_train)

        y_pred = self.gbr.predict(X_test)
        self.metrics = {
            "r2":  round(float(r2_score(y_test, y_pred)), 4),
            "mae": round(float(mean_absolute_error(y_test, y_pred)), 2),
        }

        ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.gbr,     ARTIFACTS_DIR / "satellite_gbr.pkl")
        joblib.dump(self.metrics, ARTIFACTS_DIR / "satellite_metrics.pkl")
        print(f"[SatelliteModel] GBR saved. R2={self.metrics['r2']}")

    # ------------------------------------------------------------------
    # Feature extraction from image bytes — returns features + detections
    # ------------------------------------------------------------------
    def _extract_features(self, image_bytes: bytes) -> tuple[dict[str, float], list[dict]]:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img   = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Could not decode image. Ensure it is a valid JPEG/PNG.")

        img_h, img_w = img.shape[:2]
        total_px   = img_h * img_w
        features   = {f: 0.0 for f in FEATURES}
        detections = []  # [{feature, confidence, bbox: [x1,y1,x2,y2] normalized}]

        # ── 1. YOLOv8: Boats & Vehicles (conf=0.10 for satellite objects) ──
        results = self.yolo(img, conf=0.10, verbose=False)[0]
        vehicle_boxes = []
        boat_confs    = []

        for box in results.boxes:
            cls_id = int(box.cls[0])
            conf   = float(box.conf[0])
            feat   = COCO_TO_FEATURE.get(cls_id)
            if feat == "Boats":
                boat_confs.append(conf)
                x1, y1, x2, y2 = box.xyxyn[0].tolist()
                detections.append({
                    "feature":    "Boats",
                    "confidence": round(conf, 4),
                    "bbox":       [round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)],
                })
            elif feat == "Parking Space":
                x1, y1, x2, y2 = box.xyxyn[0].tolist()
                vehicle_boxes.append({"conf": conf, "bbox": [x1, y1, x2, y2]})

        if boat_confs:
            features["Boats"] = float(np.max(boat_confs))

        # ── 2. OpenCV Color & Texture Heuristics ──────────────────────────
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # ── 2a. Paved Surface / Parking Space & Driveway ─────────────────
        # Paved surfaces (asphalt/concrete driveways & parking lots): low sat, mid brightness
        paved_mask = cv2.inRange(hsv, (0, 0, 30), (180, 60, 200))
        paved_contours, _ = cv2.findContours(paved_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        paved_candidates = []
        for c in paved_contours:
            area = cv2.contourArea(c)
            ratio = area / total_px
            if 0.01 <= ratio <= 0.35:
                cx, cy, cw, ch = cv2.boundingRect(c)
                paved_candidates.append({
                    "bbox": [cx / img_w, cy / img_h, (cx + cw) / img_w, (cy + ch) / img_h],
                    "ratio": ratio
                })

        parking_dets = []
        if vehicle_boxes:
            for v in vehicle_boxes:
                vx1, vy1, vx2, vy2 = v["bbox"]
                vw = vx2 - vx1
                vh = vy2 - vy1
                # Expand bounding box ~1.8x to cover the surrounding parking space / driveway in front of car
                margin_x = max(vw * 0.8, 0.06)
                margin_y = max(vh * 0.8, 0.06)
                px1 = max(0.0, vx1 - margin_x)
                py1 = max(0.0, vy1 - margin_y)
                px2 = min(1.0, vx2 + margin_x)
                py2 = min(1.0, vy2 + margin_y)

                score = min(0.65 + v["conf"] * 0.35, 1.0)
                parking_dets.append({
                    "feature":    "Parking Space",
                    "confidence": round(score, 4),
                    "bbox":       [round(px1, 4), round(py1, 4), round(px2, 4), round(py2, 4)],
                })
        elif paved_candidates:
            paved_candidates.sort(key=lambda x: x["ratio"], reverse=True)
            best_paved = paved_candidates[0]
            score = min(best_paved["ratio"] * 12.0, 0.85)
            parking_dets.append({
                "feature":    "Parking Space",
                "confidence": round(score, 4),
                "bbox":       [round(b, 4) for b in best_paved["bbox"]],
            })

        for pd in parking_dets:
            detections.append(pd)
        if parking_dets:
            features["Parking Space"] = float(np.max([d["confidence"] for d in parking_dets]))

        # ── 2b. Swimming Pools vs. Tennis Courts (with Disambiguation) ───
        # Swimming Pool: bright cyan/blue water (H: 88-132, S: 65-255, V: 125-255)
        pool_mask = cv2.inRange(hsv, (88, 65, 125), (132, 255, 255))
        
        # Tennis Court: blue, green, or clay court surfaces
        court_blue  = cv2.inRange(hsv, (92, 35, 60), (115, 180, 190))
        court_green = cv2.inRange(hsv, (35, 35, 60), (85, 200, 190))
        court_clay  = cv2.inRange(hsv, (0, 40, 70), (15, 220, 210))
        court_mask  = cv2.bitwise_or(cv2.bitwise_or(court_blue, court_green), court_clay)

        pool_candidates = []
        pool_contours, _ = cv2.findContours(pool_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in pool_contours:
            area  = cv2.contourArea(c)
            ratio = area / total_px
            if 0.0006 < ratio < 0.06:
                cx, cy, cw, ch = cv2.boundingRect(c)
                aspect   = max(cw, ch) / max(min(cw, ch), 1)
                solidity = area / max(cw * ch, 1)
                pool_candidates.append({
                    "bbox": [cx / img_w, cy / img_h, (cx + cw) / img_w, (cy + ch) / img_h],
                    "ratio": ratio, "aspect": aspect, "solidity": solidity,
                })

        court_candidates = []
        court_contours, _ = cv2.findContours(court_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in court_contours:
            area  = cv2.contourArea(c)
            ratio = area / total_px
            if 0.0025 < ratio < 0.12:
                cx, cy, cw, ch = cv2.boundingRect(c)
                aspect   = max(cw, ch) / max(min(cw, ch), 1)
                solidity = area / max(cw * ch, 1)
                # Strict shape constraint for tennis courts: rectangular 1.35-3.0 aspect, solidity >= 0.60
                if 1.35 <= aspect <= 3.0 and solidity >= 0.60:
                    court_candidates.append({
                        "bbox": [cx / img_w, cy / img_h, (cx + cw) / img_w, (cy + ch) / img_h],
                        "ratio": ratio, "aspect": aspect, "solidity": solidity,
                    })

        def _iou(boxA, boxB):
            xA = max(boxA[0], boxB[0])
            yA = max(boxA[1], boxB[1])
            xB = min(boxA[2], boxB[2])
            yB = min(boxA[3], boxB[3])
            interArea = max(0, xB - xA) * max(0, yB - yA)
            boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
            boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])
            return interArea / float(boxAArea + boxBArea - interArea + 1e-6)

        final_pools  = []
        final_courts = []

        for p in pool_candidates:
            is_court = False
            for c in court_candidates:
                if _iou(p["bbox"], c["bbox"]) > 0.15:
                    if 1.4 <= p["aspect"] <= 2.8 and p["solidity"] >= 0.65 and p["ratio"] >= 0.003:
                        is_court = True
                        break
            if not is_court:
                final_pools.append(p)

        for c in court_candidates:
            is_pool = False
            for p in pool_candidates:
                if _iou(c["bbox"], p["bbox"]) > 0.15:
                    if c["ratio"] < 0.003 or c["solidity"] < 0.60:
                        is_pool = True
                        break
            if not is_pool:
                final_courts.append(c)

        if final_pools:
            best_p = max(final_pools, key=lambda x: x["ratio"])
            score  = min(best_p["ratio"] * 25.0, 1.0)
            features["Swimming Pools"] = round(score, 4)
            detections.append({
                "feature":    "Swimming Pools",
                "confidence": round(score, 4),
                "bbox":       [round(b, 4) for b in best_p["bbox"]],
            })

        if final_courts:
            best_c = max(final_courts, key=lambda x: x["ratio"])
            score  = min(best_c["ratio"] * 20.0, 1.0)
            features["Tennis Court"] = round(score, 4)
            detections.append({
                "feature":    "Tennis Court",
                "confidence": round(score, 4),
                "bbox":       [round(b, 4) for b in best_c["bbox"]],
            })

        # ── 2c. Waterbodies ──────────────────────────────────────────────
        water_mask  = cv2.inRange(hsv, (85, 40, 60), (140, 255, 255))
        water_ratio = cv2.countNonZero(water_mask) / total_px
        if water_ratio > 0.15:
            features["Waterbodies"] = 1.0
            w_contours, _ = cv2.findContours(water_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if w_contours:
                cx, cy, cw, ch = cv2.boundingRect(max(w_contours, key=cv2.contourArea))
                detections.append({
                    "feature":    "Waterbodies",
                    "confidence": 1.0,
                    "bbox": [
                        round(cx / img_w, 4), round(cy / img_h, 4),
                        round((cx + cw) / img_w, 4), round((cy + ch) / img_h, 4)
                    ],
                })

        # ── 2d. Gardens ──────────────────────────────────────────────────
        green_mask  = cv2.inRange(hsv, (35, 40, 40), (85, 255, 255))
        green_ratio = cv2.countNonZero(green_mask) / total_px
        if green_ratio > 0.05:
            score = min(green_ratio * 5.0, 1.0)
            features["Gardens"] = round(score, 4)
            g_contours, _ = cv2.findContours(green_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if g_contours:
                cx, cy, cw, ch = cv2.boundingRect(max(g_contours, key=cv2.contourArea))
                detections.append({
                    "feature":    "Gardens",
                    "confidence": round(score, 4),
                    "bbox": [
                        round(cx / img_w, 4), round(cy / img_h, 4),
                        round((cx + cw) / img_w, 4), round((cy + ch) / img_h, 4)
                    ],
                })

        # ── 2e. Solar Panels (with Tree Shade Exclusion & Grid Line Filter) ─
        # Dark navy / blue-black silicon panels (H: 92-135, S: 30-180, V: 30-165)
        solar_color_mask = cv2.inRange(hsv, (92, 30, 30), (135, 180, 165))

        # Dilate green vegetation mask to identify tree shade/shadow zones
        tree_shadow_zone = cv2.dilate(green_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

        # Exclude tree shadows from solar panel mask
        solar_filtered_mask = cv2.bitwise_and(solar_color_mask, cv2.bitwise_not(tree_shadow_zone))

        # Edge grid detection for rooftop panel mounting frames / solar cells
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)

        solar_contours, _ = cv2.findContours(solar_filtered_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        solar_candidates = []
        for c in solar_contours:
            area  = cv2.contourArea(c)
            ratio = area / total_px
            if 0.0008 < ratio < 0.08:
                cx, cy, cw, ch = cv2.boundingRect(c)
                aspect   = max(cw, ch) / max(min(cw, ch), 1)
                solidity = area / max(cw * ch, 1)

                roi_edges = edges[cy:cy+ch, cx:cx+cw]
                edge_density = np.count_nonzero(roi_edges) / max(cw * ch, 1)

                # Solar panels are rectangular grids (aspect 1.05-3.5, solidity >= 0.55, edge_density >= 0.04)
                if 1.05 <= aspect <= 3.5 and solidity >= 0.55 and edge_density >= 0.04:
                    solar_candidates.append({
                        "bbox":  [cx / img_w, cy / img_h, (cx + cw) / img_w, (cy + ch) / img_h],
                        "ratio": ratio,
                    })
        if solar_candidates:
            best_s = max(solar_candidates, key=lambda x: x["ratio"])
            score  = min(best_s["ratio"] * 25.0, 1.0)
            features["Solar Panels"] = round(score, 4)
            detections.append({
                "feature":    "Solar Panels",
                "confidence": round(score, 4),
                "bbox":       [round(b, 4) for b in best_s["bbox"]],
            })

        return features, detections

    # ------------------------------------------------------------------
    # Public: predict from raw image bytes
    # ------------------------------------------------------------------
    def predict(self, image_bytes: bytes) -> dict:
        features, detections = self._extract_features(image_bytes)
        feature_vec = np.array([[features[f] for f in FEATURES]])
        predicted   = float(self.gbr.predict(feature_vec)[0])

        formula_price = BASE_PRICE + sum(
            features[f] * PRICE_WEIGHTS[f] for f in FEATURES
        )

        return {
            "predicted_price":   round(predicted, 2),
            "formula_price":     round(formula_price, 2),
            "detected_features": {k: round(v, 4) for k, v in features.items()},
            "detections":        detections,
        }

    # ------------------------------------------------------------------
    # Fetch ESRI satellite tile from lat/lon/zoom (user-provided code)
    # ------------------------------------------------------------------
    @staticmethod
    def fetch_tile_bytes(lat: float, lon: float, zoom: int) -> tuple[bytes, int, int]:
        lat_rad = math.radians(lat)
        n = 2.0 ** zoom
        x = int((lon + 180.0) / 360.0 * n)
        y = int((1.0 - math.log(math.tan(lat_rad) + (1 / math.cos(lat_rad))) / math.pi) / 2.0 * n)

        url = (
            f"https://services.arcgisonline.com/ArcGIS/rest/services/"
            f"World_Imagery/MapServer/tile/{zoom}/{y}/{x}"
        )
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0",
            "Referer":    "https://www.arcgis.com/",
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            image_bytes = resp.read()

        if len(image_bytes) < 1000:
            raise ValueError(
                f"Tile returned no imagery for lat={lat}, lon={lon}, zoom={zoom}. "
                "Try a different location or lower zoom level."
            )

        return image_bytes, x, y

    # ------------------------------------------------------------------
    # Public: predict from lat/lon coordinates
    # ------------------------------------------------------------------
    def predict_from_coords(self, lat: float, lon: float, zoom: int) -> dict:
        image_bytes, tile_x, tile_y = self.fetch_tile_bytes(lat, lon, zoom)
        result = self.predict(image_bytes)
        result["image_b64"] = base64.b64encode(image_bytes).decode()
        result["tile_info"] = {
            "lat": lat, "lon": lon, "zoom": zoom,
            "tile_x": tile_x, "tile_y": tile_y,
        }
        return result
