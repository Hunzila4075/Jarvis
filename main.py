import os
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai

load_dotenv()

app = FastAPI(title="Jarvis API", version="1.0.0")

# Enable CORS for n8n, ngrok and browser clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_gemini_client() -> Optional[genai.Client]:
    """Initialize Google GenAI client using environment variable or .env"""
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key and api_key != "AAP_KI_GEMINI_API_KEY":
        return genai.Client(api_key=api_key)
    return None


class CommandRequest(BaseModel):
    text: str = ""
    sender: str = "User"

    class Config:
        extra = "allow"


@app.get("/")
def root():
    return {
        "message": "Jarvis API is running",
        "status": "online"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/command")
def process_command(req: CommandRequest):
    """
    Called by n8n.
    Generates intelligent responses via Google Gemini 3.8 Flash.
    """
    clean_text = req.text.lstrip("=").strip() if req.text else ""
    clean_sender = req.sender.lstrip("=").strip() if req.sender else "User"

    print(f"[n8n] Request from {clean_sender}: '{clean_text}'")

    client = get_gemini_client()
    if not client:
        reply = (
            f"Hello {clean_sender}! Gemini API key is missing. "
            "Please paste your key in d:\\Jarvis\\.env (GEMINI_API_KEY=your_key) or main.py."
        )
    else:
        try:
            prompt = (
                f"You are Jarvis, a concise AI assistant. "
                f"The user {clean_sender} says: '{clean_text}'. Reply in at most 2 sentences."
            )
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
            )
            reply = response.text.strip() if response and response.text else "No response generated."
        except Exception as e:
            print(f"[Gemini Error]: {e}")
            reply = f"Gemini error: {str(e)}"

    return {
        "status": "success",
        "sender": clean_sender,
        "command": clean_text,
        "action": "none",
        "reply": reply
    }
