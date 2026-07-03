# 🌌 Realty_AI: Smart Real Estate Insight Platform

Realty_AI is a hybrid real estate intelligence platform that combines traditional structured property valuation regression with geospatial computer vision analysis. By fusing architectural details with satellite and aerial images, it delivers highly accurate property value estimations and localized geographical insights.

---

## 1. Problem Statement

Determining the exact market value of a residential property is a challenging problem for buyers, sellers, and financial institutions. Conventional property valuation methods suffer from two key limitations:
1. **Insular Architectural Focus**: Traditional platforms rely purely on structured data (e.g., bedrooms, square footage, building year). They fail to capture visual, environmental, and landscaping features that immediately influence buyers—such as swimming pools, surrounding waterbodies, extensive gardens, and private tennis courts.
2. **Disconnected Spatial Context**: Static databases lack live geospatial insights. Home values are strongly linked to local neighborhood dynamics, transportation corridors, and proximity to crucial amenities (schools, hospitals, parks), which are hard to query dynamically.

**Realty_AI** solves this by providing a dual-engine estimation pipeline. Users can predict prices based on either high-detail structural configurations (Ames Housing XGBoost engine) or direct satellite image analysis (YOLOv8 + OpenCV + Gradient Boosting engine). The platform geocodes queries, maps adjacent residential zones, and extracts proximity metrics to critical local amenities to provide a complete real estate analysis.

---

## 2. System Architecture

The following diagram illustrates the interaction between the React frontend, the FastAPI backend, the ML/CV models, and external geospatial APIs:

```mermaid
graph TD
    %% Frontend Layer
    subgraph Frontend [React Frontend - Vite + Tailwind]
        UI[User Interface Dashboard]
        Map[React-Leaflet Interactive Map]
        State[React Context State Manager]
    end

    %% Backend Layer
    subgraph Backend [FastAPI Backend Web Server]
        Main[main.py Lifespan & Middleware]
        
        subgraph Routers [API Routes]
            LR[location_router]
            PR[prediction_router]
            SR[satellite_router]
        end
        
        subgraph Managers [ML Model Singletons]
            MM[ModelManager]
            SMM[SatelliteModelManager]
        end
    end

    %% Models Layer
    subgraph ML_CV [Models & Processing]
        XGB[XGBoost Regressor - Ames Housing]
        YOLO[YOLOv8n - Object Detection]
        CV[OpenCV Heuristics - HSV Segmentation]
        GBR[Gradient Boosting Regressor]
    end

    %% External Layer
    subgraph External_APIs [Geospatial APIs]
        OSM[OpenStreetMap Nominatim API]
        ESRI[ESRI World Imagery Map Server]
    end

    %% Data Flows
    UI <--> State
    Map <--> State
    State <--> |HTTP Requests| Routers

    LR <--> |Geocode / Reverse-Geocode| OSM
    SR <--> |Fetch Imagery Tiles| ESRI
    
    PR --> |Structured Predict| MM
    SR --> |Satellite Predict| SMM
    
    MM --> |Inference| XGB
    SMM --> |Inference| YOLO
    SMM --> |Image Processing| CV
    SMM --> |Inference| GBR

    classDef react fill:#61dafb,stroke:#333,stroke-width:2px,color:#000;
    classDef fastapi fill:#009688,stroke:#333,stroke-width:2px,color:#fff;
    classDef ml fill:#ff9800,stroke:#333,stroke-width:2px,color:#000;
    classDef api fill:#4caf50,stroke:#333,stroke-width:2px,color:#fff;
    
    class UI,Map,State react;
    class Main,LR,PR,SR,MM,SMM fastapi;
    class XGB,YOLO,CV,GBR ml;
    class OSM,ESRI api;
```

---

## 3. User Flow

This diagram traces the actions a user takes on the Realty_AI platform to obtain valuations and explore locations:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant FE as Frontend Dashboard
    participant BE as FastAPI Backend
    participant OSM as OpenStreetMap API
    participant ESRI as ESRI Imagery API
    participant ML as ML/CV Pipeline

    User->>FE: Open Realty_AI Dashboard
    FE->>BE: Query Model & Component Health
    BE-->>FE: Return Health & Ready Status (XGB & YOLO Loaded)
    
    alt Structured Input Valuation
        User->>FE: Fill out architectural characteristics (Size, Quality, Baths)
        FE->>BE: POST /api/v1/predictions/predict
        BE->>ML: Run XGBoost Regressor (Impute & Scale)
        ML-->>BE: Estimated House Price ($)
        BE-->>FE: Return JSON Response
        FE-->>User: Display Estimated House Price on Dashboard
    
    else Coordinates / Satellite Valuation
        User->>FE: Enter Location Address or Lat/Lon
        FE->>BE: GET /api/v1/location/search
        BE->>OSM: Geocode query address
        OSM-->>BE: Coordinates (Lat, Lon)
        BE-->>FE: Return Coordinates & Update Map View
        
        User->>FE: Click "Estimate via Satellite"
        FE->>BE: POST /api/v1/satellite/predict-by-coords (Lat, Lon, Zoom)
        BE->>ESRI: Fetch Satellite Imagery Tile
        ESRI-->>BE: Raw Image Bytes
        BE->>ML: Run YOLOv8 (Boats/Parking) + OpenCV HSV (Pools/Gardens/Water)
        ML->>ML: Fit features vector to Gradient Boosting Regressor
        ML-->>BE: Predicted Price + Feature Coordinates
        BE-->>FE: Return Price + Bounding Boxes + base64 Tile Image
        FE-->>User: Render Map Overlay with Bounding Boxes & Price Summary
    end
