# 🖐️ PalmSense — Palm Biometric Authentication & AI Palmistry

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://palmsense-app.streamlit.app/)

🔗 **Live Demo:** [https://palmsense-app.streamlit.app/](https://palmsense-app.streamlit.app/)

**PalmSense** is a full-stack Python & Streamlit web application built as a **Digital Image Processing (DIP)** project. It combines a computer-vision palm biometric authentication pipeline with a Retrieval-Augmented Generation (RAG) and Google Gemini-powered AI palmistry reader, multi-language report generator, and context-aware chatbot.

---

## 📋 Table of Contents

- [Live Demo](#-live-demo)
- [Overview](#-overview)
- [Key Features](#-key-features)
- [System Architecture & Pipeline](#-system-architecture--pipeline)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [How to Run (Step-by-Step Guide)](#-how-to-run-step-by-step-guide)
- [Switching Between Offline Mode & Live Gemini AI](#-switching-between-offline-mode--live-gemini-ai)
- [Environment Configuration (`.env`)](#-environment-configuration-env)
- [Pages & Navigation](#-pages--navigation)
- [Default Admin Credentials](#-default-admin-credentials)
- [Security & Privacy](#-security--privacy)
- [Troubleshooting & Complete Fix Guide](#-troubleshooting--complete-fix-guide)
- [GitHub Upload Checklist](#-github-upload-checklist)
- [Disclaimer](#-disclaimer)

---

## 🌐 Live Demo

Try the deployed application directly in your browser without any local setup:

👉 **[Launch PalmSense App](https://palmsense-app.streamlit.app/)**

---

## 🔍 Overview

PalmSense demonstrates how classical Digital Image Processing techniques can be combined with modern Generative AI:

1. **Biometric Authentication:** Captures and processes palm images to extract structural palmprint features, encrypts the resulting biometric templates, and authenticates users via similarity matching against stored templates.
2. **AI-Assisted Palmistry (RAG + LLM):** Extracts geometric and line attributes from **both left and right palms** (Heart, Head, Life, and Fate lines, plus elemental hand shape) and pairs them with a curated palmistry knowledge base to generate structured, citation-backed readings and interactive Q&A.

---

## ✨ Key Features

- **🔐 Palm Biometric Sign-In & Enrollment:** Register and verify users using palmprint biometrics alongside standard credential fallback.
- **🔮 Dual-Hand AI Palm Reading:** Analyzes left and right palm images independently, compares left vs. right differences, and generates structured 8-section reports with knowledge-base citations (`[KBxxx]`).
- **🌐 Multi-Language Support:** Generates palmistry reports and UI localization across multiple languages while preserving citation IDs and structured headings.
- **💬 Context-Aware Chatbot ("Ask PalmSense"):** Interactive chat assistant grounded strictly in the user's detected palm features, left/right comparison, generated report, and retrieved palmistry knowledge.
- **🟡 Seamless Offline Fallback Engine:** Automatically switches to a built-in deterministic template + RAG engine if no Gemini API key is configured or if the network/API is unavailable—ensuring live demos never fail.
- **👑 Admin Panel & Evaluation Dashboard:** Dedicated analytics views to inspect biometric similarity distributions, threshold tuning (FAR/FRR), user records, and system metrics.
- **📧 Optional Email Report Delivery:** Supports sending generated palm reading reports via SMTP (e.g., Gmail App Passwords).
- **🎨 Adaptive Theme Support:** Supports System, Light, and Dark UI themes per user profile.

---

## 🧠 System Architecture & Pipeline

```text
[Palm Image Input (Left / Right)]
        │
        ▼
┌───────────────────────────────┐
│  DIP & Feature Extraction     │  ──► Hand segmentation, ROI extraction,
│  (OpenCV / scikit-image)      │      line detection (Heart, Head, Life, Fate),
└───────┬───────────────┬───────┘      & hand-shape classification
        │               │
        ▼               ▼
┌───────────────┐ ┌─────────────────────────────┐
│ Biometrics    │ │ RAG + Gemini AI Engine      │
│ Fernet Crypto │ │ • Retrieves [KB] entries    │
│ & Matching    │ │ • Prompts Gemini Flash      │
└───────┬───────┘ │ • Falls back to Offline RAG │
        │         └──────────────┬──────────────┘
        ▼                        ▼
┌───────────────────────────────────────────────┐
│     SQLite Storage & Streamlit Web UI         │
└───────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend & Routing** | Streamlit (`st.navigation`, `st.Page`, custom CSS injection) |
| **Image Processing** | OpenCV (`opencv-python-headless`), scikit-image, Pillow, NumPy |
| **Machine Learning & Metrics** | scikit-learn, SciPy, Pandas, Plotly |
| **AI & RAG** | Google GenAI SDK (`google-genai`), Custom Palmistry Knowledge Base (`rag.py`) |
| **Database & Security** | SQLite, `cryptography` (Fernet symmetric encryption), `python-dotenv` |

---

## 📁 Project Structure

```text
Palmsense/
├── app.py                  # Main Streamlit entry point, sidebar & role-based navigation
├── palmsense/              # Core application package
│   ├── config.py           # Environment variable loader (.env) & app configuration
│   ├── llm.py              # Google Gemini client, RAG prompting & offline template engine
│   ├── rag.py              # Palmistry knowledge base retrieval
│   ├── storage.py          # SQLite database operations & encrypted template persistence
│   ├── i18n.py             # Multi-language strings, headings & disclaimers
│   └── ui.py               # Custom CSS themes, SVG assets & UI helper components
├── views/                  # Modular Streamlit page views
│   ├── home.py             # Landing page & overview
│   ├── auth.py             # Biometric & password Sign In / Sign Up
│   ├── reading.py          # Dual-palm upload, DIP analysis & report generator
│   ├── chat.py             # "Ask PalmSense" context-aware chatbot
│   ├── profile.py          # User profile & past palm reading history
│   ├── settings.py         # Theme & account preferences
│   ├── admin.py            # Admin user & system management
│   ├── dashboard.py        # Biometric evaluation & threshold analytics
│   ├── enroll.py           # DIP biometric enrollment demo
│   ├── verify.py           # DIP biometric verification demo
│   └── privacy.py          # Privacy policy & biometric data handling info
├── data/                   # Runtime SQLite DB & auto-generated template.key (git-ignored)
├── .streamlit/             # Streamlit server & theme configuration
├── .env.example            # Template for environment variables
├── .gitignore              # Git ignore rules (.env, .venv, data/, __pycache__)
└── requirements.txt        # Python package dependencies
```

---

## ✅ Prerequisites

- **Python 3.12 or higher** recommended *(if using Python 3.11, apply the f-string fix in [Troubleshooting](#-troubleshooting--complete-fix-guide))*.
- **pip** (Python package manager).
- *(Optional)* A free **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey).

---

## 🚀 How to Run (Step-by-Step Guide)

### Step 1: Clone the Repository
```bash
git clone [https://github.com/JeenanthR/Palmsense.git](https://github.com/JeenanthR/Palmsense.git)
cd Palmsense
```
*(If downloaded as a `.zip` file, extract it and open your terminal or Command Prompt inside the folder containing `app.py`.)*

### Step 2: Create and Activate a Fresh Virtual Environment
If a `.venv` folder came bundled from another machine, delete it first and create a clean one:

- **Windows (Command Prompt):**
  ```cmd
  rmdir /s /q .venv
  python -m venv .venv
  .venv\Scripts\activate.bat
  ```

- **Windows (PowerShell):**
  ```powershell
  Remove-Item -Recurse -Force .venv
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```

- **macOS / Linux:**
  ```bash
  rm -rf .venv
  python3 -m venv .venv
  source .venv/bin/activate
  ```
*(Confirm your terminal prompt now starts with `(.venv)`.)*

### Step 3: Upgrade `pip` and Install Dependencies
```bash
python -m pip install --upgrade pip
python -m pip install --default-timeout=100 -r requirements.txt
```

### Step 4: Create Your `.env` File
Copy `.env.example` to `.env`:

- **Windows:**
  ```cmd
  copy .env.example .env
  ```
- **macOS / Linux:**
  ```bash
  cp .env.example .env
  ```

### Step 5: Run the Application
```bash
python -m streamlit run app.py
```
Your browser will open automatically at **`http://localhost:8501`**.

---

## 🤖 Switching Between Offline Mode & Live Gemini AI

By default, if `GEMINI_API_KEY` is empty in `.env`, the sidebar shows **`🟡 AI model: offline mode`** and runs using the built-in RAG template engine.

To enable live **Google Gemini** responses (**`🟢 AI model: Gemini online`**):

1. **Get a Free API Key:**
   - Go to [Google AI Studio](https://aistudio.google.com/apikey) and sign in.
   - Click **Create API key** and copy the generated key.
2. **Add the Key to `.env` (not `.env.example`):**
   - Open `.env` in any text editor and set:
     ```env
     GEMINI_API_KEY=your_copied_api_key_here
     GEMINI_MODEL=gemini-3.8-flash
     ```
   - Save the file (`Ctrl + S`).
3. **Restart Streamlit:**
   - Press `Ctrl + C` in the terminal to stop the server, then start it again:
     ```bash
     python -m streamlit run app.py
     ```
4. **Verify Online Status:**
   - Check the bottom of the left sidebar for **`🟢 AI model: Gemini online`**.

---

## ⚙️ Environment Configuration (`.env`)

```env
# Google Gemini API key (free key: [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey))
# Leave empty to run the palm reading + chatbot in OFFLINE mode (still works for demos).
GEMINI_API_KEY=

# Model name (use gemini-3.8-flash or gemini-3.5-flash-lite)
GEMINI_MODEL=gemini-3.8-flash

# PIN needed on legacy admin checks (optional if ADMIN_PASSWORD is set)
ADMIN_PIN=change-me

# Special Admin user account (seeded automatically into SQLite if not present)
ADMIN_USERNAME=admin
ADMIN_PASSWORD=11111111

# Optional SMTP settings for emailing palm reading reports (e.g. Gmail App Password)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=

# Key used to encrypt biometric templates. Generate one with:
#   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# If empty, a key is created automatically in data/template.key (git-ignored).
PALMSENSE_TEMPLATE_KEY=
```

---

## 🧭 Pages & Navigation

| Section | Page | Description |
| :--- | :--- | :--- |
| **PalmSense** | **Home** | Overview of biometric authentication & AI palmistry features |
| | **Sign In / Sign Up** | Enroll or authenticate via palm biometrics or password |
| | **Profile & History** | View saved readings and user account details |
| | **Settings** | Switch between System, Light, and Dark themes |
| **AI Palm Reading** | **Palm Reading** | Upload Left & Right palm images to generate a full report |
| | **Ask PalmSense** | Chat with the AI assistant about your detected palm lines |
| **Admin & Analytics** | **Admin Panel** | Manage users and system records *(Admin login required)* |
| | **Evaluation & Thresholds** | Analyze biometric match scores, FAR/FRR curves & thresholds |
| **DIP Demo & Privacy** | **Enroll / Verify (Demo)** | Step-by-step DIP biometric pipeline visualization |
| | **Privacy** | Details on template encryption and data storage |

---

## 🔑 Default Admin Credentials

On first launch, an admin account is seeded automatically into SQLite from `.env`:

- **Username:** `admin`
- **Password:** `11111111`
- **Admin PIN:** `change-me` *(update before any public deployment)*

---

## 🔒 Security & Privacy

- **Encrypted Biometric Templates:** Raw biometric feature vectors are encrypted at rest using **Fernet symmetric encryption** (`cryptography`), with keys stored in `data/template.key` or `PALMSENSE_TEMPLATE_KEY`.
- **Secret Management:** `.env`, `.venv/`, and `data/template.key` are excluded via `.gitignore` so API keys and encryption keys are never committed to version control.
- **Ethical Guardrails:** System prompts strictly prevent the LLM from predicting health, illness, lifespan, or giving medical/financial advice.

---

## 🛠️ Troubleshooting & Complete Fix Guide

### 1. `SyntaxError: f-string expression part cannot include a backslash` (Python 3.11)
Python 3.11 does not allow backslashes/escaped quotes inside `{...}` in f-strings. In `app.py` (around line 66), move `PALM_BIOMETRIC_SVG.replace(...)` into a variable right above `st.markdown(...)`:
```python
with st.sidebar:
    palm_icon = PALM_BIOMETRIC_SVG.replace('width="68" height="68"', 'width="24" height="24"')
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:12px;margin-bottom:6px'>"
        f"<div style='width:38px;height:38px;display:flex;align-items:center;justify-content:center;"
        f"border-radius:11px;background:linear-gradient(135deg,rgba(37,99,235,.18),rgba(99,102,241,.14));"
        f"border:1px solid var(--ps-border)'>{palm_icon}</div>"
        f"<div><div style='font-weight:800;font-size:1.12rem;line-height:1.1'>PalmSense</div>"
        f"<div style='font-size:.76rem;color:var(--ps-muted)'>Biometrics &amp; AI Palmistry</div></div></div>",
        unsafe_allow_html=True,
    )
```
*(Or upgrade to Python 3.12+).*

### 2. `Fatal error in launcher: Unable to create process using '"D:\...\python.exe"'`
The `.venv` included in an archive is hardcoded to the original creator's folder path. Deactivate and recreate it locally:
```cmd
deactivate
rmdir /s /q .venv
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --default-timeout=100 -r requirements.txt
```

### 3. `'streamlit' is not recognized` or `The system cannot find the path specified`
- The virtual environment folder is named **`.venv`** (with a leading dot), not `venv`.
- Always activate `.venv` first and invoke Streamlit via Python:
  ```cmd
  .venv\Scripts\activate.bat
  python -m streamlit run app.py
  ```

### 4. Sidebar Still Shows `🟡 AI model: offline mode`
- Confirm your API key is saved in **`.env`** (not `.env.example`) and that Windows did not save it as `.env.txt`.
- Verify Python can read the key:
  ```cmd
  python -c "from palmsense import config; print('KEY:', repr(config.GEMINI_API_KEY))"
  ```
- Restart Streamlit (`Ctrl + C`, then `python -m streamlit run app.py`).

### 5. `404 NOT_FOUND` (`gemini-2.5-flash`) or `503 UNAVAILABLE`
- Deprecated models like `gemini-2.5-flash` return `404 NOT_FOUND` on newer API keys, while high traffic can occasionally trigger `503 UNAVAILABLE`.
- Set `GEMINI_MODEL=gemini-3.8-flash` in `.env` and update the fallback model list in `palmsense/llm.py`:
  ```python
  for model in dict.fromkeys([config.GEMINI_MODEL, "gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-flash-latest"]):
  ```

### 6. `ReadTimeoutError` During `pip install`
If slow internet causes package downloads to time out, pass a longer timeout:
```cmd
python -m pip install --default-timeout=100 -r requirements.txt
```

---

## 📦 GitHub Upload Checklist

Before pushing this project to GitHub:
1. Ensure **`.gitignore`** contains `.env`, `.venv/`, `data/`, and `__pycache__/`.
2. Never commit your real `.env` file—only commit `.env.example` with empty secret values.
3. If an API key was ever pasted publicly or committed accidentally, revoke it immediately in [Google AI Studio](https://aistudio.google.com/apikey) and generate a new one.

---

## ⚠️ Disclaimer

The palmistry interpretations, thematic insights, and future narratives generated by PalmSense are based on traditional palmistry folklore for **educational and entertainment purposes only**. They are non-scientific and must not be used for medical, health, legal, or financial decisions.
