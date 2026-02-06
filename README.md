# Real-Time Voice Insurance Eligibility Agent

A deterministic, real-time voice agent for insurance eligibility verification, built for **reliability in real phone-call conditions**.

The system integrates **LiveKit (WebRTC)** for real-time audio streaming, **Whisper ASR**, **LangGraph** for structured conversation control, and **Text-to-Speech**, with explicit safeguards against noisy ASR, partial answers, and uncontrolled LLM behavior.

---

## Architecture Overview (Visual)

![Architecture Overview](assets/architecture.png)

---

## Why This Project

Most voice-agent demos fail in real-world calls due to noisy ASR, interruptions, partial answers, and free-form LLM loops.

This project focuses on **production reliability**:
- deterministic state transitions
- confidence gating before state mutation
- structured, audit-friendly transcripts
- zero inferred or assumed eligibility data

---

## High-Level System Flow

```mermaid
flowchart LR
    A["Insurance Rep<br/>Audio Input"]
    B["LiveKit<br/>WebRTC Audio Stream"]
    C["Audio Buffering<br/>+ Silence Detection"]
    D["Whisper ASR"]
    E["ASR Text"]
    F["Preprocessor<br/>Intent + Confidence"]
    G["Repeat Request"]
    H["LangGraph State Machine"]
    I["Agent Text Response"]
    J["Text-to-Speech"]
    K["Audio Playback"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|Low confidence| G
    F -->|High confidence| H
    H --> I
    I --> J
    J --> K
```

## LangGraph Conversation Control

Conversation flow is governed by a LangGraph state machine, not autonomous free-form agents.

```mermaid
stateDiagram-v2
    [*] --> Preprocessor

    Preprocessor --> RepeatRequest: low_confidence
    Preprocessor --> HandlePatientInfo: patient_info_requested
    Preprocessor --> SmallTalk: generic_turn
    Preprocessor --> AskNextQuestion: default

    RepeatRequest --> AdvanceMissingFields
    HandlePatientInfo --> AdvanceMissingFields
    SmallTalk --> AdvanceMissingFields
    AskNextQuestion --> AdvanceMissingFields

    AdvanceMissingFields --> CheckMissingFields

    CheckMissingFields --> EndCall: no_missing_fields
    CheckMissingFields --> [*]: still_missing_fields
```

## How Reliability Is Enforced

- Low-confidence ASR turns do not mutate conversation state
- Eligibility fields advance only on high-confidence answers
- Agent never infers or guesses missing information
- Conversation ends only when all required fields are resolved
- All turns are stored as structured, auditable transcripts

## Eligibility Fields Tracked

- Eligibility status
- Termination date
- Copay
- Coinsurance
- Deductible
- Maximum out-of-pocket (MOOP)
- Prior authorization requirement

## Project Structure

```text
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

```env
OPENAI_API_KEY=your_openai_key
LIVEKIT_API=your_livekit_key
LIVEKIT_API_SECRET=your_livekit_secret
LIVEKIT_URL=wss://your-livekit-url
```

### Run

```bash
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