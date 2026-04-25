# 🌿 MAATRA — Multilingual Learning Platform for Tribal Students

> *"Learn in the language of your mother tongue"*

MAATRA is a full-stack web application built for **PS01 Hackathon** — empowering tribal students in India to learn in their native languages.

## 🚀 Quick Start

```bash
# 1. Clone / extract the project
cd maatra

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Install Tesseract OCR (for Scan & Explain feature)
# Ubuntu/Debian:  sudo apt-get install tesseract-ocr
# macOS:          brew install tesseract
# Windows:        https://github.com/UB-Mannheim/tesseract/wiki

# 4. Set environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 5. Run!
python app.py
# → Open http://localhost:5000
```

## 🌐 Languages Supported

| Language | Script | Region |
|----------|--------|--------|
| English | Latin | National |
| Hindi | Devanagari | National |
| Gondi | Devanagari | Central India (MP, Chhattisgarh) |
| Santali | Ol Chiki | East India (Jharkhand, WB, Odisha) |
| Bhili | Devanagari | West India (Rajasthan, MP, Gujarat) |
| Mundari | Devanagari | Jharkhand |

## ✨ Features

1. **🎙 Voice Learning** — Text-to-Speech in all 6 languages (Hindi TTS fallback for tribal languages)
2. **📸 Scan & Explain** — Upload a textbook page; OCR + AI explains in your language
3. **🌐 Language Toggle** — Switch language anytime from the home dashboard
4. **🧠 AI Tutor** — Streaming chat with Claude, tailored to the student's class and language
5. **📶 Offline Lessons** — Pre-loaded Science, Math, EVS lessons (work without internet)

## 🗂 Project Structure

```
maatra/
├── app.py                  # Flask app entry point
├── requirements.txt
├── render.yaml             # Render.com deployment config
├── translations/           # 6 language JSON files
├── templates/              # Jinja2 HTML templates
├── static/
│   ├── css/style.css       # Tribal-inspired design system
│   ├── js/app.js           # Frontend logic
│   └── offline/            # Pre-loaded JSON lessons
└── routes/
    ├── auth.py             # Login, board selector
    ├── ai_tutor.py         # Claude streaming chat
    ├── scan.py             # OCR + AI explanation
    └── tts.py              # Text-to-Speech
```

## ☁️ Deploy to Render (Free Tier)

1. Push to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Render auto-detects `render.yaml`
5. Add `ANTHROPIC_API_KEY` as a secret environment variable
6. Deploy! 🚀

## 🔑 Demo Mode

If `ANTHROPIC_API_KEY` is not set, the app runs in **demo mode** — all AI features return mock responses so the UI can be tested without an API key.

## 🎨 Design

- **Palette**: Deep orange (#E05C1A), Forest green (#2D6A4F), Cream (#FFF8F0)
- **Fonts**: Noto Sans, Noto Sans Devanagari, Noto Sans OlChiki
- **Inspired by**: Tribal geometric art patterns from Central and Eastern India
- **Mobile-first** responsive design

---
Built with ❤️ for tribal students of India · PS01 Hackathon
