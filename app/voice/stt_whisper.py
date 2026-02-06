from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")


client = OpenAI()

def transcribe_wav(wav_buffer) -> str:
    """
    Takes an in-memory WAV file (BytesIO)
    Returns transcribed text
    """
    try:
        transcript = client.audio.transcriptions.create(
            file=("audio.wav", wav_buffer),
            model="gpt-4o-transcribe",
            language="en"
        )
        return transcript.text.strip()
    except Exception as exc:
        print(f"STT error: {exc}")
        return ""
