import os
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# ============================================================
# FILES
# ============================================================

INPUT_FILE = "physiotherapy_video_features.csv"
MODEL_FILE = "physiotherapy_model.pkl"

# ============================================================
# LOAD DATA
# ============================================================

print("\n==============================================")
print("AI PHYSIOTHERAPY MODEL TRAINING")
print("==============================================\n")

if not os.path.exists(INPUT_FILE):
    print("ERROR: Dataset not found:")
    print(os.path.abspath(INPUT_FILE))
    exit()

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded successfully")
print("Samples:", len(df))
print("Columns:", len(df.columns))


# ============================================================
# REMOVE NON-ML COLUMNS
# ============================================================

# These columns are identifiers / target information
# and should not be given to the model.

DROP_COLUMNS = [
    "exercise",
    "label",
    "video"
]

X = df.drop(columns=DROP_COLUMNS)

y = df["label"]


# ============================================================
# CONVERT TARGET
# ============================================================

# Correct = 1
# Incorrect = 0

y = y.map({
    "Correct": 1,
    "Incorrect": 0
})


# ============================================================
# HANDLE MISSING / INFINITE VALUES
# ============================================================

X = X.replace(
    [np.inf, -np.inf],
    np.nan
)

X = X.fillna(
    X.median(numeric_only=True)
)

# Any remaining missing values
X = X.fillna(0)


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

print("\nSplitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training samples:", len(X_train))
print("Testing samples :", len(X_test))


# ============================================================
# RANDOM FOREST
# ============================================================

print("\nTraining Random Forest...")

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

model.fit(
    X_train,
    y_train
)

print("Training completed!")


# ============================================================
# PREDICTION
# ============================================================

y_pred = model.predict(X_test)


# ============================================================
# ACCURACY
# ============================================================

accuracy = accuracy_score(
    y_test,
    y_pred
)

print("\n==============================================")
print("MODEL PERFORMANCE")
print("==============================================")

print(
    f"\nAccuracy: {accuracy * 100:.2f}%"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

print("\nClassification Report:\n")

print(
    classification_report(
        y_test,
        y_pred,
        target_names=[
            "Incorrect",
            "Correct"
        ],
        zero_division=0
    )
)


# ============================================================
# CONFUSION MATRIX
# ============================================================

cm = confusion_matrix(
    y_test,
    y_pred
)

print("\nConfusion Matrix:")
print(cm)


# ============================================================
# FEATURE IMPORTANCE
# ============================================================

importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nTop 15 Important Features:")

print(
    importance.head(15).to_string(index=False)
)


# ============================================================
# SAVE MODEL
# ============================================================

joblib.dump(
    {
        "model": model,
        "features": list(X.columns)
    },
    MODEL_FILE
)

print("\n==============================================")
print("MODEL SAVED SUCCESSFULLY")
print("==============================================")

print(
    "\nModel file:"
)

print(
    os.path.abspath(MODEL_FILE)
)

print("\n==============================================")
print("DONE")
print("==============================================")