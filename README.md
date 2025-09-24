# Speech-to-Text API

This is a FastAPI backend using Vosk models for speech-to-text. 
It can be deployed directly on Render.

## Deploy on Render
1. Push this repo to GitHub.
2. Go to Render → New Web Service → Connect GitHub repo.
3. Environment: Python
4. Build command: pip install -r requirements.txt
5. Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
6. Add `apt.txt` in repo for ffmpeg system package.

## API Endpoint
POST /transcribe

- Upload audio file (`webm` or other formats)
- Returns JSON with `text`
