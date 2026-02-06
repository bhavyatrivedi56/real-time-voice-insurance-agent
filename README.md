# Real-Time Voice Insurance Eligibility Agent

A deterministic, real-time voice agent for insurance eligibility verification, designed for **reliability in real phone-call conditions**.

The system integrates **LiveKit (WebRTC)** for real-time audio streaming, **Whisper ASR**, **LangGraph** for structured conversation control, and **Text-to-Speech**, with explicit safeguards against noisy ASR, partial answers, and uncontrolled LLM behavior.

---

## Why This Project

Most voice-agent demos fail in real-world calls due to:
- noisy ASR output
- interruptions and partial responses
- free-form LLM loops
- hallucinated or inferred data

This project focuses on **production-oriented reliability**:
- deterministic state transitions
- explicit confidence gating before state mutation
- structured, audit-friendly transcripts
- no assumptions or inferred eligibility data

---

## High-Level System Flow

```mermaid
flowchart LR
    A[Insurance Rep<br/>Audio Input] --> B[LiveKit<br/>WebRTC Audio Stream]
    B --> C[Audio Buffering<br/>+ Silence Detection]
    C --> D[Whisper ASR]
    D --> E[ASR Text]
    E --> F[Preprocessor<br/>Intent + Confidence]
    F -->|Low confidence| G[Repeat Request]
    F -->|High confidence| H[LangGraph State Machine]
    H --> I[Agent Text Response]
    I --> J[Text-to-Speech]
    J --> K[Audio Playback]
```

```mermaid
stateDiagram-v2
    [*] --> Preprocessor

    Preprocessor --> RepeatRequest: low_confidence
    Preprocessor --> HandlePatientInfo: insurance_asks_patient_info
    Preprocessor --> SmallTalk: generic_turn
    Preprocessor --> AskNextQuestion: otherwise

    RepeatRequest --> AdvanceMissingFields
    HandlePatientInfo --> AdvanceMissingFields
    SmallTalk --> AdvanceMissingFields
    AskNextQuestion --> AdvanceMissingFields

    AdvanceMissingFields --> CheckMissingFields

    CheckMissingFields --> EndCall: no_missing_fields
    CheckMissingFields --> [*]: still_missing_fields
```

## Core Design Principles

- Deterministic state management using LangGraph
- Preprocessor gate before mutating conversation state
- Explicit missing-field tracking (no inference, no guessing)
- Audit-friendly transcripts for debugging and review

## Eligibility Fields Tracked

- Eligibility status
- Termination date
- Copay
- Coinsurance
- Deductible
- Maximum out-of-pocket (MOOP)
- Prior authorization requirement

## Project Structure
```
app/
+-- agent/
¦   +-- graph.py           # LangGraph state machine
¦   +-- state.py           # Pydantic schemas and state
¦   +-- prompt.py          # Prompt definitions
¦   +-- call_session.py    # Per-call lifecycle
+-- voice/
¦   +-- stt_whisper.py     # Whisper ASR
¦   +-- tts.py             # Text-to-Speech
+-- livekit/
¦   +-- client.py          # LiveKit real-time audio client
¦   +-- token.py           # Token generation
```

## Running Locally

### Requirements
- Python 3.10+
- LiveKit server (local or cloud)
- OpenAI API key

### Environment Variables
```
OPENAI_API_KEY=your_openai_key
LIVEKIT_API=your_livekit_key
LIVEKIT_API_SECRET=your_livekit_secret
LIVEKIT_URL=wss://your-livekit-url
```

### Run
```
python app/livekit/token.py
python app/livekit/client.py
```

Join the LiveKit room as the insurance representative and speak normally.

## Current Limitations

- No ASR model fine-tuning (uses Whisper as-is)
- No personalization or long-term memory
- No horizontal scaling or multi-call orchestration
- Evaluation harness is currently synthetic / manual

## Planned Improvements

- ASR confidence calibration and repair loop
- Automated conversation evaluation framework
- Human-in-the-loop review triggers
- Latency and cost benchmarking across models