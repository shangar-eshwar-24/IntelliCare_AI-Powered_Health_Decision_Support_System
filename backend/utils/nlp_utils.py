"""NLP utilities for medical report simplification."""
import re
import string
from collections import Counter

# Abnormal value patterns with ranges
ABNORMAL_PATTERNS = [
    {'pattern': r'hemoglobin[:\s]+(\d+\.?\d*)', 'normal_min': 12.0, 'normal_max': 17.5, 'unit': 'g/dL', 'name': 'Hemoglobin'},
    {'pattern': r'wbc[:\s]+(\d+\.?\d*)', 'normal_min': 4000, 'normal_max': 11000, 'unit': '/µL', 'name': 'WBC Count'},
    {'pattern': r'rbc[:\s]+(\d+\.?\d*)', 'normal_min': 4.1, 'normal_max': 5.9, 'unit': 'million/µL', 'name': 'RBC Count'},
    {'pattern': r'glucose[:\s]+(\d+\.?\d*)', 'normal_min': 70, 'normal_max': 140, 'unit': 'mg/dL', 'name': 'Glucose'},
    {'pattern': r'blood pressure[:\s]+(\d+)', 'normal_min': 60, 'normal_max': 120, 'unit': 'mmHg', 'name': 'Blood Pressure'},
    {'pattern': r'cholesterol[:\s]+(\d+\.?\d*)', 'normal_min': 0, 'normal_max': 200, 'unit': 'mg/dL', 'name': 'Cholesterol'},
    {'pattern': r'creatinine[:\s]+(\d+\.?\d*)', 'normal_min': 0.6, 'normal_max': 1.2, 'unit': 'mg/dL', 'name': 'Creatinine'},
    {'pattern': r'bilirubin[:\s]+(\d+\.?\d*)', 'normal_min': 0.2, 'normal_max': 1.2, 'unit': 'mg/dL', 'name': 'Bilirubin'},
    {'pattern': r'platelets?[:\s]+(\d+)', 'normal_min': 150000, 'normal_max': 400000, 'unit': '/µL', 'name': 'Platelets'},
    {'pattern': r'sodium[:\s]+(\d+\.?\d*)', 'normal_min': 135, 'normal_max': 145, 'unit': 'mEq/L', 'name': 'Sodium'},
    {'pattern': r'potassium[:\s]+(\d+\.?\d*)', 'normal_min': 3.5, 'normal_max': 5.0, 'unit': 'mEq/L', 'name': 'Potassium'},
]

MEDICAL_JARGON = {
    'hemoglobin': 'red blood cell protein (carries oxygen)',
    'leukocytes': 'white blood cells (fight infection)',
    'erythrocytes': 'red blood cells (carry oxygen)',
    'thrombocytes': 'platelets (help clotting)',
    'creatinine': 'kidney waste product',
    'bilirubin': 'liver waste product from broken red blood cells',
    'lymphocytes': 'immune system cells',
    'neutrophils': 'infection-fighting white blood cells',
    'eosinophils': 'allergy/parasite fighting cells',
    'basophils': 'inflammatory response cells',
    'monocytes': 'large immune cells',
    'prothrombin': 'clotting factor produced by liver',
    'albumin': 'main protein in blood',
    'globulin': 'immune proteins in blood',
    'hematocrit': 'percentage of blood that is red blood cells',
    'mcv': 'average size of red blood cells',
    'mch': 'average amount of hemoglobin in each red cell',
    'mchc': 'concentration of hemoglobin in red blood cells',
    'rdw': 'variation in red blood cell size',
    'sgot': 'liver enzyme (AST)',
    'sgpt': 'liver enzyme (ALT)',
    'alkaline phosphatase': 'liver/bone enzyme',
    'urea': 'kidney waste product',
    'uric acid': 'breakdown product of purines',
    'triglycerides': 'type of fat in blood',
    'hdl': 'good cholesterol',
    'ldl': 'bad cholesterol',
    'vldl': 'very bad cholesterol',
    'tsh': 'thyroid stimulating hormone',
    'fasting': 'no food for 8+ hours before test',
    'post-prandial': 'after a meal',
    'ecg': 'heart electrical activity test',
    'eeg': 'brain electrical activity test',
    'mri': 'detailed imaging using magnetic fields',
    'ct scan': 'detailed X-ray imaging',
    'ultrasound': 'imaging using sound waves',
}


def summarize_text(text: str, max_sentences: int = 5) -> str:
    """Simple frequency-based extractive summarization."""
    if not text or len(text.strip()) < 50:
        return text

    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    if len(sentences) <= max_sentences:
        return text

    # Clean and score each sentence by word frequency
    stop_words = set([
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'this', 'that', 'these', 'those', 'it',
        'its', 'as', 'by', 'from', 'up', 'about', 'into', 'through', 'during'
    ])

    word_freq = Counter()
    for sent in sentences:
        words = sent.lower().translate(str.maketrans('', '', string.punctuation)).split()
        for w in words:
            if w not in stop_words and len(w) > 2:
                word_freq[w] += 1

    # Score sentences
    sent_scores = {}
    for i, sent in enumerate(sentences):
        words = sent.lower().translate(str.maketrans('', '', string.punctuation)).split()
        score = sum(word_freq.get(w, 0) for w in words if w not in stop_words)
        sent_scores[i] = score / max(len(words), 1)

    # Pick top sentences, maintaining original order
    top_indices = sorted(sorted(sent_scores, key=sent_scores.get, reverse=True)[:max_sentences])
    return ' '.join(sentences[i] for i in top_indices)


def simplify_medical_text(text: str) -> str:
    """Replace medical jargon with simple explanations."""
    simplified = text
    for term, explanation in MEDICAL_JARGON.items():
        pattern = re.compile(rf'\b{re.escape(term)}\b', re.IGNORECASE)
        simplified = pattern.sub(f'{term} ({explanation})', simplified, count=1)
    return simplified


def detect_abnormal_values(text: str) -> list:
    """Detect abnormal test values in medical report text."""
    abnormals = []
    text_lower = text.lower()

    for item in ABNORMAL_PATTERNS:
        match = re.search(item['pattern'], text_lower)
        if match:
            try:
                value = float(match.group(1))
                is_low = value < item['normal_min']
                is_high = value > item['normal_max']
                if is_low or is_high:
                    status = 'LOW' if is_low else 'HIGH'
                    abnormals.append({
                        'name': item['name'],
                        'value': value,
                        'unit': item['unit'],
                        'status': status,
                        'normal_range': f"{item['normal_min']} - {item['normal_max']} {item['unit']}"
                    })
            except (ValueError, IndexError):
                continue

    return abnormals
