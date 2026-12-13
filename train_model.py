"""Train a demo classifier on generated sensor readings.

For a real deployment, replace the synthetic training data with labelled,
validated historical equipment data and evaluate the model before use.
"""
from pathlib import Path
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.joblib"

def make_training_data(rows=3000, seed=42):
    rng = np.random.default_rng(seed)
    temperature = rng.uniform(45, 110, rows)
    vibration = rng.uniform(0.5, 9.0, rows)
    pressure = rng.uniform(20, 75, rows)
    # Synthetic label rule for demonstration, not an industrial failure standard
    risk = (
        (temperature > 88) |
        (vibration > 6.2) |
        ((temperature > 78) & (vibration > 4.8)) |
        (pressure < 28) |
        (pressure > 69)
    )
    # Add small label noise so the model learns a probabilistic boundary
    flip = rng.random(rows) < 0.035
    labels = np.logical_xor(risk, flip).astype(int)
    X = np.column_stack([temperature, vibration, pressure])
    return X, labels

def train_and_save():
    X, y = make_training_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=160, max_depth=10, min_samples_leaf=3,
        class_weight="balanced", random_state=42
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    print(f"Demo model accuracy: {accuracy_score(y_test, predictions):.3f}")
    print(classification_report(y_test, predictions, target_names=["Normal", "Risk"]))
    joblib.dump(model, MODEL_PATH)
    return model

if __name__ == "__main__":
    train_and_save()
