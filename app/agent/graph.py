# this is graph that involves llm's intelligence it asks eligibility questions to the insurance agent
from app.agent.state import EligibilityState, Preprocessresult, TranscriptTurn
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from app.agent.prompt import (
    preprocessor_prompt,
    patient_info_prompt,
    smalltalk_prompt,
    ask_next_prompt,
)
from typing import Literal
import os
from dotenv import load_dotenv

load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
os.environ["LANGCHAIN_PROJECT"] = "insurance-calling-agent"
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

llm_main = ChatOpenAI(model="gpt-5-mini-2025-08-07")
llm_fast = ChatOpenAI(model="gpt-4o-mini")
llm_preprocessor = llm_fast.with_structured_output(Preprocessresult)

# ---------- Helpers ----------

def format_transcript(call_transcript):
    return "\n".join(f"{t.speaker}: {t.text}" for t in call_transcript)

# ---------- Nodes ----------

def preprocessor(state: EligibilityState):
    last_message = state.call_transcript[-1].text if state.call_transcript else ""
    prompt_value = preprocessor_prompt.invoke({"last_message": last_message})
    result = llm_preprocessor.invoke(prompt_value)
    return {"preprocessor": result}

def handle_patient_info(state: EligibilityState):
    prompt_value = patient_info_prompt.invoke({
        "patient_id": state.patient_id,
        "patient_full_name": state.patient_full_name,
        "patient_dob": state.patient_dob,
        "requested_slots": ", ".join(state.preprocessor.requested_slots) if state.preprocessor else "",
        "missing_fields": ", ".join(state.missing_fields),
    })

    response = llm_main.invoke(prompt_value)
    agent_text = (response.content or "").strip()

    if not agent_text:
        agent_text = "Let me continue with the eligibility verification."

    state.call_transcript.append(
        TranscriptTurn(
            speaker="AGENT",
            text=agent_text
        )
    )

    return {"call_transcript": state.call_transcript}

def handle_smalltalk(state: EligibilityState):
    prompt_value = smalltalk_prompt.invoke({
        "missing_fields": ", ".join(state.missing_fields),
    })

    response = llm_main.invoke(prompt_value)
    agent_text = (response.content or "").strip()

    if not agent_text:
        agent_text = "Thank you. Can you confirm the eligibility status?"

    state.call_transcript.append(
        TranscriptTurn(
            speaker="AGENT",
            text=agent_text
        )
    )

    return {"call_transcript": state.call_transcript}

def ask_next_question(state: EligibilityState):
    prompt_value = ask_next_prompt.invoke({
        "missing_fields": ", ".join(state.missing_fields),
    })

    response = llm_main.invoke(prompt_value)
    agent_text = (response.content or "").strip()

    if not agent_text:
        agent_text = "Can you confirm the patient's eligibility status?"

    state.call_transcript.append(
        TranscriptTurn(
            speaker="AGENT",
            text=agent_text
        )
    )

    return {"call_transcript": state.call_transcript}

def repeat_request(state: EligibilityState):
    state.call_transcript.pop()
    state.call_transcript.append(
        TranscriptTurn(
            speaker="AGENT",
            text="Sorry, could you please repeat that?"
        )
    )
    return {"call_transcript": state.call_transcript}

def advance_missing_fields(state: EligibilityState):
    pre = state.preprocessor
    if not pre:
        return {}
    if pre.turn_type == "ANSWER" and pre.confidence == "high":
        if state.missing_fields:
            state.missing_fields.pop(0)
    return {"missing_fields": state.missing_fields}

# ---------- Routing ----------

def route_after_preprocess(state: EligibilityState) -> Literal["repeat", "patient_info", "smalltalk", "ask_next"]:
    if not state.call_transcript or state.call_transcript[-1].speaker != "INSURANCE":
        return "ask_next"

    pre = state.preprocessor
    last_message = state.call_transcript[-1].text if state.call_transcript else ""

    if pre and pre.confidence == "low":
        return "repeat"

    if pre and pre.turn_type == "QUESTION" and pre.requested_slots:
        return "patient_info"

    if pre and pre.turn_type == "GENERIC":
        return "smalltalk"

    return "ask_next"

# ---------- Missing field logic ----------

def check_missing_fields(state: EligibilityState):
    return {
        "missing_fields": state.missing_fields,
        "conversation_done": len(state.missing_fields) == 0
    }

def route_after_check(state: EligibilityState) -> Literal["wait", "done"]:
    return "done" if state.conversation_done else "wait"

def end_call(state: EligibilityState):
    state.call_transcript.append(
        TranscriptTurn(
            speaker="AGENT",
            text="Thank you for your help. That’s all I need."
        )
    )
    return {"call_transcript": state.call_transcript}

# ---------- Graph ----------

def build_graph():
    graph = StateGraph(EligibilityState)

    graph.add_node("run_preprocessor", preprocessor)
    graph.add_node("repeat_request", repeat_request)
    graph.add_node("handle_patient_info", handle_patient_info)
    graph.add_node("handle_smalltalk", handle_smalltalk)
    graph.add_node("ask_next_question", ask_next_question)
    graph.add_node("advance_missing_fields", advance_missing_fields)
    graph.add_node("check_missing_fields", check_missing_fields)
    graph.add_node("end_call", end_call)

    graph.add_edge(START, "run_preprocessor")
    graph.add_conditional_edges(
        "run_preprocessor",
        route_after_preprocess,
        {
            "repeat": "repeat_request",
            "patient_info": "handle_patient_info",
            "smalltalk": "handle_smalltalk",
            "ask_next": "ask_next_question",
        }
    )

    graph.add_edge("repeat_request", "advance_missing_fields")
    graph.add_edge("handle_patient_info", "advance_missing_fields")
    graph.add_edge("handle_smalltalk", "advance_missing_fields")
    graph.add_edge("ask_next_question", "advance_missing_fields")

    graph.add_edge("advance_missing_fields", "check_missing_fields")

    graph.add_conditional_edges(
        "check_missing_fields",
        route_after_check,
        {
            "wait": END,
            "done": "end_call",
        }
    )

    graph.add_edge("end_call", END)

    return graph.compile()
