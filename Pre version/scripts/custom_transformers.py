#Custom transformer
from sklearn.base import BaseEstimator, TransformerMixin
import pandas as pd
import numpy as np

class FeatureEngineer(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        X = X.copy()

        # DATE FEATURES
        if "Date" in X.columns:
            X["Date"] = pd.to_datetime(X["Date"], dayfirst=True, errors="coerce")
            X["Sale_Year"] = X["Date"].dt.year
            X["Sale_Month"] = X["Date"].dt.month
            X = X.drop(columns=["Date"])

        # FIX YEAR
        if "YearBuilt" in X.columns:
            X.loc[X["YearBuilt"] < 1800, "YearBuilt"] = np.nan

        # MISSING FLAGS
        if "BuildingArea" in X.columns:
            X["BuildingArea_missing"] = X["BuildingArea"].isnull().astype(int)

        if "YearBuilt" in X.columns:
            X["YearBuilt_missing"] = X["YearBuilt"].isnull().astype(int)

        # PROPERTY AGE
        if "Sale_Year" in X.columns and "YearBuilt" in X.columns:
            X["Property_Age_At_Sale"] = X["Sale_Year"] - X["YearBuilt"]
            X["Property_Age_At_Sale"] = X["Property_Age_At_Sale"].clip(lower=0)

        return X

class FrequencyEncoder(BaseEstimator, TransformerMixin):
    def __init__(self, columns):
        self.columns = columns
        self.freq_maps = {}

    def fit(self, X, y=None):
        for col in self.columns:
            freq = X[col].value_counts(normalize=True)
            self.freq_maps[col] = freq
        return self

    def transform(self, X):
        X = X.copy()
        for col in self.columns:
            X[col + "_freq"] = X[col].map(self.freq_maps[col])
            X[col + "_freq"] = X[col + "_freq"].fillna(0)
        return X