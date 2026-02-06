from openai import OpenAI
import soundfile as sf
import sounddevice as sd
import tempfile
import os

# Create client once
client = OpenAI()

def speak(text: str):
    """
    Convert text to speech and play it.
    """
    if not text.strip():
        return

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        filename = f.name

    try:
        response = client.audio.speech.create(
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=text
        )

        # write audio to file
        response.stream_to_file(filename)

        # play audio
        data, samplerate = sf.read(filename)
        sd.play(data, samplerate)
        sd.wait()

    except Exception as exc:
        print(f"TTS error: {exc}")
    finally:
        if os.path.exists(filename):
            os.remove(filename)