```

---

## 4. Technical Workflows

### Structured Data Valuation Pipeline
```mermaid
graph LR
    Input[Raw House Features] --> Imp[Median / Mode Imputation]
    Imp --> Scaler[StandardScaler Transformation]
    Scaler --> Derive[Feature Derivation: HouseAge, TotalSF, TotalBaths]
    Derive --> XGB[XGBoost Regressor Model]
    XGB --> Price[Sale Price USD]
```

### Satellite & Aerial Image Analysis Pipeline
```mermaid
graph TD
    Raw[Satellite Tile / Uploaded Image] --> Split{Split Processing}
    
    %% Object Detection
    Split -->|Deep Learning| YOLO[YOLOv8n COCO Detector]
    YOLO -->|Detect class 8| Boats[Boat Conf Score]
    YOLO -->|Detect classes 2,5,7| Parking[Vehicles Conf Score]
    
    %% Digital Image Processing
    Split -->|OpenCV Color Mask| HSV[Convert to HSV Space]
    HSV -->|Blue Hue range| Pools[Pool Area Ratio]
    HSV -->|Dark Blue range| Water[Waterbody Area Ratio]
    HSV -->|Green Hue range| Gardens[Garden Area Ratio]
    HSV -->|Teal/Blue range| Courts[Tennis Court Area Ratio]
    HSV -->|Dark Slate range| Solar[Solar Panel Area Ratio]
    
    %% Convergence
    Boats & Parking & Pools & Water & Gardens & Courts & Solar --> Feed[Construct Features Vector]
    Feed --> GBR[Gradient Boosting Regressor]
    GBR --> RegPrice[GBR Estimated Price]
    
    %% Base Baseline
    Feed --> Form[Deterministic Pricing Weight Formula]
    Form --> FormPrice[Formula Baseline Price]
    
    RegPrice & FormPrice --> Out[Combine Price, Detections & Bounding Boxes]
```

---

## 5. Activity Diagram (Geospatial Exploration)

This diagram details the sequence of backend activities triggered when a user explores a geospatial location:

```mermaid
stateDiagram-v2
    [*] --> RequestReceived : User queries coordinates
    state RequestReceived {
        --> SearchAddress
        --> SpiralSampling
    }
    
    state SearchAddress {
        [*] --> GeocodeQuery
        GeocodeQuery --> NominatimAPI
        NominatimAPI --> ExtractCoords
    }
    
    state SpiralSampling {
        [*] --> CalculateFibonacciPoints
        CalculateFibonacciPoints --> ReverseGeocodePoint : 12 points sampled
        ReverseGeocodePoint --> ExtractDistinctSuburbs
        ExtractDistinctSuburbs --> CalculateHaversineDistances
    }
    
    ExtractCoords --> FetchNearbyAmenities
    CalculateHaversineDistances --> FetchNearbyAmenities
    
    state FetchNearbyAmenities {
        [*] --> QueryBBox
        QueryBBox --> FilterByCategories : Schools, Hospitals, Parks, Banks, Markets
        FilterByCategories --> MapAmenitiesAndDistances
    }
    
    FetchNearbyAmenities --> ReturnGeospatialBundle
    ReturnGeospatialBundle --> [*]
```

---

## 6. Use Case Diagram

```mermaid
leftToRightDirection
fcg
    actor User as "Real Estate User"
    actor OSM as "Nominatim Server (External)"
    actor ESRI as "ESRI Imagery Map Server (External)"
    
    rectangle Realty_AI_System {
        usecase UC1 as "Estimate Price via Structured Characteristics"
        usecase UC2 as "Search & Geocode Locations"
        usecase UC3 as "Explore Nearby Suburbs (Spiral Search)"
        usecase UC4 as "Discover Local Proximity Amenities"
        usecase UC5 as "Estimate Price via Coordinates"
        usecase UC6 as "Estimate Price via Image Upload"
        usecase UC7 as "View Model Info & Performance Metrics"
    }

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7

    UC2 --> OSM
    UC3 --> OSM
    UC4 --> OSM
    UC5 --> ESRI
