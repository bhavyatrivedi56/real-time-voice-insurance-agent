from app.agent.graph import build_graph
from app.agent.state import EligibilityState, TranscriptTurn

# build graph ONCE
workflow = build_graph()

# one state per call (key = participant.identity)
CALL_SESSIONS: dict[str, EligibilityState] = {}


from app.agent.state import REQUIRED_ELIGIBILITY_FIELDS

def init_call(
    participant_id: str,
    patient_id: str = "P-10023",
    patient_full_name: str = "John Carter",
    patient_dob: str = "1990-04-12",
    item_required: str = "DME",
):
    state = EligibilityState(
        patient_id=patient_id,
        patient_full_name=patient_full_name,
        patient_dob=patient_dob,
        item_required=item_required,
        call_transcript=[],
        missing_fields=REQUIRED_ELIGIBILITY_FIELDS.copy(),
        conversation_done=False,
        output=None,
        confidence="low",
        direction="ask_next_elligibilty_question",
        preprocessor=None,
        conversation_started=True,
    )

    state.call_transcript.append(
        TranscriptTurn(
            speaker="AGENT",
            text="Hello, i am calling to verify eligibility details for the pateint?"
        )
    )

    CALL_SESSIONS[participant_id] = state




def process_insurance_turn(participant_id: str, user_text: str) -> str:
    """
    One turn of the insurance conversation
    """
    if user_text.strip().lower() in {"exit", "quit", "bye"}:
        return "Ending the call. Thank you."

    state = CALL_SESSIONS[participant_id]

    # add insurance speaker message
    state.call_transcript.append(
        TranscriptTurn(
            speaker="INSURANCE",
            text=user_text
        )
    )

    # run langgraph
    updated_state = workflow.invoke(state)

    # LangGraph returns a dict-like state (AddableValuesDict)
    if isinstance(updated_state, dict):
        # merge into existing pydantic state
        state = state.model_copy(update=updated_state)
        updated_state = state

    # store updated state
    CALL_SESSIONS[participant_id] = updated_state

    # last message is agent response
    return updated_state.call_transcript[-1].text
