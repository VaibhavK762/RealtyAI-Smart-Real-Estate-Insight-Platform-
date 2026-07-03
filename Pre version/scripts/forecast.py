import pandas as pd
from prophet import Prophet
import os

# FIX PATH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "../dataset/melb_timeseries.csv")


def get_region_ts(region):
    data = pd.read_csv(DATA_PATH)
    data["ds"] = pd.to_datetime(data["ds"])
    
    region_df = data[data["Regionname"] == region]
    
    if region_df.empty:
        return None
    
    return region_df[["ds", "y"]]


def forecast_region(region):

    df = get_region_ts(region)

    if df is None:
        return None

    model = Prophet()
    model.fit(df)

    future = model.make_future_dataframe(periods=6, freq="ME")
    forecast = model.predict(future)

    result = forecast[["ds", "yhat"]].tail(6)

    # CLEAN OUTPUT
    result["yhat"] = result["yhat"].astype(int)

    return result