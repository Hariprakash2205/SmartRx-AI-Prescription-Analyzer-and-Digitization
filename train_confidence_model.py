import pandas as pd
import joblib
import os

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

print("SCRIPT STARTED")

# -------------------------
# LOAD DATASET
# -------------------------
df = pd.read_csv("synthetic_confidence_dataset.csv")

X = df[["risk_score", "disease_conf", "medicine_count", "recency"]]
y = df["label"]

# -------------------------
# SCALE FEATURES
# -------------------------
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# -------------------------
# TRAIN / TEST SPLIT
# -------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)

# -------------------------
# TRAIN LOGISTIC REGRESSION
# -------------------------
model = LogisticRegression()
model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)

print("Model trained successfully!")
print("Test Accuracy:", round(accuracy * 100, 2), "%")

# -------------------------
# SAVE MODEL
# -------------------------
model_dir = os.path.join("prescriptions", "ai")
os.makedirs(model_dir, exist_ok=True)

joblib.dump(model, os.path.join(model_dir, "confidence_model.pkl"))
joblib.dump(scaler, os.path.join(model_dir, "confidence_scaler.pkl"))

print("Model saved inside prescriptions/ai/")


print("SCRIPT FINISHED")

