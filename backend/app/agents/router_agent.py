from app.models import Route
from app.retrieval import tokenize


ACTION_TERMS = {
    "reset",
    "create",
    "open",
    "raise",
    "request",
    "install",
    "unlock",
    "approve",
    "check",
    "status",
    "ticket",
    "access",
}

RAG_TERMS = {
    "how",
    "what",
    "when",
    "policy",
    "guideline",
    "eligible",
    "eligibility",
    "benefit",
    "process",
    "explain",
}


class RouterAgent:
    def route(self, message: str) -> tuple[Route, float, str]:
        tokens = set(tokenize(message))
        action_hits = len(tokens & ACTION_TERMS)
        rag_hits = len(tokens & RAG_TERMS)

        if action_hits > rag_hits:
            confidence = min(0.95, 0.62 + action_hits * 0.08)
            return Route.action, confidence, "Request contains execution-oriented language and is best handled by tools."

        confidence = min(0.94, 0.65 + max(rag_hits, 1) * 0.07)
        return Route.rag, confidence, "Request is informational or policy-oriented and should be grounded in retrieved articles."
