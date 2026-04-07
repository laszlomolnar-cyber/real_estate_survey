import openai, io

def transcribe_audio(file_bytes: bytes) -> str:
    audio_file = io.BytesIO(file_bytes)
    # Itt a Whisper API hívás történik (pszeudokód):
    transcript = openai.Audio.transcriptions.create(model="whisper-1", file=audio_file)
    return transcript.text
