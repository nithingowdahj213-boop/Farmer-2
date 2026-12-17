# KisanSahay — AI-Powered Farmer Distress Prediction & Support Chatbot

An end-to-end Python application that predicts which farmers are experiencing **economic or climate stress** using regional weather anomalies, crop mandi-vs-MSP price gaps, and farmer survey records, and provides a conversational **Support Chatbot** + **Live Risk Dashboard** recommending government schemes, actionable agronomic/financial advice, and verified helplines.

## Features
- **Trainable ML Distress Predictor (`src/model.py`)**: Pure-Python L2-regularized Logistic Regression trained on joined survey, weather, and crop price features (no external packages required). Outputs overall distress probability, risk tier (`Low`, `Moderate`, `High`, `Critical`), separate Economic Stress & Climate Stress scores (0–100), and top explainable risk drivers.
- **KisanSahay AI Chatbot (`src/chatbot.py`)**:
  - **Multi-turn & One-shot Triage**: Extracts region, crop, irrigation, insurance, crop loss %, and debt burden from natural language and runs live predictions.
  - **Crisis & Emotional Distress Guardrail**: Immediately detects emotional distress/hopelessness cues and prioritizes 24/7 confidential helplines (Tele-MANAS `14416`, KIRAN `1800-599-0019`, Kisan Call Centre `1800-180-1551`).
  - **Farmer Lookup & Regional Screening**: Inspect any farmer (`F101`–`F260`), list highest-risk farmers by region, check weather anomalies, or compare mandi prices against MSP.
  - **Scheme & Advice Matching**: Recommends eligible schemes (`PMFBY`, `PM-KISAN`, `KCC & Interest Subvention`, `PMKSY`, `e-NAM & MSP`, `State Calamity Input Subsidy`) with application steps and required documents.
- **Web Chatbot & Support Dashboard (`web/index.html`, `src/server.py`)**: Interactive chat interface with inline visual assessment cards, live risk simulator, at-risk farmer radar, and scheme/helpline directory.
- **Terminal CLI Mode (`src/cli_chat.py`)**: Chat directly from the terminal.

## Quick Start

### 1. Run the Web Chatbot & Dashboard
```bash
cd /home/nithingowdahj213/farmer-distress-support
python3 main.py --port 8500
```
Open `http://127.0.0.1:8500` in your browser.

### 2. Run the Terminal Chatbot (CLI)
```bash
cd /home/nithingowdahj213/farmer-distress-support
python3 main.py --cli
```

### 3. Run Tests
```bash
cd /home/nithingowdahj213/farmer-distress-support
python3 -m unittest discover -s tests -v
```

### 4. Regenerate Synthetic Datasets (Optional)
```bash
cd /home/nithingowdahj213/farmer-distress-support
python3 scripts/generate_data.py
```
