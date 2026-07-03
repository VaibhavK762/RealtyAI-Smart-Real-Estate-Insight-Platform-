import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import r2_score
from xgboost import XGBRegressor

from scripts.custom_transformers import FeatureEngineer, FrequencyEncoder

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

data_path = os.path.join(BASE_DIR, "../dataset/melb_data.csv")
model_path = os.path.join(BASE_DIR, "../Models/xgb_pipeline.pkl")

data = pd.read_csv(data_path)

np.random.seed(42)


# RENAME
data.rename(columns={
    "Type": "Property_Type",
    "Method": "Sale_Method"
}, inplace=True)

# CLEAN CATEGORICAL
data["Property_Type"] = data["Property_Type"].replace({
    "h":"House","u":"Unit","t":"Townhouse"
})

data["Sale_Method"] = data["Sale_Method"].replace({
    "S":"Sold","SP":"Sold_Prior","PI":"Passed_In",
    "VB":"Vendor_Bid","SA":"Sold_After"
})

# FREQ ENCODING
data["CouncilArea"] = data["CouncilArea"].fillna("Unknown")
data["Suburb"] = data["Suburb"].fillna("Unknown")

# DROP IRRELEVANT
data = data.drop(columns=[
    "Address","SellerG","Postcode","Bedroom2"
])

# SPLIT TARGET
X = data.drop("Price", axis=1)
y = data["Price"]

# FEATURES
categorical_features = ["Property_Type","Sale_Method","Regionname"]

numeric_features = [
    "Rooms","Distance","Bathroom","Car","Landsize",
    "BuildingArea","YearBuilt","Lattitude","Longtitude",
    "BuildingArea_missing","YearBuilt_missing",
    "Sale_Year","Sale_Month","Property_Age_At_Sale",
    "CouncilArea_freq","Suburb_freq"
]

# TRANSFORMERS
cat_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])

num_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# PREPROCESSOR
preprocessor = ColumnTransformer([
    ("cat", cat_transformer, categorical_features),
    ("num", num_transformer, numeric_features)
])

# PIPELINE
pipeline = Pipeline([
    ("feature_eng", FeatureEngineer()),
    ("freq", FrequencyEncoder(columns=["Suburb", "CouncilArea"])),
    ("preprocessor", preprocessor),
    ("regressor", XGBRegressor(random_state=42,n_jobs=-1))
])

# SPLIT
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# GRIDSEARCH
param_grid = {
    "regressor__n_estimators": [200, 300],
    "regressor__max_depth": [3, 5],
    "regressor__learning_rate": [0.05, 0.1],
    "regressor__subsample": [0.8],
    "regressor__colsample_bytree": [0.8]
}

grid = GridSearchCV(
    pipeline,
    param_grid,
    cv=5,
    scoring="r2",
    n_jobs=-1,
    verbose=2
)

# TRAIN
grid.fit(X_train, y_train)

# BEST MODEL
best_model = grid.best_estimator_

# PREDICT
y_pred = best_model.predict(X_test)

# RESULT
print("Best Params:", grid.best_params_)
print("R2 Score:", r2_score(y_test, y_pred))

import pickle

with open(model_path, "wb") as f:
    pickle.dump(best_model, f)