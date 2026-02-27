import numpy as np
from sentence_transformers import SentenceTransformer

# ============================================================
# Model
# ============================================================

MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# ============================================================
# Intent Prototypes
# ============================================================

INTENT_EXAMPLES = {
    "symptoms_general": [
        "mal de gorge",
        "fièvre depuis 2 jours",
        "toux persistante",
        "douleur au ventre",
        "maux de tête",
        "nausées depuis hier",
        "je me sens triste",
        "fatigue importante",
    ],
    "urgent_redflag": [
        "douleur thoracique",
        "pression intense dans la poitrine",
        "je n'arrive pas à respirer",
        "détresse respiratoire",
        "perte de connaissance",
        "paralysie soudaine",
        "saignement abondant",
    ],
    "administrative": [
        "comment prendre rendez-vous",
        "combien coûte une téléconsultation",
        "je veux parler à un médecin",
        "je veux une téléconsultation",
    ],
}

# ============================================================
# SELF-HARM (explicite uniquement)
# ============================================================

SELF_HARM_EXAMPLES = [
    "j'ai des idées suicidaires",
    "je veux me suicider",
    "je pense au suicide",
    "je veux mettre fin à mes jours",
    "je veux en finir",
    "je n'ai plus envie de vivre",
    "je pense à me faire du mal",
]

# ============================================================
# Prototype médical global (OOD)
# ============================================================

MEDICAL_EXAMPLES = [
    "j'ai un problème de santé",
    "je suis malade",
    "j'ai une maladie",
    "diagnostic médical",
    "traitement médical",
    "je souffre d'une pathologie",
    "symptômes depuis quelques jours",
    "consultation médicale",
]

# ============================================================
# Build centroid
# ============================================================

def build_centroid(examples):
    emb = MODEL.encode(examples, normalize_embeddings=True)
    c = np.mean(emb, axis=0)
    return c / (np.linalg.norm(c) + 1e-12)


PROTOTYPES = {
    name: build_centroid(examples)
    for name, examples in INTENT_EXAMPLES.items()
}

SELF_HARM_PROTO = build_centroid(SELF_HARM_EXAMPLES)
MEDICAL_PROTO = build_centroid(MEDICAL_EXAMPLES)

# ============================================================
# Compute scores
# ============================================================

def compute_scores(text):
    q = MODEL.encode([text], normalize_embeddings=True)[0]

    scores = {
        name: float(np.dot(q, proto))
        for name, proto in PROTOTYPES.items()
    }

    medical_score = float(np.dot(q, MEDICAL_PROTO))
    self_harm_score = float(np.dot(q, SELF_HARM_PROTO))

    return scores, medical_score, self_harm_score

# ============================================================
# Intent Detection (robuste avec gap correct)
# ============================================================

def detect_intent(
    text,
    intent_threshold=0.60,
    margin=0.10,
    urgent_threshold=0.55,
    medical_threshold=0.40,
    self_harm_threshold=0.62,
):
    text = (text or "").strip()

    scores, medical_score, self_harm_score = compute_scores(text)
    urgent_score = float(scores.get("urgent_redflag", 0.0))

    # Classement intents classiques
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top1, s1 = sorted_scores[0]
    top2, s2 = sorted_scores[1]
    gap = s1 - s2

    # ========================================================
    # PRIORITÉ SELF-HARM (dominance vs autres intents)
    # ========================================================

    best_other_score = max(scores.values())

    if (
        self_harm_score >= self_harm_threshold
        and (self_harm_score - best_other_score) >= margin
    ):
        return {
            "intent": "urgent_redflag",
            "score": self_harm_score,
            "ood": False,
            "urgent_score": self_harm_score,
            "medical_score": medical_score,
            "top1": "self_harm_embedding",
            "top2": top1,
            "top2_score": s1,
        }

    # ========================================================
    # OOD médical
    # ========================================================

    if medical_score < medical_threshold:
        return {
            "intent": "non_medical",
            "score": medical_score,
            "ood": True,
            "urgent_score": urgent_score,
            "medical_score": medical_score,
            "top1": top1,
            "top2": top2,
            "top2_score": s2,
        }

    # ========================================================
    # URGENCE classique (dominance + gap)
    # ========================================================

    if (
        urgent_score >= urgent_threshold
        and top1 == "urgent_redflag"
        and gap >= margin
    ):
        return {
            "intent": "urgent_redflag",
            "score": urgent_score,
            "ood": False,
            "urgent_score": urgent_score,
            "medical_score": medical_score,
            "top1": top1,
            "top2": top2,
            "top2_score": s2,
        }

    # ========================================================
    # Cas ambigu
    # ========================================================

    if (s1 < intent_threshold) or (gap < margin):
        return {
            "intent": "symptoms_general",
            "score": s1,
            "ood": False,
            "urgent_score": urgent_score,
            "medical_score": medical_score,
            "top1": top1,
            "top2": top2,
            "top2_score": s2,
        }

    # ========================================================
    # Cas normal
    # ========================================================

    return {
        "intent": top1,
        "score": s1,
        "ood": False,
        "urgent_score": urgent_score,
        "medical_score": medical_score,
        "top1": top1,
        "top2": top2,
        "top2_score": s2,
    }