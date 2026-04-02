"""Symptom-Based Disease Prediction API."""
import pickle
import os
import numpy as np
from flask import Blueprint, request, jsonify

symptom_bp = Blueprint('symptom', __name__)

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'symptom_model.pkl')

SYMPTOM_COLS = [
    'fever', 'cough', 'fatigue', 'headache', 'nausea', 'vomiting',
    'chest_pain', 'shortness_of_breath', 'sore_throat', 'runny_nose',
    'muscle_pain', 'joint_pain', 'skin_rash', 'diarrhea', 'abdominal_pain',
    'loss_of_appetite', 'sweating', 'chills', 'dizziness', 'back_pain'
]

DISEASE_INFO = {
    'Influenza': {
        'severity': 'moderate',
        'precautions': [
            'Rest and stay hydrated',
            'Take paracetamol for fever',
            'Avoid contact with others to prevent spread',
            'Consult a doctor if symptoms worsen'
        ],
        'consult_doctor': True
    },
    'Common Cold': {
        'severity': 'low',
        'precautions': [
            'Rest well and stay warm',
            'Drink plenty of fluids',
            'Over-the-counter cold remedies may help',
            'Gargle with warm salt water for sore throat'
        ],
        'consult_doctor': False
    },
    'Malaria': {
        'severity': 'high',
        'precautions': [
            'Seek IMMEDIATE medical attention',
            'Anti-malarial medications are required',
            'Use mosquito nets and repellents',
            'Stay hydrated and monitor temperature'
        ],
        'consult_doctor': True
    },
    'Dengue': {
        'severity': 'high',
        'precautions': [
            'Seek IMMEDIATE medical attention',
            'Monitor platelet count closely',
            'Stay hydrated - drink lots of fluids',
            'Avoid Aspirin and Ibuprofen'
        ],
        'consult_doctor': True
    },
    'Gastroenteritis': {
        'severity': 'moderate',
        'precautions': [
            'Stay hydrated with ORS (oral rehydration solution)',
            'Eat bland foods (BRAT diet: banana, rice, applesauce, toast)',
            'Avoid dairy, fatty, and spicy foods temporarily',
            'Consult doctor if vomiting persists > 24 hours'
        ],
        'consult_doctor': True
    },
    'Heart Disease': {
        'severity': 'high',
        'precautions': [
            'SEEK EMERGENCY CARE IMMEDIATELY',
            'Avoid physical exertion',
            'Take prescribed medications',
            'Monitor blood pressure and cholesterol levels'
        ],
        'consult_doctor': True
    },
    'Diabetes': {
        'severity': 'moderate',
        'precautions': [
            'Monitor blood glucose levels regularly',
            'Follow diabetic diet - avoid sugar and refined carbs',
            'Exercise regularly (30 mins/day)',
            'Take prescribed medications as directed'
        ],
        'consult_doctor': True
    },
    'Pneumonia': {
        'severity': 'high',
        'precautions': [
            'Requires medical treatment with antibiotics',
            'Rest completely and stay warm',
            'Stay hydrated - drink plenty of fluids',
            'Seek immediate care if breathing worsens'
        ],
        'consult_doctor': True
    },
    'Arthritis': {
        'severity': 'low',
        'precautions': [
            'Apply warm/cold compresses to affected joints',
            'Low-impact exercise like swimming or yoga',
            'Maintain healthy weight to reduce joint stress',
            'Anti-inflammatory medications may help'
        ],
        'consult_doctor': True
    },
    'Typhoid': {
        'severity': 'high',
        'precautions': [
            'Requires antibiotic treatment - see a doctor',
            'Complete bed rest',
            'Eat easily digestible foods',
            'Stay hydrated with clean water'
        ],
        'consult_doctor': True
    },
    'Allergy': {
        'severity': 'low',
        'precautions': [
            'Identify and avoid allergen triggers',
            'Antihistamines can relieve symptoms',
            'Keep windows closed during high pollen season',
            'Consult doctor for allergy testing'
        ],
        'consult_doctor': False
    },
    'Hepatitis': {
        'severity': 'high',
        'precautions': [
            'CONSULT A DOCTOR IMMEDIATELY',
            'Avoid alcohol completely',
            'Rest and eat a nutritious diet',
            'Avoid medications that stress the liver'
        ],
        'consult_doctor': True
    },
    'Migraine': {
        'severity': 'moderate',
        'precautions': [
            'Rest in a dark, quiet room',
            'Apply cold or warm compress to forehead/neck',
            'Stay hydrated and avoid known triggers',
            'Over-the-counter pain relievers may help'
        ],
        'consult_doctor': False
    },
    'Asthma': {
        'severity': 'moderate',
        'precautions': [
            'Use your prescribed inhaler immediately',
            'Avoid triggers like smoke, dust, pet dander',
            'Stay in clean air environments',
            'Seek emergency care if breathing is very difficult'
        ],
        'consult_doctor': True
    },
    'UTI': {
        'severity': 'moderate',
        'precautions': [
            'Drink plenty of water to flush bacteria',
            'Antibiotics are usually required - see a doctor',
            'Avoid irritants like caffeine and alcohol',
            'Take cranberry supplements or juice'
        ],
        'consult_doctor': True
    },
}

_model_cache = None


def load_model():
    global _model_cache
    if _model_cache is None:
        with open(MODEL_PATH, 'rb') as f:
            _model_cache = pickle.load(f)
    return _model_cache


@symptom_bp.route('/api/symptom-predict', methods=['POST'])
def predict_disease():
    try:
        data = request.get_json(force=True)
        symptoms = data.get('symptoms', [])

        if not symptoms:
            return jsonify({'error': 'No symptoms provided'}), 400

        # Convert symptom list to feature vector
        feature_vec = np.zeros(len(SYMPTOM_COLS))
        normalized = [s.lower().replace(' ', '_') for s in symptoms]
        for i, col in enumerate(SYMPTOM_COLS):
            if col in normalized or col.replace('_', ' ') in symptoms:
                feature_vec[i] = 1

        model_data = load_model()
        model = model_data['model']
        le = model_data['label_encoder']

        # Get top-3 predictions
        proba = model.predict_proba([feature_vec])[0]
        top3_idx = np.argsort(proba)[::-1][:3]

        results = []
        for idx in top3_idx:
            disease_name = le.inverse_transform([idx])[0]
            probability = round(float(proba[idx]) * 100, 1)
            info = DISEASE_INFO.get(disease_name, {
                'severity': 'moderate',
                'precautions': ['Consult a healthcare professional'],
                'consult_doctor': True
            })
            results.append({
                'disease': disease_name,
                'probability': probability,
                'severity': info['severity'],
                'precautions': info['precautions'],
                'consult_doctor': info['consult_doctor']
            })

        return jsonify({
            'success': True,
            'input_symptoms': symptoms,
            'predictions': results
        })

    except FileNotFoundError:
        return jsonify({'error': 'Model not trained yet. Run utils/train_models.py first.'}), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@symptom_bp.route('/api/symptoms-list', methods=['GET'])
def get_symptoms():
    """Return available symptom list for UI multi-select."""
    display = [col.replace('_', ' ').title() for col in SYMPTOM_COLS]
    return jsonify({'symptoms': display, 'raw': SYMPTOM_COLS})
