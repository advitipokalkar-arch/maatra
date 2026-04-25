"""
MAATRA — Multilingual Learning Platform for Tribal Students
Main Flask application entry point
"""

import os
from flask import Flask, render_template, request, session, redirect, url_for, jsonify, send_file
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'maatra-dev-secret-key-2024')

# Register blueprints
from routes.auth import auth_bp
from routes.ai_tutor import ai_bp
from routes.scan import scan_bp
from routes.tts import tts_bp

app.register_blueprint(auth_bp)
app.register_blueprint(ai_bp)
app.register_blueprint(scan_bp)
app.register_blueprint(tts_bp)

# ── Language selector ──────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/set-language', methods=['POST'])
def set_language():
    lang = request.form.get('language', 'en')
    session['language'] = lang
    return redirect(url_for('auth.login'))

# ── Home dashboard ─────────────────────────────────────────────────────────────

@app.route('/home')
def home():
    if 'student_name' not in session:
        return redirect(url_for('auth.login'))
    return render_template('home.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ── Translations API ───────────────────────────────────────────────────────────

@app.route('/translations/<lang>')
def get_translations(lang):
    import json
    try:
        with open(f'translations/{lang}.json', encoding='utf-8') as f:
            return jsonify(json.load(f))
    except FileNotFoundError:
        with open('translations/en.json', encoding='utf-8') as f:
            return jsonify(json.load(f))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
