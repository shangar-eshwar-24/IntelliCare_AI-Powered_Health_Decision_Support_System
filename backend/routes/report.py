"""Medical Report Simplifier API — OCR + NLP."""
import os
import io
from flask import Blueprint, request, jsonify

report_bp = Blueprint('report', __name__)

# Try importing optional OCR/PDF libs (graceful fallback if not installed)
try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Import NLP utilities
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.nlp_utils import summarize_text, simplify_medical_text, detect_abnormal_values

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp', 'gif'}


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_image(file_bytes: bytes) -> str:
    if not OCR_AVAILABLE:
        raise RuntimeError("pytesseract and Pillow not installed. Use the 'text' field instead.")
    img = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(img)
    return text.strip()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    if not PDF_AVAILABLE:
        raise RuntimeError("pdfplumber not installed. Use the 'text' field instead.")
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return '\n'.join(text_parts).strip()


@report_bp.route('/api/simplify-report', methods=['POST'])
def simplify_report():
    try:
        raw_text = ''

        # Handle file upload
        if 'file' in request.files:
            f = request.files['file']
            if f.filename == '':
                return jsonify({'error': 'Empty filename'}), 400
            if not allowed_file(f.filename):
                return jsonify({'error': f'File type not allowed. Supported: {", ".join(ALLOWED_EXTENSIONS)}'}), 400

            file_bytes = f.read()
            ext = f.filename.rsplit('.', 1)[1].lower()

            if ext == 'pdf':
                raw_text = extract_text_from_pdf(file_bytes)
            else:
                raw_text = extract_text_from_image(file_bytes)

        elif request.is_json:
            # Accept plain text input (no OCR needed — great for testing)
            data = request.get_json(force=True)
            raw_text = data.get('text', '')
        else:
            return jsonify({'error': 'Send a file upload or JSON body with "text" field'}), 400

        if not raw_text or len(raw_text.strip()) < 10:
            return jsonify({'error': 'No text could be extracted from the report'}), 400

        # Process the extracted text
        simplified = simplify_medical_text(raw_text)
        summary = summarize_text(simplified, max_sentences=5)
        abnormal_values = detect_abnormal_values(raw_text)

        return jsonify({
            'success': True,
            'original_text': raw_text,
            'simplified_text': simplified,
            'summary': summary,
            'abnormal_values': abnormal_values,
            'abnormal_count': len(abnormal_values),
            'ocr_available': OCR_AVAILABLE,
            'pdf_available': PDF_AVAILABLE,
            'char_count': len(raw_text)
        })

    except RuntimeError as e:
        return jsonify({'error': str(e), 'hint': 'You can send plain text via JSON body: {"text": "your report here"}'}), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@report_bp.route('/api/report-status', methods=['GET'])
def report_status():
    """Check which optional features are available."""
    return jsonify({
        'ocr_available': OCR_AVAILABLE,
        'pdf_available': PDF_AVAILABLE,
        'supported_formats': list(ALLOWED_EXTENSIONS)
    })
