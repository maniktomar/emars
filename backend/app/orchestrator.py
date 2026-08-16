from time import perf_counter

from app.agents.action_agent import ActionAgent
from app.agents.critic_agent import CriticAgent
from app.agents.rag_agent import RagAgent
from app.agents.router_agent import RouterAgent
from app.config import settings
from app.models import ChatRequest, ChatResponse, ReasoningStep, Route
from app.tracing.setup import agent_span


class Orchestrator:
    def __init__(self) -> None:
        self.router = RouterAgent()
        self.rag = RagAgent()
        self.action = ActionAgent()
        self.critic = CriticAgent()

    def handle(self, request: ChatRequest) -> ChatResponse:
        reasoning: list[ReasoningStep] = []

        start = perf_counter()
        with agent_span("RouterSpan", conversation_id=request.conversation_id):
            route, route_confidence, route_summary = self.router.route(request.message)
        reasoning.append(
            ReasoningStep(
                agent="Router",
                status="completed",
                latency_ms=self._elapsed_ms(start),
                summary=route_summary,
                details={"route": route.value, "confidence": route_confidence},
            )
        )

        citations = []
        specialist_details = {}
        start = perf_counter()
        if route == Route.rag:
            with agent_span("RAGSpan", conversation_id=request.conversation_id):
                answer, citations, confidence = self.rag.answer(request.message)
            specialist = "RAG"
            specialist_summary = f"Retrieved {len(citations)} citation(s) and generated a grounded answer."
            specialist_details = {"citations": [citation.article_id for citation in citations]}
        else:
            with agent_span("ActionSpan", conversation_id=request.conversation_id, demo_mode=settings.demo_mode):
                answer, react_steps, confidence = self.action.run(request.message, request.employee_id)
            specialist = "Action"
            specialist_summary = "Completed a simulated ReAct tool workflow in demo mode."
            specialist_details = {"react_steps": react_steps}

        reasoning.append(
            ReasoningStep(
                agent=specialist,
                status="completed",
                latency_ms=self._elapsed_ms(start),
                summary=specialist_summary,
                details=specialist_details,
            )
        )

        start = perf_counter()
        with agent_span("CriticSpan", conversation_id=request.conversation_id):
            critic_score, critic_summary = self.critic.evaluate(route, answer, citations)
        reasoning.append(
            ReasoningStep(
                agent="Critic",
                status="completed",
                latency_ms=self._elapsed_ms(start),
                summary=critic_summary,
                details={"score": critic_score, "threshold": settings.critic_threshold},
            )
        )

        return ChatResponse(
            conversation_id=request.conversation_id,
            route=route,
            answer=answer,
            confidence=round(min(confidence, route_confidence), 2),
            citations=citations,
            reasoning=reasoning,
            critic_score=critic_score,
            retry_recommended=critic_score < settings.critic_threshold,
        )

    @staticmethod
    def _elapsed_ms(start: float) -> int:
        return max(1, int((perf_counter() - start) * 1000))
