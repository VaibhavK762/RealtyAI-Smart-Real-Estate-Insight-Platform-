# Realty_AI Project Details & Codebase Walkthrough

This document provides a comprehensive technical guide to the architecture, files, functions, scripts, machine learning (ML), and data mining techniques implemented in **Realty_AI**.

---

## 1. Overall System Architecture

Realty_AI is a hybrid real estate intelligence platform that combines traditional structured regression with geospatial computer vision analysis.

The system is decoupled into:
1. **Frontend (React + Vite + Tailwind CSS)**: Interactive UI featuring a dashboard, Leaflet geospatial maps, and data entry forms.
2. **Backend (FastAPI Web Server)**: High-performance ASGI Python server that hosts machine learning managers, processes geospatial queries, and serves REST APIs.
3. **Machine Learning Layer**:
   - **Structured Predictor**: XGBoost Regressor trained on Ames Housing data.
   - **Geospatial/Satellite Predictor**: Hybrid pipeline combining YOLOv8 (object detection), OpenCV (color analysis and image segmentations), and a Gradient Boosting Regressor (price estimation).

---

## 2. File-by-File Breakdown

### Root-Level Files

#### 1. [main.py](file:///home/vasterk/Realty_AI/main.py)
The entry point of the FastAPI application.
* **Lifespan Manager (`lifespan`)**: Pre-loads both `ModelManager` and `SatelliteModelManager` singletons on startup. This prevents cold-start delays when users request predictions.
* **CORS Middleware**: Allows cross-origin requests from frontend servers (defaulting to `http://localhost:5173`).
* **Router Inclusion**: Mounts prediction, satellite, and location routers under `/api/v1`.

#### 2. [house_price_pipeline.py](file:///home/vasterk/Realty_AI/house_price_pipeline.py)
A standalone script that showcases the training, preprocessing, evaluation, and inference of the structured XGBoost model.
* **`fetch_openml`**: Downloads the Ames Housing dataset.
* **Preprocessing**: Imputes numerical features with the median and categorical features with the mode, then encodes using one-hot encoding.
* **Feature Engineering**: Calculates `HouseAge`, `YearsSinceRemod`, `TotalSF`, and `TotalBaths`.
* **Inference Sample**: Simulates price predictions for a small older home, an average family home, and a luxury home.
* **Top Features**: Extracts and visualizes the top 10 feature importances.

---

### Machine Learning Layer (`/ml`)

#### 1. [ml/model.py](file:///home/vasterk/Realty_AI/ml/model.py)
Contains the `ModelManager` singleton, responsible for structured Ames Housing price predictions.
* **`load()`**: Checks if pre-trained artifacts (`model.json`, `scaler.pkl`, etc.) exist in `/artifacts`. If yes, it loads them instantly. If not, it triggers `train_and_save()`.
* **`train_and_save()`**:
  - Imputes missing numerical values via `SimpleImputer(strategy="median")`.
  - Imputes missing categorical values via `SimpleImputer(strategy="most_frequent")`.
  - Scales inputs using `StandardScaler`.
  - Trains an `XGBRegressor` with hyperparameters tuned for regression.
  - Computes and pickles performance metrics ($R^2$, MAE, RMSE, MAPE).
* **`predict()` & `predict_batch()`**: Handles inference. Fills in missing inputs with the median parameters of the dataset to support partial inputs from the user.
* **`top_features()`**: Returns the relative importances of features.

