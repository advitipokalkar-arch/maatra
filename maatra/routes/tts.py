"""
Text-to-Speech route using gTTS
Tribal languages fall back to Hindi TTS
"""

import os
import io
from flask import Blueprint, request, session, send_file

tts_bp = Blueprint('tts', __name__)

# gTTS language codes
GTTS_LANG_MAP = {
    'en':      ('en', False),   # (lang_code, is_fallback)
    'hi':      ('hi', False),
    'gondi':   ('hi', True),
    'santali': ('hi', True),
    'bhili':   ('hi', True),
    'mundari': ('hi', True),
}


@tts_bp.route('/tts', methods=['POST'])
def tts():
    data     = request.get_json(force=True)
    text     = data.get('text', '').strip()
    language = session.get('language', 'en')

    if not text:
        return {'error': 'No text provided'}, 400

    lang_code, is_fallback = GTTS_LANG_MAP.get(language, ('hi', True))

    try:
        from gtts import gTTS
        tts_obj = gTTS(text=text, lang=lang_code, slow=False)
        mp3_buffer = io.BytesIO()
        tts_obj.write_to_fp(mp3_buffer)
        mp3_buffer.seek(0)
        response = send_file(mp3_buffer, mimetype='audio/mpeg', as_attachment=False)
        response.headers['X-Fallback'] = 'true' if is_fallback else 'false'
        return response
    except Exception as e:
        # Return a JSON error so the front-end can handle gracefully
        from flask import jsonify
        return jsonify({'error': str(e)}), 500
