from datetime import UTC, datetime
from hashlib import sha1


class ActionAgent:
    def run(self, message: str, employee_id: str | None) -> tuple[str, list[dict[str, str]], float]:
        ticket_seed = sha1(f"{employee_id}:{message}".encode("utf-8")).hexdigest()[:8].upper()
        ticket_id = f"EMARS-{ticket_seed}"
        now = datetime.now(UTC).isoformat(timespec="seconds")

        steps = [
            {"type": "Thought", "value": "Classify the operational intent and select the safest simulated enterprise tool."},
            {"type": "Action", "value": "service_desk.create_or_update_case"},
            {"type": "Observation", "value": f"Demo case {ticket_id} recorded at {now} for employee {employee_id or 'unknown'}."},
            {"type": "Final Answer", "value": "Confirm the action, include the reference, and avoid claiming external completion outside demo mode."},
        ]

        answer = (
            f"I created a demo support workflow reference `{ticket_id}` for this request. "
            "A service desk analyst would verify identity, approvals, and system status before making production changes."
        )
        return answer, steps, 0.86
