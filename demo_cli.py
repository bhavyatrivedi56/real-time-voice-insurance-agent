from app.agent.call_session import init_call, process_insurance_turn, CALL_SESSIONS

def main():
    participant_id = "demo_call_1"

    # start call
    init_call(
        participant_id,
        patient_id="P-10023",
        patient_full_name="John Carter",
        patient_dob="1990-04-12",
        item_required="DME",
    )

    print("Insurance call started. Type 'exit' to stop.\n")

    # ✅ PRINT FIRST AGENT MESSAGE
    state = CALL_SESSIONS[participant_id]
    if state.call_transcript and state.call_transcript[-1].speaker == "AGENT":
        print(f"AGENT: {state.call_transcript[-1].text}")

    while True:
        user_input = input("INSURANCE: ")

        if user_input.lower() == "exit":
            break

        agent_reply = process_insurance_turn(
            participant_id=participant_id,
            user_text=user_input
        )

        print(f"AGENT: {agent_reply}")

if __name__ == "__main__":
    main()
