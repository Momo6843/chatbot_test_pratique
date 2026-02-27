import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/chat"
METRICS_URL = "http://127.0.0.1:8000/metrics"

st.set_page_config(page_title="Tessan Chatbot", layout="centered")
st.title("🩺 Assistant Santé ")

# Sidebar Metrics


with st.sidebar:
    st.subheader(" Metrics")

    if st.button("Rafraîchir métriques"):
        try:
            m = requests.get(METRICS_URL, timeout=500).json()
            st.json(m)
        except Exception as e:
            st.error(f"Erreur metrics: {e}")


# Session 


if "history" not in st.session_state:
    st.session_state.history = []



msg = st.text_input(
    "Décrivez vos symptômes (sans données personnelles)."
)

#  request


if st.button("Envoyer") and msg.strip():

    try:
        r = requests.post(
            API_URL,
            json={"message": msg, "user_id": "demo"},
            timeout=500
        )
        r.raise_for_status()
        data = r.json()

        # Historique
        st.session_state.history.append(("Vous", msg))
        st.session_state.history.append(("Assistant", data.get("answer", "")))

        # ====================================================
        # Debug Panel
        # ====================================================

        with st.expander("🔎 Debug (intent / OOD / urgence)"):

            debug_payload = {
                "intent": data.get("intent"),
                "intent_score": data.get("intent_score"),
                "medical_score": data.get("medical_score"),
                "urgent_score": data.get("urgent_score"),
                "ood": data.get("ood"),
                "uncertainty_score": data.get("uncertainty_score"),
                "urgent": data.get("urgent"),
                "teleconsultation_suggested": data.get("teleconsultation_suggested"),
                "debug_top1": data.get("debug_top1"),
                "debug_top2": data.get("debug_top2"),
                "debug_top2_score": data.get("debug_top2_score"),
            }

            st.json(debug_payload)

    except Exception as e:
        st.error(f"Erreur appel API: {e}")

# ============================================================
# Chat history
# ============================================================

for who, text in st.session_state.history:
    if who == "Vous":
        st.markdown(f" {who} : {text}")
    else:
        st.markdown(f" {who} : {text}")