```

---

## 7. Accuracy & Evaluation Metrics

The Realty_AI machine learning algorithms are tested on rigorous hold-out validation sets. The table below compares the performance of the current structured/satellite models against the pre-version models:

| Engine / Model | Target Target | Dataset Source | Algorithm | R² Score | Mean Absolute Error (MAE) | RMSE | MAPE (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Structured Model (Current)** | `SalePrice` ($ USD) | Ames Housing (OpenML) | XGBoost Regressor | **0.9176** | **$15,757.21** | **$25,135.20** | **9.52%** |
| **Structured Model (Pre-Version)** | `Price` ($ AUD) | Melbourne Housing | XGBoost Pipeline | **0.8487** | **$152,139.86** | **$245,180.73** | **14.09%** |
| **Satellite Model (Current)** | `Price` ($ USD) | Synthetic (5k formulas) | Gradient Boosting | **0.9306** | **$2,446,843.77** | *N/A* | *N/A* |
| **Satellite Model (Pre-Version)** | *N/A* (Footprints only) | Ade20k Aerial Imagery | SegFormer (Ade-512) | *N/A* | *N/A* | *N/A* | *N/A* |

> [!NOTE]
> * The **Ames Structured Model (Current)** achieves a higher $R^2$ score (**91.76%** vs **84.87%**) and lower relative percentage error (**9.52%** vs **14.09%**) than the Melbourne Model (Pre-version) due to the inclusion of structural, basement, and material quality characteristics.
> * The **Satellite Model (Current)** uses Gradient Boosting to map detected image features directly to home pricing, whereas the **Pre-Version** model only extracted contours for land density mapping without performing numerical house price estimations.

For a detailed file-by-file codebase walkthrough, feature list, and ML/data mining implementation details, see [PROJECT_DETAILS.md](file:///home/vasterk/Realty_AI/PROJECT_DETAILS.md).

---

## 8. Role of Backend & Frontend in AI/ML Projects

In modern AI/ML applications, separating the responsibilities of the backend and frontend is crucial:

### The Backend: The Heavy Lifter
* **Model Lifecycle Management**: Pre-loads heavy models (like YOLOv8 weights and XGBoost regressors) into memory on server startup to ensure instant, sub-second API responses.
* **Pipeline Integration**: Chains computer vision (OpenCV color heuristics) and deep learning (YOLO) together before passing normalized numerical features into regression models.
* **API Standardization**: Validates client requests using schemas (Pydantic) and manages timeouts, rate-limiting, and error-handling when contacting third-party geospatial providers (Nominatim, ESRI).

### The Frontend: The User Experience (UX) Catalyst
* **Asynchronous State Management**: Handles loading spinners, progress trackers, and error message transitions, preventing the UI from freezing during model runs.
* **Interactive Data Visualization**: Renders complex geographic data (suburb boundaries, amenity nodes, satellite layers) using Leaflet and overlays SVG/HTML5 bounding boxes over detected pools, gardens, or solar panels based on coordinates returned from the backend.
* **Partial inputs rendering**: Dynamically shows predicted prices as users fill out forms, adapting the request payload on the fly.

---

## 9. Local Setup Tutorial

### Prerequisites
* Python 3.10+ installed
* Node.js v18+ and npm installed

---

### Step 1: Backend Setup
1. **Navigate to project root directory**:
   ```bash
   cd /home/vasterk/Realty_AI
   ```
2. **Create Python virtual environment**:
   ```bash
   python3 -m venv venv
   ```
3. **Activate virtual environment**:
   ```bash
   source venv/bin/activate
   ```
4. **Install Python packages**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. **Run the FastAPI server**:
   ```bash
   uvicorn main:app --port 8000 --reload
   ```
   *The server will load the trained artifacts from `/artifacts` (or train from scratch if missing) and start listening on `http://127.0.0.1:8000`.*

---

### Step 2: Frontend Setup
1. **Navigate to the frontend folder**:
   ```bash
   cd /home/vasterk/Realty_AI/frontend
   ```
2. **Install node packages**:
   *If you encounter React peer dependency version conflicts, run:*
   ```bash
   npm install --legacy-peer-deps
   ```
3. **Handle filesystem execution permissions** *(important for environments with `noexec` mounts)*:
   If Vite fails to build or start due to `Permission denied` on `vite` or `esbuild` binaries, run:
   ```bash
   chmod -R +x node_modules/.bin
   chmod +x node_modules/@esbuild/linux-x64/bin/esbuild
   ```
4. **Run the React development server**:
   If a shell permission error persists on `npm run dev`, run Vite directly via Node:
   ```bash
   node node_modules/vite/bin/vite.js
   ```
   *The frontend dashboard will be available at `http://localhost:5173`.*

---

## 10. Screenshots & Video Demonstrations

### Application Interfaces
*Coming soon!*
<!-- 
Please place screenshots in `/artifacts` and embed them below:
![Landing Page](/artifacts/screenshots/landing.png)
![Satellite Analysis Overlay](/artifacts/screenshots/satellite_analysis.png)
![Amenities Exploration Dashboard](/artifacts/screenshots/amenities.png)
-->

### Video Walkthrough
*Coming soon!*
<!--
Please upload the video demonstration to `/artifacts` and link it below:
[Realty_AI Walkthrough Video](/artifacts/videos/walkthrough.mp4)
-->
