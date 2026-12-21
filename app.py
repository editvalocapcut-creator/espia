import os
import requests
from flask import Flask, request

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "qwen/qwen3.8-27b"

MOUVEMENTS = ["NON", "OUI", "SALUT", "CURIEUX", "NEUTRE"]


@app.get("/")
def index():
    return "OK", 200


@app.post("/ask")
def ask():
    question = request.get_data(as_text=True).strip()
    if not question:
        return "Question vide", 400
    if not GROQ_API_KEY:
        return "Cle Groq manquante", 500

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Reponds en francais tres court, sans accents, max 45 caracteres. "
                    "Choisis un mouvement servo parmi: NON, OUI, SALUT, CURIEUX, NEUTRE. "
                    "Format obligatoire: MOUVEMENT: <NOM> | <reponse>"
                ),
            },
            {"role": "user", "content": question},
        ],
        "max_tokens": 200,
        "temperature": 0.3,
    }

    try:
        r = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
    except requests.RequestException as e:
        return f"Erreur reseau Groq: {e}", 502

    if not r.ok:
        return f"Erreur Groq {r.status_code}: {r.text[:200]}", 502

    data = r.json()
    print("GROQ RAW:", data, flush=True)
    msg = data.get("choices", [{}])[0].get("message", {})
    texte = (msg.get("content") or "").strip()
    if not texte:
        texte = "MOUVEMENT: NEUTRE | Reponse vide"
    return texte[:80], 200, {"Content-Type": "text/plain; charset=utf-8"}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
