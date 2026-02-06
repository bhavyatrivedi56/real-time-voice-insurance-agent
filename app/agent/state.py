#this is to store every state that is required in the langgraph

from pydantic import BaseModel
from typing import TypedDict, List, Literal, Optional
from langgraph.graph import StateGraph

class Copay(BaseModel):
    primary_care: str = "unknown"
    specialist: str = "unknown"

class Deductible(BaseModel):
    individual_total: str = "unknown"
    individual_remaining: str = "unknown"

class CoInsurance(BaseModel):
    general_coinsurance: str = "unknown"
    dme_coinsurance: str = "unknown"
    diabetic_coinsurance: Optional[str] =  "unknown"



class EligibilityReport(BaseModel):
    patient_id: str = "unknown"
    patient_name: str = "unknown"
    patient_dob: str = "unknown"
    eligibility_status: Literal["active", "inactive", "patient not found", "unknown"] = "unknown"
    effective_date: Optional[str] = "unknown"
    termination_date: Optional[str] = "unknown"
    copay: Copay = Copay()
    co_insurance: CoInsurance = CoInsurance()
    deductible: Deductible = Deductible()
    moop: str = "unknown"
    prior_auth_required: Literal["yes", "no", "unknown"] = "unknown"



class TranscriptTurn(BaseModel):
    speaker: Literal["INSURANCE", "AGENT"]
    text: str
    timestamp: Optional[str] = None

class Preprocessresult(BaseModel):
    speaker: Literal["INSURANCE", "AGENT"]
    turn_type: Literal["QUESTION","ANSWER","GENERIC"]
    requested_slots: list[Literal["patient_name","patient_dob","patient_id"]]
    intent: Literal["REQUEST_ELIGIBILITY_INFO","ASKING_QUESTION","GENERIC"]
    confidence: Literal["high","low"]
    should_commit: bool

class EligibilityState(BaseModel):
    patient_id: str
    patient_full_name: str
    patient_dob: str
    item_required: str
    call_transcript: List[TranscriptTurn]
    output: Optional[EligibilityReport] = None
    missing_fields: list[str] = []
    conversation_done: bool = False
    direction: Literal["answer_insurance","ask_next_elligibilty_question","PROCESS_ELIGIBILITY_UPDATE","end_call"] = "ask_next_elligibilty_question"
    confidence: Literal["high","low"] = "low"
    preprocessor: Optional[Preprocessresult] = None
    conversation_started: bool = False
    should_extract: bool = False


REQUIRED_ELIGIBILITY_FIELDS = [
    "eligibility_status",
    "termination_date",
    "copay",
    "co_insurance",
    "deductible",
    "moop",
    "prior_auth_required",
]



                                   
