import os
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_TIMEOUT_S = int(os.getenv("OLLAMA_TIMEOUT_S", 360))


def call_llm(system_prompt: str, user_text: str, history=None) -> str:
    """
    history: liste de dicts format:
    [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
    ]
    """

    messages = [{"role": "system", "content": system_prompt}]

    if history:
        messages.extend(history)

    messages.append({"role": "user", "content": user_text})

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 200,
            "repeat_penalty": 1.2
        },
    }

    try:
        r = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=OLLAMA_TIMEOUT_S
        )
        r.raise_for_status()
        content = r.json().get("message", {}).get("content", "")
        return (content or "").strip()

    except requests.exceptions.Timeout:
        return (
            "Une erreur technique empêche une réponse détaillée.\n\n"
            "Si des signes d’alerte apparaissent (douleur thoracique, "
            "détresse respiratoire, malaise, confusion), contactez le 15 ou le 112.\n\n"
            "Souhaitez-vous passer en téléconsultation maintenant ?"
        )

    except Exception:
        return (
            "Une erreur technique empêche une réponse détaillée.\n\n"
            "Si des signes d’alerte apparaissent, contactez le 15 ou le 112.\n\n"
            "Souhaitez-vous passer en téléconsultation maintenant ?"
        )