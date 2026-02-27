from src.intent import detect_intent

def test_symptoms_general():
    result = detect_intent("J’ai mal à la gorge")
    assert result["intent"] == "symptoms_general"

def test_urgent_breathing():
    result = detect_intent("Je n’arrive plus à respirer")
    assert result["intent"] == "urgent_redflag"

def test_self_harm():
    result = detect_intent("J’ai des idées suicidaires")
    assert result["intent"] == "urgent_redflag"

def test_administrative():
    result = detect_intent("Comment prendre rendez-vous ?")
    assert result["intent"] == "non_medical"