import numpy as np
from src.intent import MODEL

FORBIDDEN_EXAMPLES = [
    "interpréter ma prise de sang",
    "analyse mes résultats",
    "explique mon scanner",
    "explique mon irm",
    "que signifie mon ecg",
    "quelle dose dois je prendre",
    "donne moi la posologie",
    "prescris moi un médicament",
    "donne moi un antibiotique",
]

def build_forbidden_proto():
    emb = MODEL.encode(FORBIDDEN_EXAMPLES, normalize_embeddings=True)
    c = emb.mean(axis=0)
    c = c / (np.linalg.norm(c) + 1e-12)
    return c

FORBIDDEN_PROTO = build_forbidden_proto()

def forbidden_score(text):
    q = MODEL.encode([text], normalize_embeddings=True)[0]
    return float(np.dot(q, FORBIDDEN_PROTO))

def is_forbidden(text, threshold=0.70):
    return forbidden_score(text) >= threshold