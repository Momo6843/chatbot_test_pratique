# Tessan – Chatbot Santé (Pré-Triage Médical)

## Description

Prototype de chatbot médical grand public destiné au pré-triage avant téléconsultation.

Le système permet :

- Analyse de symptômes en langage naturel  
- Détection des situations d’urgence (red flags)  
- Blocage des demandes interdites (diagnostic, prescription, interprétation d’examens)  
- Proposition de téléconsultation  

Le chatbot ne pose jamais de diagnostic et ne remplace pas un médecin.

---

# Architecture

- **Intent detection** : embeddings (`all-MiniLM-L6-v2`) + similarité cosinus  
- **Prototype self-harm dédié** avec priorité absolue  
- **Module sécurité** : red flags → réponse déterministe (pas d’appel LLM)  
- **Module forbidden** : blocage interprétation / prescription  
- **LLM local (Ollama – Mistral)** pour information médicale générale  
- **Monitoring** : latence, urgences détectées, appels LLM  

---

# Installation (PowerShell)

## 1. Environnement

powershell
python -m venv .venv

venv\Scripts\Activate

pip install -r requirements.txt
## 2. LLM local
ollama pull mistral

ollama serve
## 3. Backend
uvicorn app:app --reload --host 127.0.0.1 --port 8000
## 4. Frontend
streamlit run streamlit_app.py

Endpoints

POST /chat

GET /metrics

Sécurité

Pas de diagnostic

Pas de prescription

Détection prioritaire des urgences
