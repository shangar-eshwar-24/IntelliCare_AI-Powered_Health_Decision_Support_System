"""Prescription Drug Interaction Checker API."""
import pandas as pd
import os
from itertools import combinations
from flask import Blueprint, request, jsonify

prescription_bp = Blueprint('prescription', __name__)

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'drug_interactions.csv')

_drug_db = None


def load_drug_db():
    global _drug_db
    if _drug_db is None:
        df = pd.read_csv(DATA_PATH)
        _drug_db = df
    return _drug_db


def check_pair(drug_a: str, drug_b: str, db: pd.DataFrame):
    """Check if two drugs interact. Returns interaction dict or None."""
    a = drug_a.strip().lower()
    b = drug_b.strip().lower()

    for _, row in db.iterrows():
        ra = str(row['drug_a']).lower()
        rb = str(row['drug_b']).lower()
        if (a == ra and b == rb) or (a == rb and b == ra):
            return {
                'drug_a': drug_a,
                'drug_b': drug_b,
                'severity': row['severity'],
                'warning': row['warning']
            }
    return None


SAFETY_ADVICE = {
    'High': [
        '🚨 DO NOT take these medications together without immediate medical supervision.',
        'Contact your doctor or pharmacist URGENTLY.',
        'This combination may cause life-threatening reactions.'
    ],
    'Moderate': [
        '⚠️ Use with caution. Consult your doctor before taking both together.',
        'Your doctor may need to adjust dosages.',
        'Monitor for unusual symptoms and report them promptly.'
    ],
    'Low': [
        'ℹ️ Minor interaction detected. Follow specific timing instructions.',
        'Generally safe if taken at the recommended time intervals.',
        'Inform your pharmacist about all medications you are taking.'
    ]
}


@prescription_bp.route('/api/check-prescription', methods=['POST'])
def check_prescription():
    try:
        data = request.get_json(force=True)
        medicines = data.get('medicines', [])

        if not medicines:
            return jsonify({'error': 'No medicines provided'}), 400
        if len(medicines) < 2:
            return jsonify({
                'success': True,
                'interactions': [],
                'safe': True,
                'message': 'Only one medicine provided. Add more medicines to check for interactions.',
                'medicines_checked': medicines
            })

        db = load_drug_db()
        interactions = []

        for drug_a, drug_b in combinations(medicines, 2):
            result = check_pair(drug_a, drug_b, db)
            if result:
                result['safety_advice'] = SAFETY_ADVICE.get(result['severity'], SAFETY_ADVICE['Low'])
                interactions.append(result)

        # Sort by severity (High first)
        severity_order = {'High': 0, 'Moderate': 1, 'Low': 2}
        interactions.sort(key=lambda x: severity_order.get(x['severity'], 3))

        has_high = any(i['severity'] == 'High' for i in interactions)
        has_moderate = any(i['severity'] == 'Moderate' for i in interactions)

        if has_high:
            overall = 'dangerous'
            summary = 'DANGEROUS interactions detected. Seek medical advice immediately.'
        elif has_moderate:
            overall = 'caution'
            summary = 'Moderate interactions found. Consult your doctor or pharmacist.'
        elif interactions:
            overall = 'minor'
            summary = 'Minor interactions found. Follow timing instructions carefully.'
        else:
            overall = 'safe'
            summary = 'No known interactions detected between the listed medicines.'

        return jsonify({
            'success': True,
            'medicines_checked': medicines,
            'interactions': interactions,
            'interaction_count': len(interactions),
            'overall_status': overall,
            'summary': summary
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prescription_bp.route('/api/medicines-list', methods=['GET'])
def get_medicines():
    """Return list of medicines in the database."""
    try:
        db = load_drug_db()
        meds = set(db['drug_a'].tolist() + db['drug_b'].tolist())
        return jsonify({'medicines': sorted(list(meds))})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
