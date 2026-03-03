import whisper

# Load model once
whisper_model = whisper.load_model("base")

def transcribe_audio(file_path: str):
    result = whisper_model.transcribe(file_path)
    return {
        "text": result.get("text", "").strip(),
        "language": result.get("language")
    }