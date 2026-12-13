"""
ml_utils.py
-----------
Utility functions for the Crop Recommendation ML model.
- train_and_save_model(): trains a Random Forest on crop_recommendation.csv and saves it.
- predict_crop(): loads the saved model and returns a prediction + confidence.
"""

import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score

# ── Paths ────────────────────────────────────────────────────────────────────
DATA_PATH  = os.path.join("data", "crop_recommendation.csv")
MODEL_PATH = os.path.join("models", "crop_model.pkl")
ENCODER_PATH = os.path.join("models", "label_encoder.pkl")

# Crop emoji mapping for a nicer UI
CROP_EMOJI = {
    "rice": "🌾", "maize": "🌽", "chickpea": "🫘", "kidneybeans": "🫘",
    "pigeonpeas": "🫘", "mothbeans": "🫘", "mungbean": "🫘", "blackgram": "🫘",
    "lentil": "🫘", "pomegranate": "🍎", "banana": "🍌", "mango": "🥭",
    "grapes": "🍇", "watermelon": "🍉", "muskmelon": "🍈", "apple": "🍎",
    "orange": "🍊", "papaya": "🍈", "coconut": "🥥", "cotton": "🌿",
    "jute": "🌿", "coffee": "☕",
}


def train_and_save_model():
    """
    Loads the crop dataset, trains a Random Forest classifier,
    saves the model and label encoder to the models/ directory.
    Returns the test accuracy as a float.
    """
    df = pd.read_csv(DATA_PATH)

    X = df[["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]]
    y = df["label"]

    # Encode string labels to integers
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    accuracy = accuracy_score(y_test, model.predict(X_test))

    # Save both model and encoder
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(le, ENCODER_PATH)

    return round(accuracy * 100, 2)


def load_model():
    """Loads and returns the saved model and label encoder."""
    model = joblib.load(MODEL_PATH)
    le    = joblib.load(ENCODER_PATH)
    return model, le


def ensure_model_exists():
    """
    Checks whether the model file exists.
    If not, trains and saves it automatically (runs once on first use).
    Returns the accuracy if newly trained, else None.
    """
    if not os.path.exists(MODEL_PATH) or not os.path.exists(ENCODER_PATH):
        accuracy = train_and_save_model()
        return accuracy
    return None


def predict_crop(n, p, k, temperature, humidity, ph, rainfall):
    """
    Predicts the best crop for the given soil/climate parameters.

    Returns:
        crop_name (str): e.g. 'rice'
        emoji     (str): e.g. '🌾'
        confidence(float): prediction confidence as a percentage (0–100)
    """
    ensure_model_exists()
    model, le = load_model()

    features = pd.DataFrame(
        [[n, p, k, temperature, humidity, ph, rainfall]],
        columns=["N", "P", "K", "temperature", "humidity", "ph", "rainfall"],
    )
    pred_encoded = model.predict(features)[0]
    pred_proba   = model.predict_proba(features)[0]

    crop_name  = le.inverse_transform([pred_encoded])[0]
    confidence = round(pred_proba[pred_encoded] * 100, 1)
    emoji      = CROP_EMOJI.get(crop_name, "🌱")

    return crop_name, emoji, confidence


def get_feature_importances():
    """
    Returns a DataFrame of feature importances from the trained model.
    Used by the Insights Dashboard.
    """
    ensure_model_exists()
    model, _ = load_model()
    features = ["N", "P", "K", "Temperature", "Humidity", "pH", "Rainfall"]
    importance_df = pd.DataFrame({
        "Feature":    features,
        "Importance": model.feature_importances_,
    }).sort_values("Importance", ascending=False)
    return importance_df
