from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import subprocess, os, uuid, json, urllib.request, zipfile
from vosk import Model, KaldiRecognizer

# ---------- CONFIG ----------
SAMPLE_RATE = 16000
MODEL_URLS = {
    "English": "https://alphacephei.com/vosk/models/vosk-model-en-in-0.5.zip",
    "Hindi": "https://alphacephei.com/vosk/models/vosk-model-hi-0.22.zip"
}
MODEL_FOLDER = "models"
# ----------------------------

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Download & extract model if not present
def download_and_extract_model(url, model_name):
    model_path = os.path.join(MODEL_FOLDER, model_name)
    if not os.path.exists(model_path):
        os.makedirs(MODEL_FOLDER, exist_ok=True)
        zip_path = f"{model_name}.zip"
        print(f"[INFO] Downloading {model_name} ...")
        urllib.request.urlretrieve(url, zip_path)
        print(f"[INFO] Extracting {model_name} ...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(MODEL_FOLDER)
        os.remove(zip_path)
        print(f"[INFO] {model_name} ready!")
    return model_path

# Load model based on language
def load_model(language="English"):
    if language not in MODEL_URLS:
        language = "English"
    model_path = download_and_extract_model(MODEL_URLS[language], language)
    print(f"[INFO] Loading Vosk model: {language}")
    return Model(model_path)

# Convert uploaded audio to 16k mono WAV
def convert_to_wav_16k(in_path, out_path):
    cmd = [
        "ffmpeg", "-y", "-i", in_path,
        "-ac", "1", "-ar", str(SAMPLE_RATE),
        "-f", "wav", out_path
    ]
    subprocess.check_output(cmd, stderr=subprocess.STDOUT)

# ---------- API ENDPOINT ----------
@app.post("/transcribe")
async def transcribe_audio(language: str = "English", file: UploadFile = File(...)):
    try:
        # Load correct model dynamically
        model = load_model(language)

        # Temporary file paths
        tmp_in = f"/tmp/{uuid.uuid4().hex}.{file.filename.split('.')[-1]}"
        tmp_wav = f"/tmp/{uuid.uuid4().hex}.wav"

        # Save uploaded file
        with open(tmp_in, "wb") as f:
            f.write(await file.read())

        # Convert to 16kHz mono WAV
        convert_to_wav_16k(tmp_in, tmp_wav)

        # Transcribe using Vosk
        rec = KaldiRecognizer(model, SAMPLE_RATE)
        with open(tmp_wav, "rb") as f:
            data = f.read()
            rec.AcceptWaveform(data)
            result = json.loads(rec.FinalResult())

        return {"text": result.get("text", "")}

    finally:
        # Clean up temporary files
        for p in (tmp_in, tmp_wav):
            if os.path.exists(p):
                os.remove(p)
