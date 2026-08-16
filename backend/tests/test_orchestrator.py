from app.models import ChatRequest, Route
from app.orchestrator import Orchestrator


def test_policy_question_routes_to_rag_with_citations():
    response = Orchestrator().handle(ChatRequest(message="What is the parental leave policy?"))

    assert response.route == Route.rag
    assert response.citations
    assert response.critic_score >= 8
    assert not response.retry_recommended


def test_execution_request_routes_to_action_with_react_steps():
    response = Orchestrator().handle(ChatRequest(message="Please reset my password and open a ticket", employee_id="E-1"))

    assert response.route == Route.action
    assert response.reasoning[1].agent == "Action"
    assert response.reasoning[1].details["react_steps"][0]["type"] == "Thought"
    assert response.critic_score >= 8
