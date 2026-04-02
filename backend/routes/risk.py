"""Health Risk Calculator API — Diabetes & Heart Disease."""
import pickle
import os
import numpy as np
from flask import Blueprint, request, jsonify

risk_bp = Blueprint('risk', __name__)

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')

DIABETES_TIPS = {
    'low': [
        'Maintain a healthy, balanced diet',
        'Exercise regularly (150 min/week)',
        'Keep BMI in healthy range (18.5-24.9)',
        'Get annual blood glucose screening'
    ],
    'moderate': [
        'Reduce sugar and refined carbohydrate intake',
        'Increase physical activity to 30+ min/day',
        'Lose 5-7% body weight if overweight',
        'Consult doctor for glucose tolerance test',
        'Monitor blood sugar regularly'
    ],
    'high': [
        'CONSULT YOUR DOCTOR IMMEDIATELY',
        'Strict diabetic diet - avoid all sugars',
        'Daily blood glucose monitoring required',
        'Start prescribed medication as advised',
        'Join a diabetes management program'
    ]
}

HEART_TIPS = {
    'low': [
        'Maintain heart-healthy diet (low fat, low sodium)',
        'Regular aerobic exercise (150 min/week)',
        'Avoid smoking and limit alcohol',
        'Annual blood pressure and cholesterol check'
    ],
    'moderate': [
        'Follow Mediterranean or DASH diet',
        'Reduce saturated fat and sodium intake',
        'Exercise 30+ minutes daily',
        'Manage stress through yoga or meditation',
        'Check blood pressure weekly'
    ],
    'high': [
        'CONSULT A CARDIOLOGIST URGENTLY',
        'Take prescribed heart medications regularly',
        'Strict low-sodium, low-fat diet',
        'Avoid strenuous physical activity without medical clearance',
        'Monitor BP and heart rate daily'
    ]
}

_models = {}


def load_models():
    global _models
    if not _models:
        with open(os.path.join(MODEL_DIR, 'diabetes_model.pkl'), 'rb') as f:
            _models['diabetes'] = pickle.load(f)
        with open(os.path.join(MODEL_DIR, 'heart_model.pkl'), 'rb') as f:
            _models['heart'] = pickle.load(f)
    return _models


def risk_category(probability: float) -> str:
    if probability < 30:
        return 'low'
    elif probability < 65:
        return 'moderate'
    else:
        return 'high'


@risk_bp.route('/api/risk-calculate', methods=['POST'])
def calculate_risk():
    try:
        data = request.get_json(force=True)

        required = ['age', 'gender', 'bmi', 'blood_pressure', 'glucose']
        missing = [f for f in required if f not in data]
        if missing:
            return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

        age = float(data['age'])
        gender = 1 if str(data['gender']).lower() in ['male', 'm', '1'] else 0
        bmi = float(data['bmi'])
        bp = float(data['blood_pressure'])
        glucose = float(data['glucose'])

        # Validation
        if not (1 <= age <= 120):
            return jsonify({'error': 'Age must be between 1 and 120'}), 400
        if not (10 <= bmi <= 70):
            return jsonify({'error': 'BMI must be between 10 and 70'}), 400
        if not (40 <= bp <= 250):
            return jsonify({'error': 'Blood pressure must be between 40 and 250 mmHg'}), 400
        if not (50 <= glucose <= 500):
            return jsonify({'error': 'Glucose must be between 50 and 500 mg/dL'}), 400

        models = load_models()

        # Diabetes prediction
        dia_feat = np.array([[age, gender, bmi, bp, glucose]])
        dia_proba = models['diabetes'].predict_proba(dia_feat)[0]
        dia_percent = round(float(dia_proba[1]) * 100, 1)
        dia_cat = risk_category(dia_percent)

        # Heart disease prediction (uses cholesterol; we estimate from BP as proxy)
        estimated_cholesterol = bp * 1.8 + bmi * 2.5 + age * 0.5
        heart_feat = np.array([[age, gender, bmi, bp, estimated_cholesterol]])
        heart_proba = models['heart'].predict_proba(heart_feat)[0]
        heart_percent = round(float(heart_proba[1]) * 100, 1)
        heart_cat = risk_category(heart_percent)

        return jsonify({
            'success': True,
            'diabetes': {
                'risk_percent': dia_percent,
                'category': dia_cat,
                'tips': DIABETES_TIPS[dia_cat]
            },
            'heart_disease': {
                'risk_percent': heart_percent,
                'category': heart_cat,
                'tips': HEART_TIPS[heart_cat]
            },
            'inputs': {
                'age': age,
                'gender': 'Male' if gender == 1 else 'Female',
                'bmi': bmi,
                'blood_pressure': bp,
                'glucose': glucose
            }
        })

    except FileNotFoundError:
        return jsonify({'error': 'Models not trained yet. Run utils/train_models.py first.'}), 503
    except ValueError as e:
        return jsonify({'error': f'Invalid input value: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
