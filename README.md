# Real-Time Voice Insurance Eligibility Agent

A deterministic, real-time voice agent for insurance eligibility verification built for **reliability under real phone-call conditions**.

This system integrates **LiveKit (WebRTC)** for audio streaming, **Whisper ASR**, **LangGraph state machines**, and **Text-to-Speech**, with explicit safeguards against noisy ASR, partial answers, and hallucinated state updates.

---

## Why This Project

Most voice-agent demos fail in real calls due to noisy ASR, interruptions, partial answers, and uncontrolled LLM behavior.

This project focuses on **production reliability**:
- deterministic state transitions
- explicit confidence gating
- structured transcripts
- zero assumptions or inferred data

---

## High-Level System Flow

```mermaid
flowchart LR
    A[Insurance Rep Audio Input] --> B[LiveKit WebRTC Audio Stream]
    B --> C[Audio Buffering + Silence Detection]
    C --> D[Whisper ASR]
    D --> E[ASR Text]
    E --> F[LangGraph State Machine]
    F --> G[Text-to-Speech]
    G --> H[Audio Playback]
    F --> I{High Confidence?}
    I -->|No| J[Repeat Request]
    I -->|Yes| F
```

### LangGraph Conversation Control

```mermaid
flowchart LR
    S[Start] --> P[Preprocessor]
    P -->|Low confidence| R[Repeat Request]
    P -->|Patient info question| PI[Handle Patient Info]
    P -->|Small talk| ST[Small Talk]
    P -->|Ask next| AN[Ask Next Question]

    R --> AMF[Advance Missing Fields]
    PI --> AMF
    ST --> AMF
    AN --> AMF

    AMF --> CMF{Check Missing Fields?}
    CMF -->|done| EC[End Call]
    CMF -->|wait| EOT[End Turn]
```

---

## Project Structure
- `app/agent/` — graph logic, prompts, state
- `app/voice/` — LiveKit, STT, TTS
- `main.py` — local CLI simulation

---

## Notes
- `.env` contains secrets and should never be committed.
- The agent uses a deterministic question order (no extraction).