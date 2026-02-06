import asyncio
import os
import time
import wave
import io
import sys
import numpy as np
from dotenv import load_dotenv

# Ensure project root is on sys.path when running this file directly
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from livekit import rtc
from livekit.api import AccessToken, VideoGrants

from app.voice.stt_whisper import transcribe_wav

from app.voice.tts import speak
from app.agent.call_session import init_call, process_insurance_turn

# ---------------------------------------------------------------------
# ENV
# ---------------------------------------------------------------------
load_dotenv()

LIVEKIT_API = os.getenv("LIVEKIT_API")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
LIVEKIT_URL = os.getenv("LIVEKIT_URL") or os.getenv("livekit_url")
ROOM_NAME = "test"

# ---------------------------------------------------------------------
# GLOBAL STATE (simple + correct)
# ---------------------------------------------------------------------
ACTIVE_PARTICIPANT = None
audio_buffer = []
buffer_lock = asyncio.Lock()
last_speech_time = None
CALL_ENDED = False

SILENCE_THRESHOLD = 0.8        # seconds
MIN_FRAMES = 20
ENERGY_THRESHOLD = 300         # RMS threshold for int16 audio


# ---------------------------------------------------------------------
# AUDIO HELPERS
# ---------------------------------------------------------------------
def is_speech(frame: rtc.AudioFrame) -> bool:
    pcm = np.frombuffer(frame.data, dtype=np.int16)

    if pcm.size == 0:
        return False

    pcm = pcm.astype(np.float32)
    rms = np.sqrt(np.mean(pcm ** 2))

    return rms > ENERGY_THRESHOLD


def frames_to_wav(frames):
    if not frames:
        return None

    sample_rate = frames[0].sample_rate
    num_channels = frames[0].num_channels

    pcm_chunks = [
        np.frombuffer(frame.data, dtype=np.int16) for frame in frames
    ]
    pcm_all = np.concatenate(pcm_chunks)

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(num_channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_all.tobytes())

    buffer.seek(0)
    return buffer


# ---------------------------------------------------------------------
# SILENCE WATCHER
# ---------------------------------------------------------------------
async def silence_watcher():
    global audio_buffer, last_speech_time, ACTIVE_PARTICIPANT
    global CALL_ENDED

    while True:
        if CALL_ENDED:
            await asyncio.sleep(0.1)
            continue
        # wait until someone joins
        if ACTIVE_PARTICIPANT is None:
            await asyncio.sleep(0.1)
            continue

        if last_speech_time is not None:
            elapsed = time.time() - last_speech_time

            if elapsed > SILENCE_THRESHOLD:
                async with buffer_lock:
                    frames = audio_buffer.copy()
                    audio_buffer.clear()
                last_speech_time = None

                if len(frames) < MIN_FRAMES:
                    continue

                wav_audio = frames_to_wav(frames)
                if not wav_audio:
                    continue

                print("🎤 Sending audio to Whisper")
                user_text = transcribe_wav(wav_audio)
                print("📝 STT:", repr(user_text))

                if not user_text.strip():
                    continue

                normalized = "".join(
                    ch if (ch.isalpha() or ch.isspace()) else " "
                    for ch in user_text.lower()
                )
                tokens = {t for t in normalized.split() if t}
                if tokens.intersection({"exit", "quit", "bye"}):
                    CALL_ENDED = True
                    agent_reply = "Ending the call. Thank you."
                else:
                    agent_reply = process_insurance_turn(
                        ACTIVE_PARTICIPANT,
                        user_text
                    )

                print("🤖 Agent:", agent_reply)
                speak(agent_reply)

        await asyncio.sleep(0.1)


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------
async def main():
    global ACTIVE_PARTICIPANT, audio_buffer, last_speech_time

    room = rtc.Room()

    if not LIVEKIT_URL:
        raise ValueError("LIVEKIT_URL is not set in the environment.")

    @room.on("participant_connected")
    def on_participant_connected(participant):
        global ACTIVE_PARTICIPANT
        print(f"participant connected: {participant.identity}")
        ACTIVE_PARTICIPANT = participant.identity
        init_call(participant.identity)

    @room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        print(f"track subscribed from {participant.identity}")
        print(" track type:", type(track))

        if not isinstance(track, rtc.RemoteAudioTrack):
            return

        async def read_audio():
            global audio_buffer, last_speech_time
            audio_stream = rtc.AudioStream(track)

            async for event in audio_stream:
                frame = event.frame
                async with buffer_lock:
                    audio_buffer.append(frame)

                if is_speech(frame):
                    last_speech_time = time.time()

        asyncio.create_task(read_audio())

    token = (
        AccessToken(
            api_key=LIVEKIT_API,
            api_secret=LIVEKIT_API_SECRET
        )
        .with_identity("insurance_agent")
        .with_grants(VideoGrants(room_join=True, room=ROOM_NAME))
        .to_jwt()
    )

    await room.connect(LIVEKIT_URL, token)
    print("connected to livekit room")

    # 🔥 START ONCE — DO NOT TIE TO EVENTS
    asyncio.create_task(silence_watcher())

    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