#### 2. [ml/satellite_model.py](file:///home/vasterk/Realty_AI/ml/satellite_model.py)
Contains the `SatelliteModelManager` singleton. It runs object detection and image analysis on satellite/aerial photographs.
* **`load()`**: Loads the YOLOv8 model (`yolov8n.pt`) and the Gradient Boosting Regressor (`satellite_gbr.pkl`).
* **`train_and_save()`**: Generates a synthetic dataset of 5,000 houses based on feature coefficients ($20M base value + pool/tennis court/garden/boat/parking weights + normal noise) to train the `GradientBoostingRegressor`.
* **`_extract_features(image_bytes)`**: The main computer vision extraction pipeline:
  - **YOLOv8 Inference**: Detects COCO classes `8` (Boat) and `2, 5, 7` (Car, Bus, Truck mapping to Parking Space).
  - **OpenCV HSV Segmentation**: Converts the image to HSV (Hue, Saturation, Value) color space and segments areas of interest using binary masks:
    - *Swimming Pools*: Small bright blue rectangles (`HSV (95, 80, 120)` to `(130, 255, 255)`).
    - *Waterbodies*: Large dark blue/teal areas (`HSV (85, 40, 60)` to `(140, 255, 255)`).
    - *Gardens*: Green vegetation zones (`HSV (35, 40, 40)` to `(85, 255, 255)`).
    - *Tennis Courts*: Vibrant blue-green surfaces (`HSV (85, 60, 100)` to `(100, 255, 255)`).
    - *Solar Panels*: Dark slate-grey arrays (`HSV (100, 20, 20)` to `(140, 120, 100)`).
  - **Contour Bounding Boxes**: Extracts the largest contour of segmented regions and calculates normalized coordinates `[x1, y1, x2, y2]` to return bounding boxes to the client.
* **`predict_from_coords(lat, lon, zoom)`**: Uses latitude, longitude, and zoom to calculate the mercator projection tile coordinates. It fetches the aerial tile directly from the **ESRI World Imagery** map service and runs `predict(image_bytes)`.

---

### Router Layer (`/routers`)

#### 1. [routers/prediction.py](file:///home/vasterk/Realty_AI/routers/prediction.py)
Exposes endpoints for the structured model.
* **`POST /predict`**: Takes a partial house feature JSON, runs single-house inference, and returns predicted price.
* **`POST /predict/batch`**: Takes up to 100 houses and returns batch predictions.
* **`GET /model-info`**: Returns the $R^2$, MAE, RMSE, MAPE metrics and top 10 important features.

#### 2. [routers/satellite.py](file:///home/vasterk/Realty_AI/routers/satellite.py)
Exposes endpoints for satellite imagery.
* **`POST /predict`**: Accepts an uploaded JPG/PNG image and runs CV analysis + Gradient Boosting Regressor price estimation.
* **`POST /predict-by-coords`**: Fetches tile coordinates, retrieves the ESRI tile, runs CV analysis, and returns the price prediction along with a base64 encoded string of the satellite image.
* **`GET /model-info`**: Returns coefficients, detectable features list, and GBR model performance metrics.

#### 3. [routers/location.py](file:///home/vasterk/Realty_AI/routers/location.py)
Provides geospatial intelligence.
* **`GET /search`**: Geocodes address queries using the **OSM Nominatim API**.
* **`GET /residential`**: Resolves suburb and neighborhood names around a given lat/lon. It samples points in a Fibonacci spiral within a given radius and runs Nominatim reverse geocoding on each point, returning unique suburbs along with distance metrics and ESRI tile URLs.
* **`GET /amenities`**: Returns counts and coordinates of nearby healthcare (`hospital`, `clinic`), education (`school`, `university`), transport (`airport`, `bus station`), commercial (`bank`, `supermarket`, `pharmacy`), and leisure (`park`, `restaurant`, `cafe`) locations.

---

### Schemas Layer (`/schemas`)
Defines the Pydantic data validation and JSON schemas.
* **[schemas/house.py](file:///home/vasterk/Realty_AI/schemas/house.py)**: Validates attributes like `OverallQual`, `GrLivArea`, `GarageCars`, etc.
* **[schemas/location.py](file:///home/vasterk/Realty_AI/schemas/location.py)**: Structures API search queries and suburb / amenity geocoding details.
* **[schemas/satellite.py](file:///home/vasterk/Realty_AI/schemas/satellite.py)**: Structures request bodies for coordinates and returns bounding boxes + estimated prices.

---

## 3. Machine Learning (ML) & Data Mining Techniques

### Machine Learning
* **Gradient Boosted Decision Trees (XGBoost Regressor)**:
  Used for structured price predictions. Decision tree ensembles excel at learning complex non-linear interactions between variables (e.g., quality vs. size vs. age) without requiring scaling of target variables.
* **Gradient Boosting Regressor (Scikit-Learn GBR)**:
  Used to estimate values from satellite-detected feature confidence scores (0.0 to 1.0). GBR minimizes squared loss by iteratively adding decision trees that model residuals.
* **Deep Learning Object Detection (YOLOv8n)**:
  State-of-the-art CNN-based object detector used to identify boats, cars, trucks, and buses in satellite imagery. YOLO (You Only Look Once) performs regression to output bounding boxes and class probabilities in a single forward pass, ensuring sub-second response times.

### Data Mining & Feature Engineering
* **Geospatial Clustering & Neighbor Sampling**:
  - **Fibonacci Spiral Sampling**: Generates evenly distributed points inside a radial search area to fetch neighborhoods without hitting heavy relational database limits or Overpass queries.
  - **Haversine Distance**: Computes great-circle distances between coordinate pairs on a sphere:
    $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta\lambda}{2}\right)}\right)$$
