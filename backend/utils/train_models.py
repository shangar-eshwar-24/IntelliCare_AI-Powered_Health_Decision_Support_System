"""
Train and save ML models for AI Health Decision Support System.
Run this script once to generate model .pkl files.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODEL_DIR = os.path.join(BASE_DIR, 'models')

os.makedirs(MODEL_DIR, exist_ok=True)

SYMPTOM_COLS = [
    'fever', 'cough', 'fatigue', 'headache', 'nausea', 'vomiting',
    'chest_pain', 'shortness_of_breath', 'sore_throat', 'runny_nose',
    'muscle_pain', 'joint_pain', 'skin_rash', 'diarrhea', 'abdominal_pain',
    'loss_of_appetite', 'sweating', 'chills', 'dizziness', 'back_pain'
]

# --- 1. Symptom Disease Model ---
print("Training symptom disease model...")
df_symp = pd.read_csv(os.path.join(DATA_DIR, 'symptoms_disease.csv'))
X_symp = df_symp[SYMPTOM_COLS]
y_symp = df_symp['disease']

le = LabelEncoder()
y_symp_enc = le.fit_transform(y_symp)

clf_symp = RandomForestClassifier(n_estimators=100, random_state=42)
clf_symp.fit(X_symp, y_symp_enc)

with open(os.path.join(MODEL_DIR, 'symptom_model.pkl'), 'wb') as f:
    pickle.dump({'model': clf_symp, 'label_encoder': le, 'features': SYMPTOM_COLS}, f)
print("  -> symptom_model.pkl saved.")

# --- 2. Diabetes Risk Model ---
print("Training diabetes model...")
df_dia = pd.read_csv(os.path.join(DATA_DIR, 'diabetes.csv'))
X_dia = df_dia[['age', 'gender', 'bmi', 'blood_pressure', 'glucose']]
y_dia = df_dia['diabetes_risk']

clf_dia = LogisticRegression(random_state=42, max_iter=1000)
clf_dia.fit(X_dia, y_dia)

with open(os.path.join(MODEL_DIR, 'diabetes_model.pkl'), 'wb') as f:
    pickle.dump(clf_dia, f)
print("  -> diabetes_model.pkl saved.")

# --- 3. Heart Disease Risk Model ---
print("Training heart disease model...")
df_heart = pd.read_csv(os.path.join(DATA_DIR, 'heart_disease.csv'))
X_heart = df_heart[['age', 'gender', 'bmi', 'blood_pressure', 'cholesterol']]
y_heart = df_heart['heart_risk']

clf_heart = LogisticRegression(random_state=42, max_iter=1000)
clf_heart.fit(X_heart, y_heart)

with open(os.path.join(MODEL_DIR, 'heart_model.pkl'), 'wb') as f:
    pickle.dump(clf_heart, f)
print("  -> heart_model.pkl saved.")

print("\nAll models trained and saved successfully!")
