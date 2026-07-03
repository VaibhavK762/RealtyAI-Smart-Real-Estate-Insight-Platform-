from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import pickle

# IMPORTANT: import transformers
from scripts.custom_transformers import FeatureEngineer, FrequencyEncoder
from scripts.forecast import forecast_region

from typing import List
import pandas as pd

app = FastAPI()


import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(BASE_DIR, "../Models/xgb_pipeline.pkl")

# LOAD MODEL
with open(model_path, "rb") as f:
    model = pickle.load(f)


# -------- INPUT SCHEMA --------
class HouseInput(BaseModel):
    Rooms: float
    Distance: float
    Bathroom: float
    Car: float
    Landsize: float
    BuildingArea: float
    YearBuilt: float
    Lattitude: float
    Longtitude: float

    Property_Type: str
    Sale_Method: str
    Regionname: str

    Suburb: str
    CouncilArea: str

    Date: str


# -------- ROOT --------
@app.get("/")
def home():
    return {"message": "RealtyAI API Running"}


# -------- PREDICT --------
@app.post("/predict")
def predict(data: HouseInput):

    df = pd.DataFrame([data.dict()])

    prediction = model.predict(df)[0]

    return {
        "predicted_price": int(prediction)
    }

@app.get("/forecast")
def get_forecast(region: str):

    result = forecast_region(region)

    if result is None:
        return {"error": "Region not found"}

    return result.to_dict(orient="records")

@app.post("/predict-batch")
def predict_batch(data: dict):

    properties = data.get("properties")

    if not properties:
        return {"error": "No properties provided"}

    df = pd.DataFrame(properties)

    # Predict using your pipeline
    preds = model.predict(df)

    # Clean output
    preds = [int(p) for p in preds]

    return {"predictions": preds}

@app.post("/analyze-batch")
def analyze_batch(data: dict):

    properties = data.get("properties")

    if not properties:
        return {"error": "No properties provided"}

    df = pd.DataFrame(properties)

    # ---------- PRICE ----------
    prices = model.predict(df)
    prices = [int(p) for p in prices]

    # ---------- FORECAST ----------
    results = []

    for i, prop in enumerate(properties):

        region = prop.get("Regionname")

        forecast = forecast_region(region)

        if forecast is not None:
            forecast = forecast.to_dict(orient="records")

        results.append({
            "input": prop,
            "predicted_price": prices[i],
            "forecast": forecast
        })

    return results