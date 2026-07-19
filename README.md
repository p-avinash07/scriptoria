# 🎬 Scriptoria: AI-Powered Cinematic Screenwriting & Pre-Production Suite

> **"From Spark to Screen in Seconds."**

Scriptoria is an intelligent, next-generation creative suite designed to democratize film pre-production. It transforms raw story ideas into industry-standard formatted screenplays, director visual vision documents, professional camera shot lists, and comprehensive producer financial breakdowns.

---

## 🌟 Key Features

### 1. ✍️ Writer Mode (Screenplay Generation)
- Converts story beats into Hollywood-standard screenplays automatically.
- Format includes INT./EXT. headings, action beats, character cues, and authentic dialogue.
- Multi-lingual support (English, Hindi, Hinglish, Telugu, Tamil, Kannada, Malayalam).

### 2. 🎥 Director Mode (Visual Vision & Shot Lists)
- Generates a Director's Visual Vision breakdown (mise-en-scène, blocking, color palette, camera strategies).
- Translates screenplays into structured film shot lists (Extreme Close-Up, Wide Shot, Dolly In, Handheld).
- Visual swatches for lighting tones and atmospheric color palettes.

### 3. 💼 Producer Mode (Financial & Production Budgeting)
- Calculates estimated total budget, shooting days schedule, cast size, and crew count metric cards.
- Itemized department expense allocation table (Above-The-Line, Production/Locations, Equipment, Post/VFX, Contingency).
- Production risk matrix with impact ratings and mitigation strategies.

### 4. 📊 Emotional Arc Timeline
- Scene-by-scene emotional intensity bar chart (Fear, Joy, Tension, Conflict).

### 5. 📥 Multi-Format Professional Exports
- Export screenplays to **PDF**, **DOCX (Word)**, or **TXT**.

---

## 📁 Architecture & Directory Structure

Scriptoria is built with modular package separation:

```
scriptoria/
├── backend/                    # Core Backend Package
│   ├── app/
│   │   ├── __init__.py         # App factory
│   │   ├── routes.py           # Web page routes (/, /about)
│   │   ├── api/                # API Blueprint
│   │   │   └── routes.py       # AI & Session Endpoints
│   │   └── services/           # AI Engine (Gemini & Groq) & Export Service
│   ├── config.py               # Config settings
│   └── run.py                  # Backend launcher
├── frontend/                   # Core Frontend Package
│   ├── templates/              # HTML Templates (base.html, index.html, about.html)
│   └── static/                 # CSS (studio.css, styles.css) & JS (script.js)
├── .env                        # Environment Configuration (API keys)
├── run.py                      # Root Application Launcher
└── requirements.txt            # Python Dependencies
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- A Google Gemini API key or Groq API key

### 1. Installation
```bash
git clone https://github.com/yourusername/scriptoria.git
cd scriptoria
pip install -r requirements.txt
```

### 2. Environment Setup
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=AIzaSy...
GROQ_API_KEY=gsk_...
```

### 3. Run the Application
```bash
python run.py
```
Open your browser and navigate to **`http://127.0.0.1:5000`**.

---

## 🛠️ Technology Stack
- **Backend**: Python 3.12, Flask, Flask-Session
- **AI Engine**: Google Gemini API (`gemini-2.5-flash`), Groq API (`llama-3.1-70b`)
- **Frontend**: HTML5, Vanilla JavaScript (ES6+), Glassmorphic CSS3
- **Document Processing**: `reportlab` (PDF), `python-docx` (Word)
