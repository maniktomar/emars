import pytest

from app.agents.action_agent import ActionAgent
from app.agents.critic_agent import CriticAgent
from app.agents.rag_agent import RagAgent
from app.agents.router_agent import RouterAgent
from app.knowledge_base import ARTICLES
from app.models import Citation, Route
from app.retrieval import TfidfRetriever, tokenize


@pytest.mark.parametrize(
    "message,expected",
    [
        ("What is the parental leave policy?", Route.rag),
        ("Explain the expense reimbursement process", Route.rag),
        ("Please reset my password and open a ticket", Route.action),
        ("Request access and install the VPN client", Route.action),
    ],
)
def test_router_separates_informational_from_execution_requests(message, expected):
    route, confidence, summary = RouterAgent().route(message)
    assert route == expected
    assert 0 < confidence <= 0.95
    assert summary


def test_router_defaults_to_rag_for_ambiguous_input():
    route, confidence, _ = RouterAgent().route("hello there")
    # Grounding an unclear request in retrieved articles is safer than firing a tool at it.
    assert route == Route.rag
    assert confidence > 0


def test_retriever_ranks_the_relevant_article_first():
    citations = TfidfRetriever().search("How do I reset my password?")
    assert citations
    assert citations[0].article_id.startswith("IT")
    assert citations[0].score > 0
    assert citations == sorted(citations, key=lambda c: c.score, reverse=True)


def test_retriever_returns_nothing_for_unmatchable_query():
    assert TfidfRetriever().search("!!! ??? ***") == []


def test_retriever_respects_the_result_limit():
    assert len(TfidfRetriever().search("policy", limit=2)) <= 2


def test_tokenizer_lowercases_and_drops_punctuation():
    assert tokenize("VPN, Password-Reset!") == ["vpn", "password-reset"]


def test_knowledge_base_ids_are_unique():
    ids = [article.article_id for article in ARTICLES]
    assert len(ids) == len(set(ids))
    assert all(article.title and article.body for article in ARTICLES)


def test_rag_agent_grounds_its_answer_in_a_citation():
    answer, citations, confidence = RagAgent().answer("What is the laptop replacement policy?")
    assert citations
    assert citations[0].title.split()[0].lower() in answer.lower()
    assert 0 < confidence <= 0.96


def test_rag_agent_declines_when_nothing_is_retrieved():
    answer, citations, confidence = RagAgent().answer("!!! ??? ***")
    assert citations == []
    assert "support case" in answer.lower()
    # An ungrounded answer must carry visibly lower confidence.
    assert confidence < 0.5


def test_action_agent_emits_a_react_trace_and_stable_reference():
    answer, steps, confidence = ActionAgent().run("reset my password", "E-1024")
    assert [step["type"] for step in steps] == ["Thought", "Action", "Observation", "Final Answer"]
    assert "EMARS-" in answer
    assert confidence > 0.5

    repeat, _, _ = ActionAgent().run("reset my password", "E-1024")
    assert repeat.split("`")[1] == answer.split("`")[1], "same request should reuse the same reference"


def test_action_agent_reference_varies_by_employee():
    first, _, _ = ActionAgent().run("reset my password", "E-1")
    second, _, _ = ActionAgent().run("reset my password", "E-2")
    assert first.split("`")[1] != second.split("`")[1]


def test_critic_penalises_an_uncited_rag_answer():
    grounded = CriticAgent().evaluate(
        Route.rag,
        "A sufficiently long grounded answer that explains the policy in enterprise tone.",
        [Citation(article_id="IT-001", title="t", snippet="s", score=0.9)],
    )
    ungrounded = CriticAgent().evaluate(
        Route.rag,
        "A sufficiently long grounded answer that explains the policy in enterprise tone.",
        [],
    )
    assert ungrounded[0] < grounded[0]
    assert "citation" in ungrounded[1].lower()


def test_critic_penalises_overstated_certainty_and_terseness():
    overstated, notes = CriticAgent().evaluate(
        Route.action,
        "This will definitely resolve the issue and we guarantee the outcome for you today.",
        [],
    )
    terse, terse_notes = CriticAgent().evaluate(Route.action, "Done.", [])
    assert overstated < 10 and "certainty" in notes.lower()
    assert terse < 10 and "terse" in terse_notes.lower()


def test_critic_score_never_drops_below_one():
    score, _ = CriticAgent().evaluate(Route.rag, "Definitely guarantee.", [])
    assert score >= 1
