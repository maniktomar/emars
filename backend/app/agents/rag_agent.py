from app.models import Citation
from app.retrieval import TfidfRetriever


class RagAgent:
    def __init__(self, retriever: TfidfRetriever | None = None) -> None:
        self.retriever = retriever or TfidfRetriever()

    def answer(self, message: str) -> tuple[str, list[Citation], float]:
        citations = self.retriever.search(message)
        if not citations:
            return (
                "I could not find a reliable enterprise article for that request. Please open a support case so the right team can verify the answer.",
                [],
                0.35,
            )

        lead = citations[0]
        answer = (
            f"Based on {lead.title}, {lead.snippet} "
            "If your situation has unusual compliance, legal, or manager-approval constraints, create a support case so the policy owner can review it."
        )
        confidence = min(0.96, 0.55 + lead.score)
        return answer, citations, round(confidence, 2)
