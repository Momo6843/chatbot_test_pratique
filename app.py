from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from fastapi.responses import JSONResponse

from src.pipeline import build_response
from src.rate_limit import check_rate_limit
from src.metrics import snapshot

app = FastAPI(
    title="Tessan - Chatbot",
    description="Medical chatbot"
)



SESSION_STORE = {}

class ChatInput(BaseModel):
    message: str
    user_id: str = "anonymous"

#  endpoint


@app.post("/chat")
def chat(payload: ChatInput, request: Request):

    ip = request.client.host if request.client else "noip"
    key = f"{payload.user_id}_{ip}"


    rl = check_rate_limit(key)
    if not rl["allowed"]:
        raise HTTPException(
            status_code=429,
            detail=f"Too many requests. Retry after {rl['retry_after_s']}s"
        )

   
    if payload.user_id not in SESSION_STORE:
        SESSION_STORE[payload.user_id] = []

    history = SESSION_STORE[payload.user_id]

     #Build response (history injected)
   
    response = build_response(
        user_text=payload.message,
        history=history
    )

    #historique pour contexte LLM 
    history.append({"role": "user", "content": payload.message})
    history.append({"role": "assistant", "content": response["answer"]})

    
    MAX_TURNS = 5
    if len(history) > MAX_TURNS * 2:
        SESSION_STORE[payload.user_id] = history[-MAX_TURNS * 2:]

    return JSONResponse(response)



@app.get("/metrics")
def metrics():
    return JSONResponse(snapshot())