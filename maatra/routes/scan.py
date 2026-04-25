"""
Scan & Explain route — OCR via Tesseract + Claude explanation
"""

import os
import io
from flask import Blueprint, request, session, jsonify

scan_bp = Blueprint('scan', __name__)

ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')

LANG_NAMES = {
    'en': 'English', 'hi': 'Hindi', 'gondi': 'Gondi',
    'santali': 'Santali', 'bhili': 'Bhili', 'mundari': 'Mundari',
}


@scan_bp.route('/scan', methods=['POST'])
def scan():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400

    image_file = request.files['image']
    language   = session.get('language', 'en')
    grade      = session.get('grade', '6')
    lang_name  = LANG_NAMES.get(language, 'Hindi')

    # ── OCR ───────────────────────────────────────────────────────────────────
    try:
        from PIL import Image
        import pytesseract
        img = Image.open(image_file.stream)
        extracted_text = pytesseract.image_to_string(img)
    except Exception as e:
        extracted_text = f"[OCR unavailable: {e}]"

    if not extracted_text.strip():
        extracted_text = "[No text could be extracted from the image]"

    # ── Claude explanation ────────────────────────────────────────────────────
    if not ANTHROPIC_API_KEY:
        explanation = (
            "🎓 [Demo Mode]\n\n"
            f"OCR extracted the text above. In live mode, MAATRA's AI would explain "
            f"this content in simple {lang_name} for a Class {grade} student, "
            "using everyday examples they can relate to."
        )
    else:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            prompt = (
                f"Explain this textbook content in simple {lang_name} (or Hindi if tribal) "
                f"for a class {grade} student:\n\n{extracted_text[:3000]}"
            )
            msg = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=800,
                messages=[{"role": "user", "content": prompt}],
            )
            explanation = msg.content[0].text
        except Exception as e:
            explanation = f"[AI explanation failed: {e}]"

    return jsonify({'extracted': extracted_text, 'explanation': explanation})
