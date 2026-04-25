"""
AI Tutor route — streams Claude responses for student doubts
"""

import os
import json
from flask import Blueprint, request, session, stream_with_context, Response

ai_bp = Blueprint('ai', __name__)

ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')

LANG_NAMES = {
    'en':      'English',
    'hi':      'Hindi',
    'gondi':   'Gondi',
    'santali': 'Santali',
    'bhili':   'Bhili',
    'mundari': 'Mundari',
}


def _mock_response(question: str) -> str:
    return (
        "🎓 [Demo Mode — ANTHROPIC_API_KEY not set]\n\n"
        f"Your question: \"{question}\"\n\n"
        "This is where MAATRA's AI Tutor would answer your doubt in your chosen language, "
        "using simple words and examples from rural Indian life. "
        "Set ANTHROPIC_API_KEY to enable real AI responses."
    )


@ai_bp.route('/ask', methods=['POST'])
def ask():
    data     = request.get_json(force=True)
    question = data.get('question', '')
    language = session.get('language', 'en')
    grade    = session.get('grade', '6')
    lang_name = LANG_NAMES.get(language, 'Hindi')

    if not ANTHROPIC_API_KEY:
        mock = _mock_response(question)
        return Response(mock, mimetype='text/plain')

    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    system_prompt = (
        f"You are MAATRA, a friendly AI tutor for tribal students in India. "
        f"The student is in class {grade}. "
        f"Always respond in {lang_name} if possible, otherwise respond in Hindi. "
        f"Use very simple words. Give short, clear answers. "
        f"Use examples from rural Indian life (farming, rivers, forests, villages). "
        f"Be encouraging and warm."
    )

    def generate():
        with client.messages.stream(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=system_prompt,
            messages=[{"role": "user", "content": question}],
        ) as stream:
            for text in stream.text_stream:
                yield text

    return Response(stream_with_context(generate()), mimetype='text/plain')
