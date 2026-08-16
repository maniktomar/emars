from app.models import Citation, Route


class CriticAgent:
    def evaluate(self, route: Route, answer: str, citations: list[Citation]) -> tuple[int, str]:
        score = 10
        notes: list[str] = []

        if route == Route.rag and not citations:
            score -= 4
            notes.append("RAG answer lacks citations.")
        if "guarantee" in answer.lower() or "definitely" in answer.lower():
            score -= 1
            notes.append("Tone may overstate certainty.")
        if len(answer) < 40:
            score -= 2
            notes.append("Answer is too terse for enterprise support.")

        if not notes:
            notes.append("Answer is grounded, appropriately cautious, and professional.")

        return max(score, 1), " ".join(notes)
