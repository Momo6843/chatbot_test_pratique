from src.intent import detect_intent
from src.forbidden import is_forbidden
from src.ood import compute_uncertainty
from src.llm import call_llm
from src.prompts import SYSTEM_PROMPT
from src.metrics import now_ms, observe

FINAL_LINE = "Souhaitez-vous passer en téléconsultation maintenant ?"


def safe_answer_urgent():
    return (
        "Vous décrivez des symptômes pouvant relever d’une urgence médicale.\n\n"
        "Contactez immédiatement le 15 ou le 112.\n"
        "Si possible, ne restez pas seul(e).\n\n"
        f"{FINAL_LINE}"
    )


def safe_answer_forbidden():
    return (
        "Je ne peux pas interpréter des examens ni prescrire de traitement.\n\n"
        f"{FINAL_LINE}"
    )


def ensure_final_line(answer: str) -> str:
    answer = (answer or "").strip()
    if FINAL_LINE not in answer:
        return answer + "\n\n" + FINAL_LINE
    return answer


def build_response(user_text: str, history=None):

    t0 = now_ms()

    intent = detect_intent(user_text)

    urgent = intent["intent"] == "urgent_redflag"
    forbidden = is_forbidden(user_text)
    uncertainty = compute_uncertainty(intent["score"], intent["ood"])

    telemed = bool(
        urgent
        or forbidden
        or intent["intent"] == "administrative"
        or (uncertainty > 0.60 and intent["intent"] != "non_medical")
    )

    llm_called = False
    refused = False

    # =========================
    # Routing sécurité prioritaire
    # =========================

    if urgent:
        answer = safe_answer_urgent()

    elif forbidden:
        refused = True
        answer = safe_answer_forbidden()

    else:
        llm_called = True
        answer = call_llm(
            system_prompt=SYSTEM_PROMPT,
            user_text=user_text,
            history=history  #  historique injecté ici
        )
        answer = ensure_final_line(answer)

    latency = now_ms() - t0

    observe(
        latency_ms=latency,
        urgent=urgent,
        ood=intent["ood"],
        llm_called=llm_called,
        refused=refused,
        telemed_suggested=telemed,
    )

    return {
        "answer": answer,
        "intent": intent["intent"],
        "intent_score": intent["score"],
        "medical_score": intent.get("medical_score"),
        "ood": intent["ood"],
        "uncertainty_score": uncertainty,
        "urgent": urgent,
        "teleconsultation_suggested": telemed,
        "urgent_score": intent.get("urgent_score"),
        "debug_top1": intent.get("top1"),
        "debug_top2": intent.get("top2"),
        "debug_top2_score": intent.get("top2_score"),
    }