
import re
from ai_engine.incident_analyzer import analyze_incident
from ai_engine.memory.learn import learn_from_outcome



def get_required_input(label, min_words=2):
    while True:
        value = input(label).strip()

        words = value.split()

        if len(words) < min_words:
            print(
                f"Please provide meaningful information "
                f"using at least {min_words} words."
            )
            continue

        if not any(char.isalpha() for char in value):
            print("Input must contain meaningful text.")
            continue

        return value
def get_valid_incident_id():
    while True:
        incident_id = input("Incident ID (e.g., INC-003): ").strip().upper()

        if re.fullmatch(r"INC-\d{3,}", incident_id):
            return incident_id

        print("Invalid ID. Use the format INC-001.")


def run_incident_agent(incident):
    print("\n========== INCIDENTIQ ANALYSIS ==========")

    result = analyze_incident(incident)
    print(result["analysis"])

    print("\n========== ENGINEER FEEDBACK ==========")

    confirmed = input(
        "\nHas this incident been investigated and resolved? (yes/no): "
    ).strip().lower()

    if confirmed not in ("yes", "no"):
        print("Invalid response. No learning performed.")
        return

    if confirmed == "no":
        print("\nOutcome not confirmed. Nothing was learned.")
        return

    print("\nEnter the engineer-confirmed incident details.")

    incident_id = get_valid_incident_id()
    service = get_required_input("Service: ", 1)
    symptoms = get_required_input("Symptoms: ", 3)
    root_cause = get_required_input("Confirmed root cause: ", 3)
    resolution = get_required_input("Resolution applied: ", 3)
    outcome = get_required_input("Verified outcome: ", 3)
    confirmed_by = get_required_input("Confirmed by: ", 2)

    learning_result = learn_from_outcome(
        incident_id=incident_id,
        service=service,
        symptoms=symptoms,
        root_cause=root_cause,
        resolution=resolution,
        outcome=outcome,
        confirmed_by=confirmed_by
    )

    print("\n========== LEARNING RESULT ==========")
    print(learning_result["message"])
