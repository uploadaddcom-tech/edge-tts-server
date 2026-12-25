import hmac
import os
from typing import Optional

import edge_tts
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

app = FastAPI(title="MM Recap Edge TTS Server", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

DEFAULT_VOICE = "my-MM-NilarNeural"
ALLOWED_VOICES = {
    "my-MM-NilarNeural": {"label": "Nilar (MY)", "locale": "my-MM", "gender": "Female"},
    "my-MM-ThihaNeural": {"label": "Thiha (MY)", "locale": "my-MM", "gender": "Male"},
    "en-US-JennyNeural": {"label": "Jenny (EN)", "locale": "en-US", "gender": "Female"},
    "en-US-GuyNeural": {"label": "Guy (EN)", "locale": "en-US", "gender": "Male"},
    "en-US-AriaNeural": {"label": "Aria (EN)", "locale": "en-US", "gender": "Female"},
}

MOOD_PROSODY = {
    "Video Recap": ("+6%", "+0Hz"),
    "Promotional": ("+8%", "+4Hz"),
    "News Report": ("+2%", "+0Hz"),
    "Storytelling": ("-3%", "-2Hz"),
}


class TtsRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=15000)
    voice: str = Field(default=DEFAULT_VOICE)
    mood: Optional[str] = Field(default="Storytelling")
    rate: Optional[str] = Field(default=None)
    pitch: Optional[str] = Field(default=None)


def verify_token(x_server_token: Optional[str] = Header(default=None)) -> None:
    expected = os.getenv("EDGE_TTS_TOKEN", "").strip()
    if not expected:
        return
    provided = (x_server_token or "").strip()
    if not provided or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing X-Server-Token.")


@app.get("/health")
async def health(auth: None = Depends(verify_token)):
    return {
        "ok": True,
        "engine": "edge-tts",
        "version": getattr(edge_tts, "__version__", "unknown"),
        "voices": list(ALLOWED_VOICES.keys()),
    }


@app.get("/voices")
async def list_voices(auth: None = Depends(verify_token)):
    return [
        {"id": vid, **meta}
        for vid, meta in ALLOWED_VOICES.items()
    ]


@app.post("/tts")
async def synthesize(payload: TtsRequest, auth: None = Depends(verify_token)):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is empty.")

    voice = payload.voice.strip()
    if voice not in ALLOWED_VOICES:
        voice = DEFAULT_VOICE

    default_rate, default_pitch = MOOD_PROSODY.get(payload.mood or "", ("+0%", "+0Hz"))
    rate = (payload.rate or default_rate).strip() or "+0%"
    pitch = (payload.pitch or default_pitch).strip() or "+0Hz"

    try:
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        audio_chunks: list[bytes] = []
        async for chunk in communicate.stream():
            if chunk.get("type") == "audio":
                data = chunk.get("data")
                if data:
                    audio_chunks.append(data)

        audio_bytes = b"".join(audio_chunks)
        if len(audio_bytes) < 100:
            raise HTTPException(
                status_code=502,
                detail="edge-tts returned empty audio. Try upgrading edge-tts on the server.",
            )

        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "X-Voice-Used": voice,
                "Cache-Control": "no-store",
            },
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"edge-tts synthesis failed: {str(exc)[:200]}",
        )
