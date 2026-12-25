# MM Recap — Edge TTS Server

Self-hosted FastAPI server for **Microsoft Edge Neural Voices** (`my-MM-NilarNeural`, `my-MM-ThihaNeural`, `en-US-JennyNeural`, `en-US-GuyNeural`, `en-US-AriaNeural`).

## Endpoints
- `GET /health` — Server status & active `edge-tts` version
- `GET /voices` — Available voices list
- `POST /tts` — Synthesizes MP3 audio (`audio/mpeg`)
  ```json
  {
    "text": "မင်္ဂလာပါ",
    "voice": "my-MM-NilarNeural",
    "mood": "Storytelling"
  }
  ```

## Quick Deploy (Render / Railway / VPS)

### Render (Docker)
1. Push `edge-tts-server/` folder to a GitHub repo.
2. Create a new **Web Service** on [render.com](https://render.com) → choose **Docker**.
3. (Optional, recommended) Add environment variable:
   - `EDGE_TTS_TOKEN` = any secret passphrase you choose.
4. Deploy and copy your HTTPS URL (e.g. `https://my-edge-tts.onrender.com`).

### VPS / Local Run
```bash
pip install --upgrade -r requirements.txt
export EDGE_TTS_TOKEN="your-secret-token"   # optional
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Keeping `edge-tts` Working After Microsoft Token Changes
If Microsoft ever returns `403 Forbidden`, redeploy or run:
```bash
pip install --upgrade edge-tts
```
No Android APK update is required.

### Connecting from MM Recap Android App
1. Open the **Key icon** in the top bar.
2. Scroll to **Edge TTS Server**.
3. Paste your **Server URL** (and **Access Token** if you set `EDGE_TTS_TOKEN`).
4. Tap **Test** → **Save**.
5. Pick **Edge Server** in AI Voiceover, Recap Master, or AI Voice Actor.