* **Missing Value Imputation**:
  - Numerical features are imputed with the **median** value of the training set to remain robust against outliers.
  - Categorical features are imputed with the **mode** (most frequent class) to preserve representative categories.
* **Feature Synthesis**:
  - `HouseAge`: Current Year (2010) - `YearBuilt`.
  - `YearsSinceRemod`: Current Year (2010) - `YearRemodAdd`.
  - `TotalSF`: Basement SF + Above Ground Living Area SF.
  - `TotalBaths`: Full Bathrooms + 0.5 * Half Bathrooms.
* **One-Hot Encoding**:
  Converts categoricals into binary columns, dropping the first category to avoid multi-collinearity issues.
* **Frequency Encoding**:
  Used in the pre-version model to replace categorical high-cardinality values (like Suburb or CouncilArea) with their relative frequency probabilities in the training split. This controls dimensionality.

---

## 4. Pre-Version Model Comparison Analysis

### Structured Regression Comparison
The pre-version structured model was trained on the **Melbourne Housing Dataset** (predicting Australian dollar prices in Melbourne), whereas the current model is trained on the **Ames Housing Dataset** (predicting US dollar prices in Ames, Iowa).

* **Melbourne Model (Pre-version)**:
  - Dataset size: 13,580 rows.
  - Features: 19 base features (Rooms, Bathroom, Car, Landsize, Suburb, Region, etc.).
  - Pipeline: Uses custom transformers (`FeatureEngineer` and `FrequencyEncoder`), categorical one-hot encoding, StandardScaler, and XGBoost inside GridSearchCV.
  - Best Test Set Metrics: $R^2 = 0.8487$, MAE = $152,139.86 AUD, MAPE = 14.09%.
* **Ames Model (Current)**:
  - Dataset size: 2,930 rows.
  - Features: 79 highly detailed columns (Neighborhood, RoofStyle, Heating, KitchenQual, Fireplaces, etc.).
  - Pipeline: Standard median/mode imputation, StandardScaler, XGBoost Regressor with 500 estimators.
  - Best Test Set Metrics: $R^2 = 0.9176$, MAE = $15,757.21 USD, MAPE = 9.52%.

**Key Takeaways**:
The current Ames model is significantly more accurate relative to its dataset, achieving a **91.76%** explained variance ($R^2$) compared to the Melbourne model's **84.87%**. Its Mean Absolute Percentage Error (MAPE) is also lower (9.52% vs 14.09%). This is because the Ames Housing dataset contains detailed structural parameters (like exterior conditions, basement configurations, and material qualities) that are highly correlated with sales price.

### Satellite Model Comparison
* **Pre-Version**:
  - Uses `nvidia/segformer-b0-finetuned-ade-512-512` (Semantic Segmentation transformer).
  - Segments building footprints in aerial imagery, extracts polygonal boundaries, and estimates development density scores and land use categories (Residential, Commercial, Mixed) using hard-coded heuristic thresholds.
  - **Does not predict real estate price.**
* **Current**:
  - Uses `YOLOv8n` to detect physical assets (Boats, Parking/Cars) and `OpenCV HSV masks` to detect landscaping assets (Swimming Pools, Waterbodies, Gardens, Tennis Courts, Solar Panels).
  - Passes these detected scores into a `GradientBoostingRegressor`.
  - **Predicts house price end-to-end** using coordinates or uploaded imagery.

**Conclusion**:
The current satellite model is a major upgrade. It introduces machine learning-based object detection (YOLOv8) and connects visual observations directly to economic valuation using Gradient Boosting regression, matching the primary product objective of Realty_AI. The pre-version's SegFormer building footprint extractor could be added as a complementary feature, but it lacks the price-prediction capabilities of the current implementation.
